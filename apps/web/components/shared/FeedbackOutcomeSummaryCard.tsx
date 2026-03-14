import Link from "next/link";
import { StateNotice } from "@/components/shared/StateNotice";
import type { FeedbackOutcomeSummaryVM } from "@/lib/types/view-models";

interface FeedbackOutcomeSummaryCardProps {
  summary: FeedbackOutcomeSummaryVM;
  title?: string;
  compact?: boolean;
}

const ACTION_LABELS: Record<keyof FeedbackOutcomeSummaryVM["totals"], string> = {
  applied: "Applied",
  skipped: "Skipped",
  oaReceived: "OA",
  interview: "Interview",
  rejected: "Rejected",
  offer: "Offer",
  total: "Total"
};

export function FeedbackOutcomeSummaryCard({
  summary,
  title = "Feedback Outcomes",
  compact = false
}: FeedbackOutcomeSummaryCardProps): JSX.Element {
  const totalsOrder: Array<keyof FeedbackOutcomeSummaryVM["totals"]> = [
    "applied",
    "skipped",
    "oaReceived",
    "interview",
    "rejected",
    "offer"
  ];

  return (
    <div className="feedback-summary-card">
      <p className="section-label">{title}</p>
      <div className="outcome-grid">
        {totalsOrder.map((key) => (
          <article key={key} className="overview-card">
            <p className="section-label">{ACTION_LABELS[key]}</p>
            <p>
              <strong>{summary.totals[key]}</strong>
            </p>
          </article>
        ))}
      </div>

      <p className="meta-line">
        <strong>Window:</strong> {summary.summaryWindow} | <strong>Total events:</strong> {summary.totals.total}
      </p>

      {summary.isPlaceholder && (
        <StateNotice
          tone="placeholder"
          title="Feedback summary is partial"
          detail="Outcome summary currently depends on fallback history or partial endpoints."
          inline
        />
      )}

      <p className="section-label">Recent Outcomes</p>
      {summary.recentOutcomes.length === 0 && (
        <StateNotice
          tone="empty"
          title="No recent feedback outcomes"
          detail="Record feedback actions on job detail pages to build this history."
          inline
        />
      )}
      {summary.recentOutcomes.length > 0 && (
        <ul className="evidence-list">
          {summary.recentOutcomes.slice(0, compact ? 5 : 8).map((event) => (
            <li key={event.id}>
              <strong>{ACTION_LABELS[event.action === "oa_received" ? "oaReceived" : event.action]}</strong> ·{" "}
              {new Date(event.at).toLocaleString()}
              {event.jobId && (
                <>
                  {" "}
                  · <Link href={`/jobs/${event.jobId}`}>Job Detail</Link>
                </>
              )}
              {event.note && <span> · {event.note}</span>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
