import { adaptFeedbackOutcomeSummaryFromApi } from "@/lib/adapters/insights";
import type {
  ArchiveDecisionSnapshotApiContract,
  ExportArchiveCenterApiContract,
  ExportDecisionSummaryApiContract,
  FrontendBoundaryApiContract,
  NotificationDigestContract,
  SponsorshipStatus
} from "@/lib/types/contracts";
import type {
  ArchiveDecisionSnapshotVM,
  CapabilityLevel,
  ExportArchiveCenterVM,
  ExportedDecisionSummaryVM,
  FrontendBoundaryVM,
  JobClassLabel,
  NotificationDigestVM,
  ResumeVariant
} from "@/lib/types/view-models";

const RESUME_VARIANTS: ResumeVariant[] = ["swe", "ml", "data", "systems"];

function toPercent(value: number | null | undefined): number | null {
  if (typeof value !== "number" || Number.isNaN(value)) {
    return null;
  }
  if (value >= 0 && value <= 1) {
    return Math.round(value * 100);
  }
  return Math.round(value);
}

function normalizeResumeVariant(value: string | null | undefined): ResumeVariant | "unknown" {
  if (!value) {
    return "unknown";
  }
  return RESUME_VARIANTS.includes(value as ResumeVariant) ? (value as ResumeVariant) : "unknown";
}

function normalizeSponsorshipStatus(value: string | null | undefined): SponsorshipStatus {
  if (value === "confirmed" || value === "likely" || value === "unknown" || value === "unlikely" || value === "denied") {
    return value;
  }
  return "unknown";
}

function classFromText(value: string | null | undefined): JobClassLabel | null {
  if (!value) {
    return null;
  }
  const normalized = value.trim().toLowerCase().replace(/[-_]/g, " ");
  if (normalized === "qualified") {
    return "Qualified";
  }
  if (normalized === "stretch") {
    return "Stretch";
  }
  if (normalized === "low chance") {
    return "Low Chance";
  }
  return null;
}

function classFromScore(score: number | null, sponsorshipStatus: SponsorshipStatus): JobClassLabel {
  if (sponsorshipStatus === "denied") {
    return "Low Chance";
  }
  if (score !== null && score >= 75 && sponsorshipStatus !== "unlikely") {
    return "Qualified";
  }
  if (score !== null && score >= 50) {
    return "Stretch";
  }
  return "Low Chance";
}

function normalizeCapability(value: string | null | undefined, fallback: CapabilityLevel): CapabilityLevel {
  if (value === "available" || value === "partial" || value === "planned") {
    return value;
  }
  return fallback;
}

function adaptBoundary(boundary: FrontendBoundaryApiContract | null | undefined): FrontendBoundaryVM {
  const flags = Object.entries(boundary?.feature_flags ?? {}).map(([key, enabled]) => ({
    key,
    enabled: Boolean(enabled),
    note: enabled ? "enabled" : "disabled"
  }));

  return {
    ownershipMode: boundary?.ownership_mode === "team" ? "team-ready" : "personal-first",
    exportSupport: normalizeCapability(boundary?.export_support ?? null, "planned"),
    archiveSupport: normalizeCapability(boundary?.archive_support ?? null, "planned"),
    currentScope: boundary?.current_scope ?? [],
    futureReady: boundary?.future_ready ?? [],
    notSupported: boundary?.not_supported ?? [],
    featureFlags: flags,
    notes: boundary?.notes ?? [],
    isPlaceholder: boundary == null
  };
}

function adaptExportSummary(item: ExportDecisionSummaryApiContract): ExportedDecisionSummaryVM {
  const format =
    item.format === "json" || item.format === "csv" || item.format === "md" ? item.format : "unknown";

  return {
    exportId: item.export_id ?? item.id ?? `export-${Date.now()}`,
    generatedAt: item.generated_at ?? item.created_at ?? new Date().toISOString(),
    format,
    scope: item.scope ?? "unknown_scope",
    itemCount: typeof item.item_count === "number" ? item.item_count : null,
    includes: item.includes ?? [],
    previewLines: item.preview_lines ?? [],
    downloadUrl: item.download_url ?? null,
    sourceLabel: item.source_label ?? item.status ?? "export-api",
    isPlaceholder: item.status !== "ready"
  };
}

function adaptDigest(item: NotificationDigestContract): NotificationDigestVM {
  return {
    digestId: item.digest_id,
    generatedAt: item.generated_at,
    items: item.items.map((entry) => {
      const score = toPercent(entry.total_score) ?? 0;
      const sponsorStatus = normalizeSponsorshipStatus(entry.sponsorship_status ?? undefined);
      return {
        jobId: entry.job_id,
        title: entry.title,
        company: entry.company,
        score,
        classLabel: classFromText(entry.classification ?? null) ?? classFromScore(score, sponsorStatus),
        bestResume: normalizeResumeVariant(entry.best_resume ?? null),
        sponsorStatus,
        topReasons: entry.top_reasons ?? [],
        reason: entry.reason
      };
    })
  };
}

function adaptArchiveDecision(item: ArchiveDecisionSnapshotApiContract): ArchiveDecisionSnapshotVM | null {
  if (!item.job_id || !item.title || !item.company) {
    return null;
  }

  const score = toPercent(item.total_score ?? null);
  const sponsorshipStatus = normalizeSponsorshipStatus(item.sponsorship_status ?? undefined);
  const classLabel =
    classFromText(item.class_label ?? item.classification ?? null) ??
    classFromScore(score, sponsorshipStatus);

  return {
    snapshotId: item.snapshot_id ?? item.id ?? `archive-${item.job_id}-${Date.now()}`,
    archivedAt: item.archived_at ?? new Date().toISOString(),
    jobId: item.job_id,
    title: item.title,
    company: item.company,
    classLabel,
    sponsorshipStatus,
    bestResume: normalizeResumeVariant(item.best_resume ?? null),
    score,
    reasonSummary: item.reason_summary ?? "Archived decision snapshot.",
    source:
      item.source === "archive-api"
        ? "archive-api"
        : item.source === "digest-derived"
          ? "digest-derived"
          : "fallback"
  };
}

export function adaptExportArchiveCenterFromApi(
  center: ExportArchiveCenterApiContract,
  args?: {
    digestFallback?: NotificationDigestContract[];
    feedbackSummaryFallback?: ExportArchiveCenterApiContract["feedback_summary"];
    boundaryFallback?: FrontendBoundaryApiContract | null;
    forcePlaceholder?: boolean;
  }
): ExportArchiveCenterVM {
  const exportSummaries = (center.exports ?? []).map((item) => adaptExportSummary(item));
  const latestExport = center.latest_export
    ? adaptExportSummary(center.latest_export)
    : exportSummaries[0] ?? null;

  const digestSnapshotsSource =
    center.digest_snapshots && center.digest_snapshots.length > 0
      ? center.digest_snapshots
      : args?.digestFallback ?? [];
  const digestSnapshots = digestSnapshotsSource.map((digest) => adaptDigest(digest));

  const archivedDecisions = (center.archived_decisions ?? [])
    .map((item) => adaptArchiveDecision(item))
    .filter((item): item is ArchiveDecisionSnapshotVM => item !== null);

  const feedbackSummary = adaptFeedbackOutcomeSummaryFromApi(
    center.feedback_summary ?? args?.feedbackSummaryFallback ?? null
  );
  const boundaries = adaptBoundary(center.boundaries ?? args?.boundaryFallback ?? null);

  return {
    latestExport,
    exportSummaries,
    digestSnapshots,
    archivedDecisions,
    feedbackSummary,
    boundaries,
    latestVsArchiveHint:
      "Latest decisions remain editable in live views; archived snapshots are read-only review references.",
    notes: center.notes ?? [],
    isPlaceholder:
      args?.forcePlaceholder === true ||
      (exportSummaries.length === 0 && archivedDecisions.length === 0)
  };
}

export function adaptFrontendBoundaryFromApi(
  boundary: FrontendBoundaryApiContract | null | undefined
): FrontendBoundaryVM {
  return adaptBoundary(boundary);
}
