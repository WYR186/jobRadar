import type { SponsorshipStatus } from "@/lib/types/contracts";

export type JobClassLabel = "Qualified" | "Stretch" | "Low Chance";
export type RemoteType = "remote" | "hybrid" | "onsite";
export type ResumeVariant = "swe" | "ml" | "data" | "systems";
export type NotificationMode = "real-time" | "digest" | "hybrid";
export type EndpointStatus = "available" | "unavailable" | "unknown";
export type ActivityEventType =
  | "import"
  | "extraction"
  | "scoring"
  | "decision_change"
  | "notification"
  | "feedback"
  | "system";
export type FeedbackActionType =
  | "applied"
  | "skipped"
  | "oa_received"
  | "interview"
  | "rejected"
  | "offer";

export interface ActivityTimelineItemVM {
  id: string;
  at: string;
  type: ActivityEventType;
  title: string;
  summary: string;
  jobId: string | null;
  latest: boolean;
  isPlaceholder: boolean;
}

export interface FeedbackOutcomeTotalsVM {
  applied: number;
  skipped: number;
  oaReceived: number;
  interview: number;
  rejected: number;
  offer: number;
  total: number;
}

export interface FeedbackOutcomeItemVM {
  id: string;
  jobId: string | null;
  action: FeedbackActionType;
  at: string;
  note: string | null;
  source: "summary" | "events" | "placeholder";
}

export interface FeedbackOutcomeSummaryVM {
  totals: FeedbackOutcomeTotalsVM;
  recentOutcomes: FeedbackOutcomeItemVM[];
  summaryWindow: string;
  isPlaceholder: boolean;
}

export interface ClassDistributionVM {
  qualified: number;
  stretch: number;
  lowChance: number;
  unknown: number;
  isPlaceholder: boolean;
}

export interface MaterialChangeSummaryVM {
  labelChanged: number | null;
  bestResumeChanged: number | null;
  sponsorStatusChanged: number | null;
  isPlaceholder: boolean;
}

export interface FunnelSummaryVM {
  tracked: number | null;
  decisionReady: number | null;
  applied: number | null;
  interview: number | null;
  offer: number | null;
  isPlaceholder: boolean;
}

export interface InsightsOverviewVM {
  generatedAt: string;
  recentImports: number | null;
  recentExtractions: number | null;
  recentScorings: number | null;
  recentAlertsCount: number | null;
  recentDigestCount: number | null;
  sponsorSensitiveCount: number | null;
  classDistribution: ClassDistributionVM;
  materialChanges: MaterialChangeSummaryVM;
  feedbackSummary: FeedbackOutcomeSummaryVM;
  funnel: FunnelSummaryVM;
  activity: ActivityTimelineItemVM[];
  notes: string[];
  isPlaceholder: boolean;
}

export interface ChangeComparisonVM<T> {
  latest: T | null;
  previous: T | null;
  changed: boolean;
  changedAt: string | null;
  isPlaceholder: boolean;
}

export interface JobHistoryVM {
  label: ChangeComparisonVM<JobClassLabel>;
  bestResume: ChangeComparisonVM<ResumeVariant | "unknown">;
  overallScore: ChangeComparisonVM<number>;
  importantStatusChanges: string[];
  processingTimestamps: {
    latestExtractionAt: string | null;
    latestScoringAt: string | null;
    latestDecisionAt: string | null;
  };
  timeline: ActivityTimelineItemVM[];
  timelineIsPlaceholder: boolean;
}

export interface ScoreBreakdownVM {
  sponsorship: number;
  skillMatch: number;
  domainMatch: number;
  levelMatch: number;
  recency: number;
  sponsorshipReason: string | null;
  skillMatchReason: string | null;
  recommendedResumeReason: string | null;
}

export interface DecisionMetadataVM {
  decisionSource: "score-api" | "decision-api" | "intelligence-fallback" | "mock";
  scoringVersion: string | null;
  priority: string | null;
  worthApplying: boolean | null;
  scoredAt: string | null;
  extractionStatus: string | null;
}

export interface NotificationReadinessVM {
  alertEligibility: "eligible" | "not_eligible" | "pending";
  digestInclusion: "likely" | "unlikely" | "pending";
  recentHistory: string[];
  modeImpact: string;
  isPlaceholder: boolean;
}

export interface JobListItemVM {
  id: string;
  title: string;
  company: string;
  location: string;
  roleBucket: string;
  remoteType: RemoteType;
  sponsorshipStatus: SponsorshipStatus;
  classLabel: JobClassLabel;
  classLabelIsPlaceholder: boolean;
  bestResume: ResumeVariant | "unknown";
  bestResumeIsPlaceholder: boolean;
  overallScore: number | null;
  overallScoreIsPlaceholder: boolean;
  topReasons: string[];
  redFlagsSummary: string[];
  weakAreas: string[];
  applyLink: string | null;
  decisionMetadata: DecisionMetadataVM;
  notificationReadiness: NotificationReadinessVM;
}

export interface ResumeRouteOptionVM {
  resumeId: string | null;
  variant: ResumeVariant | "unknown";
  score: number | null;
  active: boolean;
  isRecommended: boolean;
}

export interface ResumeRecommendationVM {
  recommendedVariant: ResumeVariant | "unknown";
  recommendedResumeId: string | null;
  whyThisResume: string;
  alternatives: ResumeRouteOptionVM[];
  routeScoreSummary: string;
  isPlaceholder: boolean;
}

export interface JobDetailVM {
  id: string;
  title: string;
  company: string;
  location: string;
  roleBucket: string;
  remoteType: RemoteType;
  sponsorshipStatus: SponsorshipStatus;
  sponsorConfidence: number | null;

  classLabel: JobClassLabel;
  classLabelIsPlaceholder: boolean;
  overallScore: number | null;
  overallScoreIsPlaceholder: boolean;

  summary: string;
  summarySource: "decision" | "extraction" | "fallback";

  sponsorEvidenceSpans: string[];
  sponsorEvidenceIsPlaceholder: boolean;

  topReasons: string[];
  weakAreas: string[];
  missingAreas: string[];
  redFlags: string[];
  realismNotes: string[];

  requiredSkills: string[];
  preferredSkills: string[];
  skillsArePlaceholder: boolean;

  techStack: string[];
  domains: string[];

  extractionMetadata: {
    hasExtraction: boolean;
    hasRawText: boolean;
    extractionMethod: string | null;
    extractorVersion: string | null;
    pipelineVersion: string | null;
    evidenceCount: number | null;
    lastProcessedAt: string | null;
  };

  decisionMetadata: DecisionMetadataVM;

  scoreBreakdown: ScoreBreakdownVM | null;
  scoreBreakdownPlaceholder: string | null;

  resumeRecommendation: ResumeRecommendationVM;

  notificationReadiness: NotificationReadinessVM;

  feedbackContext: {
    endpointStatus: EndpointStatus;
    history: FeedbackHistoryItemVM[];
    historyIsPlaceholder: boolean;
  };
  feedbackSummary: FeedbackOutcomeSummaryVM;
  historyView: JobHistoryVM;

  applyLink: string | null;
  rawNotes: string[];
}

export interface FeedbackHistoryItemVM {
  id: string;
  action: FeedbackActionType;
  createdAt: string;
  note: string | null;
  resumeUsed: string | null;
  source: "real-api" | "mock-fallback" | "mock-forced";
}

export interface ResumeItemVM {
  id: string;
  fileName: string;
  variant: ResumeVariant;
  status: "active" | "inactive";
  updatedAt: string;
  targetRoles: string[];
  skillTags: string[];
  yearsExperience: number | null;
  dataCompletenessNotes: string[];
}

export interface PreferencesVM {
  userId: string;
  visaStatus: "F1-OPT" | "H1B" | "GC" | "USC";
  hardFilters: {
    requireSponsorship: boolean;
    minScoreThreshold: number;
    blockedCompanies: string[];
    blockedKeywords: string[];
  };
  riskPreferences: {
    tolerateUnknownSponsorship: boolean;
    allowStretchJobs: boolean;
  };
  targetJobTypes: string[];
  roleBuckets: string[];
  locationPreference: {
    locations: string[];
    remoteOk: boolean;
  };
  notificationMode: NotificationMode;
  notificationChannels: string[];
  notifyAboveScore: number;
  placeholders: Record<string, string>;
  updatedAt: string;
}

export interface NotificationDigestVM {
  digestId: string;
  generatedAt: string;
  items: Array<{
    jobId: string;
    title: string;
    company: string;
    score: number;
    classLabel: JobClassLabel;
    bestResume: ResumeVariant | "unknown";
    sponsorStatus: SponsorshipStatus;
    topReasons: string[];
    reason: string;
  }>;
}

export interface NotificationAlertVM {
  id: string;
  sentAt: string;
  channel: "console" | "slack" | "email";
  jobId: string;
  title: string;
  company: string;
  location: string;
  sponsorshipStatus: SponsorshipStatus;
  classLabel: JobClassLabel;
  bestResume: ResumeVariant | "unknown";
  score: number;
  reasons: string[];
}

export interface NotificationCenterVM {
  mode: NotificationMode;
  latestDigest: NotificationDigestVM;
  digestList: NotificationDigestVM[];
  recentAlerts: NotificationAlertVM[];
}

export type CapabilityLevel = "available" | "partial" | "planned";

export interface FeatureFlagVM {
  key: string;
  enabled: boolean;
  note: string;
}

export interface FrontendBoundaryVM {
  ownershipMode: "personal-first" | "team-ready";
  exportSupport: CapabilityLevel;
  archiveSupport: CapabilityLevel;
  currentScope: string[];
  futureReady: string[];
  notSupported: string[];
  featureFlags: FeatureFlagVM[];
  notes: string[];
  isPlaceholder: boolean;
}

export interface ExportedDecisionSummaryVM {
  exportId: string;
  generatedAt: string;
  format: "json" | "csv" | "md" | "unknown";
  scope: string;
  itemCount: number | null;
  includes: string[];
  previewLines: string[];
  downloadUrl: string | null;
  sourceLabel: string;
  isPlaceholder: boolean;
}

export interface ArchiveDecisionSnapshotVM {
  snapshotId: string;
  archivedAt: string;
  jobId: string;
  title: string;
  company: string;
  classLabel: JobClassLabel;
  sponsorshipStatus: SponsorshipStatus;
  bestResume: ResumeVariant | "unknown";
  score: number | null;
  reasonSummary: string;
  source: "archive-api" | "digest-derived" | "fallback";
}

export interface ExportArchiveCenterVM {
  latestExport: ExportedDecisionSummaryVM | null;
  exportSummaries: ExportedDecisionSummaryVM[];
  digestSnapshots: NotificationDigestVM[];
  archivedDecisions: ArchiveDecisionSnapshotVM[];
  feedbackSummary: FeedbackOutcomeSummaryVM;
  boundaries: FrontendBoundaryVM;
  latestVsArchiveHint: string;
  notes: string[];
  isPlaceholder: boolean;
}
