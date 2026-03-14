import type { FeedbackEventApiContract } from "@/lib/types/contracts";
import type { DataSource } from "@/lib/types/api-results";
import type { FeedbackActionType, FeedbackHistoryItemVM } from "@/lib/types/view-models";

const ACTION_MAP: Record<string, FeedbackActionType> = {
  applied: "applied",
  bookmarked: "skipped",
  skip: "skipped",
  skipped: "skipped",
  oa_received: "oa_received",
  "oa received": "oa_received",
  phone_screen: "interview",
  final_round: "interview",
  interview: "interview",
  withdrawn: "rejected",
  rejected: "rejected",
  offer: "offer"
};

function normalizeAction(value: string): FeedbackActionType {
  const normalized = value.trim().toLowerCase().replace(/-/g, "_");
  return ACTION_MAP[normalized] ?? "skipped";
}

export function adaptFeedbackEvent(
  contract: FeedbackEventApiContract,
  source: DataSource
): FeedbackHistoryItemVM {
  const action = contract.action ?? contract.event_type ?? "skipped";

  return {
    id: contract.event_id ?? contract.id ?? `feedback-${contract.job_id}-${action}-${Date.now()}`,
    action: normalizeAction(action),
    createdAt: contract.created_at ?? new Date().toISOString(),
    note: contract.notes ?? null,
    resumeUsed: contract.resume_used ?? null,
    source
  };
}

export function adaptFeedbackHistory(
  contracts: FeedbackEventApiContract[],
  source: DataSource
): FeedbackHistoryItemVM[] {
  return contracts
    .map((contract) => adaptFeedbackEvent(contract, source))
    .sort((a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime());
}
