import { LabelBadge } from "@/components/shared/LabelBadge";
import { ResumeBadge } from "@/components/shared/ResumeBadge";
import { StateNotice } from "@/components/shared/StateNotice";
import type { JobHistoryVM } from "@/lib/types/view-models";

interface JobHistoryChangePanelProps {
  history: JobHistoryVM;
}

function formatScore(value: number | null): string {
  if (value === null) {
    return "Pending";
  }
  return `${value}%`;
}

export function JobHistoryChangePanel({ history }: JobHistoryChangePanelProps): JSX.Element {
  return (
    <div className="job-history-panel">
      <p className="section-label">Latest vs Previous Decision</p>

      <div className="comparison-grid">
        <article className="overview-card">
          <p className="section-label">Class Label</p>
          <div className="job-card-badges">
            {history.label.latest && <LabelBadge label={history.label.latest} />}
            <span className="chip">previous: {history.label.previous ?? "N/A"}</span>
            <span className="chip">{history.label.changed ? "changed" : "unchanged"}</span>
          </div>
          <p className="meta-line">
            <strong>Changed at:</strong>{" "}
            {history.label.changedAt ? new Date(history.label.changedAt).toLocaleString() : "N/A"}
          </p>
        </article>

        <article className="overview-card">
          <p className="section-label">Best Resume</p>
          <div className="job-card-badges">
            <ResumeBadge variant={history.bestResume.latest ?? "unknown"} />
            <span className="chip">previous: {history.bestResume.previous ?? "N/A"}</span>
            <span className="chip">{history.bestResume.changed ? "changed" : "unchanged"}</span>
          </div>
          <p className="meta-line">
            <strong>Changed at:</strong>{" "}
            {history.bestResume.changedAt ? new Date(history.bestResume.changedAt).toLocaleString() : "N/A"}
          </p>
        </article>

        <article className="overview-card">
          <p className="section-label">Overall Score</p>
          <div className="job-card-badges">
            <span className="chip">latest: {formatScore(history.overallScore.latest)}</span>
            <span className="chip">previous: {formatScore(history.overallScore.previous)}</span>
            <span className="chip">{history.overallScore.changed ? "changed" : "unchanged"}</span>
          </div>
          <p className="meta-line">
            <strong>Changed at:</strong>{" "}
            {history.overallScore.changedAt
              ? new Date(history.overallScore.changedAt).toLocaleString()
              : "N/A"}
          </p>
        </article>
      </div>

      {(history.label.isPlaceholder || history.bestResume.isPlaceholder || history.overallScore.isPlaceholder) && (
        <StateNotice
          tone="placeholder"
          title="Part of change comparison is fallback-derived"
          detail="Historical latest/previous fields are partially unavailable from current read models."
          inline
        />
      )}

      <p className="section-label">Recent Processing Timestamps</p>
      <div className="kv-grid">
        <p>
          <strong>Latest extraction:</strong>{" "}
          {history.processingTimestamps.latestExtractionAt
            ? new Date(history.processingTimestamps.latestExtractionAt).toLocaleString()
            : "N/A"}
        </p>
        <p>
          <strong>Latest scoring:</strong>{" "}
          {history.processingTimestamps.latestScoringAt
            ? new Date(history.processingTimestamps.latestScoringAt).toLocaleString()
            : "N/A"}
        </p>
        <p>
          <strong>Latest decision:</strong>{" "}
          {history.processingTimestamps.latestDecisionAt
            ? new Date(history.processingTimestamps.latestDecisionAt).toLocaleString()
            : "N/A"}
        </p>
      </div>

      <p className="section-label">Important Status Changes</p>
      {history.importantStatusChanges.length === 0 && (
        <StateNotice
          tone="empty"
          title="No explicit status changes returned"
          detail="Status-change summary will appear when history endpoints expose it."
          inline
        />
      )}
      {history.importantStatusChanges.length > 0 && (
        <ul className="evidence-list">
          {history.importantStatusChanges.map((change) => (
            <li key={change}>{change}</li>
          ))}
        </ul>
      )}

      <p className="section-label">History Timeline</p>
      {history.timeline.length === 0 && (
        <StateNotice
          tone="empty"
          title="No timeline events available"
          detail="Timeline will populate once job history read model is enabled."
          inline
        />
      )}
      {history.timeline.length > 0 && (
        <ol className="decision-list">
          {history.timeline.slice(0, 8).map((event) => (
            <li key={event.id}>
              <strong>{event.title}</strong> · {new Date(event.at).toLocaleString()}
              <div className="job-card-badges">
                <span className="chip">type: {event.type}</span>
                {event.latest && <span className="chip">latest</span>}
                {event.isPlaceholder && <span className="chip chip-placeholder">placeholder</span>}
              </div>
              <p className="meta-line">{event.summary}</p>
            </li>
          ))}
        </ol>
      )}

      {history.timelineIsPlaceholder && (
        <StateNotice
          tone="placeholder"
          title="Timeline is partially derived"
          detail="Current timeline may include fallback events when history read model is unavailable."
          inline
        />
      )}
    </div>
  );
}
