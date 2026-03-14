import Link from "next/link";
import { FeedbackOutcomeSummaryCard } from "@/components/shared/FeedbackOutcomeSummaryCard";
import { StateNotice } from "@/components/shared/StateNotice";
import type { InsightsOverviewVM } from "@/lib/types/view-models";

interface ActivityOverviewPanelProps {
  insights: InsightsOverviewVM;
}

function metricValue(value: number | null): string {
  if (value === null) {
    return "Pending";
  }
  return String(value);
}

export function ActivityOverviewPanel({ insights }: ActivityOverviewPanelProps): JSX.Element {
  return (
    <div className="activity-overview">
      <div className="overview-grid">
        <article className="overview-card">
          <p className="section-label">Recent Imports</p>
          <p>
            <strong>{metricValue(insights.recentImports)}</strong>
          </p>
        </article>
        <article className="overview-card">
          <p className="section-label">Recent Extractions</p>
          <p>
            <strong>{metricValue(insights.recentExtractions)}</strong>
          </p>
        </article>
        <article className="overview-card">
          <p className="section-label">Recent Scorings</p>
          <p>
            <strong>{metricValue(insights.recentScorings)}</strong>
          </p>
        </article>
        <article className="overview-card">
          <p className="section-label">Recent Alerts / Digests</p>
          <p>
            <strong>{metricValue(insights.recentAlertsCount)}</strong> /{" "}
            <strong>{metricValue(insights.recentDigestCount)}</strong>
          </p>
        </article>
      </div>

      <div className="meta-grid-2">
        <div>
          <p className="section-label">Class Distribution Snapshot</p>
          <div className="chip-row">
            <span className="chip">Qualified {insights.classDistribution.qualified}</span>
            <span className="chip">Stretch {insights.classDistribution.stretch}</span>
            <span className="chip">Low Chance {insights.classDistribution.lowChance}</span>
            <span className="chip">Unknown {insights.classDistribution.unknown}</span>
          </div>
        </div>
        <div>
          <p className="section-label">Material Changes</p>
          <div className="chip-row">
            <span className="chip">
              Label changed {metricValue(insights.materialChanges.labelChanged)}
            </span>
            <span className="chip">
              Resume changed {metricValue(insights.materialChanges.bestResumeChanged)}
            </span>
            <span className="chip">
              Sponsor changed {metricValue(insights.materialChanges.sponsorStatusChanged)}
            </span>
            <span className="chip">
              Sponsor-sensitive {metricValue(insights.sponsorSensitiveCount)}
            </span>
          </div>
        </div>
      </div>

      <div className="meta-grid-2">
        <div>
          <p className="section-label">Funnel Summary</p>
          <div className="chip-row">
            <span className="chip">Tracked {metricValue(insights.funnel.tracked)}</span>
            <span className="chip">Decision-ready {metricValue(insights.funnel.decisionReady)}</span>
            <span className="chip">Applied {metricValue(insights.funnel.applied)}</span>
            <span className="chip">Interview {metricValue(insights.funnel.interview)}</span>
            <span className="chip">Offer {metricValue(insights.funnel.offer)}</span>
          </div>
          {insights.funnel.isPlaceholder && (
            <StateNotice
              tone="placeholder"
              title="Funnel values are inferred"
              detail="Backend funnel read model is not fully exposed yet."
              inline
            />
          )}
        </div>
        <FeedbackOutcomeSummaryCard summary={insights.feedbackSummary} compact />
      </div>

      <p className="section-label">Recent Activity</p>
      {insights.activity.length === 0 && (
        <StateNotice
          tone="empty"
          title="No activity events yet"
          detail="Event summary will appear after imports/scorings/feedback actions."
          inline
        />
      )}
      {insights.activity.length > 0 && (
        <ol className="decision-list">
          {insights.activity.slice(0, 8).map((event) => (
            <li key={event.id}>
              <strong>{event.title}</strong> · {new Date(event.at).toLocaleString()}
              <div className="job-card-badges">
                <span className="chip">type: {event.type}</span>
                {event.latest && <span className="chip">latest</span>}
                {event.jobId && (
                  <Link className="btn btn-secondary" href={`/jobs/${event.jobId}`}>
                    Open Job
                  </Link>
                )}
              </div>
              <p className="meta-line">{event.summary}</p>
            </li>
          ))}
        </ol>
      )}

      {insights.notes.length > 0 && (
        <>
          <p className="section-label">Notes</p>
          <ul className="evidence-list">
            {insights.notes.map((note) => (
              <li key={note}>{note}</li>
            ))}
          </ul>
        </>
      )}

      <p className="meta-line">
        <strong>Generated at:</strong> {new Date(insights.generatedAt).toLocaleString()}
      </p>

      {insights.isPlaceholder && (
        <StateNotice
          tone="placeholder"
          title="Insights overview is partial"
          detail="Some analytics/read-model endpoints are not fully available. Summary cards may be fallback-derived."
          inline
        />
      )}
    </div>
  );
}
