export type SponsorshipStatus = "confirmed" | "likely" | "unknown" | "unlikely" | "denied";
export type JobType = "intern" | "new_grad" | "full_time" | "unknown";
export type JobLevel = "intern" | "entry" | "mid" | "senior" | "unknown";

// ------------------------------------------------------------------
// Current backend API contracts (apps/api routers)
// ------------------------------------------------------------------

export interface JobsListApiItemContract {
  id: string;
  title: string;
  company: string;
  location: string | null;
  remote: boolean | null;
  job_type: JobType;
  level: JobLevel;
  sponsorship_status: SponsorshipStatus;
  source: string;
  apply_url: string | null;
  posted_at: string | null;
  created_at: string;
}

export interface JobsListApiResponseContract {
  total: number;
  limit: number;
  offset: number;
  items: JobsListApiItemContract[];
}

export interface JobDetailApiContract extends JobsListApiItemContract {
  source_url: string | null;
  source_job_id: string | null;
  tech_stack: string[];
  domains: string[];
  sponsorship_notes: string | null;
  us_work_auth_required: boolean | null;
  ingestion_method: string | null;
  content_hash: string | null;
  expires_at: string | null;
  updated_at: string | null;
  has_raw_text: boolean;
  has_extraction: boolean;
}

export interface ResumeApiItemContract {
  id: string;
  variant: "swe" | "ml" | "data" | "systems";
  filename: string;
  file_size: number | null;
  mime_type: string | null;
  is_active: boolean;
  created_at: string;
}

export interface ResumesListApiResponseContract {
  items: ResumeApiItemContract[];
}

export interface UserPreferencesContract {
  schema_version: string;
  user_id: string;
  require_sponsorship: boolean;
  visa_status: "F1-OPT" | "H1B" | "GC" | "USC";
  target_job_types: string[];
  target_domains: string[];
  target_locations: string[];
  remote_ok: boolean;
  min_score_threshold: number;
  blocked_companies: string[];
  blocked_keywords: string[];
  notification_channels: string[];
  notify_above_score: number;
  updated_at: string;
  _placeholders?: Record<string, string>;
}

export interface PreferencesUpdateInput {
  require_sponsorship?: boolean;
  visa_status?: "F1-OPT" | "H1B" | "GC" | "USC";
  target_job_types?: string[];
  target_domains?: string[];
  target_locations?: string[];
  remote_ok?: boolean;
  min_score_threshold?: number;
  notify_above_score?: number;
  blocked_companies?: string[];
  blocked_keywords?: string[];
  notification_channels?: string[];
}

// ------------------------------------------------------------------
// Decision / score related API contracts (current + forward compatible)
// ------------------------------------------------------------------

export interface SponsorDecisionContract {
  decision: "yes" | "no" | "unclear";
  confidence: number;
  notes: string | null;
  deny_signals: string[];
  confirm_signals: string[];
  clearance_signals: string[];
}

export interface EvidenceSpanApiContract {
  text: string;
  section: string;
  signal_type: string;
  confidence: number;
  start_char: number | null;
  end_char: number | null;
}

export interface JobIntelligenceApiContract {
  job_id: string;
  title: string;
  company: string;
  location: string | null;
  apply_url: string | null;
  source_url: string | null;
  sponsor: SponsorDecisionContract | null;
  red_flags: Array<string | DecisionRedFlagContract>;
  realism_notes: string[];
  extraction_status: "pending" | "complete" | string;
  job_family?: string | null;
  level?: string | null;
  job_type?: string | null;
  remote_type?: string | null;
  required_skills?: string[];
  preferred_skills?: string[];
  tech_stack?: string[];
  domains?: string[];
  min_experience_years?: number | null;
  evidence_count?: number;
  extraction_method?: string;
  extractor_version?: string;
  pipeline_version?: string;
  extracted_at?: string | null;
  score?: ScoreResultApiContract | null;
  worth_applying?: boolean | null;
  recommended_resume?: string | null;
  _placeholders?: Record<string, string>;
}

export interface JobExtractionApiContract {
  job_id: string;
  schema_version: string;
  extractor_version: string;
  pipeline_version: string;
  extraction_method: string;
  extracted_at: string;
  sponsor: SponsorDecisionContract;
  sponsorship_status: SponsorshipStatus;
  sponsorship_confidence: number;
  red_flags: Array<string | DecisionRedFlagContract>;
  required_skills: string[];
  preferred_skills: string[];
  tech_stack: string[];
  domains: string[];
  min_experience_years: number | null;
  evidence_spans: EvidenceSpanApiContract[];
  realism_notes: string[];
  summary: string | null;
  _placeholders?: Record<string, string>;
}

export interface ScoreBreakdownApiContract {
  sponsorship_score: number;
  skill_match_score: number;
  domain_match_score: number;
  level_match_score: number;
  recency_score: number;
  sponsorship_reason?: string | null;
  skill_match_reason?: string | null;
  recommended_resume_reason?: string | null;
}

export interface ScoreResultApiContract {
  schema_version?: string;
  scoring_version?: string;
  job_id?: string;
  resume_id?: string | null;
  total_score: number;
  breakdown: ScoreBreakdownApiContract;
  recommended_resume_id?: string | null;
  recommended_resume_variant?: string | null;
  worth_applying?: boolean;
  priority?: "high" | "normal" | "low" | string;
  scored_at?: string;
}

export interface DecisionRouteScoreContract {
  resume_id: string | null;
  resume_variant: string;
  score: number;
  active: boolean;
}

export interface DecisionRedFlagContract {
  code?: string;
  severity?: "low" | "medium" | "high" | string;
  message: string;
}

export interface DecisionPayloadApiContract {
  schema_version?: string;
  scoring_version?: string;
  class_label?: string;
  total_score?: number;
  best_resume_id?: string | null;
  best_resume_variant?: string | null;
  explanations?: string[];
  top_reasons?: string[];
  weak_areas?: string[];
  missing_areas?: string[];
  route_scores?: DecisionRouteScoreContract[];
  red_flags?: Array<string | DecisionRedFlagContract>;
  worth_applying?: boolean;
  priority?: "high" | "normal" | "low" | string;
  score_breakdown?: ScoreBreakdownApiContract;
  breakdown?: ScoreBreakdownApiContract;
  decision_metadata?: Record<string, unknown>;
}

export interface ScoreOrDecisionEnvelopeApiContract {
  score?: ScoreResultApiContract;
  decision?: DecisionPayloadApiContract;
  data?: ScoreResultApiContract | DecisionPayloadApiContract;
}

export interface JobDecisionAggregateApiContract {
  job: JobsListApiItemContract;
  intelligence: JobIntelligenceApiContract | null;
  score: ScoreResultApiContract | null;
  decision: DecisionPayloadApiContract | null;
}

export interface JobDecisionDetailAggregateApiContract {
  job: JobDetailApiContract;
  intelligence: JobIntelligenceApiContract | null;
  extraction: JobExtractionApiContract | null;
  score: ScoreResultApiContract | null;
  decision: DecisionPayloadApiContract | null;
  resumes: ResumeApiItemContract[];
  preferences: UserPreferencesContract | null;
}

// ------------------------------------------------------------------
// Existing mock aggregate contracts (future scoring/enrichment shape)
// ------------------------------------------------------------------

export interface CanonicalJobContract {
  schema_version: string;
  id: string;
  source: string;
  source_url: string | null;
  source_job_id: string | null;
  title: string;
  company: string;
  location: string | null;
  remote: boolean | null;
  job_type: JobType;
  level: JobLevel;
  sponsorship_status: SponsorshipStatus;
  sponsorship_notes: string | null;
  us_work_auth_required: boolean | null;
  raw_description: string | null;
  normalized_description: string | null;
  tech_stack: string[];
  domains: string[];
  teams: string[];
  posted_at: string | null;
  expires_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ExtractionResultContract {
  schema_version: string;
  extractor_version: string;
  job_id: string;
  sponsorship_status: SponsorshipStatus;
  sponsorship_confidence: number;
  sponsorship_notes: string | null;
  tech_stack: string[];
  domains: string[];
  level: JobLevel;
  job_type: JobType;
  required_skills: string[];
  preferred_skills: string[];
  min_experience_years: number | null;
  extraction_method: "rule_based" | "llm" | "hybrid";
  extracted_at: string;
  raw_signals: Record<string, unknown>;
}

export interface ScoreBreakdownContract {
  sponsorship_score: number;
  skill_match_score: number;
  domain_match_score: number;
  level_match_score: number;
  recency_score: number;
  sponsorship_reason: string | null;
  skill_match_reason: string | null;
  recommended_resume_reason: string | null;
}

export interface ScoreResultContract {
  schema_version: string;
  scoring_version: string;
  job_id: string;
  resume_id: string | null;
  total_score: number;
  breakdown: ScoreBreakdownContract;
  recommended_resume_id: string | null;
  recommended_resume_variant: string | null;
  worth_applying: boolean;
  priority: "high" | "normal" | "low";
  scored_at: string;
}

export interface JobListItemContract {
  job: CanonicalJobContract;
  score: ScoreResultContract;
  role_bucket: string;
  remote_type: "remote" | "hybrid" | "onsite";
  red_flags: string[];
  sponsor_evidence: string[];
}

export interface JobDetailContract {
  job: CanonicalJobContract;
  extraction: ExtractionResultContract;
  score: ScoreResultContract;
  jd_summary: string;
  red_flags: string[];
  sponsor_evidence: string[];
  raw_notes: string[];
}

export interface ResumeContract {
  id: string;
  variant: "swe" | "ml" | "data" | "systems";
  is_active: boolean;
  file_name: string;
  last_uploaded_at: string;
  skill_tags: string[];
  target_roles: string[];
  years_experience: number | null;
}

// ------------------------------------------------------------------
// Notification contracts (currently mock-first on frontend)
// ------------------------------------------------------------------

export interface NotificationPayloadContract {
  schema_version: string;
  notification_id: string;
  channel: "console" | "slack" | "email";
  job_id: string;
  title: string;
  company: string;
  location: string | null;
  job_url: string | null;
  sponsorship_status: SponsorshipStatus;
  total_score: number;
  recommended_resume: string | null;
  key_reasons: string[];
  classification?: string | null;
  sponsor_verdict?: string | null;
  red_flags?: string[];
  caution_notes?: string[];
  sent_at: string | null;
  created_at: string;
}

export interface NotificationListApiResponseContract {
  items: NotificationPayloadContract[];
  total?: number;
}

export interface NotificationDigestContract {
  digest_id: string;
  generated_at: string;
  items: Array<{
    job_id: string;
    title: string;
    company: string;
    total_score: number;
    reason: string;
    classification?: string | null;
    sponsorship_status?: SponsorshipStatus | null;
    best_resume?: string | null;
    top_reasons?: string[];
    red_flags?: string[];
  }>;
}

export interface NotificationDigestListApiResponseContract {
  items: NotificationDigestContract[];
}

export type FeedbackActionContract =
  | "applied"
  | "skipped"
  | "bookmarked"
  | "oa_received"
  | "phone_screen"
  | "interview"
  | "final_round"
  | "rejected"
  | "offer"
  | "withdrawn";

export interface FeedbackEventApiContract {
  event_id?: string;
  id?: string;
  schema_version?: string;
  job_id: string;
  user_id?: string;
  action?: string;
  event_type?: string;
  resume_used?: string | null;
  notes?: string | null;
  created_at?: string;
  metadata?: Record<string, unknown>;
}

export interface FeedbackListApiResponseContract {
  items: FeedbackEventApiContract[];
}

export interface FeedbackCreateInput {
  job_id: string;
  action: FeedbackActionContract;
  user_id?: string;
  resume_used?: string | null;
  notes?: string;
}

// ------------------------------------------------------------------
// Insights / history read models (frontend integration assumptions)
// ------------------------------------------------------------------

export interface ActivityEventApiContract {
  id?: string;
  event_id?: string;
  at?: string;
  created_at?: string;
  timestamp?: string;
  type?: string;
  event_type?: string;
  title?: string;
  summary?: string;
  note?: string;
  job_id?: string | null;
  metadata?: Record<string, unknown>;
}

export interface FeedbackOutcomeSummaryApiContract {
  window?: string | null;
  totals?: Record<string, number | null> | null;
  recent?: FeedbackEventApiContract[] | null;
}

export interface ClassDistributionApiContract {
  qualified?: number | null;
  stretch?: number | null;
  low_chance?: number | null;
  unknown?: number | null;
}

export interface MaterialChangesApiContract {
  label_changed?: number | null;
  best_resume_changed?: number | null;
  sponsor_status_changed?: number | null;
}

export interface FunnelSummaryApiContract {
  tracked?: number | null;
  decision_ready?: number | null;
  applied?: number | null;
  interview?: number | null;
  offer?: number | null;
}

export interface InsightsOverviewApiContract {
  generated_at?: string | null;
  recent_imports?: number | null;
  recent_extractions?: number | null;
  recent_scorings?: number | null;
  recent_alerts_count?: number | null;
  recent_digest_count?: number | null;
  sponsor_sensitive_count?: number | null;
  class_distribution?: ClassDistributionApiContract | null;
  material_changes?: MaterialChangesApiContract | null;
  funnel?: FunnelSummaryApiContract | null;
  feedback_summary?: FeedbackOutcomeSummaryApiContract | null;
  activity?: ActivityEventApiContract[] | null;
  notes?: string[] | null;
}

export interface HistoryComparisonApiContract<TValue = string | number> {
  latest?: TValue | null;
  previous?: TValue | null;
  changed?: boolean | null;
  changed_at?: string | null;
}

export interface JobHistoryApiContract {
  job_id?: string;
  generated_at?: string | null;
  label?: HistoryComparisonApiContract<string> | null;
  best_resume?: HistoryComparisonApiContract<string> | null;
  overall_score?: HistoryComparisonApiContract<number> | null;
  important_status_changes?: string[] | null;
  latest_extraction_at?: string | null;
  latest_scoring_at?: string | null;
  latest_decision_at?: string | null;
  timeline?: ActivityEventApiContract[] | null;
  feedback_timeline?: FeedbackEventApiContract[] | null;
}

// ------------------------------------------------------------------
// Export / archive / readiness contracts (frontend integration assumptions)
// ------------------------------------------------------------------

export interface ExportDecisionSummaryApiContract {
  export_id?: string;
  id?: string;
  generated_at?: string | null;
  created_at?: string | null;
  format?: string | null;
  scope?: string | null;
  item_count?: number | null;
  includes?: string[] | null;
  preview_lines?: string[] | null;
  download_url?: string | null;
  source_label?: string | null;
  status?: string | null;
}

export interface ArchiveDecisionSnapshotApiContract {
  snapshot_id?: string;
  id?: string;
  archived_at?: string | null;
  job_id?: string;
  title?: string | null;
  company?: string | null;
  class_label?: string | null;
  classification?: string | null;
  sponsorship_status?: SponsorshipStatus | null;
  best_resume?: string | null;
  total_score?: number | null;
  reason_summary?: string | null;
  source?: string | null;
}

export interface FrontendBoundaryApiContract {
  ownership_mode?: string | null;
  export_support?: "available" | "partial" | "planned" | string | null;
  archive_support?: "available" | "partial" | "planned" | string | null;
  current_scope?: string[] | null;
  future_ready?: string[] | null;
  not_supported?: string[] | null;
  feature_flags?: Record<string, boolean> | null;
  notes?: string[] | null;
}

export interface ExportArchiveCenterApiContract {
  exports?: ExportDecisionSummaryApiContract[] | null;
  latest_export?: ExportDecisionSummaryApiContract | null;
  archived_decisions?: ArchiveDecisionSnapshotApiContract[] | null;
  digest_snapshots?: NotificationDigestContract[] | null;
  feedback_summary?: FeedbackOutcomeSummaryApiContract | null;
  boundaries?: FrontendBoundaryApiContract | null;
  notes?: string[] | null;
}
