import Link from "next/link";
import { ActivityOverviewPanel } from "@/components/shared/ActivityOverviewPanel";
import { DataStatusBanner } from "@/components/shared/DataStatusBanner";
import { LabelBadge } from "@/components/shared/LabelBadge";
import { Panel } from "@/components/shared/Panel";
import { ResumeBadge } from "@/components/shared/ResumeBadge";
import { ShowcaseFlowCard } from "@/components/shared/ShowcaseFlowCard";
import { SponsorStatusBadge } from "@/components/shared/SponsorStatusBadge";
import { StateNotice } from "@/components/shared/StateNotice";
import type { ApiResult } from "@/lib/types/api-results";
import type { InsightsOverviewVM, JobListItemVM, NotificationCenterVM } from "@/lib/types/view-models";

interface DashboardOverviewPageProps {
  jobsResult: ApiResult<JobListItemVM[]>;
  notificationsResult: ApiResult<NotificationCenterVM>;
  insightsResult: ApiResult<InsightsOverviewVM>;
}

function scoreValue(value: number | null): number {
  return value ?? -1;
}

function isSponsorSensitive(status: JobListItemVM["sponsorshipStatus"]): boolean {
  return status === "unknown" || status === "unlikely" || status === "denied";
}

export function DashboardOverviewPage({
  jobsResult,
  notificationsResult,
  insightsResult
}: DashboardOverviewPageProps): JSX.Element {
  const jobs = jobsResult.ok ? jobsResult.data : [];
  const qualifiedJobs = jobs
    .filter((job) => job.classLabel === "Qualified")
    .sort((a, b) => scoreValue(b.overallScore) - scoreValue(a.overallScore));
  const stretchJobs = jobs
    .filter((job) => job.classLabel === "Stretch")
    .sort((a, b) => scoreValue(b.overallScore) - scoreValue(a.overallScore));
  const actionNeededJobs = jobs
    .filter(
      (job) =>
        job.notificationReadiness.alertEligibility === "eligible" ||
        job.classLabel === "Qualified"
    )
    .sort((a, b) => scoreValue(b.overallScore) - scoreValue(a.overallScore));
  const sponsorSensitiveJobs = jobs
    .filter((job) => isSponsorSensitive(job.sponsorshipStatus))
    .sort((a, b) => scoreValue(b.overallScore) - scoreValue(a.overallScore));
  const representativeJobId =
    actionNeededJobs[0]?.id ?? qualifiedJobs[0]?.id ?? stretchJobs[0]?.id ?? jobs[0]?.id ?? null;

  return (
    <div className="page-stack">
      <ShowcaseFlowCard representativeJobId={representativeJobId} />

      <Panel
        title="Decision Command Center"
        subtitle="A sponsor-aware apply queue for international students: what to apply, why, and what to do next."
      >
        <div className="hero-grid">
          <div className="kpi-grid">
            <article className="kpi-card">
              <p className="section-label">Qualified Queue</p>
              <p className="kpi-value">{qualifiedJobs.length}</p>
              <p className="meta-line">High-signal jobs for immediate application actions.</p>
            </article>
            <article className="kpi-card">
              <p className="section-label">Stretch Queue</p>
              <p className="kpi-value">{stretchJobs.length}</p>
              <p className="meta-line">Candidates that need gap and sponsor-risk review.</p>
            </article>
            <article className="kpi-card">
              <p className="section-label">Sponsor-sensitive</p>
              <p className="kpi-value">{sponsorSensitiveJobs.length}</p>
              <p className="meta-line">Unknown/unlikely/denied sponsorship watchlist.</p>
            </article>
            <article className="kpi-card">
              <p className="section-label">Action Needed</p>
              <p className="kpi-value">{actionNeededJobs.length}</p>
              <p className="meta-line">Jobs that should receive apply/feedback updates now.</p>
            </article>
          </div>
        </div>
        <div className="inline-actions">
          <Link className="btn btn-secondary" href="#insights-overview">
            Jump to Insights & Activity
          </Link>
          <Link className="btn btn-secondary" href="/archive">
            Open Export & Archive Center
          </Link>
        </div>
      </Panel>

      {jobsResult.ok ? (
        <DataStatusBanner source={jobsResult.source} warning={jobsResult.warning} />
      ) : (
        <StateNotice
          tone="error"
          title="Jobs decision feed unavailable"
          detail={jobsResult.error}
        />
      )}

      {notificationsResult.ok ? (
        <DataStatusBanner source={notificationsResult.source} warning={notificationsResult.warning} />
      ) : (
        <StateNotice
          tone="warning"
          title="Notification feed unavailable"
          detail={notificationsResult.error}
        />
      )}

      {insightsResult.ok ? (
        <DataStatusBanner source={insightsResult.source} warning={insightsResult.warning} />
      ) : (
        <StateNotice
          tone="warning"
          title="Insights feed unavailable"
          detail={insightsResult.error}
        />
      )}

      <Panel
        id="insights-overview"
        title="Insights & Activity Overview"
        subtitle="Quick retrospective: processing volume, material decision changes, and feedback outcomes."
      >
        {insightsResult.ok ? (
          <ActivityOverviewPanel insights={insightsResult.data} />
        ) : (
          <StateNotice
            tone="placeholder"
            title="Insights summary is in fallback mode"
            detail="v7 read models are not fully available. Existing dashboard sections still show decision data."
            inline
          />
        )}
      </Panel>

      <div className="dashboard-layout">
        <div className="dashboard-column">
          <Panel
            title="Action Needed Queue"
            subtitle="Prioritized items that benefit from immediate apply/feedback updates."
          >
            {actionNeededJobs.length === 0 && (
              <StateNotice
                tone="empty"
                title="No urgent actions right now"
                detail="Once new qualified jobs or high-priority alerts arrive, they will appear here."
                inline
              />
            )}
            {actionNeededJobs.length > 0 && (
              <ol className="decision-list">
                {actionNeededJobs.slice(0, 6).map((job) => (
                  <li key={`action-${job.id}`}>
                    <strong>{job.title}</strong> · {job.company} · {job.overallScore ?? "Pending"}%
                    <p className="meta-line">
                      <strong>Top reason:</strong> {job.topReasons[0] ?? "Decision explanation pending"}
                    </p>
                    <div className="inline-actions">
                      <Link className="btn btn-primary" href={`/jobs/${job.id}`}>
                        Open Decision Detail
                      </Link>
                      <Link className="btn btn-secondary" href={`/jobs/${job.id}#feedback-actions`}>
                        Add Feedback
                      </Link>
                    </div>
                  </li>
                ))}
              </ol>
            )}
          </Panel>

          <Panel
            title="New Qualified Jobs"
            subtitle="Best candidates for immediate application decisions."
          >
            {qualifiedJobs.length === 0 && (
              <StateNotice
                tone="empty"
                title="No qualified jobs yet"
                detail="Try lowering thresholds or wait for new scoring runs."
                inline
              />
            )}
            {qualifiedJobs.length > 0 && (
              <ol className="decision-list">
                {qualifiedJobs.slice(0, 5).map((job) => (
                  <li key={`qualified-${job.id}`}>
                    <strong>{job.title}</strong> · {job.company}
                    <div className="job-card-badges">
                      <LabelBadge label={job.classLabel} />
                      <SponsorStatusBadge status={job.sponsorshipStatus} />
                      <ResumeBadge variant={job.bestResume} />
                      <span className="chip">{job.overallScore ?? "Pending"}%</span>
                    </div>
                    <p className="meta-line">
                      <strong>Reason summary:</strong> {job.topReasons.join("; ") || "Pending"}
                    </p>
                    <div className="inline-actions">
                      <Link className="btn btn-secondary" href={`/jobs/${job.id}`}>
                        Open
                      </Link>
                      <Link className="btn btn-secondary" href={`/jobs/${job.id}#feedback-actions`}>
                        Feedback
                      </Link>
                    </div>
                  </li>
                ))}
              </ol>
            )}
          </Panel>

          <Panel
            title="Stretch Candidates"
            subtitle="Strong opportunities with missing pieces or sponsor ambiguity."
          >
            {stretchJobs.length === 0 && (
              <StateNotice
                tone="empty"
                title="No stretch candidates"
                detail="Stretch entries will appear here when score bands are in range."
                inline
              />
            )}
            {stretchJobs.length > 0 && (
              <ol className="decision-list">
                {stretchJobs.slice(0, 5).map((job) => (
                  <li key={`stretch-${job.id}`}>
                    <strong>{job.title}</strong> · {job.company}
                    <p className="meta-line">
                      <strong>Weak areas:</strong> {job.weakAreas.join("; ") || "Not returned"}
                    </p>
                    <div className="inline-actions">
                      <Link className="btn btn-secondary" href={`/jobs/${job.id}`}>
                        Open
                      </Link>
                      <Link className="btn btn-secondary" href={`/jobs/${job.id}#feedback-actions`}>
                        Feedback
                      </Link>
                    </div>
                  </li>
                ))}
              </ol>
            )}
          </Panel>
        </div>

        <div className="dashboard-column">
          <Panel
            title="Sponsor-Sensitive Highlights"
            subtitle="Jobs that need extra caution for F1/OPT sponsorship decisions."
          >
            {sponsorSensitiveJobs.length === 0 && (
              <StateNotice
                tone="success"
                title="No sponsor-sensitive jobs in current queue"
                detail="Current top jobs are not flagged as sponsor-risk heavy."
                inline
              />
            )}
            {sponsorSensitiveJobs.length > 0 && (
              <ol className="decision-list">
                {sponsorSensitiveJobs.slice(0, 5).map((job) => (
                  <li key={`sponsor-${job.id}`}>
                    <strong>{job.title}</strong> · {job.company}
                    <div className="job-card-badges">
                      <SponsorStatusBadge status={job.sponsorshipStatus} />
                      <span className="chip">{job.classLabel}</span>
                      <span className="chip">{job.overallScore ?? "Pending"}%</span>
                    </div>
                    <p className="meta-line">
                      <strong>Red flags:</strong>{" "}
                      {job.redFlagsSummary.join("; ") || "No explicit red flags returned"}
                    </p>
                    <div className="inline-actions">
                      <Link className="btn btn-secondary" href={`/jobs/${job.id}`}>
                        Review Evidence
                      </Link>
                    </div>
                  </li>
                ))}
              </ol>
            )}
          </Panel>

          <Panel
            title="Latest Digest Preview"
            subtitle="Batch summary of the latest recommendation wave."
          >
            {!notificationsResult.ok && (
              <StateNotice
                tone="warning"
                title="Digest preview unavailable"
                detail="Digest endpoint is not ready or returned an error."
                inline
              />
            )}

            {notificationsResult.ok && notificationsResult.data.latestDigest.items.length === 0 && (
              <StateNotice
                tone="empty"
                title="Latest digest is empty"
                detail="No digest entries were generated for this cycle."
                inline
              />
            )}

            {notificationsResult.ok && notificationsResult.data.latestDigest.items.length > 0 && (
              <ol className="decision-list">
                {notificationsResult.data.latestDigest.items.slice(0, 4).map((item) => (
                  <li key={`digest-${item.jobId}`}>
                    <strong>{item.title}</strong> · {item.company} · {item.score}%
                    <p className="meta-line">
                      <strong>Class / sponsor / resume:</strong> {item.classLabel} / {item.sponsorStatus} /{" "}
                      {item.bestResume}
                    </p>
                    <p className="meta-line">
                      <strong>Reason:</strong> {item.reason}
                    </p>
                    <div className="inline-actions">
                      <Link className="btn btn-secondary" href={`/jobs/${item.jobId}`}>
                        Open
                      </Link>
                      <Link className="btn btn-secondary" href={`/jobs/${item.jobId}#feedback-actions`}>
                        Feedback
                      </Link>
                    </div>
                  </li>
                ))}
              </ol>
            )}
          </Panel>

          <Panel
            title="Recent Alerts"
            subtitle="Real-time notifications that were recently dispatched."
          >
            {!notificationsResult.ok && (
              <StateNotice
                tone="warning"
                title="Alerts unavailable"
                detail="Recent alert history cannot be loaded right now."
                inline
              />
            )}

            {notificationsResult.ok && notificationsResult.data.recentAlerts.length === 0 && (
              <StateNotice
                tone="empty"
                title="No recent alerts"
                detail="When jobs pass alert criteria, they will appear here."
                inline
              />
            )}

            {notificationsResult.ok && notificationsResult.data.recentAlerts.length > 0 && (
              <ol className="decision-list">
                {notificationsResult.data.recentAlerts.slice(0, 4).map((alert) => (
                  <li key={alert.id}>
                    <strong>{alert.title}</strong> · {alert.company} · {alert.score}% · {alert.channel}
                    <p className="meta-line">
                      <strong>Class / sponsor / resume:</strong> {alert.classLabel} / {alert.sponsorshipStatus} /{" "}
                      {alert.bestResume}
                    </p>
                    <p className="meta-line">
                      <strong>Reason summary:</strong> {alert.reasons.join("; ") || "Not returned"}
                    </p>
                    <div className="inline-actions">
                      <Link className="btn btn-secondary" href={`/jobs/${alert.jobId}`}>
                        Open
                      </Link>
                      <Link className="btn btn-secondary" href={`/jobs/${alert.jobId}#feedback-actions`}>
                        Feedback
                      </Link>
                    </div>
                  </li>
                ))}
              </ol>
            )}
          </Panel>
        </div>
      </div>
    </div>
  );
}
