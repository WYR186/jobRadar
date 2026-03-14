import type {
  ActivityEventApiContract,
  FeedbackEventApiContract,
  FeedbackOutcomeSummaryApiContract,
  InsightsOverviewApiContract,
  JobHistoryApiContract
} from "@/lib/types/contracts";
import type {
  ActivityEventType,
  ActivityTimelineItemVM,
  ChangeComparisonVM,
  ClassDistributionVM,
  FeedbackActionType,
  FeedbackHistoryItemVM,
  FeedbackOutcomeItemVM,
  FeedbackOutcomeSummaryVM,
  FeedbackOutcomeTotalsVM,
  FunnelSummaryVM,
  InsightsOverviewVM,
  JobClassLabel,
  JobHistoryVM,
  MaterialChangeSummaryVM,
  ResumeVariant
} from "@/lib/types/view-models";

const RESUME_VARIANTS: ResumeVariant[] = ["swe", "ml", "data", "systems"];

function toNumber(value: unknown): number | null {
  if (typeof value !== "number" || Number.isNaN(value)) {
    return null;
  }
  return value;
}

function toTimestamp(value: unknown): string | null {
  if (typeof value !== "string" || value.trim().length === 0) {
    return null;
  }
  return value;
}

function toPercent(value: number | null | undefined): number | null {
  if (typeof value !== "number" || Number.isNaN(value)) {
    return null;
  }
  if (value >= 0 && value <= 1) {
    return Math.round(value * 100);
  }
  return Math.round(value);
}

function normalizeResumeVariant(value: unknown): ResumeVariant | "unknown" {
  if (typeof value !== "string") {
    return "unknown";
  }
  return RESUME_VARIANTS.includes(value as ResumeVariant)
    ? (value as ResumeVariant)
    : "unknown";
}

function normalizeClassLabel(value: unknown): JobClassLabel | null {
  if (typeof value !== "string") {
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

function normalizeActivityType(value: unknown): ActivityEventType {
  if (typeof value !== "string") {
    return "system";
  }

  const normalized = value.trim().toLowerCase().replace(/[-\s]/g, "_");
  if (normalized === "import") {
    return "import";
  }
  if (normalized === "extraction") {
    return "extraction";
  }
  if (normalized === "scoring") {
    return "scoring";
  }
  if (normalized === "decision_change" || normalized === "decision") {
    return "decision_change";
  }
  if (normalized === "notification" || normalized === "alert" || normalized === "digest") {
    return "notification";
  }
  if (normalized === "feedback") {
    return "feedback";
  }
  return "system";
}

const FEEDBACK_ACTION_MAP: Record<string, FeedbackActionType> = {
  applied: "applied",
  bookmarked: "skipped",
  skip: "skipped",
  skipped: "skipped",
  oa_received: "oa_received",
  oa: "oa_received",
  oaresult: "oa_received",
  phone_screen: "interview",
  final_round: "interview",
  interview: "interview",
  withdrawn: "rejected",
  rejected: "rejected",
  offer: "offer"
};

function normalizeFeedbackAction(value: unknown): FeedbackActionType {
  if (typeof value !== "string") {
    return "skipped";
  }
  const normalized = value.trim().toLowerCase().replace(/[-\s]/g, "_");
  return FEEDBACK_ACTION_MAP[normalized] ?? "skipped";
}

function buildEmptyFeedbackTotals(): FeedbackOutcomeTotalsVM {
  return {
    applied: 0,
    skipped: 0,
    oaReceived: 0,
    interview: 0,
    rejected: 0,
    offer: 0,
    total: 0
  };
}

function incrementFeedbackTotals(
  totals: FeedbackOutcomeTotalsVM,
  action: FeedbackActionType
): FeedbackOutcomeTotalsVM {
  if (action === "applied") {
    totals.applied += 1;
  } else if (action === "skipped") {
    totals.skipped += 1;
  } else if (action === "oa_received") {
    totals.oaReceived += 1;
  } else if (action === "interview") {
    totals.interview += 1;
  } else if (action === "rejected") {
    totals.rejected += 1;
  } else if (action === "offer") {
    totals.offer += 1;
  }
  totals.total += 1;
  return totals;
}

function adaptRecentOutcomeFromEvent(
  event: FeedbackEventApiContract,
  source: FeedbackOutcomeItemVM["source"]
): FeedbackOutcomeItemVM {
  const action = normalizeFeedbackAction(event.action ?? event.event_type);
  return {
    id:
      (typeof event.event_id === "string" && event.event_id.length > 0
        ? event.event_id
        : typeof event.id === "string" && event.id.length > 0
          ? event.id
          : `feedback-outcome-${event.job_id}-${action}-${Date.now()}`),
    jobId: typeof event.job_id === "string" ? event.job_id : null,
    action,
    at: event.created_at ?? new Date().toISOString(),
    note: event.notes ?? null,
    source
  };
}

function adaptActivityItem(event: ActivityEventApiContract): ActivityTimelineItemVM {
  const at = event.created_at ?? event.at ?? event.timestamp ?? new Date().toISOString();
  const eventType = normalizeActivityType(event.type ?? event.event_type);
  const title =
    (typeof event.title === "string" && event.title.length > 0
      ? event.title
      : typeof event.summary === "string" && event.summary.length > 0
        ? event.summary
        : `Activity: ${eventType}`);
  const summary =
    (typeof event.summary === "string" && event.summary.length > 0
      ? event.summary
      : typeof event.note === "string" && event.note.length > 0
        ? event.note
        : "No additional detail provided.");

  return {
    id:
      (typeof event.event_id === "string" && event.event_id.length > 0
        ? event.event_id
        : typeof event.id === "string" && event.id.length > 0
          ? event.id
          : `activity-${eventType}-${at}`),
    at,
    type: eventType,
    title,
    summary,
    jobId: typeof event.job_id === "string" ? event.job_id : null,
    latest: false,
    isPlaceholder: false
  };
}

function markLatest(items: ActivityTimelineItemVM[]): ActivityTimelineItemVM[] {
  return items
    .slice()
    .sort((a, b) => new Date(b.at).getTime() - new Date(a.at).getTime())
    .map((item, index) => ({
      ...item,
      latest: index === 0
    }));
}

function adaptClassDistribution(
  value: InsightsOverviewApiContract["class_distribution"] | undefined | null,
  fallback?: Partial<ClassDistributionVM>
): ClassDistributionVM {
  const qualified = toNumber(value?.qualified) ?? fallback?.qualified ?? 0;
  const stretch = toNumber(value?.stretch) ?? fallback?.stretch ?? 0;
  const lowChance = toNumber(value?.low_chance) ?? fallback?.lowChance ?? 0;
  const unknown = toNumber(value?.unknown) ?? fallback?.unknown ?? 0;

  return {
    qualified,
    stretch,
    lowChance,
    unknown,
    isPlaceholder: value == null
  };
}

function adaptMaterialChanges(
  value: InsightsOverviewApiContract["material_changes"] | undefined | null
): MaterialChangeSummaryVM {
  return {
    labelChanged: toNumber(value?.label_changed),
    bestResumeChanged: toNumber(value?.best_resume_changed),
    sponsorStatusChanged: toNumber(value?.sponsor_status_changed),
    isPlaceholder: value == null
  };
}

function adaptFunnelSummary(
  value: InsightsOverviewApiContract["funnel"] | undefined | null,
  feedbackSummary: FeedbackOutcomeSummaryVM,
  classDistribution: ClassDistributionVM
): FunnelSummaryVM {
  if (!value) {
    const tracked = classDistribution.qualified + classDistribution.stretch + classDistribution.lowChance;
    return {
      tracked: tracked > 0 ? tracked : null,
      decisionReady: tracked > 0 ? classDistribution.qualified + classDistribution.stretch : null,
      applied: feedbackSummary.totals.applied,
      interview: feedbackSummary.totals.interview,
      offer: feedbackSummary.totals.offer,
      isPlaceholder: true
    };
  }

  return {
    tracked: toNumber(value.tracked),
    decisionReady: toNumber(value.decision_ready),
    applied: toNumber(value.applied),
    interview: toNumber(value.interview),
    offer: toNumber(value.offer),
    isPlaceholder: false
  };
}

function buildFeedbackSummaryFromEvents(
  events: FeedbackEventApiContract[],
  source: FeedbackOutcomeItemVM["source"],
  window: string,
  isPlaceholder: boolean
): FeedbackOutcomeSummaryVM {
  const totals = events.reduce((acc, event) => {
    incrementFeedbackTotals(acc, normalizeFeedbackAction(event.action ?? event.event_type));
    return acc;
  }, buildEmptyFeedbackTotals());

  const recentOutcomes = events
    .map((event) => adaptRecentOutcomeFromEvent(event, source))
    .sort((a, b) => new Date(b.at).getTime() - new Date(a.at).getTime())
    .slice(0, 8);

  return {
    totals,
    recentOutcomes,
    summaryWindow: window,
    isPlaceholder
  };
}

export function adaptFeedbackOutcomeSummaryFromApi(
  summary: FeedbackOutcomeSummaryApiContract | null | undefined,
  fallbackEvents: FeedbackEventApiContract[] = []
): FeedbackOutcomeSummaryVM {
  const normalizedWindow =
    typeof summary?.window === "string" && summary.window.length > 0 ? summary.window : "recent";

  const recentEvents = Array.isArray(summary?.recent) ? summary.recent : fallbackEvents;
  const summaryFromEvents = buildFeedbackSummaryFromEvents(
    recentEvents,
    summary?.recent ? "summary" : fallbackEvents.length > 0 ? "events" : "placeholder",
    normalizedWindow,
    summary == null && fallbackEvents.length === 0
  );

  if (!summary?.totals) {
    if (fallbackEvents.length === 0 && recentEvents.length === 0) {
      return {
        ...summaryFromEvents,
        summaryWindow: "pending",
        isPlaceholder: true
      };
    }
    return summaryFromEvents;
  }

  const totals = buildEmptyFeedbackTotals();
  totals.applied = toNumber(summary.totals.applied) ?? totals.applied;
  totals.skipped = toNumber(summary.totals.skipped) ?? totals.skipped;
  totals.oaReceived =
    toNumber(summary.totals.oa_received) ??
    toNumber(summary.totals.oaReceived) ??
    totals.oaReceived;
  totals.interview = toNumber(summary.totals.interview) ?? totals.interview;
  totals.rejected = toNumber(summary.totals.rejected) ?? totals.rejected;
  totals.offer = toNumber(summary.totals.offer) ?? totals.offer;
  totals.total =
    toNumber(summary.totals.total) ??
    totals.applied +
      totals.skipped +
      totals.oaReceived +
      totals.interview +
      totals.rejected +
      totals.offer;

  return {
    totals,
    recentOutcomes: summaryFromEvents.recentOutcomes,
    summaryWindow: normalizedWindow,
    isPlaceholder: false
  };
}

export function adaptFeedbackOutcomeSummaryFromHistory(
  history: FeedbackHistoryItemVM[]
): FeedbackOutcomeSummaryVM {
  const totals = history.reduce((acc, event) => {
    incrementFeedbackTotals(acc, event.action);
    return acc;
  }, buildEmptyFeedbackTotals());

  const recentOutcomes: FeedbackOutcomeItemVM[] = history.slice(0, 8).map((event) => ({
    id: event.id,
    jobId: null,
    action: event.action,
    at: event.createdAt,
    note: event.note,
    source: "events"
  }));

  return {
    totals,
    recentOutcomes,
    summaryWindow: "job_history",
    isPlaceholder: history.length === 0
  };
}

export function adaptInsightsOverviewFromApi(
  overview: InsightsOverviewApiContract,
  args?: {
    classDistributionFallback?: Partial<ClassDistributionVM>;
    feedbackEventsFallback?: FeedbackEventApiContract[];
    recentAlertsCountFallback?: number | null;
    recentDigestCountFallback?: number | null;
    sponsorSensitiveCountFallback?: number | null;
    forcePlaceholder?: boolean;
  }
): InsightsOverviewVM {
  const feedbackSummary = adaptFeedbackOutcomeSummaryFromApi(
    overview.feedback_summary,
    args?.feedbackEventsFallback ?? []
  );
  const classDistribution = adaptClassDistribution(
    overview.class_distribution,
    args?.classDistributionFallback
  );
  const activityItems = markLatest(
    (overview.activity ?? []).map((event) => adaptActivityItem(event))
  );

  const isPlaceholder =
    args?.forcePlaceholder === true ||
    (!overview.class_distribution && !overview.material_changes && activityItems.length === 0);

  return {
    generatedAt: toTimestamp(overview.generated_at) ?? new Date().toISOString(),
    recentImports: toNumber(overview.recent_imports),
    recentExtractions: toNumber(overview.recent_extractions),
    recentScorings: toNumber(overview.recent_scorings),
    recentAlertsCount:
      toNumber(overview.recent_alerts_count) ?? args?.recentAlertsCountFallback ?? null,
    recentDigestCount:
      toNumber(overview.recent_digest_count) ?? args?.recentDigestCountFallback ?? null,
    sponsorSensitiveCount:
      toNumber(overview.sponsor_sensitive_count) ?? args?.sponsorSensitiveCountFallback ?? null,
    classDistribution,
    materialChanges: adaptMaterialChanges(overview.material_changes),
    feedbackSummary,
    funnel: adaptFunnelSummary(overview.funnel, feedbackSummary, classDistribution),
    activity:
      activityItems.length > 0
        ? activityItems
        : [
            {
              id: "activity-placeholder",
              at: new Date().toISOString(),
              type: "system",
              title: "Activity timeline pending",
              summary: "Event read model is not available yet.",
              jobId: null,
              latest: true,
              isPlaceholder: true
            }
          ],
    notes: overview.notes ?? [],
    isPlaceholder
  };
}

function buildChangeComparison<T>(args: {
  latest: T | null;
  previous: T | null;
  changed: boolean | null | undefined;
  changedAt: string | null;
  isPlaceholder: boolean;
}): ChangeComparisonVM<T> {
  return {
    latest: args.latest,
    previous: args.previous,
    changed: args.changed ?? (args.latest !== null && args.previous !== null && args.latest !== args.previous),
    changedAt: args.changedAt,
    isPlaceholder: args.isPlaceholder
  };
}

function buildFeedbackTimelineFromHistory(history: FeedbackHistoryItemVM[]): ActivityTimelineItemVM[] {
  return history.slice(0, 6).map((event, index) => ({
    id: `feedback-history-${event.id}`,
    at: event.createdAt,
    type: "feedback",
    title: `Feedback: ${event.action}`,
    summary: event.note ?? "Feedback event recorded.",
    jobId: null,
    latest: index === 0,
    isPlaceholder: false
  }));
}

export function adaptJobHistoryFromApi(
  history: JobHistoryApiContract | null | undefined,
  fallback: {
    latestLabel: JobClassLabel;
    latestBestResume: ResumeVariant | "unknown";
    latestScore: number | null;
    latestExtractionAt: string | null;
    latestScoringAt: string | null;
    latestDecisionAt: string | null;
    feedbackHistory?: FeedbackHistoryItemVM[];
  }
): JobHistoryVM {
  const fallbackTimeline = buildFeedbackTimelineFromHistory(fallback.feedbackHistory ?? []);
  const historyTimeline = markLatest((history?.timeline ?? []).map((event) => adaptActivityItem(event)));
  const timeline = historyTimeline.length > 0 ? historyTimeline : fallbackTimeline;
  const timelineIsPlaceholder = historyTimeline.length === 0;

  const labelLatest = normalizeClassLabel(history?.label?.latest) ?? fallback.latestLabel;
  const labelPrevious = normalizeClassLabel(history?.label?.previous);

  const resumeLatest = normalizeResumeVariant(history?.best_resume?.latest);
  const scoreLatest = toPercent(toNumber(history?.overall_score?.latest)) ?? fallback.latestScore;
  const scorePrevious = toPercent(toNumber(history?.overall_score?.previous));

  return {
    label: buildChangeComparison({
      latest: labelLatest,
      previous: labelPrevious,
      changed: history?.label?.changed ?? undefined,
      changedAt: toTimestamp(history?.label?.changed_at),
      isPlaceholder: history?.label == null
    }),
    bestResume: buildChangeComparison({
      latest: resumeLatest !== "unknown" ? resumeLatest : fallback.latestBestResume,
      previous: normalizeResumeVariant(history?.best_resume?.previous),
      changed: history?.best_resume?.changed ?? undefined,
      changedAt: toTimestamp(history?.best_resume?.changed_at),
      isPlaceholder: history?.best_resume == null
    }),
    overallScore: buildChangeComparison({
      latest: scoreLatest,
      previous: scorePrevious,
      changed: history?.overall_score?.changed ?? undefined,
      changedAt: toTimestamp(history?.overall_score?.changed_at),
      isPlaceholder: history?.overall_score == null
    }),
    importantStatusChanges:
      history?.important_status_changes && history.important_status_changes.length > 0
        ? history.important_status_changes
        : [],
    processingTimestamps: {
      latestExtractionAt: toTimestamp(history?.latest_extraction_at) ?? fallback.latestExtractionAt,
      latestScoringAt: toTimestamp(history?.latest_scoring_at) ?? fallback.latestScoringAt,
      latestDecisionAt: toTimestamp(history?.latest_decision_at) ?? fallback.latestDecisionAt
    },
    timeline:
      timeline.length > 0
        ? timeline
        : [
            {
              id: "timeline-placeholder",
              at: new Date().toISOString(),
              type: "system",
              title: "History timeline pending",
              summary: "No history events were returned by current read models.",
              jobId: null,
              latest: true,
            isPlaceholder: true
          }
        ],
    timelineIsPlaceholder
  };
}
