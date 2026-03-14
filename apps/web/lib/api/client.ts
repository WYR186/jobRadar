import {
  adaptExportArchiveCenterFromApi,
  adaptFrontendBoundaryFromApi
} from "@/lib/adapters/archive";
import { adaptFeedbackEvent, adaptFeedbackHistory } from "@/lib/adapters/feedback";
import {
  adaptFeedbackOutcomeSummaryFromApi,
  adaptInsightsOverviewFromApi,
  adaptJobHistoryFromApi
} from "@/lib/adapters/insights";
import {
  adaptJobDecisionDetailFromApi,
  adaptJobDetailFromMock,
  adaptJobsDecisionListFromApi,
  adaptJobsListFromMock
} from "@/lib/adapters/jobs";
import { adaptNotificationCenter } from "@/lib/adapters/notifications";
import { adaptPreferences } from "@/lib/adapters/preferences";
import { adaptResumesFromApi, adaptResumesFromMock } from "@/lib/adapters/resumes";
import { mockFeedbackEventsByJobId } from "@/lib/mocks/feedback";
import { mockExportArchiveCenter, mockFrontendBoundaries } from "@/lib/mocks/export-archive";
import { mockInsightsOverviewContract, mockJobHistoryById } from "@/lib/mocks/insights";
import { mockJobDetailsById, mockJobListContracts } from "@/lib/mocks/jobs";
import { mockLatestDigest, mockNotificationAlerts } from "@/lib/mocks/notifications";
import { mockPreferencesContract } from "@/lib/mocks/preferences";
import { mockResumeContracts } from "@/lib/mocks/resumes";
import type {
  ActivityEventApiContract,
  ArchiveDecisionSnapshotApiContract,
  DecisionPayloadApiContract,
  ExportArchiveCenterApiContract,
  ExportDecisionSummaryApiContract,
  FeedbackCreateInput,
  FeedbackEventApiContract,
  FeedbackOutcomeSummaryApiContract,
  FrontendBoundaryApiContract,
  InsightsOverviewApiContract,
  JobDecisionAggregateApiContract,
  JobDecisionDetailAggregateApiContract,
  JobDetailApiContract,
  JobExtractionApiContract,
  JobHistoryApiContract,
  JobIntelligenceApiContract,
  JobsListApiResponseContract,
  NotificationDigestContract,
  NotificationPayloadContract,
  PreferencesUpdateInput,
  ResumesListApiResponseContract,
  ScoreResultApiContract,
  UserPreferencesContract
} from "@/lib/types/contracts";
import type { ApiResult, DataSource } from "@/lib/types/api-results";
import type {
  EndpointStatus,
  ExportArchiveCenterVM,
  FeedbackHistoryItemVM,
  FrontendBoundaryVM,
  JobDetailVM,
  JobListItemVM,
  InsightsOverviewVM,
  NotificationCenterVM,
  PreferencesVM,
  ResumeItemVM
} from "@/lib/types/view-models";

const FORCE_MOCKS = process.env.NEXT_PUBLIC_USE_MOCKS === "true";
const ALLOW_MOCK_FALLBACK = process.env.NEXT_PUBLIC_ALLOW_MOCK_FALLBACK !== "false";
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const EXPORT_UI_ENABLED = process.env.NEXT_PUBLIC_FEATURE_EXPORT_UI !== "false";
const ARCHIVE_UI_ENABLED = process.env.NEXT_PUBLIC_FEATURE_ARCHIVE_UI !== "false";
const BOUNDARY_HINTS_ENABLED = process.env.NEXT_PUBLIC_FEATURE_BOUNDARY_HINTS !== "false";

type ScoreEndpointKey = "unknown" | "none" | "jobs-score" | "scores" | "jobs-decision";
type FeedbackReadEndpointKey = "unknown" | "none" | "feedback-query" | "feedback-events-query" | "job-feedback";
type FeedbackWriteEndpointKey =
  | "unknown"
  | "none"
  | "feedback-job"
  | "feedback"
  | "feedback-events"
  | "job-feedback";
type InsightsEndpointKey =
  | "unknown"
  | "none"
  | "insights-overview"
  | "insights-summary"
  | "analytics-summary"
  | "events-summary";
type JobHistoryEndpointKey = "unknown" | "none" | "job-history" | "job-changes" | "job-activity";
type ExportEndpointKey =
  | "unknown"
  | "none"
  | "exports"
  | "exports-latest"
  | "exports-summaries";
type ArchiveEndpointKey =
  | "unknown"
  | "none"
  | "archive-decisions"
  | "archive-jobs"
  | "archive-snapshots";
type BoundaryEndpointKey =
  | "unknown"
  | "none"
  | "boundaries"
  | "system-boundaries"
  | "readiness-boundaries";

let discoveredScoreEndpoint: ScoreEndpointKey = "unknown";
let discoveredFeedbackReadEndpoint: FeedbackReadEndpointKey = "unknown";
let discoveredFeedbackWriteEndpoint: FeedbackWriteEndpointKey = "unknown";
let discoveredInsightsEndpoint: InsightsEndpointKey = "unknown";
let discoveredJobHistoryEndpoint: JobHistoryEndpointKey = "unknown";
let discoveredExportEndpoint: ExportEndpointKey = "unknown";
let discoveredArchiveEndpoint: ArchiveEndpointKey = "unknown";
let discoveredBoundaryEndpoint: BoundaryEndpointKey = "unknown";

class HttpRequestError extends Error {
  status?: number;

  constructor(message: string, status?: number) {
    super(message);
    this.name = "HttpRequestError";
    this.status = status;
  }
}

function success<T>(data: T, source: DataSource, warning?: string): ApiResult<T> {
  return { ok: true, data, source, warning };
}

function failure<T>(error: string, status?: number): ApiResult<T> {
  return {
    ok: false,
    error,
    status,
    source: status ? "real-api" : "none"
  };
}

function readError(error: unknown): { message: string; status?: number } {
  if (error instanceof HttpRequestError) {
    return { message: error.message, status: error.status };
  }

  if (error instanceof Error) {
    return { message: error.message };
  }

  return { message: "Unknown error" };
}

function asRecord(value: unknown): Record<string, unknown> | null {
  if (typeof value === "object" && value !== null && !Array.isArray(value)) {
    return value as Record<string, unknown>;
  }
  return null;
}

function toStringArray(value: unknown): string[] {
  if (!Array.isArray(value)) {
    return [];
  }

  return value.filter((item): item is string => typeof item === "string");
}

function normalizeScoreValue(value: unknown): number | null {
  if (typeof value !== "number" || Number.isNaN(value)) {
    return null;
  }

  if (value > 1 && value <= 100) {
    return value / 100;
  }

  return Math.max(0, Math.min(1, value));
}

function normalizeTimestamp(value: unknown): string | null {
  if (typeof value === "string" && value.length > 0) {
    return value;
  }

  return null;
}

function normalizeChannel(value: unknown): NotificationPayloadContract["channel"] {
  if (value === "slack" || value === "email") {
    return value;
  }

  return "console";
}

function normalizeSponsorshipStatus(value: unknown): NotificationPayloadContract["sponsorship_status"] {
  if (value === "confirmed" || value === "likely" || value === "unlikely" || value === "denied") {
    return value;
  }

  return "unknown";
}

function normalizeNotificationPayload(value: unknown): NotificationPayloadContract | null {
  const raw = asRecord(value);
  if (!raw) {
    return null;
  }

  const jobId = typeof raw.job_id === "string" ? raw.job_id : null;
  const title = typeof raw.title === "string" ? raw.title : null;
  const company = typeof raw.company === "string" ? raw.company : "Unknown company";
  const totalScore = normalizeScoreValue(raw.total_score) ?? normalizeScoreValue(raw.overall_score);

  if (!jobId || !title || totalScore === null) {
    return null;
  }

  const classification = typeof raw.classification === "string" ? raw.classification : null;
  const reasonsFromPayload = toStringArray(raw.key_reasons);
  const keyReasons =
    reasonsFromPayload.length > 0
      ? reasonsFromPayload
      : classification
        ? [`Classification: ${classification}`]
        : ["Notification sent"];

  const sentAt = normalizeTimestamp(raw.sent_at);
  const createdAt = normalizeTimestamp(raw.created_at) ?? sentAt ?? new Date().toISOString();

  return {
    schema_version: typeof raw.schema_version === "string" ? raw.schema_version : "2.0",
    notification_id:
      (typeof raw.notification_id === "string" && raw.notification_id.length > 0
        ? raw.notification_id
        : typeof raw.id === "string" && raw.id.length > 0
          ? raw.id
          : `ntf-${jobId}-${createdAt}`),
    channel: normalizeChannel(raw.channel),
    job_id: jobId,
    title,
    company,
    location: typeof raw.location === "string" ? raw.location : null,
    job_url:
      (typeof raw.job_url === "string" && raw.job_url.length > 0
        ? raw.job_url
        : typeof raw.apply_url === "string" && raw.apply_url.length > 0
          ? raw.apply_url
          : null),
    sponsorship_status: normalizeSponsorshipStatus(raw.sponsorship_status),
    total_score: totalScore,
    recommended_resume:
      (typeof raw.recommended_resume === "string" && raw.recommended_resume.length > 0
        ? raw.recommended_resume
        : typeof raw.best_resume === "string" && raw.best_resume.length > 0
          ? raw.best_resume
          : null),
    key_reasons: keyReasons,
    classification,
    sponsor_verdict: typeof raw.sponsor_verdict === "string" ? raw.sponsor_verdict : null,
    red_flags: toStringArray(raw.red_flags),
    caution_notes: toStringArray(raw.caution_notes),
    sent_at: sentAt,
    created_at: createdAt
  };
}

function normalizeDigestItem(
  value: unknown
): NotificationDigestContract["items"][number] | null {
  const raw = asRecord(value);
  if (!raw) {
    return null;
  }

  const jobId = typeof raw.job_id === "string" ? raw.job_id : null;
  const title = typeof raw.title === "string" ? raw.title : null;
  const company = typeof raw.company === "string" ? raw.company : null;
  const totalScore = normalizeScoreValue(raw.total_score) ?? normalizeScoreValue(raw.overall_score);

  if (!jobId || !title || !company || totalScore === null) {
    return null;
  }

  const topReasons = toStringArray(raw.top_reasons);
  const reason =
    (typeof raw.reason === "string" && raw.reason.length > 0
      ? raw.reason
      : topReasons[0] ?? (typeof raw.sponsor_verdict === "string" ? raw.sponsor_verdict : "Digest entry"));

  return {
    job_id: jobId,
    title,
    company,
    total_score: totalScore,
    reason,
    classification: typeof raw.classification === "string" ? raw.classification : null,
    sponsorship_status: normalizeSponsorshipStatus(raw.sponsorship_status),
    best_resume:
      (typeof raw.best_resume === "string" && raw.best_resume.length > 0
        ? raw.best_resume
        : typeof raw.recommended_resume === "string" && raw.recommended_resume.length > 0
          ? raw.recommended_resume
          : null),
    top_reasons: topReasons,
    red_flags: toStringArray(raw.red_flags)
  };
}

function normalizeDigestPayload(value: unknown): NotificationDigestContract | null {
  const raw = asRecord(value);
  if (!raw) {
    return null;
  }

  const payload = asRecord(raw.payload);
  const digestId =
    (typeof raw.digest_id === "string" && raw.digest_id.length > 0
      ? raw.digest_id
      : typeof raw.id === "string" && raw.id.length > 0
        ? raw.id
        : payload && typeof payload.digest_id === "string"
          ? payload.digest_id
          : `digest-${Date.now()}`);
  const generatedAt =
    normalizeTimestamp(raw.generated_at) ??
    normalizeTimestamp(payload?.generated_at) ??
    new Date().toISOString();

  const directItems = Array.isArray(raw.items) ? raw.items : [];
  const dataItems = Array.isArray(raw.data) ? raw.data : [];
  const payloadQualified = Array.isArray(payload?.qualified_entries) ? payload.qualified_entries : [];
  const payloadStretch = Array.isArray(payload?.stretch_entries) ? payload.stretch_entries : [];

  const itemCandidates =
    directItems.length > 0
      ? directItems
      : dataItems.length > 0
        ? dataItems
        : [...payloadQualified, ...payloadStretch];

  const items = itemCandidates
    .map((item) => normalizeDigestItem(item))
    .filter((item): item is NotificationDigestContract["items"][number] => item !== null);

  return {
    digest_id: digestId,
    generated_at: generatedAt,
    items
  };
}

function normalizeFeedbackPayload(value: unknown): FeedbackEventApiContract | null {
  const raw = asRecord(value);
  if (!raw || typeof raw.job_id !== "string") {
    return null;
  }

  const action =
    (typeof raw.action === "string" && raw.action.length > 0
      ? raw.action
      : typeof raw.event_type === "string" && raw.event_type.length > 0
        ? raw.event_type
        : null);
  if (!action) {
    return null;
  }

  return {
    event_id: typeof raw.event_id === "string" ? raw.event_id : undefined,
    id: typeof raw.id === "string" ? raw.id : undefined,
    schema_version: typeof raw.schema_version === "string" ? raw.schema_version : undefined,
    job_id: raw.job_id,
    user_id: typeof raw.user_id === "string" ? raw.user_id : undefined,
    action,
    event_type: typeof raw.event_type === "string" ? raw.event_type : action,
    resume_used: typeof raw.resume_used === "string" ? raw.resume_used : null,
    notes: typeof raw.notes === "string" ? raw.notes : null,
    created_at: normalizeTimestamp(raw.created_at) ?? new Date().toISOString(),
    metadata: asRecord(raw.metadata) ?? undefined
  };
}

function parseNotificationListPayload(payload: unknown): NotificationPayloadContract[] {
  const direct = normalizeNotificationPayload(payload);
  if (direct) {
    return [direct];
  }

  if (Array.isArray(payload)) {
    return payload
      .map((item) => normalizeNotificationPayload(item))
      .filter((item): item is NotificationPayloadContract => item !== null);
  }

  const raw = asRecord(payload);
  if (!raw) {
    return [];
  }

  if (Array.isArray(raw.items)) {
    return raw.items
      .map((item) => normalizeNotificationPayload(item))
      .filter((item): item is NotificationPayloadContract => item !== null);
  }

  if (Array.isArray(raw.data)) {
    return raw.data
      .map((item) => normalizeNotificationPayload(item))
      .filter((item): item is NotificationPayloadContract => item !== null);
  }

  return [];
}

function parseDigestPayload(payload: unknown): NotificationDigestContract | null {
  const direct = normalizeDigestPayload(payload);
  if (direct) {
    return direct;
  }

  const raw = asRecord(payload);
  if (!raw) {
    return null;
  }

  const nestedCandidates = [
    raw.latest_digest,
    ...(Array.isArray(raw.items) ? raw.items : []),
    ...(Array.isArray(raw.data) ? raw.data : [])
  ];

  for (const candidate of nestedCandidates) {
    const normalized = normalizeDigestPayload(candidate);
    if (normalized) {
      return normalized;
    }
  }

  return null;
}

function parseDigestListPayload(payload: unknown): NotificationDigestContract[] {
  if (Array.isArray(payload)) {
    return payload
      .map((item) => normalizeDigestPayload(item))
      .filter((item): item is NotificationDigestContract => item !== null);
  }

  const raw = asRecord(payload);
  if (!raw) {
    return [];
  }

  if (Array.isArray(raw.items)) {
    return raw.items
      .map((item) => normalizeDigestPayload(item))
      .filter((item): item is NotificationDigestContract => item !== null);
  }

  if (Array.isArray(raw.data)) {
    return raw.data
      .map((item) => normalizeDigestPayload(item))
      .filter((item): item is NotificationDigestContract => item !== null);
  }

  const single = normalizeDigestPayload(payload);
  if (single) {
    return [single];
  }

  return [];
}

function parseFeedbackEventsPayload(payload: unknown): FeedbackEventApiContract[] {
  if (Array.isArray(payload)) {
    return payload
      .map((item) => normalizeFeedbackPayload(item))
      .filter((item): item is FeedbackEventApiContract => item !== null);
  }

  const raw = asRecord(payload);
  if (!raw) {
    return [];
  }

  if (Array.isArray(raw.items)) {
    return raw.items
      .map((item) => normalizeFeedbackPayload(item))
      .filter((item): item is FeedbackEventApiContract => item !== null);
  }

  if (Array.isArray(raw.data)) {
    return raw.data
      .map((item) => normalizeFeedbackPayload(item))
      .filter((item): item is FeedbackEventApiContract => item !== null);
  }

  const direct = normalizeFeedbackPayload(payload);
  if (direct) {
    return [direct];
  }

  const nested = normalizeFeedbackPayload(raw.event);
  if (nested) {
    return [nested];
  }

  return [];
}

function normalizeActivityEventPayload(value: unknown): ActivityEventApiContract | null {
  const raw = asRecord(value);
  if (!raw) {
    return null;
  }

  const createdAt =
    normalizeTimestamp(raw.created_at) ?? normalizeTimestamp(raw.at) ?? normalizeTimestamp(raw.timestamp);
  const type =
    (typeof raw.type === "string" && raw.type.length > 0
      ? raw.type
      : typeof raw.event_type === "string" && raw.event_type.length > 0
        ? raw.event_type
        : null);
  const title = typeof raw.title === "string" ? raw.title : null;
  const summary =
    (typeof raw.summary === "string" && raw.summary.length > 0
      ? raw.summary
      : typeof raw.note === "string" && raw.note.length > 0
        ? raw.note
        : null);

  if (!createdAt && !title && !summary && !type) {
    return null;
  }

  return {
    id: typeof raw.id === "string" ? raw.id : undefined,
    event_id: typeof raw.event_id === "string" ? raw.event_id : undefined,
    at: normalizeTimestamp(raw.at) ?? undefined,
    created_at: createdAt ?? undefined,
    timestamp: normalizeTimestamp(raw.timestamp) ?? undefined,
    type: type ?? undefined,
    event_type: typeof raw.event_type === "string" ? raw.event_type : undefined,
    title: title ?? undefined,
    summary: summary ?? undefined,
    note: typeof raw.note === "string" ? raw.note : undefined,
    job_id:
      typeof raw.job_id === "string"
        ? raw.job_id
        : typeof raw.jobId === "string"
          ? raw.jobId
          : null,
    metadata: asRecord(raw.metadata) ?? undefined
  };
}

function parseActivityEventsPayload(payload: unknown): ActivityEventApiContract[] {
  if (Array.isArray(payload)) {
    return payload
      .map((item) => normalizeActivityEventPayload(item))
      .filter((item): item is ActivityEventApiContract => item !== null);
  }

  const raw = asRecord(payload);
  if (!raw) {
    return [];
  }

  const collectionCandidates = [raw.activity, raw.events, raw.items, raw.data];
  for (const candidate of collectionCandidates) {
    if (!Array.isArray(candidate)) {
      continue;
    }
    const parsed = candidate
      .map((item) => normalizeActivityEventPayload(item))
      .filter((item): item is ActivityEventApiContract => item !== null);
    if (parsed.length > 0) {
      return parsed;
    }
  }

  const direct = normalizeActivityEventPayload(payload);
  if (direct) {
    return [direct];
  }

  return [];
}

function parseFeedbackSummaryPayload(payload: unknown): FeedbackOutcomeSummaryApiContract | null {
  const raw = asRecord(payload);
  if (!raw) {
    return null;
  }

  const directTotals = asRecord(raw.totals);
  const directRecent = Array.isArray(raw.recent) ? raw.recent : null;
  if (directTotals || directRecent) {
    return {
      window: typeof raw.window === "string" ? raw.window : null,
      totals: directTotals as Record<string, number | null> | null,
      recent: (directRecent ?? []).map((item) => normalizeFeedbackPayload(item)).filter(
        (item): item is FeedbackEventApiContract => item !== null
      )
    };
  }

  const nestedSummary = asRecord(raw.feedback_summary);
  if (nestedSummary) {
    return parseFeedbackSummaryPayload(nestedSummary);
  }

  return null;
}

function parseInsightsOverviewPayload(payload: unknown): InsightsOverviewApiContract | null {
  const raw = asRecord(payload);
  if (!raw) {
    return null;
  }

  const classDistributionRaw = asRecord(raw.class_distribution);
  const materialChangesRaw = asRecord(raw.material_changes);
  const funnelRaw = asRecord(raw.funnel);
  const notes = toStringArray(raw.notes);
  const feedbackSummary = parseFeedbackSummaryPayload(raw.feedback_summary ?? raw.feedback);
  const activity = parseActivityEventsPayload(raw.activity ?? raw.events ?? raw.items ?? raw.data);

  const hasCoreSignals =
    typeof raw.recent_imports === "number" ||
    typeof raw.recent_extractions === "number" ||
    typeof raw.recent_scorings === "number" ||
    classDistributionRaw !== null ||
    activity.length > 0 ||
    feedbackSummary !== null ||
    notes.length > 0;

  if (!hasCoreSignals) {
    return null;
  }

  return {
    generated_at:
      normalizeTimestamp(raw.generated_at) ??
      normalizeTimestamp(raw.created_at) ??
      new Date().toISOString(),
    recent_imports: typeof raw.recent_imports === "number" ? raw.recent_imports : null,
    recent_extractions: typeof raw.recent_extractions === "number" ? raw.recent_extractions : null,
    recent_scorings: typeof raw.recent_scorings === "number" ? raw.recent_scorings : null,
    recent_alerts_count:
      typeof raw.recent_alerts_count === "number"
        ? raw.recent_alerts_count
        : typeof raw.alerts_count === "number"
          ? raw.alerts_count
          : null,
    recent_digest_count:
      typeof raw.recent_digest_count === "number"
        ? raw.recent_digest_count
        : typeof raw.digest_count === "number"
          ? raw.digest_count
          : null,
    sponsor_sensitive_count:
      typeof raw.sponsor_sensitive_count === "number" ? raw.sponsor_sensitive_count : null,
    class_distribution: classDistributionRaw
      ? {
          qualified:
            typeof classDistributionRaw.qualified === "number" ? classDistributionRaw.qualified : null,
          stretch: typeof classDistributionRaw.stretch === "number" ? classDistributionRaw.stretch : null,
          low_chance:
            typeof classDistributionRaw.low_chance === "number"
              ? classDistributionRaw.low_chance
              : typeof classDistributionRaw.lowChance === "number"
                ? classDistributionRaw.lowChance
                : null,
          unknown: typeof classDistributionRaw.unknown === "number" ? classDistributionRaw.unknown : null
        }
      : null,
    material_changes: materialChangesRaw
      ? {
          label_changed:
            typeof materialChangesRaw.label_changed === "number"
              ? materialChangesRaw.label_changed
              : typeof materialChangesRaw.labelChanged === "number"
                ? materialChangesRaw.labelChanged
                : null,
          best_resume_changed:
            typeof materialChangesRaw.best_resume_changed === "number"
              ? materialChangesRaw.best_resume_changed
              : typeof materialChangesRaw.bestResumeChanged === "number"
                ? materialChangesRaw.bestResumeChanged
                : null,
          sponsor_status_changed:
            typeof materialChangesRaw.sponsor_status_changed === "number"
              ? materialChangesRaw.sponsor_status_changed
              : typeof materialChangesRaw.sponsorStatusChanged === "number"
                ? materialChangesRaw.sponsorStatusChanged
                : null
        }
      : null,
    funnel: funnelRaw
      ? {
          tracked: typeof funnelRaw.tracked === "number" ? funnelRaw.tracked : null,
          decision_ready:
            typeof funnelRaw.decision_ready === "number"
              ? funnelRaw.decision_ready
              : typeof funnelRaw.decisionReady === "number"
                ? funnelRaw.decisionReady
                : null,
          applied: typeof funnelRaw.applied === "number" ? funnelRaw.applied : null,
          interview: typeof funnelRaw.interview === "number" ? funnelRaw.interview : null,
          offer: typeof funnelRaw.offer === "number" ? funnelRaw.offer : null
        }
      : null,
    feedback_summary: feedbackSummary,
    activity,
    notes
  };
}

function parseJobHistoryPayload(payload: unknown): JobHistoryApiContract | null {
  const raw = asRecord(payload);
  if (!raw) {
    return null;
  }

  const labelRaw = asRecord(raw.label);
  const bestResumeRaw = asRecord(raw.best_resume ?? raw.bestResume);
  const scoreRaw = asRecord(raw.overall_score ?? raw.score);
  const timeline = parseActivityEventsPayload(raw.timeline ?? raw.history ?? raw.activity);
  const feedbackTimeline = parseFeedbackEventsPayload(raw.feedback_timeline);
  const importantChanges = toStringArray(raw.important_status_changes ?? raw.status_changes);

  const hasHistorySignals =
    labelRaw !== null ||
    bestResumeRaw !== null ||
    scoreRaw !== null ||
    timeline.length > 0 ||
    feedbackTimeline.length > 0 ||
    importantChanges.length > 0;

  if (!hasHistorySignals) {
    return null;
  }

  return {
    job_id: typeof raw.job_id === "string" ? raw.job_id : undefined,
    generated_at:
      normalizeTimestamp(raw.generated_at) ?? normalizeTimestamp(raw.updated_at) ?? new Date().toISOString(),
    label: labelRaw
      ? {
          latest: typeof labelRaw.latest === "string" ? labelRaw.latest : null,
          previous: typeof labelRaw.previous === "string" ? labelRaw.previous : null,
          changed: typeof labelRaw.changed === "boolean" ? labelRaw.changed : null,
          changed_at: normalizeTimestamp(labelRaw.changed_at)
        }
      : null,
    best_resume: bestResumeRaw
      ? {
          latest: typeof bestResumeRaw.latest === "string" ? bestResumeRaw.latest : null,
          previous: typeof bestResumeRaw.previous === "string" ? bestResumeRaw.previous : null,
          changed: typeof bestResumeRaw.changed === "boolean" ? bestResumeRaw.changed : null,
          changed_at: normalizeTimestamp(bestResumeRaw.changed_at)
        }
      : null,
    overall_score: scoreRaw
      ? {
          latest:
            normalizeScoreValue(scoreRaw.latest) ??
            (typeof scoreRaw.latest === "number" ? scoreRaw.latest : null),
          previous:
            normalizeScoreValue(scoreRaw.previous) ??
            (typeof scoreRaw.previous === "number" ? scoreRaw.previous : null),
          changed: typeof scoreRaw.changed === "boolean" ? scoreRaw.changed : null,
          changed_at: normalizeTimestamp(scoreRaw.changed_at)
        }
      : null,
    important_status_changes: importantChanges,
    latest_extraction_at:
      normalizeTimestamp(raw.latest_extraction_at) ?? normalizeTimestamp(raw.extracted_at) ?? null,
    latest_scoring_at:
      normalizeTimestamp(raw.latest_scoring_at) ?? normalizeTimestamp(raw.scored_at) ?? null,
    latest_decision_at:
      normalizeTimestamp(raw.latest_decision_at) ?? normalizeTimestamp(raw.decided_at) ?? null,
    timeline,
    feedback_timeline: feedbackTimeline
  };
}

function normalizeExportSummaryPayload(value: unknown): ExportDecisionSummaryApiContract | null {
  const raw = asRecord(value);
  if (!raw) {
    return null;
  }

  const exportId =
    (typeof raw.export_id === "string" && raw.export_id.length > 0
      ? raw.export_id
      : typeof raw.id === "string" && raw.id.length > 0
        ? raw.id
        : null);
  const generatedAt = normalizeTimestamp(raw.generated_at) ?? normalizeTimestamp(raw.created_at);
  if (!exportId && !generatedAt) {
    return null;
  }

  return {
    export_id: exportId ?? undefined,
    id: typeof raw.id === "string" ? raw.id : undefined,
    generated_at: generatedAt ?? undefined,
    created_at: normalizeTimestamp(raw.created_at) ?? undefined,
    format: typeof raw.format === "string" ? raw.format : null,
    scope: typeof raw.scope === "string" ? raw.scope : null,
    item_count: typeof raw.item_count === "number" ? raw.item_count : null,
    includes: toStringArray(raw.includes),
    preview_lines: toStringArray(raw.preview_lines ?? raw.preview),
    download_url: typeof raw.download_url === "string" ? raw.download_url : null,
    source_label:
      typeof raw.source_label === "string"
        ? raw.source_label
        : typeof raw.source === "string"
          ? raw.source
          : null,
    status: typeof raw.status === "string" ? raw.status : null
  };
}

function parseExportSummaryListPayload(payload: unknown): ExportDecisionSummaryApiContract[] {
  if (Array.isArray(payload)) {
    return payload
      .map((item) => normalizeExportSummaryPayload(item))
      .filter((item): item is ExportDecisionSummaryApiContract => item !== null);
  }

  const raw = asRecord(payload);
  if (!raw) {
    return [];
  }

  const collectionCandidates = [raw.items, raw.data, raw.exports];
  for (const candidate of collectionCandidates) {
    if (!Array.isArray(candidate)) {
      continue;
    }
    const parsed = candidate
      .map((item) => normalizeExportSummaryPayload(item))
      .filter((item): item is ExportDecisionSummaryApiContract => item !== null);
    if (parsed.length > 0) {
      return parsed;
    }
  }

  const direct = normalizeExportSummaryPayload(payload);
  if (direct) {
    return [direct];
  }

  return [];
}

function normalizeArchiveDecisionPayload(value: unknown): ArchiveDecisionSnapshotApiContract | null {
  const raw = asRecord(value);
  if (!raw) {
    return null;
  }

  const jobId = typeof raw.job_id === "string" ? raw.job_id : null;
  if (!jobId) {
    return null;
  }

  return {
    snapshot_id:
      (typeof raw.snapshot_id === "string" && raw.snapshot_id.length > 0
        ? raw.snapshot_id
        : typeof raw.id === "string" && raw.id.length > 0
          ? raw.id
          : undefined),
    id: typeof raw.id === "string" ? raw.id : undefined,
    archived_at:
      normalizeTimestamp(raw.archived_at) ??
      normalizeTimestamp(raw.created_at) ??
      normalizeTimestamp(raw.generated_at) ??
      undefined,
    job_id: jobId,
    title: typeof raw.title === "string" ? raw.title : null,
    company: typeof raw.company === "string" ? raw.company : null,
    class_label:
      (typeof raw.class_label === "string" ? raw.class_label : typeof raw.classification === "string" ? raw.classification : null),
    classification:
      typeof raw.classification === "string"
        ? raw.classification
        : typeof raw.class_label === "string"
          ? raw.class_label
          : null,
    sponsorship_status: normalizeSponsorshipStatus(raw.sponsorship_status),
    best_resume:
      (typeof raw.best_resume === "string" && raw.best_resume.length > 0
        ? raw.best_resume
        : typeof raw.recommended_resume === "string" && raw.recommended_resume.length > 0
          ? raw.recommended_resume
          : null),
    total_score: normalizeScoreValue(raw.total_score) ?? normalizeScoreValue(raw.overall_score),
    reason_summary:
      (typeof raw.reason_summary === "string"
        ? raw.reason_summary
        : typeof raw.reason === "string"
          ? raw.reason
          : null),
    source: typeof raw.source === "string" ? raw.source : null
  };
}

function parseArchiveDecisionListPayload(payload: unknown): ArchiveDecisionSnapshotApiContract[] {
  if (Array.isArray(payload)) {
    return payload
      .map((item) => normalizeArchiveDecisionPayload(item))
      .filter((item): item is ArchiveDecisionSnapshotApiContract => item !== null);
  }

  const raw = asRecord(payload);
  if (!raw) {
    return [];
  }

  const collectionCandidates = [raw.items, raw.data, raw.archived_decisions, raw.decisions];
  for (const candidate of collectionCandidates) {
    if (!Array.isArray(candidate)) {
      continue;
    }
    const parsed = candidate
      .map((item) => normalizeArchiveDecisionPayload(item))
      .filter((item): item is ArchiveDecisionSnapshotApiContract => item !== null);
    if (parsed.length > 0) {
      return parsed;
    }
  }

  const direct = normalizeArchiveDecisionPayload(payload);
  if (direct) {
    return [direct];
  }

  return [];
}

function parseBoundaryPayload(payload: unknown): FrontendBoundaryApiContract | null {
  const raw = asRecord(payload);
  if (!raw) {
    return null;
  }

  const hasSignals =
    typeof raw.ownership_mode === "string" ||
    typeof raw.export_support === "string" ||
    typeof raw.archive_support === "string" ||
    Array.isArray(raw.current_scope) ||
    Array.isArray(raw.future_ready) ||
    Array.isArray(raw.not_supported) ||
    asRecord(raw.feature_flags) !== null;

  if (!hasSignals) {
    return null;
  }

  const featureFlagsRaw = asRecord(raw.feature_flags);
  const featureFlags =
    featureFlagsRaw === null
      ? null
      : Object.entries(featureFlagsRaw).reduce<Record<string, boolean>>((acc, [key, value]) => {
          acc[key] = Boolean(value);
          return acc;
        }, {});

  return {
    ownership_mode: typeof raw.ownership_mode === "string" ? raw.ownership_mode : null,
    export_support: typeof raw.export_support === "string" ? raw.export_support : null,
    archive_support: typeof raw.archive_support === "string" ? raw.archive_support : null,
    current_scope: toStringArray(raw.current_scope),
    future_ready: toStringArray(raw.future_ready),
    not_supported: toStringArray(raw.not_supported),
    feature_flags: featureFlags,
    notes: toStringArray(raw.notes)
  };
}

function parseExportArchiveCenterPayload(payload: unknown): ExportArchiveCenterApiContract | null {
  const raw = asRecord(payload);
  if (!raw) {
    return null;
  }

  const exports = parseExportSummaryListPayload(raw.exports ?? raw.export_summaries);
  const latestExport = normalizeExportSummaryPayload(raw.latest_export);
  const archivedDecisions = parseArchiveDecisionListPayload(raw.archived_decisions ?? raw.archive);
  const digestSnapshots = parseDigestListPayload(raw.digest_snapshots ?? raw.digests);
  const feedbackSummary = parseFeedbackSummaryPayload(raw.feedback_summary);
  const boundaries = parseBoundaryPayload(raw.boundaries ?? raw.readiness);
  const notes = toStringArray(raw.notes);

  const hasSignals =
    exports.length > 0 ||
    latestExport !== null ||
    archivedDecisions.length > 0 ||
    digestSnapshots.length > 0 ||
    feedbackSummary !== null ||
    boundaries !== null ||
    notes.length > 0;

  if (!hasSignals) {
    return null;
  }

  return {
    exports,
    latest_export: latestExport,
    archived_decisions: archivedDecisions,
    digest_snapshots: digestSnapshots,
    feedback_summary: feedbackSummary,
    boundaries,
    notes
  };
}

function parseScorePayload(payload: unknown): ScoreResultApiContract | null {
  const raw = asRecord(payload);
  if (!raw) {
    return null;
  }

  if (typeof raw.total_score === "number" && asRecord(raw.breakdown) !== null) {
    const breakdown = asRecord(raw.breakdown);
    if (!breakdown) {
      return null;
    }

    return {
      ...raw,
      total_score: normalizeScoreValue(raw.total_score) ?? raw.total_score,
      breakdown: {
        sponsorship_score: normalizeScoreValue(breakdown.sponsorship_score) ?? 0,
        skill_match_score: normalizeScoreValue(breakdown.skill_match_score) ?? 0,
        domain_match_score: normalizeScoreValue(breakdown.domain_match_score) ?? 0,
        level_match_score: normalizeScoreValue(breakdown.level_match_score) ?? 0,
        recency_score: normalizeScoreValue(breakdown.recency_score) ?? 0,
        sponsorship_reason:
          typeof breakdown.sponsorship_reason === "string" ? breakdown.sponsorship_reason : null,
        skill_match_reason:
          typeof breakdown.skill_match_reason === "string" ? breakdown.skill_match_reason : null,
        recommended_resume_reason:
          typeof breakdown.recommended_resume_reason === "string"
            ? breakdown.recommended_resume_reason
            : null
      }
    } as ScoreResultApiContract;
  }

  if (typeof raw.overall_score === "number") {
    const dimensions = asRecord(raw.dimensions);
    if (!dimensions) {
      return null;
    }
    const eligibility = asRecord(dimensions?.eligibility);
    const techFit = asRecord(dimensions?.tech_fit);
    const projectRelevance = asRecord(dimensions?.project_relevance);
    const resumeRouting = asRecord(raw.resume_routing);
    const explanation = asRecord(raw.explanation);
    const routes = Array.isArray(resumeRouting?.routes) ? resumeRouting.routes : [];
    const firstRoute = asRecord(routes[0]);
    const topReasons = toStringArray(explanation?.top_reasons);

    const sponsorReason =
      (typeof eligibility?.sponsor_reason === "string" && eligibility.sponsor_reason.length > 0
        ? eligibility.sponsor_reason
        : typeof explanation?.sponsor_verdict === "string" && explanation.sponsor_verdict.length > 0
          ? explanation.sponsor_verdict
          : null);
    const recommendedResumeReason =
      (typeof explanation?.best_resume_reason === "string" && explanation.best_resume_reason.length > 0
        ? explanation.best_resume_reason
        : typeof firstRoute?.reasoning === "string" && firstRoute.reasoning.length > 0
          ? firstRoute.reasoning
          : null);

    return {
      schema_version: typeof raw.schema_version === "string" ? raw.schema_version : undefined,
      scoring_version: typeof raw.scoring_version === "string" ? raw.scoring_version : undefined,
      job_id: typeof raw.job_id === "string" ? raw.job_id : undefined,
      total_score: normalizeScoreValue(raw.overall_score) ?? raw.overall_score,
      breakdown: {
        sponsorship_score:
          normalizeScoreValue(eligibility?.sponsor_fit) ??
          normalizeScoreValue(eligibility?.score) ??
          0,
        skill_match_score: normalizeScoreValue(techFit?.score) ?? 0,
        domain_match_score:
          normalizeScoreValue(techFit?.domain_alignment) ??
          normalizeScoreValue(projectRelevance?.score) ??
          0,
        level_match_score:
          normalizeScoreValue(eligibility?.level_fit) ??
          normalizeScoreValue(eligibility?.score) ??
          0,
        recency_score: normalizeScoreValue(projectRelevance?.score) ?? 0,
        sponsorship_reason: sponsorReason,
        skill_match_reason: topReasons[0] ?? null,
        recommended_resume_reason: recommendedResumeReason
      },
      recommended_resume_id:
        typeof resumeRouting?.best_resume_id === "string" ? resumeRouting.best_resume_id : null,
      recommended_resume_variant:
        (typeof resumeRouting?.best_resume_variant === "string"
          ? resumeRouting.best_resume_variant
          : typeof explanation?.best_resume_variant === "string"
            ? explanation.best_resume_variant
            : typeof raw.use_resume === "string"
              ? raw.use_resume
              : null),
      worth_applying: typeof raw.worth_applying === "boolean" ? raw.worth_applying : undefined,
      priority: typeof raw.priority === "string" ? raw.priority : undefined,
      scored_at: normalizeTimestamp(raw.scored_at) ?? undefined
    };
  }

  return null;
}

function parseDecisionPayload(payload: unknown): DecisionPayloadApiContract | null {
  const raw = asRecord(payload);
  if (!raw) {
    return null;
  }

  const explanation = asRecord(raw.explanation);
  const resumeRouting = asRecord(raw.resume_routing);
  const routeCandidates = Array.isArray(resumeRouting?.routes) ? resumeRouting.routes : [];
  const normalizedRoutes = routeCandidates
    .map((route) => {
      const item = asRecord(route);
      if (!item || typeof item.variant !== "string") {
        return null;
      }

      return {
        resume_id:
          typeof item.resume_id === "string" && item.resume_id.length > 0
            ? item.resume_id
            : null,
        resume_variant: item.variant,
        score: normalizeScoreValue(item.score) ?? 0,
        active: true
      };
    })
    .filter((route): route is NonNullable<DecisionPayloadApiContract["route_scores"]>[number] => route !== null);

  const classification =
    (typeof raw.class_label === "string" && raw.class_label.length > 0
      ? raw.class_label
      : typeof raw.classification === "string" && raw.classification.length > 0
        ? raw.classification
        : undefined);

  const hasDecisionSignals =
    typeof classification === "string" ||
    typeof raw.overall_score === "number" ||
    Array.isArray(raw.route_scores) ||
    normalizedRoutes.length > 0 ||
    Array.isArray(raw.explanations) ||
    Array.isArray(explanation?.top_reasons) ||
    Array.isArray(raw.top_reasons) ||
    Array.isArray(explanation?.red_flags) ||
    Array.isArray(raw.red_flags) ||
    Array.isArray(raw.missing_skills);

  if (!hasDecisionSignals) {
    return null;
  }

  const bestResumeVariant =
    (typeof raw.best_resume_variant === "string" && raw.best_resume_variant.length > 0
      ? raw.best_resume_variant
      : typeof resumeRouting?.best_resume_variant === "string" && resumeRouting.best_resume_variant.length > 0
        ? resumeRouting.best_resume_variant
        : typeof explanation?.best_resume_variant === "string" && explanation.best_resume_variant.length > 0
          ? explanation.best_resume_variant
          : typeof raw.use_resume === "string" && raw.use_resume.length > 0
            ? raw.use_resume
            : null);

  return {
    schema_version: typeof raw.schema_version === "string" ? raw.schema_version : undefined,
    scoring_version: typeof raw.scoring_version === "string" ? raw.scoring_version : undefined,
    class_label: classification,
    total_score:
      normalizeScoreValue(raw.total_score) ??
      normalizeScoreValue(raw.overall_score) ??
      undefined,
    best_resume_id:
      (typeof raw.best_resume_id === "string" && raw.best_resume_id.length > 0
        ? raw.best_resume_id
        : null),
    best_resume_variant: bestResumeVariant,
    explanations: toStringArray(raw.explanations).concat(toStringArray(explanation?.top_reasons)),
    top_reasons: toStringArray(raw.top_reasons).concat(toStringArray(explanation?.top_reasons)),
    weak_areas: toStringArray(raw.weak_areas)
      .concat(toStringArray(raw.caution_notes))
      .concat(toStringArray(explanation?.caution_notes)),
    missing_areas: toStringArray(raw.missing_areas)
      .concat(toStringArray(raw.missing_skills))
      .concat(toStringArray(explanation?.missing_skills)),
    route_scores: Array.isArray(raw.route_scores)
      ? (raw.route_scores as DecisionPayloadApiContract["route_scores"])
      : normalizedRoutes.length > 0
        ? normalizedRoutes
      : undefined,
    red_flags: Array.isArray(raw.red_flags)
      ? (raw.red_flags as DecisionPayloadApiContract["red_flags"])
      : Array.isArray(explanation?.red_flags)
        ? (explanation.red_flags as DecisionPayloadApiContract["red_flags"])
      : undefined,
    worth_applying: typeof raw.worth_applying === "boolean" ? raw.worth_applying : undefined,
    priority: typeof raw.priority === "string" ? raw.priority : undefined
  };
}

function parseScoreDecisionPayload(payload: unknown): {
  score: ScoreResultApiContract | null;
  decision: DecisionPayloadApiContract | null;
} {
  const score = parseScorePayload(payload);
  const decision = parseDecisionPayload(payload);

  if (score || decision) {
    return { score, decision };
  }

  const raw = asRecord(payload);
  if (!raw) {
    return { score: null, decision: null };
  }

  if ("score" in raw || "decision" in raw || "data" in raw) {
    const nestedScore = parseScorePayload(raw.score);
    const nestedDecision = parseDecisionPayload(raw.decision);
    const dataScore = parseScorePayload(raw.data);
    const dataDecision = parseDecisionPayload(raw.data);

    return {
      score: nestedScore ?? dataScore,
      decision: nestedDecision ?? dataDecision
    };
  }

  return { score: null, decision: null };
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = new Headers(init?.headers);
  if (!(init?.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
    cache: "no-store"
  });

  if (!response.ok) {
    let detail = response.statusText;
    try {
      const payload = (await response.json()) as { detail?: string };
      if (payload?.detail) {
        detail = payload.detail;
      }
    } catch {
      // keep fallback error detail
    }

    throw new HttpRequestError(`API request failed (${response.status}): ${detail}`, response.status);
  }

  return (await response.json()) as T;
}

async function tryRequestJson<T>(path: string, init?: RequestInit): Promise<
  | { ok: true; data: T }
  | { ok: false; status?: number; message: string }
> {
  try {
    const data = await requestJson<T>(path, init);
    return { ok: true, data };
  } catch (error) {
    const parsed = readError(error);
    return { ok: false, status: parsed.status, message: parsed.message };
  }
}

async function fetchOptionalJson<T>(path: string): Promise<T | null> {
  const result = await tryRequestJson<T>(path);
  return result.ok ? result.data : null;
}

function scorePathFor(key: Exclude<ScoreEndpointKey, "unknown" | "none">, jobId: string): string {
  if (key === "jobs-score") {
    return `/jobs/${jobId}/score`;
  }
  if (key === "scores") {
    return `/scores/${jobId}`;
  }
  return `/jobs/${jobId}/decision`;
}

function feedbackReadPathFor(key: Exclude<FeedbackReadEndpointKey, "unknown" | "none">, jobId: string): string {
  if (key === "feedback-query") {
    return `/feedback?job_id=${jobId}`;
  }
  if (key === "feedback-events-query") {
    return `/feedback/events?job_id=${jobId}`;
  }
  return `/jobs/${jobId}/feedback`;
}

function feedbackWritePathFor(key: Exclude<FeedbackWriteEndpointKey, "unknown" | "none">, jobId: string): string {
  if (key === "feedback-job") {
    return `/feedback/${jobId}/feedback`;
  }
  if (key === "feedback") {
    return "/feedback";
  }
  if (key === "feedback-events") {
    return "/feedback/events";
  }
  return `/jobs/${jobId}/feedback`;
}

function insightsPathFor(key: Exclude<InsightsEndpointKey, "unknown" | "none">): string {
  if (key === "insights-overview") {
    return "/insights/overview";
  }
  if (key === "insights-summary") {
    return "/insights/summary";
  }
  if (key === "analytics-summary") {
    return "/analytics/summary";
  }
  return "/events/summary";
}

function jobHistoryPathFor(key: Exclude<JobHistoryEndpointKey, "unknown" | "none">, jobId: string): string {
  if (key === "job-history") {
    return `/jobs/${jobId}/history`;
  }
  if (key === "job-changes") {
    return `/jobs/${jobId}/changes`;
  }
  return `/jobs/${jobId}/activity`;
}

function exportPathFor(key: Exclude<ExportEndpointKey, "unknown" | "none">): string {
  if (key === "exports") {
    return "/exports";
  }
  if (key === "exports-latest") {
    return "/exports/latest";
  }
  return "/exports/summaries";
}

function archivePathFor(key: Exclude<ArchiveEndpointKey, "unknown" | "none">): string {
  if (key === "archive-decisions") {
    return "/archive/decisions";
  }
  if (key === "archive-jobs") {
    return "/archive/jobs";
  }
  return "/archive/snapshots";
}

function boundaryPathFor(key: Exclude<BoundaryEndpointKey, "unknown" | "none">): string {
  if (key === "boundaries") {
    return "/boundaries";
  }
  if (key === "system-boundaries") {
    return "/system/boundaries";
  }
  return "/readiness/boundaries";
}

function serializeFeedbackPayload(
  key: Exclude<FeedbackWriteEndpointKey, "unknown" | "none">,
  input: FeedbackCreateInput
): Record<string, unknown> {
  if (key === "feedback-job") {
    return {
      event_type: input.action,
      resume_used: input.resume_used ?? null,
      notes: input.notes ?? null,
      metadata: {}
    };
  }

  if (key === "job-feedback") {
    return {
      action: input.action,
      event_type: input.action,
      user_id: input.user_id ?? "default",
      resume_used: input.resume_used ?? null,
      notes: input.notes ?? null
    };
  }

  return {
    job_id: input.job_id,
    action: input.action,
    event_type: input.action,
    user_id: input.user_id ?? "default",
    resume_used: input.resume_used ?? null,
    notes: input.notes ?? null
  };
}

function buildFallbackFeedbackEvent(input: FeedbackCreateInput, source: DataSource): FeedbackHistoryItemVM {
  return adaptFeedbackEvent(
    {
      event_id: `fb-local-${Date.now()}`,
      schema_version: "1.0",
      job_id: input.job_id,
      user_id: input.user_id ?? "default",
      action: input.action,
      resume_used: input.resume_used ?? null,
      notes: input.notes ?? null,
      created_at: new Date().toISOString()
    },
    source
  );
}

function buildAlertHistoryByJobId(alerts: NotificationPayloadContract[]): Record<string, string[]> {
  return alerts.reduce<Record<string, string[]>>((acc, alert) => {
    const at = new Date(alert.sent_at ?? alert.created_at).toLocaleString();
    const firstReason = alert.key_reasons[0] ?? "Notification sent";
    const summary = `${at} | ${alert.channel} | ${firstReason}`;

    if (!acc[alert.job_id]) {
      acc[alert.job_id] = [];
    }
    acc[alert.job_id].push(summary);
    return acc;
  }, {});
}

function buildFallbackDigestFromAlerts(alerts: NotificationPayloadContract[]): NotificationDigestContract | null {
  if (alerts.length === 0) {
    return null;
  }

  const latest = alerts
    .slice()
    .sort((a, b) => new Date(b.sent_at ?? b.created_at).getTime() - new Date(a.sent_at ?? a.created_at).getTime());

  return {
    digest_id: `digest-from-alerts-${Date.now()}`,
    generated_at: latest[0].sent_at ?? latest[0].created_at,
    items: latest.slice(0, 10).map((alert) => ({
      job_id: alert.job_id,
      title: alert.title,
      company: alert.company,
      total_score: alert.total_score,
      reason: alert.key_reasons[0] ?? "Included from recent alert stream.",
      classification: alert.classification ?? null,
      sponsorship_status: alert.sponsorship_status,
      best_resume: alert.recommended_resume,
      top_reasons: alert.key_reasons,
      red_flags: alert.red_flags ?? []
    }))
  };
}

async function fetchOptionalScoreAndDecision(jobId: string): Promise<{
  score: ScoreResultApiContract | null;
  decision: DecisionPayloadApiContract | null;
}> {
  if (discoveredScoreEndpoint === "none") {
    return { score: null, decision: null };
  }

  const candidates: Array<Exclude<ScoreEndpointKey, "unknown" | "none">> =
    discoveredScoreEndpoint === "unknown"
      ? ["jobs-score", "scores", "jobs-decision"]
      : [discoveredScoreEndpoint];

  let all404 = true;

  for (const candidate of candidates) {
    const response = await tryRequestJson<unknown>(scorePathFor(candidate, jobId));

    if (response.ok) {
      const parsed = parseScoreDecisionPayload(response.data);
      if (discoveredScoreEndpoint === "unknown") {
        discoveredScoreEndpoint = candidate;
      }
      return parsed;
    }

    if (response.status !== 404) {
      all404 = false;
    }
  }

  if (discoveredScoreEndpoint === "unknown" && all404) {
    discoveredScoreEndpoint = "none";
  }

  return { score: null, decision: null };
}

async function fetchOptionalInsightsOverviewRaw(): Promise<InsightsOverviewApiContract | null> {
  if (discoveredInsightsEndpoint === "none") {
    return null;
  }

  const candidates: Array<Exclude<InsightsEndpointKey, "unknown" | "none">> =
    discoveredInsightsEndpoint === "unknown"
      ? ["insights-overview", "insights-summary", "analytics-summary", "events-summary"]
      : [discoveredInsightsEndpoint];

  let all404 = true;

  for (const candidate of candidates) {
    const response = await tryRequestJson<unknown>(insightsPathFor(candidate));

    if (response.ok) {
      const parsed = parseInsightsOverviewPayload(response.data);
      if (parsed) {
        if (discoveredInsightsEndpoint === "unknown") {
          discoveredInsightsEndpoint = candidate;
        }
        return parsed;
      }
      all404 = false;
      continue;
    }

    if (response.status !== 404) {
      all404 = false;
    }
  }

  if (discoveredInsightsEndpoint === "unknown" && all404) {
    discoveredInsightsEndpoint = "none";
  }

  return null;
}

async function fetchOptionalJobHistoryRaw(jobId: string): Promise<JobHistoryApiContract | null> {
  if (discoveredJobHistoryEndpoint === "none") {
    return null;
  }

  const candidates: Array<Exclude<JobHistoryEndpointKey, "unknown" | "none">> =
    discoveredJobHistoryEndpoint === "unknown"
      ? ["job-history", "job-changes", "job-activity"]
      : [discoveredJobHistoryEndpoint];

  let all404 = true;

  for (const candidate of candidates) {
    const response = await tryRequestJson<unknown>(jobHistoryPathFor(candidate, jobId));

    if (response.ok) {
      const parsed = parseJobHistoryPayload(response.data);
      if (parsed) {
        if (discoveredJobHistoryEndpoint === "unknown") {
          discoveredJobHistoryEndpoint = candidate;
        }
        return parsed;
      }
      all404 = false;
      continue;
    }

    if (response.status !== 404) {
      all404 = false;
    }
  }

  if (discoveredJobHistoryEndpoint === "unknown" && all404) {
    discoveredJobHistoryEndpoint = "none";
  }

  return null;
}

async function fetchOptionalFeedbackSummaryAndEvents(): Promise<{
  summary: FeedbackOutcomeSummaryApiContract | null;
  events: FeedbackEventApiContract[];
}> {
  const summaryCandidates = ["/feedback/summary", "/feedback/outcomes/summary", "/insights/feedback-summary"];
  const eventCandidates = ["/feedback", "/feedback/events"];

  let summary: FeedbackOutcomeSummaryApiContract | null = null;
  for (const path of summaryCandidates) {
    const response = await tryRequestJson<unknown>(path);
    if (!response.ok) {
      continue;
    }
    summary = parseFeedbackSummaryPayload(response.data);
    if (summary) {
      break;
    }
  }

  let events: FeedbackEventApiContract[] = [];
  for (const path of eventCandidates) {
    const response = await tryRequestJson<unknown>(path);
    if (!response.ok) {
      continue;
    }

    const parsed = parseFeedbackEventsPayload(response.data);
    if (parsed.length > 0) {
      events = parsed;
      break;
    }
  }

  return { summary, events };
}

async function fetchOptionalExportSummariesRaw(): Promise<ExportDecisionSummaryApiContract[]> {
  if (discoveredExportEndpoint === "none") {
    return [];
  }

  const candidates: Array<Exclude<ExportEndpointKey, "unknown" | "none">> =
    discoveredExportEndpoint === "unknown"
      ? ["exports", "exports-latest", "exports-summaries"]
      : [discoveredExportEndpoint];

  let all404 = true;

  for (const candidate of candidates) {
    const response = await tryRequestJson<unknown>(exportPathFor(candidate));
    if (response.ok) {
      const centerParsed = parseExportArchiveCenterPayload(response.data);
      if (centerParsed?.exports && centerParsed.exports.length > 0) {
        if (discoveredExportEndpoint === "unknown") {
          discoveredExportEndpoint = candidate;
        }
        return centerParsed.exports;
      }

      const parsed = parseExportSummaryListPayload(response.data);
      if (parsed.length > 0) {
        if (discoveredExportEndpoint === "unknown") {
          discoveredExportEndpoint = candidate;
        }
        return parsed;
      }
      all404 = false;
      continue;
    }

    if (response.status !== 404) {
      all404 = false;
    }
  }

  if (discoveredExportEndpoint === "unknown" && all404) {
    discoveredExportEndpoint = "none";
  }

  return [];
}

async function fetchOptionalArchiveDecisionsRaw(): Promise<ArchiveDecisionSnapshotApiContract[]> {
  if (discoveredArchiveEndpoint === "none") {
    return [];
  }

  const candidates: Array<Exclude<ArchiveEndpointKey, "unknown" | "none">> =
    discoveredArchiveEndpoint === "unknown"
      ? ["archive-decisions", "archive-jobs", "archive-snapshots"]
      : [discoveredArchiveEndpoint];

  let all404 = true;

  for (const candidate of candidates) {
    const response = await tryRequestJson<unknown>(archivePathFor(candidate));
    if (response.ok) {
      const centerParsed = parseExportArchiveCenterPayload(response.data);
      if (centerParsed?.archived_decisions && centerParsed.archived_decisions.length > 0) {
        if (discoveredArchiveEndpoint === "unknown") {
          discoveredArchiveEndpoint = candidate;
        }
        return centerParsed.archived_decisions;
      }

      const parsed = parseArchiveDecisionListPayload(response.data);
      if (parsed.length > 0) {
        if (discoveredArchiveEndpoint === "unknown") {
          discoveredArchiveEndpoint = candidate;
        }
        return parsed;
      }
      all404 = false;
      continue;
    }

    if (response.status !== 404) {
      all404 = false;
    }
  }

  if (discoveredArchiveEndpoint === "unknown" && all404) {
    discoveredArchiveEndpoint = "none";
  }

  return [];
}

async function fetchOptionalBoundaryRaw(): Promise<FrontendBoundaryApiContract | null> {
  if (discoveredBoundaryEndpoint === "none") {
    return null;
  }

  const candidates: Array<Exclude<BoundaryEndpointKey, "unknown" | "none">> =
    discoveredBoundaryEndpoint === "unknown"
      ? ["boundaries", "system-boundaries", "readiness-boundaries"]
      : [discoveredBoundaryEndpoint];

  let all404 = true;

  for (const candidate of candidates) {
    const response = await tryRequestJson<unknown>(boundaryPathFor(candidate));
    if (response.ok) {
      const centerParsed = parseExportArchiveCenterPayload(response.data);
      if (centerParsed?.boundaries) {
        if (discoveredBoundaryEndpoint === "unknown") {
          discoveredBoundaryEndpoint = candidate;
        }
        return centerParsed.boundaries;
      }

      const parsed = parseBoundaryPayload(response.data);
      if (parsed) {
        if (discoveredBoundaryEndpoint === "unknown") {
          discoveredBoundaryEndpoint = candidate;
        }
        return parsed;
      }

      all404 = false;
      continue;
    }

    if (response.status !== 404) {
      all404 = false;
    }
  }

  if (discoveredBoundaryEndpoint === "unknown" && all404) {
    discoveredBoundaryEndpoint = "none";
  }

  return null;
}

async function fetchOptionalExportArchiveCenterRaw(): Promise<ExportArchiveCenterApiContract | null> {
  const combinedCandidates = ["/archive/center", "/exports/archive", "/archive"];
  for (const path of combinedCandidates) {
    const response = await tryRequestJson<unknown>(path);
    if (!response.ok) {
      continue;
    }

    const parsed = parseExportArchiveCenterPayload(response.data);
    if (parsed) {
      return parsed;
    }
  }

  const [exports, archivedDecisions, boundaries] = await Promise.all([
    fetchOptionalExportSummariesRaw(),
    fetchOptionalArchiveDecisionsRaw(),
    fetchOptionalBoundaryRaw()
  ]);

  if (exports.length === 0 && archivedDecisions.length === 0 && boundaries === null) {
    return null;
  }

  return {
    exports,
    archived_decisions: archivedDecisions,
    boundaries
  };
}

async function fetchOptionalFeedbackHistory(jobId: string): Promise<{
  events: FeedbackHistoryItemVM[];
  endpointStatus: EndpointStatus;
}> {
  if (discoveredFeedbackReadEndpoint === "none") {
    return { events: [], endpointStatus: "unavailable" };
  }

  const candidates: Array<Exclude<FeedbackReadEndpointKey, "unknown" | "none">> =
    discoveredFeedbackReadEndpoint === "unknown"
      ? ["feedback-query", "feedback-events-query", "job-feedback"]
      : [discoveredFeedbackReadEndpoint];

  let all404 = true;

  for (const candidate of candidates) {
    const response = await tryRequestJson<unknown>(feedbackReadPathFor(candidate, jobId));

    if (response.ok) {
      const parsed = parseFeedbackEventsPayload(response.data).filter((event) => event.job_id === jobId);
      if (discoveredFeedbackReadEndpoint === "unknown") {
        discoveredFeedbackReadEndpoint = candidate;
      }
      return {
        events: adaptFeedbackHistory(parsed, "real-api"),
        endpointStatus: "available"
      };
    }

    if (response.status !== 404) {
      all404 = false;
    }
  }

  if (discoveredFeedbackReadEndpoint === "unknown" && all404) {
    discoveredFeedbackReadEndpoint = "none";
  }

  return {
    events: [],
    endpointStatus: discoveredFeedbackReadEndpoint === "none" ? "unavailable" : "unknown"
  };
}

async function submitFeedbackToApi(input: FeedbackCreateInput): Promise<{
  event: FeedbackHistoryItemVM | null;
  endpointStatus: EndpointStatus;
  error?: string;
}> {
  if (discoveredFeedbackWriteEndpoint === "none") {
    return {
      event: null,
      endpointStatus: "unavailable",
      error: "Feedback write endpoint is not exposed."
    };
  }

  const candidates: Array<Exclude<FeedbackWriteEndpointKey, "unknown" | "none">> =
    discoveredFeedbackWriteEndpoint === "unknown"
      ? ["feedback-job", "feedback", "feedback-events", "job-feedback"]
      : [discoveredFeedbackWriteEndpoint];

  let all404 = true;

  for (const candidate of candidates) {
    const response = await tryRequestJson<unknown>(feedbackWritePathFor(candidate, input.job_id), {
      method: "POST",
      body: JSON.stringify(serializeFeedbackPayload(candidate, input))
    });

    if (response.ok) {
      const events = parseFeedbackEventsPayload(response.data);
      const event = events.length > 0
        ? adaptFeedbackEvent(events[0], "real-api")
        : buildFallbackFeedbackEvent(input, "real-api");

      if (discoveredFeedbackWriteEndpoint === "unknown") {
        discoveredFeedbackWriteEndpoint = candidate;
      }

      return {
        event,
        endpointStatus: "available"
      };
    }

    if (response.status !== 404) {
      all404 = false;
    }
  }

  if (discoveredFeedbackWriteEndpoint === "unknown" && all404) {
    discoveredFeedbackWriteEndpoint = "none";
  }

  return {
    event: null,
    endpointStatus: discoveredFeedbackWriteEndpoint === "none" ? "unavailable" : "unknown",
    error: "Feedback write endpoint call failed."
  };
}

async function loadNotificationsRaw(): Promise<{
  alerts: NotificationPayloadContract[];
  latestDigest: NotificationDigestContract;
  digestList: NotificationDigestContract[];
} | null> {
  const alertsCandidates = ["/notifications", "/notifications/latest", "/notifications/history"];
  const digestCandidates = [
    "/notifications/digests/latest",
    "/notifications/digest/latest",
    "/notifications/digests",
    "/notifications/digest"
  ];

  let alerts: NotificationPayloadContract[] = [];
  let hasAlertsSuccess = false;
  for (const path of alertsCandidates) {
    const result = await tryRequestJson<unknown>(path);
    if (result.ok) {
      hasAlertsSuccess = true;
      alerts = parseNotificationListPayload(result.data);
      if (alerts.length > 0) {
        break;
      }
    }
  }

  let digestList: NotificationDigestContract[] = [];
  let latestDigest: NotificationDigestContract | null = null;
  let hasDigestSuccess = false;

  for (const path of digestCandidates) {
    const result = await tryRequestJson<unknown>(path);
    if (!result.ok) {
      continue;
    }

    hasDigestSuccess = true;

    const single = parseDigestPayload(result.data);
    const list = parseDigestListPayload(result.data);

    if (single) {
      latestDigest = single;
    }

    if (list.length > 0) {
      digestList = list;
      if (!latestDigest) {
        latestDigest = list[0];
      }
    }

    if (latestDigest) {
      break;
    }
  }

  if (!latestDigest) {
    const digestFromAlerts = buildFallbackDigestFromAlerts(alerts);
    if (!digestFromAlerts) {
      if (!hasAlertsSuccess && !hasDigestSuccess) {
        return null;
      }

      const emptyDigest: NotificationDigestContract = {
        digest_id: "digest-empty",
        generated_at: new Date().toISOString(),
        items: []
      };

      return {
        alerts,
        latestDigest: emptyDigest,
        digestList: [emptyDigest]
      };
    }

    return {
      alerts,
      latestDigest: digestFromAlerts,
      digestList: [digestFromAlerts]
    };
  }

  if (digestList.length === 0) {
    digestList = [latestDigest];
  }

  return {
    alerts,
    latestDigest,
    digestList
  };
}

async function resolveRealFirst<T>(args: {
  entityName: string;
  loadReal: () => Promise<T>;
  loadMock: () => T;
  disableFallbackOn404?: boolean;
}): Promise<ApiResult<T>> {
  if (FORCE_MOCKS) {
    return success(args.loadMock(), "mock-forced", "Mock mode is forced by NEXT_PUBLIC_USE_MOCKS=true.");
  }

  try {
    const data = await args.loadReal();
    return success(data, "real-api");
  } catch (error) {
    const parsed = readError(error);
    if (parsed.status === 404 && args.disableFallbackOn404) {
      return failure<T>(parsed.message, parsed.status);
    }

    if (!ALLOW_MOCK_FALLBACK) {
      return failure<T>(`${args.entityName} load failed: ${parsed.message}`, parsed.status);
    }

    try {
      const fallbackData = args.loadMock();
      return success(
        fallbackData,
        "mock-fallback",
        `${args.entityName} real API unavailable (${parsed.message}). Showing mock fallback.`
      );
    } catch {
      return failure<T>(`${args.entityName} load failed and no mock fallback available.`, parsed.status);
    }
  }
}

function withUiFeatureFlags(boundary: FrontendBoundaryVM): FrontendBoundaryVM {
  const flagsByKey = new Map(boundary.featureFlags.map((flag) => [flag.key, flag]));

  const enforcedFlags = [
    {
      key: "export_ui",
      enabled: EXPORT_UI_ENABLED,
      note: EXPORT_UI_ENABLED ? "enabled via env/default" : "disabled via NEXT_PUBLIC_FEATURE_EXPORT_UI"
    },
    {
      key: "archive_ui",
      enabled: ARCHIVE_UI_ENABLED,
      note: ARCHIVE_UI_ENABLED ? "enabled via env/default" : "disabled via NEXT_PUBLIC_FEATURE_ARCHIVE_UI"
    },
    {
      key: "boundary_hints",
      enabled: BOUNDARY_HINTS_ENABLED,
      note:
        BOUNDARY_HINTS_ENABLED
          ? "enabled via env/default"
          : "disabled via NEXT_PUBLIC_FEATURE_BOUNDARY_HINTS"
    }
  ];

  enforcedFlags.forEach((flag) => {
    flagsByKey.set(flag.key, flag);
  });

  return {
    ...boundary,
    featureFlags: Array.from(flagsByKey.values())
  };
}

function mergeMockPreferences(patch: PreferencesUpdateInput): UserPreferencesContract {
  return {
    ...mockPreferencesContract,
    ...patch,
    updated_at: new Date().toISOString()
  };
}

async function loadPreferencesRaw(): Promise<UserPreferencesContract | null> {
  return fetchOptionalJson<UserPreferencesContract>("/preferences");
}

async function loadResumesRaw(): Promise<ResumesListApiResponseContract | null> {
  return fetchOptionalJson<ResumesListApiResponseContract>("/resumes");
}

export async function getJobsListResource(): Promise<ApiResult<JobListItemVM[]>> {
  return resolveRealFirst({
    entityName: "Jobs decision list",
    loadReal: async () => {
      const [jobsResponse, preferences, notificationsRaw] = await Promise.all([
        requestJson<JobsListApiResponseContract>("/jobs"),
        loadPreferencesRaw(),
        loadNotificationsRaw()
      ]);

      const alertHistoryByJobId = buildAlertHistoryByJobId(notificationsRaw?.alerts ?? []);
      const digestJobIds = new Set(notificationsRaw?.latestDigest.items.map((item) => item.job_id) ?? []);

      const aggregates = await Promise.all(
        jobsResponse.items.map(async (job): Promise<JobDecisionAggregateApiContract> => {
          const [intelligence, scoreDecision] = await Promise.all([
            fetchOptionalJson<JobIntelligenceApiContract>(`/jobs/${job.id}/intelligence`),
            fetchOptionalScoreAndDecision(job.id)
          ]);

          return {
            job,
            intelligence,
            score: scoreDecision.score,
            decision: scoreDecision.decision
          };
        })
      );

      return adaptJobsDecisionListFromApi(aggregates, {
        notifyAboveScore: preferences?.notify_above_score,
        notificationChannels: preferences?.notification_channels,
        alertHistoryByJobId,
        digestJobIds
      });
    },
    loadMock: () => adaptJobsListFromMock(mockJobListContracts)
  });
}

export async function getInsightsOverviewResource(): Promise<ApiResult<InsightsOverviewVM>> {
  return resolveRealFirst({
    entityName: "Insights overview",
    loadReal: async () => {
      const [overviewRaw, feedbackRaw, notificationsRaw, jobsResponse] = await Promise.all([
        fetchOptionalInsightsOverviewRaw(),
        fetchOptionalFeedbackSummaryAndEvents(),
        loadNotificationsRaw(),
        fetchOptionalJson<JobsListApiResponseContract>("/jobs")
      ]);

      if (!overviewRaw && !notificationsRaw && !jobsResponse && feedbackRaw.events.length === 0) {
        throw new HttpRequestError("Insights endpoints are unavailable.", 404);
      }

      const fallbackClassDistribution = jobsResponse
        ? {
            qualified: 0,
            stretch: 0,
            lowChance: 0,
            unknown: jobsResponse.items.length
          }
        : undefined;

      const fallbackSponsorSensitiveCount = jobsResponse
        ? jobsResponse.items.filter((item) =>
            item.sponsorship_status === "unknown" ||
            item.sponsorship_status === "unlikely" ||
            item.sponsorship_status === "denied"
          ).length
        : null;

      const mergedOverview: InsightsOverviewApiContract =
        overviewRaw ?? {
          generated_at: new Date().toISOString()
        };

      if (!mergedOverview.feedback_summary && feedbackRaw.summary) {
        mergedOverview.feedback_summary = feedbackRaw.summary;
      }
      if (!mergedOverview.feedback_summary && feedbackRaw.events.length > 0) {
        mergedOverview.feedback_summary = {
          window: "recent",
          recent: feedbackRaw.events,
          totals: null
        };
      }

      if ((!mergedOverview.activity || mergedOverview.activity.length === 0) && feedbackRaw.events.length > 0) {
        mergedOverview.activity = feedbackRaw.events.slice(0, 6).map((event) => ({
          event_id: event.event_id ?? event.id,
          type: "feedback",
          created_at: event.created_at,
          job_id: event.job_id,
          title: `Feedback: ${event.action ?? event.event_type ?? "update"}`,
          summary: event.notes ?? "Feedback event"
        }));
      }

      return adaptInsightsOverviewFromApi(mergedOverview, {
        classDistributionFallback: fallbackClassDistribution,
        feedbackEventsFallback: feedbackRaw.events,
        recentAlertsCountFallback: notificationsRaw?.alerts.length ?? null,
        recentDigestCountFallback: notificationsRaw?.digestList.length ?? null,
        sponsorSensitiveCountFallback: fallbackSponsorSensitiveCount,
        forcePlaceholder: overviewRaw === null
      });
    },
    loadMock: () => adaptInsightsOverviewFromApi(mockInsightsOverviewContract)
  });
}

export async function getExportArchiveCenterResource(): Promise<ApiResult<ExportArchiveCenterVM>> {
  return resolveRealFirst({
    entityName: "Export archive center",
    loadReal: async () => {
      const [centerRaw, notificationsRaw, feedbackRaw, boundaryRaw] = await Promise.all([
        fetchOptionalExportArchiveCenterRaw(),
        loadNotificationsRaw(),
        fetchOptionalFeedbackSummaryAndEvents(),
        fetchOptionalBoundaryRaw()
      ]);

      if (!centerRaw && !notificationsRaw && feedbackRaw.events.length === 0 && !boundaryRaw) {
        throw new HttpRequestError("Export/archive endpoints are unavailable.", 404);
      }

      const merged: ExportArchiveCenterApiContract = centerRaw ?? {};

      if ((!merged.digest_snapshots || merged.digest_snapshots.length === 0) && notificationsRaw) {
        merged.digest_snapshots = notificationsRaw.digestList;
      }

      if (!merged.feedback_summary) {
        merged.feedback_summary =
          feedbackRaw.summary ??
          (feedbackRaw.events.length > 0
            ? {
                window: "recent",
                recent: feedbackRaw.events,
                totals: null
              }
            : null);
      }

      if (!merged.boundaries && boundaryRaw) {
        merged.boundaries = boundaryRaw;
      }

      const center = adaptExportArchiveCenterFromApi(merged, {
        digestFallback: notificationsRaw?.digestList ?? [],
        feedbackSummaryFallback: merged.feedback_summary,
        boundaryFallback: boundaryRaw ?? mockFrontendBoundaries,
        forcePlaceholder: centerRaw === null
      });

      return {
        ...center,
        boundaries: withUiFeatureFlags(center.boundaries)
      };
    },
    loadMock: () => {
      const center = adaptExportArchiveCenterFromApi(mockExportArchiveCenter, {
        boundaryFallback: mockFrontendBoundaries
      });
      return {
        ...center,
        boundaries: withUiFeatureFlags(center.boundaries)
      };
    }
  });
}

export async function getFrontendBoundaryResource(): Promise<ApiResult<FrontendBoundaryVM>> {
  return resolveRealFirst({
    entityName: "Frontend boundary readiness",
    loadReal: async () => {
      const boundaryRaw = await fetchOptionalBoundaryRaw();
      if (!boundaryRaw) {
        throw new HttpRequestError("Boundary endpoint is unavailable.", 404);
      }
      return withUiFeatureFlags(adaptFrontendBoundaryFromApi(boundaryRaw));
    },
    loadMock: () => withUiFeatureFlags(adaptFrontendBoundaryFromApi(mockFrontendBoundaries))
  });
}

export async function getJobDetailResource(jobId: string): Promise<ApiResult<JobDetailVM>> {
  return resolveRealFirst({
    entityName: "Job decision detail",
    loadReal: async () => {
      const job = await requestJson<JobDetailApiContract>(`/jobs/${jobId}`);

      const [intelligence, extraction, scoreDecision, resumes, preferences, notificationsRaw, feedbackRaw, jobHistoryRaw] =
        await Promise.all([
          fetchOptionalJson<JobIntelligenceApiContract>(`/jobs/${jobId}/intelligence`),
          fetchOptionalJson<JobExtractionApiContract>(`/jobs/${jobId}/extraction`),
          fetchOptionalScoreAndDecision(jobId),
          loadResumesRaw(),
          loadPreferencesRaw(),
          loadNotificationsRaw(),
          fetchOptionalFeedbackHistory(jobId),
          fetchOptionalJobHistoryRaw(jobId)
        ]);

      const alertHistoryByJobId = buildAlertHistoryByJobId(notificationsRaw?.alerts ?? []);
      const digestJobIds = new Set(notificationsRaw?.latestDigest.items.map((item) => item.job_id) ?? []);

      const aggregate: JobDecisionDetailAggregateApiContract = {
        job,
        intelligence,
        extraction,
        score: scoreDecision.score,
        decision: scoreDecision.decision,
        resumes: resumes?.items ?? [],
        preferences
      };

      return adaptJobDecisionDetailFromApi(aggregate, {
        feedbackHistory: feedbackRaw.events,
        feedbackEndpointStatus: feedbackRaw.endpointStatus,
        alertHistory: alertHistoryByJobId[jobId] ?? [],
        inLatestDigest: digestJobIds.has(jobId),
        jobHistory: jobHistoryRaw
      });
    },
    loadMock: () => {
      const contract = mockJobDetailsById[jobId];
      if (!contract) {
        throw new HttpRequestError(`Job ${jobId} not found in mock fallback.`, 404);
      }
      const detail = adaptJobDetailFromMock(contract);
      const mockHistory = adaptFeedbackHistory(mockFeedbackEventsByJobId[jobId] ?? [], "mock-fallback");
      return {
        ...detail,
        feedbackContext: {
          endpointStatus: "unavailable",
          history: mockHistory,
          historyIsPlaceholder: false
        },
        feedbackSummary: adaptFeedbackOutcomeSummaryFromApi(
          {
            window: "job_history",
            recent: mockFeedbackEventsByJobId[jobId] ?? [],
            totals: null
          },
          mockFeedbackEventsByJobId[jobId] ?? []
        ),
        historyView: adaptJobHistoryFromApi(mockJobHistoryById[jobId] ?? null, {
          latestLabel: detail.classLabel,
          latestBestResume: detail.resumeRecommendation.recommendedVariant,
          latestScore: detail.overallScore,
          latestExtractionAt: contract.extraction.extracted_at,
          latestScoringAt: contract.score.scored_at,
          latestDecisionAt: contract.score.scored_at,
          feedbackHistory: mockHistory
        })
      };
    },
    disableFallbackOn404: true
  });
}

export async function getResumesResource(): Promise<ApiResult<ResumeItemVM[]>> {
  return resolveRealFirst({
    entityName: "Resume list",
    loadReal: async () => {
      const response = await requestJson<ResumesListApiResponseContract>("/resumes");
      return adaptResumesFromApi(response);
    },
    loadMock: () => adaptResumesFromMock(mockResumeContracts)
  });
}

export async function getPreferencesResource(): Promise<ApiResult<PreferencesVM>> {
  return resolveRealFirst({
    entityName: "Preferences",
    loadReal: async () => {
      const response = await requestJson<UserPreferencesContract>("/preferences");
      return adaptPreferences(response);
    },
    loadMock: () => adaptPreferences(mockPreferencesContract)
  });
}

export async function updatePreferencesResource(
  patch: PreferencesUpdateInput
): Promise<ApiResult<PreferencesVM>> {
  if (FORCE_MOCKS) {
    return success(
      adaptPreferences(mergeMockPreferences(patch)),
      "mock-forced",
      "Preferences saved in mock mode only."
    );
  }

  try {
    const response = await requestJson<UserPreferencesContract>("/preferences", {
      method: "PATCH",
      body: JSON.stringify(patch)
    });
    return success(adaptPreferences(response), "real-api");
  } catch (error) {
    const parsed = readError(error);
    if (!ALLOW_MOCK_FALLBACK) {
      return failure(`Preferences update failed: ${parsed.message}`, parsed.status);
    }

    return success(
      adaptPreferences(mergeMockPreferences(patch)),
      "mock-fallback",
      `Preferences update fallback active (${parsed.message}). Changes are not persisted to backend.`
    );
  }
}

export async function getNotificationCenterResource(): Promise<ApiResult<NotificationCenterVM>> {
  if (FORCE_MOCKS) {
    return success(
      adaptNotificationCenter(
        mockNotificationAlerts,
        mockLatestDigest,
        [mockLatestDigest],
        mockPreferencesContract
      ),
      "mock-forced",
      "Notifications are running in mock mode."
    );
  }

  try {
    const [notificationsRaw, preferences] = await Promise.all([
      loadNotificationsRaw(),
      loadPreferencesRaw()
    ]);

    if (!notificationsRaw) {
      throw new HttpRequestError("Notification endpoints are unavailable.", 404);
    }

    return success(
      adaptNotificationCenter(
        notificationsRaw.alerts,
        notificationsRaw.latestDigest,
        notificationsRaw.digestList,
        preferences ?? mockPreferencesContract
      ),
      "real-api"
    );
  } catch (error) {
    const parsed = readError(error);

    if (!ALLOW_MOCK_FALLBACK) {
      return failure(`Notification center load failed: ${parsed.message}`, parsed.status);
    }

    return success(
      adaptNotificationCenter(
        mockNotificationAlerts,
        mockLatestDigest,
        [mockLatestDigest],
        mockPreferencesContract
      ),
      "mock-fallback",
      `Notifications endpoint unavailable (${parsed.message}). Showing mock fallback.`
    );
  }
}

export async function getFeedbackHistoryResource(jobId: string): Promise<ApiResult<FeedbackHistoryItemVM[]>> {
  if (FORCE_MOCKS) {
    return success(
      adaptFeedbackHistory(mockFeedbackEventsByJobId[jobId] ?? [], "mock-forced"),
      "mock-forced",
      "Feedback history is running in mock mode."
    );
  }

  const history = await fetchOptionalFeedbackHistory(jobId);

  if (history.endpointStatus === "available") {
    return success(history.events, "real-api");
  }

  if (!ALLOW_MOCK_FALLBACK) {
    return failure("Feedback history endpoint unavailable.");
  }

  return success(
    adaptFeedbackHistory(mockFeedbackEventsByJobId[jobId] ?? [], "mock-fallback"),
    "mock-fallback",
    "Feedback endpoint unavailable. Showing mock feedback history."
  );
}

export async function submitFeedbackActionResource(
  input: FeedbackCreateInput
): Promise<ApiResult<FeedbackHistoryItemVM>> {
  if (FORCE_MOCKS) {
    return success(
      buildFallbackFeedbackEvent(input, "mock-forced"),
      "mock-forced",
      "Feedback action saved in mock mode only."
    );
  }

  const submitted = await submitFeedbackToApi(input);

  if (submitted.event) {
    return success(submitted.event, "real-api");
  }

  if (!ALLOW_MOCK_FALLBACK) {
    return failure(submitted.error ?? "Feedback action failed.");
  }

  return success(
    buildFallbackFeedbackEvent(input, "mock-fallback"),
    "mock-fallback",
    "Feedback endpoint unavailable. Action is recorded in local fallback only."
  );
}
