"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { DataStatusBanner } from "@/components/shared/DataStatusBanner";
import { FilterPanel, type JobsFilterState } from "@/components/shared/FilterPanel";
import { JobCard } from "@/components/shared/JobCard";
import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";
import type { ApiResult } from "@/lib/types/api-results";
import type { JobListItemVM, NotificationCenterVM } from "@/lib/types/view-models";

const DEFAULT_FILTERS: JobsFilterState = {
  classLabel: "all",
  sponsorshipStatus: "all",
  roleBucket: "all",
  remoteType: "all"
};

interface JobsListPageProps {
  result: ApiResult<JobListItemVM[]>;
  notificationsResult: ApiResult<NotificationCenterVM>;
}

function scoreRank(job: JobListItemVM): number {
  return job.overallScore ?? -1;
}

export function JobsListPage({ result, notificationsResult }: JobsListPageProps): JSX.Element {
  const [filters, setFilters] = useState<JobsFilterState>(DEFAULT_FILTERS);

  if (!result.ok) {
    return (
      <div className="page-stack">
        <Panel title="Jobs Decision List Unavailable">
          <StateNotice
            tone="error"
            title="Failed to load jobs decision data"
            detail={result.error}
          />
          <StateNotice
            tone="warning"
            title="Troubleshooting"
            detail="Check score/decision endpoints or enable mock fallback mode."
            inline
          />
        </Panel>
      </div>
    );
  }

  const jobs = result.data;
  const qualifiedCount = jobs.filter((job) => job.classLabel === "Qualified").length;
  const stretchCount = jobs.filter((job) => job.classLabel === "Stretch").length;
  const lowChanceCount = jobs.filter((job) => job.classLabel === "Low Chance").length;

  const roleBuckets = useMemo(
    () => Array.from(new Set(jobs.map((job) => job.roleBucket))).sort((a, b) => a.localeCompare(b)),
    [jobs]
  );

  const filteredJobs = useMemo(() => {
    const picked = jobs.filter((job) => {
      if (filters.classLabel !== "all" && job.classLabel !== filters.classLabel) {
        return false;
      }
      if (
        filters.sponsorshipStatus !== "all" &&
        job.sponsorshipStatus !== filters.sponsorshipStatus
      ) {
        return false;
      }
      if (filters.roleBucket !== "all" && job.roleBucket !== filters.roleBucket) {
        return false;
      }
      if (filters.remoteType !== "all" && job.remoteType !== filters.remoteType) {
        return false;
      }
      return true;
    });

    return picked.sort((a, b) => scoreRank(b) - scoreRank(a));
  }, [filters, jobs]);
  const representativeJobId = filteredJobs[0]?.id ?? jobs[0]?.id ?? null;

  return (
    <div className="page-stack">
      <DataStatusBanner source={result.source} warning={result.warning} />

      <Panel
        title="Showcase Step: Decision List"
        subtitle="Use this page to explain ranking logic before opening one representative detail page."
      >
        {representativeJobId ? (
          <div className="inline-actions">
            <Link className="btn btn-primary" href={`/jobs/${representativeJobId}`}>
              Open Representative Job Detail
            </Link>
            <Link className="btn btn-secondary" href={`/jobs/${representativeJobId}#resume-recommendation`}>
              Jump to Resume Recommendation
            </Link>
            <Link className="btn btn-secondary" href="/archive">
              Open Export & Archive
            </Link>
          </div>
        ) : (
          <StateNotice
            tone="empty"
            title="No representative job available"
            detail="Once list data is available, this shortcut will point to a showcase detail page."
            inline
          />
        )}
      </Panel>

      <Panel
        title="Decision Jobs List"
        subtitle="Sponsor risk, class label, resume routing and top reasons ranked for action."
      >
        <FilterPanel filters={filters} roleBuckets={roleBuckets} onChange={setFilters} />
      </Panel>

      <Panel title="Decision Overview">
        <div className="overview-grid">
          <article className="overview-card">
            <p className="section-label">New Qualified Jobs</p>
            <p>
              <strong>{qualifiedCount}</strong> jobs
            </p>
            <p className="meta-line">High-priority candidates with stronger apply signal.</p>
          </article>
          <article className="overview-card">
            <p className="section-label">Stretch Candidates</p>
            <p>
              <strong>{stretchCount}</strong> jobs
            </p>
            <p className="meta-line">Review sponsor ambiguity and missing skills before applying.</p>
          </article>
          <article className="overview-card">
            <p className="section-label">Low Chance</p>
            <p>
              <strong>{lowChanceCount}</strong> jobs
            </p>
            <p className="meta-line">Keep for tracking, not immediate apply queue.</p>
          </article>
        </div>
      </Panel>

      {notificationsResult.ok && (
        <Panel title="Latest Digest & Recent Alerts">
          <div className="overview-grid">
            <article className="overview-card">
              <p className="section-label">Latest Digest</p>
              <p className="meta-line">
                {new Date(notificationsResult.data.latestDigest.generatedAt).toLocaleString()}
              </p>
              {notificationsResult.data.latestDigest.items.length === 0 && (
                <StateNotice
                  tone="empty"
                  title="No digest items available"
                  detail="Digest entries will appear after digest generation."
                  inline
                />
              )}
              <ul className="evidence-list">
                {notificationsResult.data.latestDigest.items.slice(0, 3).map((item) => (
                  <li key={item.jobId}>
                    <strong>{item.title}</strong> ({item.score}%) · {item.classLabel} · {item.sponsorStatus}
                    <p className="meta-line">
                      <strong>Best Resume:</strong> {item.bestResume} | <strong>Reason:</strong> {item.reason}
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
                  </li>
                ))}
              </ul>
            </article>

            <article className="overview-card">
              <p className="section-label">Recent Alerts</p>
              {notificationsResult.data.recentAlerts.length === 0 && (
                <StateNotice
                  tone="empty"
                  title="No recent alerts"
                  detail="Alert records will show when notification criteria is met."
                  inline
                />
              )}
              <ul className="evidence-list">
                {notificationsResult.data.recentAlerts.slice(0, 3).map((alert) => (
                  <li key={alert.id}>
                    <strong>{alert.title}</strong> ({alert.score}%) · {alert.classLabel} · {alert.sponsorshipStatus}
                    <p className="meta-line">
                      <strong>Best Resume:</strong> {alert.bestResume}
                    </p>
                    <p className="meta-line">
                      <strong>Reasons:</strong> {alert.reasons.join("; ") || "N/A"}
                    </p>
                    <div className="inline-actions">
                      <Link className="btn btn-secondary" href={`/jobs/${alert.jobId}`}>
                        Open
                      </Link>
                      <Link className="btn btn-secondary" href={`/jobs/${alert.jobId}#feedback-actions`}>
                        Quick Feedback
                      </Link>
                    </div>
                  </li>
                ))}
              </ul>
            </article>
          </div>
        </Panel>
      )}

      {!notificationsResult.ok && (
        <Panel title="Alerts Context Unavailable">
          <StateNotice
            tone="warning"
            title="Notification context unavailable"
            detail={notificationsResult.error}
            inline
          />
        </Panel>
      )}

      <Panel title={`Results (${filteredJobs.length})`}>
        <div className="jobs-grid">
          {filteredJobs.map((job) => (
            <JobCard key={job.id} job={job} />
          ))}
          {filteredJobs.length === 0 && (
            <StateNotice
              tone="empty"
              title="No jobs matched current filters"
              detail="Try broadening class label, sponsor status, or role bucket filters."
              inline
            />
          )}
        </div>
      </Panel>
    </div>
  );
}
