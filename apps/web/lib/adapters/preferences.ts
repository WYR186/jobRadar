import type { UserPreferencesContract } from "@/lib/types/contracts";
import type { NotificationMode, PreferencesVM } from "@/lib/types/view-models";

function deriveNotificationMode(channels: string[]): NotificationMode {
  const hasConsoleOrSlack = channels.includes("console") || channels.includes("slack");
  const hasEmail = channels.includes("email");

  if (hasConsoleOrSlack && hasEmail) {
    return "hybrid";
  }

  if (hasEmail) {
    return "digest";
  }

  return "real-time";
}

export function adaptPreferences(contract: UserPreferencesContract): PreferencesVM {
  return {
    userId: contract.user_id,
    visaStatus: contract.visa_status,
    hardFilters: {
      requireSponsorship: contract.require_sponsorship,
      minScoreThreshold: contract.min_score_threshold,
      blockedCompanies: contract.blocked_companies,
      blockedKeywords: contract.blocked_keywords
    },
    riskPreferences: {
      tolerateUnknownSponsorship: !contract.require_sponsorship,
      allowStretchJobs: contract.min_score_threshold <= 0.55
    },
    targetJobTypes: contract.target_job_types,
    roleBuckets: contract.target_domains,
    locationPreference: {
      locations: contract.target_locations,
      remoteOk: contract.remote_ok
    },
    notificationMode: deriveNotificationMode(contract.notification_channels),
    notificationChannels: contract.notification_channels,
    notifyAboveScore: contract.notify_above_score,
    placeholders: contract._placeholders ?? {},
    updatedAt: contract.updated_at
  };
}
