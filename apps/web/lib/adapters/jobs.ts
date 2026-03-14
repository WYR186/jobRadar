import type {
  DecisionPayloadApiContract,
  DecisionRedFlagContract,
  DecisionRouteScoreContract,
  JobDecisionAggregateApiContract,
  JobDecisionDetailAggregateApiContract,
  JobDetailContract,
  JobHistoryApiContract,
  JobListItemContract,
  ScoreBreakdownApiContract,
  ScoreResultApiContract,
  SponsorshipStatus
} from "@/lib/types/contracts";
import type {
  DecisionMetadataVM,
  EndpointStatus,
  FeedbackHistoryItemVM,
  JobClassLabel,
  JobDetailVM,
  JobListItemVM,
  NotificationReadinessVM,
  RemoteType,
  ResumeRecommendationVM,
  ResumeRouteOptionVM,
  ResumeVariant,
  ScoreBreakdownVM
} from "@/lib/types/view-models";
import { ADAPTER_PLACEHOLDER_COPY } from "@/lib/adapters/copy";
import {
  adaptFeedbackOutcomeSummaryFromHistory,
  adaptJobHistoryFromApi
} from "@/lib/adapters/insights";

const RESUME_VARIANTS: ResumeVariant[] = ["swe", "ml", "data", "systems"];

function normalizeResumeVariant(value: string | null | undefined): ResumeVariant | "unknown" {
  if (!value) {
    return "unknown";
  }
  return RESUME_VARIANTS.includes(value as ResumeVariant)
    ? (value as ResumeVariant)
    : "unknown";
}

function toPercent(value: number): number {
  return Math.round(value * 100);
}

function uniq(values: string[]): string[] {
  return Array.from(new Set(values.filter((value) => value.trim().length > 0)));
}

function formatDate(value: string | null | undefined): string | null {
  if (!value) {
    return null;
  }
  return new Date(value).toLocaleString();
}

function mapSponsorDecisionToStatus(
  decision: "yes" | "no" | "unclear" | undefined,
  fallback: SponsorshipStatus
): SponsorshipStatus {
  if (decision === "yes") {
    return "confirmed";
  }
  if (decision === "no") {
    return "denied";
  }
  if (decision === "unclear") {
    return "unknown";
  }
  return fallback;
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
  if (normalized === "low chance") {
    return "Low Chance";
  }
  return null;
}

function classifyFromScore(totalScore: number, sponsorshipStatus: SponsorshipStatus): JobClassLabel {
  if (sponsorshipStatus === "denied") {
    return "Low Chance";
  }

  if (totalScore >= 0.75 && sponsorshipStatus !== "unlikely") {
    return "Qualified";
  }

  if (totalScore >= 0.5) {
    return "Stretch";
  }

  return "Low Chance";
}

function classifyFallback(sponsorshipStatus: SponsorshipStatus): JobClassLabel {
  if (sponsorshipStatus === "denied" || sponsorshipStatus === "unlikely") {
    return "Low Chance";
  }
  return "Stretch";
}

function mapRemoteType(value: string | boolean | null | undefined): RemoteType {
  if (value === true || value === "remote") {
    return "remote";
  }
  if (value === "hybrid") {
    return "hybrid";
  }
  return "onsite";
}

function readRedFlagMessage(flag: string | DecisionRedFlagContract): string {
  if (typeof flag === "string") {
    return flag;
  }
  const severity = flag.severity ? `[${String(flag.severity).toUpperCase()}] ` : "";
  return `${severity}${flag.message}`.trim();
}

function adaptScoreBreakdown(breakdown: ScoreBreakdownApiContract | null | undefined): ScoreBreakdownVM | null {
  if (!breakdown) {
    return null;
  }
  return {
    sponsorship: toPercent(breakdown.sponsorship_score),
    skillMatch: toPercent(breakdown.skill_match_score),
    domainMatch: toPercent(breakdown.domain_match_score),
    levelMatch: toPercent(breakdown.level_match_score),
    recency: toPercent(breakdown.recency_score),
    sponsorshipReason: breakdown.sponsorship_reason ?? null,
    skillMatchReason: breakdown.skill_match_reason ?? null,
    recommendedResumeReason: breakdown.recommended_resume_reason ?? null
  };
}

function weakAreasFromBreakdown(breakdown: ScoreBreakdownVM | null): string[] {
  if (!breakdown) {
    return [];
  }

  const weakAreas: string[] = [];
  if (breakdown.sponsorship < 60) weakAreas.push("Sponsorship fit is below 60%");
  if (breakdown.skillMatch < 60) weakAreas.push("Skill match is below 60%");
  if (breakdown.domainMatch < 60) weakAreas.push("Domain match is below 60%");
  if (breakdown.levelMatch < 60) weakAreas.push("Level alignment is below 60%");
  return weakAreas;
}

function defaultTopReasons(sponsorshipStatus: SponsorshipStatus): string[] {
  if (sponsorshipStatus === "denied") {
    return ["Employer indicates sponsorship is denied."];
  }
  if (sponsorshipStatus === "unknown") {
    return ["Sponsorship policy is unclear and needs verification."];
  }
  return [ADAPTER_PLACEHOLDER_COPY.decisionTopReasonsPending];
}

function mergeTopReasons(args: {
  decision: DecisionPayloadApiContract | null;
  score: ScoreResultApiContract | null;
  intelligenceNotes: string[];
  sponsorshipStatus: SponsorshipStatus;
}): string[] {
  const reasons: string[] = [];

  const decisionReasons = args.decision?.top_reasons ?? args.decision?.explanations ?? [];
  reasons.push(...decisionReasons);

  if (args.score?.breakdown?.sponsorship_reason) {
    reasons.push(args.score.breakdown.sponsorship_reason);
  }
  if (args.score?.breakdown?.skill_match_reason) {
    reasons.push(args.score.breakdown.skill_match_reason);
  }
  if (args.score?.breakdown?.recommended_resume_reason) {
    reasons.push(args.score.breakdown.recommended_resume_reason);
  }

  reasons.push(...args.intelligenceNotes);

  const uniqueReasons = uniq(reasons);
  return uniqueReasons.length > 0 ? uniqueReasons : defaultTopReasons(args.sponsorshipStatus);
}

function buildDecisionMetadata(args: {
  decision: DecisionPayloadApiContract | null;
  score: ScoreResultApiContract | null;
  extractionStatus: string | null;
  source: DecisionMetadataVM["decisionSource"];
}): DecisionMetadataVM {
  return {
    decisionSource: args.source,
    scoringVersion: args.decision?.scoring_version ?? args.score?.scoring_version ?? null,
    priority: args.decision?.priority ?? args.score?.priority ?? null,
    worthApplying: args.decision?.worth_applying ?? args.score?.worth_applying ?? null,
    scoredAt: formatDate(args.score?.scored_at),
    extractionStatus: args.extractionStatus
  };
}

function buildNotificationReadiness(args: {
  totalScore: number | null;
  threshold: number | null;
  channels: string[];
  recentHistory?: string[];
  inLatestDigest?: boolean;
}): NotificationReadinessVM {
  const thresholdPercent = args.threshold === null ? 60 : Math.round(args.threshold * 100);

  const alertEligibility: NotificationReadinessVM["alertEligibility"] =
    args.totalScore === null
      ? "pending"
      : args.totalScore >= thresholdPercent
        ? "eligible"
        : "not_eligible";

  const digestInclusion: NotificationReadinessVM["digestInclusion"] =
    args.inLatestDigest === true
      ? "likely"
      : args.totalScore === null
        ? "pending"
        : args.totalScore >= 55
          ? "likely"
          : "unlikely";

  const modeImpact =
    args.channels.includes("email") && (args.channels.includes("console") || args.channels.includes("slack"))
      ? "Hybrid mode can trigger both immediate alerts and digest inclusion."
      : args.channels.includes("email")
        ? "Digest mode prioritizes batch inclusion over real-time alerts."
        : "Real-time channels prioritize immediate alert eligibility.";

  const recentHistory = args.recentHistory ?? [];
  const hasRealHistory = recentHistory.length > 0;

  return {
    alertEligibility,
    digestInclusion,
    recentHistory: hasRealHistory ? recentHistory : [ADAPTER_PLACEHOLDER_COPY.notificationHistoryPending],
    modeImpact,
    isPlaceholder: !hasRealHistory
  };
}

function resolveClassLabel(args: {
  decision: DecisionPayloadApiContract | null;
  score: ScoreResultApiContract | null;
  sponsorshipStatus: SponsorshipStatus;
}): { label: JobClassLabel; placeholder: boolean } {
  const fromDecision = classFromText(args.decision?.class_label);
  if (fromDecision) {
    return { label: fromDecision, placeholder: false };
  }

  const scoreValue = args.decision?.total_score ?? args.score?.total_score;
  if (typeof scoreValue === "number") {
    return {
      label: classifyFromScore(scoreValue, args.sponsorshipStatus),
      placeholder: false
    };
  }

  return {
    label: classifyFallback(args.sponsorshipStatus),
    placeholder: true
  };
}

function resolveBestResume(args: {
  decision: DecisionPayloadApiContract | null;
  score: ScoreResultApiContract | null;
}): { variant: ResumeVariant | "unknown"; resumeId: string | null; placeholder: boolean } {
  const decisionRouteScores = args.decision?.route_scores ?? [];

  const fromDecisionVariant = normalizeResumeVariant(args.decision?.best_resume_variant);
  if (fromDecisionVariant !== "unknown") {
    return {
      variant: fromDecisionVariant,
      resumeId: args.decision?.best_resume_id ?? null,
      placeholder: false
    };
  }

  const topRoute = [...decisionRouteScores]
    .sort((a, b) => b.score - a.score)
    .at(0);
  if (topRoute) {
    return {
      variant: normalizeResumeVariant(topRoute.resume_variant),
      resumeId: topRoute.resume_id,
      placeholder: false
    };
  }

  const fromScoreVariant = normalizeResumeVariant(args.score?.recommended_resume_variant);
  if (fromScoreVariant !== "unknown") {
    return {
      variant: fromScoreVariant,
      resumeId: args.score?.recommended_resume_id ?? null,
      placeholder: false
    };
  }

  return {
    variant: "unknown",
    resumeId: null,
    placeholder: true
  };
}

function adaptRouteScores(
  routeScores: DecisionRouteScoreContract[] | undefined,
  bestResumeId: string | null,
  bestResumeVariant: ResumeVariant | "unknown"
): ResumeRouteOptionVM[] {
  const normalized = (routeScores ?? [])
    .slice()
    .sort((a, b) => b.score - a.score)
    .map((route) => {
      const variant = normalizeResumeVariant(route.resume_variant);
      return {
        resumeId: route.resume_id,
        variant,
        score: toPercent(route.score),
        active: route.active,
        isRecommended:
          (bestResumeId !== null && route.resume_id === bestResumeId) ||
          (bestResumeId === null && bestResumeVariant !== "unknown" && variant === bestResumeVariant)
      };
    });

  return normalized;
}

function buildResumeRecommendation(args: {
  decision: DecisionPayloadApiContract | null;
  score: ScoreResultApiContract | null;
  bestResumeVariant: ResumeVariant | "unknown";
  bestResumeId: string | null;
  topReasons: string[];
  availableResumeVariants: Array<ResumeVariant | "unknown">;
}): ResumeRecommendationVM {
  const routeScores = adaptRouteScores(args.decision?.route_scores, args.bestResumeId, args.bestResumeVariant);

  const alternativesFromRoutes = routeScores.filter((route) => !route.isRecommended);
  const alternativesFromVariants = args.availableResumeVariants
    .filter((variant) => variant !== "unknown" && variant !== args.bestResumeVariant)
    .map((variant) => ({
      resumeId: null,
      variant,
      score: null,
      active: true,
      isRecommended: false
    }));

  const alternatives = alternativesFromRoutes.length > 0 ? alternativesFromRoutes : alternativesFromVariants;

  const whyThisResume =
    args.score?.breakdown?.recommended_resume_reason ??
    args.topReasons[0] ??
    ADAPTER_PLACEHOLDER_COPY.resumeRoutingWhyPending;

  const routeScoreSummary =
    routeScores.length > 0
      ? `Route candidates available (${routeScores.length}). Highest route score: ${routeScores[0].score ?? "N/A"}%.`
      : ADAPTER_PLACEHOLDER_COPY.resumeRouteSummaryPending;

  return {
    recommendedVariant: args.bestResumeVariant,
    recommendedResumeId: args.bestResumeId,
    whyThisResume,
    alternatives,
    routeScoreSummary,
    isPlaceholder: args.bestResumeVariant === "unknown"
  };
}

function adaptMockToListItem(contract: JobListItemContract): JobListItemVM {
  const breakdown = adaptScoreBreakdown(contract.score.breakdown);
  const classLabel = resolveClassLabel({
    decision: {
      class_label: classifyFromScore(contract.score.total_score, contract.job.sponsorship_status),
      total_score: contract.score.total_score,
      best_resume_variant: contract.score.recommended_resume_variant ?? null,
      explanations: [
        contract.score.breakdown.sponsorship_reason ?? "",
        contract.score.breakdown.skill_match_reason ?? ""
      ],
      red_flags: contract.red_flags,
      worth_applying: contract.score.worth_applying,
      priority: contract.score.priority
    },
    score: contract.score,
    sponsorshipStatus: contract.job.sponsorship_status
  });

  const bestResume = resolveBestResume({
    decision: {
      best_resume_variant: contract.score.recommended_resume_variant,
      best_resume_id: contract.score.recommended_resume_id,
      route_scores: []
    },
    score: contract.score
  });

  const topReasons = mergeTopReasons({
    decision: {
      explanations: [
        contract.score.breakdown.sponsorship_reason ?? "",
        contract.score.breakdown.skill_match_reason ?? ""
      ]
    },
    score: contract.score,
    intelligenceNotes: [],
    sponsorshipStatus: contract.job.sponsorship_status
  });

  return {
    id: contract.job.id,
    title: contract.job.title,
    company: contract.job.company,
    location: contract.job.location ?? "Location TBD",
    roleBucket: contract.role_bucket,
    remoteType: contract.remote_type,
    sponsorshipStatus: contract.job.sponsorship_status,
    classLabel: classLabel.label,
    classLabelIsPlaceholder: false,
    bestResume: bestResume.variant,
    bestResumeIsPlaceholder: bestResume.placeholder,
    overallScore: toPercent(contract.score.total_score),
    overallScoreIsPlaceholder: false,
    topReasons: topReasons.slice(0, 3),
    redFlagsSummary: uniq(contract.red_flags),
    weakAreas: weakAreasFromBreakdown(breakdown),
    applyLink: contract.job.source_url,
    decisionMetadata: {
      decisionSource: "mock",
      scoringVersion: contract.score.scoring_version,
      priority: contract.score.priority,
      worthApplying: contract.score.worth_applying,
      scoredAt: formatDate(contract.score.scored_at),
      extractionStatus: "complete"
    },
    notificationReadiness: buildNotificationReadiness({
      totalScore: toPercent(contract.score.total_score),
      threshold: 0.6,
      channels: ["console", "email"]
    })
  };
}

export function adaptJobsListFromMock(contracts: JobListItemContract[]): JobListItemVM[] {
  return contracts.map(adaptMockToListItem);
}

export function adaptJobsDecisionListFromApi(
  aggregates: JobDecisionAggregateApiContract[],
  args?: {
    notifyAboveScore?: number;
    notificationChannels?: string[];
    alertHistoryByJobId?: Record<string, string[]>;
    digestJobIds?: Set<string>;
  }
): JobListItemVM[] {
  const notifyThreshold = args?.notifyAboveScore ?? null;
  const channels = args?.notificationChannels ?? ["console"];

  return aggregates.map((aggregate) => {
    const sponsorshipStatus = mapSponsorDecisionToStatus(
      aggregate.intelligence?.sponsor?.decision,
      aggregate.job.sponsorship_status
    );

    const scoreBreakdown = adaptScoreBreakdown(
      aggregate.score?.breakdown ?? aggregate.decision?.score_breakdown ?? aggregate.decision?.breakdown
    );

    const decisionSource: DecisionMetadataVM["decisionSource"] =
      aggregate.decision !== null
        ? "decision-api"
        : aggregate.score !== null
          ? "score-api"
          : "intelligence-fallback";

    const classLabel = resolveClassLabel({
      decision: aggregate.decision,
      score: aggregate.score,
      sponsorshipStatus
    });

    const bestResume = resolveBestResume({
      decision: aggregate.decision,
      score: aggregate.score
    });

    const topReasons = mergeTopReasons({
      decision: aggregate.decision,
      score: aggregate.score,
      intelligenceNotes: [
        aggregate.intelligence?.sponsor?.notes ?? "",
        ...(aggregate.intelligence?.realism_notes ?? []).slice(0, 1)
      ],
      sponsorshipStatus
    });

    const redFlags = uniq([
      ...(aggregate.intelligence?.red_flags ?? []).map(readRedFlagMessage),
      ...(aggregate.decision?.red_flags ?? []).map(readRedFlagMessage)
    ]);

    const scoreValue = aggregate.decision?.total_score ?? aggregate.score?.total_score;

    return {
      id: aggregate.job.id,
      title: aggregate.job.title,
      company: aggregate.job.company,
      location: aggregate.job.location ?? "Location TBD",
      roleBucket: aggregate.intelligence?.job_family ?? aggregate.job.job_type,
      remoteType: mapRemoteType(aggregate.intelligence?.remote_type ?? aggregate.job.remote),
      sponsorshipStatus,
      classLabel: classLabel.label,
      classLabelIsPlaceholder: classLabel.placeholder,
      bestResume: bestResume.variant,
      bestResumeIsPlaceholder: bestResume.placeholder,
      overallScore: typeof scoreValue === "number" ? toPercent(scoreValue) : null,
      overallScoreIsPlaceholder: typeof scoreValue !== "number",
      topReasons: topReasons.slice(0, 3),
      redFlagsSummary: redFlags,
      weakAreas: uniq([
        ...(aggregate.decision?.weak_areas ?? []),
        ...weakAreasFromBreakdown(scoreBreakdown)
      ]),
      applyLink: aggregate.job.apply_url,
      decisionMetadata: buildDecisionMetadata({
        decision: aggregate.decision,
        score: aggregate.score,
        extractionStatus: aggregate.intelligence?.extraction_status ?? null,
        source: decisionSource
      }),
      notificationReadiness: buildNotificationReadiness({
        totalScore: typeof scoreValue === "number" ? toPercent(scoreValue) : null,
        threshold: notifyThreshold,
        channels,
        recentHistory: args?.alertHistoryByJobId?.[aggregate.job.id] ?? [],
        inLatestDigest: args?.digestJobIds?.has(aggregate.job.id) ?? false
      })
    };
  });
}

export function adaptJobDetailFromMock(contract: JobDetailContract): JobDetailVM {
  const scoreBreakdown = adaptScoreBreakdown(contract.score.breakdown);
  const sponsorshipStatus = contract.job.sponsorship_status;
  const classLabel = resolveClassLabel({
    decision: {
      class_label: classifyFromScore(contract.score.total_score, sponsorshipStatus),
      total_score: contract.score.total_score
    },
    score: contract.score,
    sponsorshipStatus
  });
  const bestResume = resolveBestResume({ decision: null, score: contract.score });
  const topReasons = mergeTopReasons({
    decision: {
      explanations: [
        contract.score.breakdown.sponsorship_reason ?? "",
        contract.score.breakdown.skill_match_reason ?? ""
      ]
    },
    score: contract.score,
    intelligenceNotes: contract.raw_notes,
    sponsorshipStatus
  });

  const recommendation = buildResumeRecommendation({
    decision: null,
    score: contract.score,
    bestResumeVariant: bestResume.variant,
    bestResumeId: bestResume.resumeId,
    topReasons,
    availableResumeVariants: []
  });

  return {
    id: contract.job.id,
    title: contract.job.title,
    company: contract.job.company,
    location: contract.job.location ?? "Location TBD",
    roleBucket: contract.extraction.job_type,
    remoteType: mapRemoteType(contract.job.remote),
    sponsorshipStatus,
    sponsorConfidence: contract.extraction.sponsorship_confidence,
    classLabel: classLabel.label,
    classLabelIsPlaceholder: false,
    overallScore: toPercent(contract.score.total_score),
    overallScoreIsPlaceholder: false,
    summary: contract.jd_summary,
    summarySource: "extraction",
    sponsorEvidenceSpans: contract.sponsor_evidence,
    sponsorEvidenceIsPlaceholder: false,
    topReasons: topReasons.slice(0, 5),
    weakAreas: weakAreasFromBreakdown(scoreBreakdown),
    missingAreas: [],
    redFlags: uniq(contract.red_flags),
    realismNotes: uniq(contract.raw_notes),
    requiredSkills: contract.extraction.required_skills,
    preferredSkills: contract.extraction.preferred_skills,
    skillsArePlaceholder: false,
    techStack: contract.extraction.tech_stack,
    domains: contract.extraction.domains,
    extractionMetadata: {
      hasExtraction: true,
      hasRawText: contract.job.raw_description !== null,
      extractionMethod: contract.extraction.extraction_method,
      extractorVersion: contract.extraction.extractor_version,
      pipelineVersion: null,
      evidenceCount: contract.sponsor_evidence.length,
      lastProcessedAt: formatDate(contract.extraction.extracted_at)
    },
    decisionMetadata: {
      decisionSource: "mock",
      scoringVersion: contract.score.scoring_version,
      priority: contract.score.priority,
      worthApplying: contract.score.worth_applying,
      scoredAt: formatDate(contract.score.scored_at),
      extractionStatus: "complete"
    },
    scoreBreakdown,
    scoreBreakdownPlaceholder: null,
    resumeRecommendation: recommendation,
    notificationReadiness: buildNotificationReadiness({
      totalScore: toPercent(contract.score.total_score),
      threshold: 0.6,
      channels: ["console", "email"]
    }),
    feedbackContext: {
      endpointStatus: "unknown",
      history: [],
      historyIsPlaceholder: true
    },
    feedbackSummary: adaptFeedbackOutcomeSummaryFromHistory([]),
    historyView: adaptJobHistoryFromApi(null, {
      latestLabel: classLabel.label,
      latestBestResume: bestResume.variant,
      latestScore: toPercent(contract.score.total_score),
      latestExtractionAt: contract.extraction.extracted_at,
      latestScoringAt: contract.score.scored_at,
      latestDecisionAt: contract.score.scored_at,
      feedbackHistory: []
    }),
    applyLink: contract.job.source_url,
    rawNotes: contract.raw_notes
  };
}

export function adaptJobDecisionDetailFromApi(
  aggregate: JobDecisionDetailAggregateApiContract,
  args?: {
    feedbackHistory?: FeedbackHistoryItemVM[];
    feedbackEndpointStatus?: EndpointStatus;
    alertHistory?: string[];
    inLatestDigest?: boolean;
    jobHistory?: JobHistoryApiContract | null;
  }
): JobDetailVM {
  const sponsorshipStatus = mapSponsorDecisionToStatus(
    aggregate.intelligence?.sponsor?.decision,
    aggregate.job.sponsorship_status
  );

  const scoreBreakdown = adaptScoreBreakdown(
    aggregate.score?.breakdown ?? aggregate.decision?.score_breakdown ?? aggregate.decision?.breakdown
  );

  const classLabel = resolveClassLabel({
    decision: aggregate.decision,
    score: aggregate.score,
    sponsorshipStatus
  });

  const bestResume = resolveBestResume({
    decision: aggregate.decision,
    score: aggregate.score
  });

  const topReasons = mergeTopReasons({
    decision: aggregate.decision,
    score: aggregate.score,
    intelligenceNotes: [
      aggregate.intelligence?.sponsor?.notes ?? "",
      ...(aggregate.intelligence?.realism_notes ?? []).slice(0, 2)
    ],
    sponsorshipStatus
  });

  const redFlags = uniq([
    ...(aggregate.intelligence?.red_flags ?? []).map(readRedFlagMessage),
    ...(aggregate.extraction?.red_flags ?? []).map(readRedFlagMessage),
    ...(aggregate.decision?.red_flags ?? []).map(readRedFlagMessage)
  ]);

  const sponsorEvidenceFromExtraction = (aggregate.extraction?.evidence_spans ?? []).map(
    (evidence) => `[${evidence.section}] ${evidence.text}`
  );
  const sponsorEvidenceFromSignals = [
    ...(aggregate.intelligence?.sponsor?.deny_signals ?? []),
    ...(aggregate.intelligence?.sponsor?.confirm_signals ?? []),
    ...(aggregate.intelligence?.sponsor?.clearance_signals ?? [])
  ];
  if (aggregate.intelligence?.sponsor?.notes) {
    sponsorEvidenceFromSignals.unshift(aggregate.intelligence.sponsor.notes);
  }

  const sponsorEvidence =
    sponsorEvidenceFromExtraction.length > 0
      ? sponsorEvidenceFromExtraction
      : uniq(sponsorEvidenceFromSignals);

  const scoreValue = aggregate.decision?.total_score ?? aggregate.score?.total_score;
  const overallScore = typeof scoreValue === "number" ? toPercent(scoreValue) : null;

  const decisionSource: DecisionMetadataVM["decisionSource"] =
    aggregate.decision !== null
      ? "decision-api"
      : aggregate.score !== null
        ? "score-api"
        : "intelligence-fallback";

  const recommendation = buildResumeRecommendation({
    decision: aggregate.decision,
    score: aggregate.score,
    bestResumeVariant: bestResume.variant,
    bestResumeId: bestResume.resumeId,
    topReasons,
    availableResumeVariants: aggregate.resumes.map((resume) => normalizeResumeVariant(resume.variant))
  });

  const summaryFromExtraction = aggregate.extraction?.summary;
  const summaryFromFallback =
    aggregate.intelligence?.sponsor?.notes ??
    aggregate.job.sponsorship_notes ??
    ADAPTER_PLACEHOLDER_COPY.decisionSummaryPending;

  const threshold = aggregate.preferences?.notify_above_score ?? null;
  const channels = aggregate.preferences?.notification_channels ?? ["console"];

  return {
    id: aggregate.job.id,
    title: aggregate.job.title,
    company: aggregate.job.company,
    location: aggregate.job.location ?? "Location TBD",
    roleBucket: aggregate.intelligence?.job_family ?? aggregate.job.job_type,
    remoteType: mapRemoteType(aggregate.intelligence?.remote_type ?? aggregate.job.remote),
    sponsorshipStatus,
    sponsorConfidence: aggregate.intelligence?.sponsor?.confidence ?? null,
    classLabel: classLabel.label,
    classLabelIsPlaceholder: classLabel.placeholder,
    overallScore,
    overallScoreIsPlaceholder: overallScore === null,
    summary: summaryFromExtraction ?? summaryFromFallback,
    summarySource: summaryFromExtraction ? "extraction" : aggregate.decision ? "decision" : "fallback",
    sponsorEvidenceSpans: sponsorEvidence.length > 0
      ? sponsorEvidence.slice(0, 10)
      : [ADAPTER_PLACEHOLDER_COPY.sponsorEvidencePending],
    sponsorEvidenceIsPlaceholder: sponsorEvidenceFromExtraction.length === 0,
    topReasons: topReasons.slice(0, 6),
    weakAreas: uniq([
      ...(aggregate.decision?.weak_areas ?? []),
      ...weakAreasFromBreakdown(scoreBreakdown)
    ]),
    missingAreas: uniq(aggregate.decision?.missing_areas ?? []),
    redFlags,
    realismNotes: uniq(aggregate.intelligence?.realism_notes ?? aggregate.extraction?.realism_notes ?? []),
    requiredSkills: aggregate.intelligence?.required_skills ?? aggregate.extraction?.required_skills ?? [],
    preferredSkills: aggregate.intelligence?.preferred_skills ?? aggregate.extraction?.preferred_skills ?? [],
    skillsArePlaceholder:
      (aggregate.intelligence?.required_skills ?? []).length === 0 &&
      (aggregate.extraction?.required_skills ?? []).length === 0,
    techStack: aggregate.job.tech_stack,
    domains: aggregate.job.domains,
    extractionMetadata: {
      hasExtraction: aggregate.job.has_extraction || aggregate.extraction !== null,
      hasRawText: aggregate.job.has_raw_text,
      extractionMethod: aggregate.extraction?.extraction_method ?? aggregate.intelligence?.extraction_method ?? null,
      extractorVersion:
        aggregate.extraction?.extractor_version ?? aggregate.intelligence?.extractor_version ?? null,
      pipelineVersion:
        aggregate.extraction?.pipeline_version ?? aggregate.intelligence?.pipeline_version ?? null,
      evidenceCount:
        aggregate.extraction?.evidence_spans.length ?? aggregate.intelligence?.evidence_count ?? null,
      lastProcessedAt:
        formatDate(aggregate.extraction?.extracted_at) ??
        formatDate(aggregate.intelligence?.extracted_at) ??
        formatDate(aggregate.job.updated_at)
    },
    decisionMetadata: buildDecisionMetadata({
      decision: aggregate.decision,
      score: aggregate.score,
      extractionStatus: aggregate.intelligence?.extraction_status ?? null,
      source: decisionSource
    }),
    scoreBreakdown,
    scoreBreakdownPlaceholder:
      scoreBreakdown === null
        ? ADAPTER_PLACEHOLDER_COPY.scoreBreakdownPending
        : null,
    resumeRecommendation: recommendation,
    notificationReadiness: buildNotificationReadiness({
      totalScore: overallScore,
      threshold,
      channels,
      recentHistory: args?.alertHistory ?? [],
      inLatestDigest: args?.inLatestDigest ?? false
    }),
    feedbackContext: {
      endpointStatus: args?.feedbackEndpointStatus ?? "unknown",
      history: args?.feedbackHistory ?? [],
      historyIsPlaceholder: (args?.feedbackHistory ?? []).length === 0
    },
    feedbackSummary: adaptFeedbackOutcomeSummaryFromHistory(args?.feedbackHistory ?? []),
    historyView: adaptJobHistoryFromApi(args?.jobHistory, {
      latestLabel: classLabel.label,
      latestBestResume: bestResume.variant,
      latestScore: overallScore,
      latestExtractionAt:
        aggregate.extraction?.extracted_at ??
        aggregate.intelligence?.extracted_at ??
        aggregate.job.updated_at,
      latestScoringAt: aggregate.score?.scored_at ?? null,
      latestDecisionAt: aggregate.score?.scored_at ?? aggregate.job.updated_at,
      feedbackHistory: args?.feedbackHistory ?? []
    }),
    applyLink: aggregate.job.apply_url ?? aggregate.job.source_url,
    rawNotes: uniq([
      `Source: ${aggregate.job.source}`,
      `Job type: ${aggregate.job.job_type}`,
      `Level: ${aggregate.job.level}`,
      `Decision source: ${decisionSource}`,
      ...(aggregate.intelligence?._placeholders
        ? Object.entries(aggregate.intelligence._placeholders).map(([key, value]) => `${key}: ${value}`)
        : [])
    ])
  };
}
