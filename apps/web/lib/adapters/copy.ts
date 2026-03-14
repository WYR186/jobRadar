export const ADAPTER_PLACEHOLDER_COPY = {
  decisionTopReasonsPending: "Decision explanations are not fully available yet.",
  notificationHistoryPending: "Notification history is not available for this job yet.",
  resumeRoutingWhyPending: "Resume routing explanation is pending scoring payload details.",
  resumeRouteSummaryPending: "Route score summary is pending decision-route payload integration.",
  decisionSummaryPending: "Decision summary is pending score and explanation payloads.",
  sponsorEvidencePending: "Sponsor evidence spans are pending extraction evidence payload.",
  scoreBreakdownPending: "Score breakdown is unavailable in current score/decision payload.",
  resumeFeaturesPending:
    "Resume features (skills, target roles, experience) are not exposed by current /resumes endpoint."
} as const;
