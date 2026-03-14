import Link from "next/link";
import { DataStatusBanner } from "@/components/shared/DataStatusBanner";
import { NotificationModeCard } from "@/components/shared/NotificationModeCard";
import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";
import type { ApiResult } from "@/lib/types/api-results";
import type { NotificationCenterVM } from "@/lib/types/view-models";

interface NotificationsPageProps {
  result: ApiResult<NotificationCenterVM>;
}

export function NotificationsPage({ result }: NotificationsPageProps): JSX.Element {
  if (!result.ok) {
    return (
      <div className="page-stack">
        <Panel title="Notification Center Unavailable">
          <StateNotice
            tone="error"
            title="Failed to load notifications and digest data"
            detail={result.error}
          />
        </Panel>
      </div>
    );
  }

  const center = result.data;
  const representativeAlertJobId = center.recentAlerts[0]?.jobId ?? center.latestDigest.items[0]?.jobId ?? null;

  return (
    <div className="page-stack">
      <DataStatusBanner source={result.source} warning={result.warning} />

      <Panel
        title="Showcase Step: Notification Loop"
        subtitle="Use this page to show how decision outputs become digest and alert signals."
      >
        <div className="inline-actions">
          <Link className="btn btn-secondary" href="/">
            Back to Dashboard
          </Link>
          <Link className="btn btn-secondary" href="/jobs">
            Back to Jobs List
          </Link>
          <Link className="btn btn-secondary" href="/archive">
            Next: Export & Archive
          </Link>
          {representativeAlertJobId && (
            <Link className="btn btn-primary" href={`/jobs/${representativeAlertJobId}#feedback-actions`}>
              Continue to Feedback Action
            </Link>
          )}
        </div>
      </Panel>

      <Panel title="Current Mode">
        <NotificationModeCard mode={center.mode} />
      </Panel>

      <Panel title="Latest Digest Preview" subtitle="Decision-focused digest with recommendation context.">
        <p className="meta-line">
          <strong>Generated at:</strong> {new Date(center.latestDigest.generatedAt).toLocaleString()}
        </p>
        {center.latestDigest.items.length === 0 && (
          <StateNotice
            tone="empty"
            title="No digest entries yet"
            detail="Once digest generation runs, decision items will appear here."
            inline
          />
        )}
        <div className="digest-list">
          {center.latestDigest.items.map((item) => (
            <article key={item.jobId} className="digest-item">
              <header>
                <h3>
                  <Link href={`/jobs/${item.jobId}`}>{item.title}</Link>
                </h3>
                <span>{item.score}%</span>
              </header>
              <p>{item.company}</p>
              <p className="meta-line">
                <strong>Class:</strong> {item.classLabel} | <strong>Sponsor:</strong> {item.sponsorStatus} |{" "}
                <strong>Best Resume:</strong> {item.bestResume}
              </p>
              <p className="meta-line">
                <strong>Reason Summary:</strong> {item.reason}
              </p>
              <p className="meta-line">
                <strong>Top Reasons:</strong> {item.topReasons.join("; ") || "N/A"}
              </p>
              <div className="inline-actions">
                <Link className="btn btn-secondary" href={`/jobs/${item.jobId}`}>
                  Open
                </Link>
                <Link className="btn btn-secondary" href={`/jobs/${item.jobId}#feedback-actions`}>
                  Feedback
                </Link>
              </div>
            </article>
          ))}
        </div>
      </Panel>

      <Panel title="Recent Alert History" subtitle="Most recent alert deliveries and decision reasons.">
        {center.recentAlerts.length === 0 && (
          <StateNotice
            tone="empty"
            title="No recent alerts sent"
            detail="Notification eligibility may still be pending for current jobs."
            inline
          />
        )}
        <div className="alert-list">
          {center.recentAlerts.map((alert) => (
            <article key={alert.id} className="alert-item">
              <header>
                <h3>
                  <Link href={`/jobs/${alert.jobId}`}>{alert.title}</Link>
                </h3>
                <span>{alert.score}%</span>
              </header>
              <p>
                {alert.company} · {alert.location}
              </p>
              <p className="meta-line">
                <strong>Channel:</strong> {alert.channel} | <strong>Sponsorship:</strong>{" "}
                {alert.sponsorshipStatus}
              </p>
              <p className="meta-line">
                <strong>Class:</strong> {alert.classLabel} | <strong>Best Resume:</strong> {alert.bestResume}
              </p>
              <p className="meta-line">
                <strong>Reasons:</strong> {alert.reasons.join("; ") || "N/A"}
              </p>
              <p className="muted">{new Date(alert.sentAt).toLocaleString()}</p>
              <div className="inline-actions">
                <Link className="btn btn-secondary" href={`/jobs/${alert.jobId}`}>
                  Open
                </Link>
                <Link className="btn btn-secondary" href={`/jobs/${alert.jobId}#feedback-actions`}>
                  Feedback
                </Link>
              </div>
            </article>
          ))}
        </div>
      </Panel>

      <Panel title="Digest History" subtitle="Latest digest snapshots for review cadence.">
        {center.digestList.length === 0 && (
          <StateNotice
            tone="empty"
            title="No digest history available"
            detail="Digest history will populate after backend keeps multiple cycles."
            inline
          />
        )}
        <div className="digest-list">
          {center.digestList.map((digest) => (
            <article key={digest.digestId} className="digest-item">
              <header>
                <h3>{digest.digestId}</h3>
                <span>{new Date(digest.generatedAt).toLocaleDateString()}</span>
              </header>
              <p className="meta-line">
                <strong>Generated at:</strong> {new Date(digest.generatedAt).toLocaleString()}
              </p>
              <p className="meta-line">
                <strong>Items:</strong> {digest.items.length}
              </p>
              <ul className="evidence-list">
                {digest.items.slice(0, 3).map((item) => (
                  <li key={`${digest.digestId}-${item.jobId}`}>
                    <Link href={`/jobs/${item.jobId}`}>{item.title}</Link> · {item.classLabel} · {item.score}% ·{" "}
                    {item.bestResume}
                  </li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      </Panel>
    </div>
  );
}
