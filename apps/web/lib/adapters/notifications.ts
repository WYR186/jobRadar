import type {
  NotificationDigestContract,
  NotificationPayloadContract,
  SponsorshipStatus,
  UserPreferencesContract
} from "@/lib/types/contracts";
import type {
  JobClassLabel,
  NotificationAlertVM,
  NotificationCenterVM,
  NotificationDigestVM,
  NotificationMode,
  ResumeVariant
} from "@/lib/types/view-models";

const RESUME_VARIANTS: ResumeVariant[] = ["swe", "ml", "data", "systems"];

function deriveMode(channels: string[]): NotificationMode {
  const realTime = channels.includes("console") || channels.includes("slack");
  const digest = channels.includes("email");

  if (realTime && digest) {
    return "hybrid";
  }

  if (digest) {
    return "digest";
  }

  return "real-time";
}

function toPercent(score: number): number {
  return Math.round(score * 100);
}

function classFromText(label: string | null | undefined): JobClassLabel | null {
  if (!label) {
    return null;
  }

  const normalized = label.trim().toLowerCase().replace(/[-_]/g, " ");
  if (normalized === "qualified") {
    return "Qualified";
  }
  if (normalized === "stretch") {
    return "Stretch";
  }
  if (normalized === "low chance" || normalized === "low_chance") {
    return "Low Chance";
  }

  return null;
}

function toClassLabel(score: number, status: SponsorshipStatus): JobClassLabel {
  if (status === "denied") {
    return "Low Chance";
  }
  if (score >= 75 && status !== "unlikely") {
    return "Qualified";
  }
  if (score >= 50) {
    return "Stretch";
  }
  return "Low Chance";
}

function normalizeResumeVariant(value: string | null | undefined): ResumeVariant | "unknown" {
  if (!value) {
    return "unknown";
  }
  return RESUME_VARIANTS.includes(value as ResumeVariant)
    ? (value as ResumeVariant)
    : "unknown";
}

function adaptDigest(contract: NotificationDigestContract): NotificationDigestVM {
  return {
    digestId: contract.digest_id,
    generatedAt: contract.generated_at,
    items: contract.items.map((item) => {
      const score = toPercent(item.total_score);
      const sponsorStatus = item.sponsorship_status ?? "unknown";
      const classLabel = classFromText(item.classification) ?? toClassLabel(score, sponsorStatus);
      const topReasons =
        item.top_reasons && item.top_reasons.length > 0 ? item.top_reasons : [item.reason];

      return {
        jobId: item.job_id,
        title: item.title,
        company: item.company,
        score,
        classLabel,
        bestResume: normalizeResumeVariant(item.best_resume),
        sponsorStatus,
        topReasons,
        reason: item.reason
      };
    })
  };
}

function adaptAlert(contract: NotificationPayloadContract): NotificationAlertVM {
  const score = toPercent(contract.total_score);
  const classLabel = classFromText(contract.classification) ?? toClassLabel(score, contract.sponsorship_status);

  return {
    id: contract.notification_id,
    sentAt: contract.sent_at ?? contract.created_at,
    channel: contract.channel,
    jobId: contract.job_id,
    title: contract.title,
    company: contract.company,
    location: contract.location ?? "Location TBD",
    sponsorshipStatus: contract.sponsorship_status,
    classLabel,
    bestResume: normalizeResumeVariant(contract.recommended_resume),
    score,
    reasons:
      contract.key_reasons.length > 0
        ? contract.key_reasons
        : [contract.classification ?? "Notification triggered"]
  };
}

export function adaptNotificationCenter(
  alerts: NotificationPayloadContract[],
  latestDigest: NotificationDigestContract,
  digestList: NotificationDigestContract[],
  preferences: UserPreferencesContract
): NotificationCenterVM {
  const normalizedDigestList = digestList
    .map(adaptDigest)
    .sort((a, b) => new Date(b.generatedAt).getTime() - new Date(a.generatedAt).getTime());
  const normalizedAlerts = alerts
    .map(adaptAlert)
    .sort((a, b) => new Date(b.sentAt).getTime() - new Date(a.sentAt).getTime());

  return {
    mode: deriveMode(preferences.notification_channels),
    latestDigest: adaptDigest(latestDigest),
    digestList: normalizedDigestList,
    recentAlerts: normalizedAlerts
  };
}
