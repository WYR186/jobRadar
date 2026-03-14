import Link from "next/link";
import { LabelBadge } from "@/components/shared/LabelBadge";
import { RedFlagList } from "@/components/shared/RedFlagList";
import { ResumeBadge } from "@/components/shared/ResumeBadge";
import { SponsorStatusBadge } from "@/components/shared/SponsorStatusBadge";
import { StateNotice } from "@/components/shared/StateNotice";
import type { JobListItemVM } from "@/lib/types/view-models";

interface JobCardProps {
  job: JobListItemVM;
}

export function JobCard({ job }: JobCardProps): JSX.Element {
  return (
    <article className="job-card">
      <header className="job-card-head">
        <div>
          <h3>{job.title}</h3>
          <p>
            {job.company} · {job.location}
          </p>
        </div>

        <div className="job-card-score">
          <span>Overall Score</span>
          <strong>{job.overallScore === null ? "Pending" : `${job.overallScore}%`}</strong>
        </div>
      </header>

      <div className="job-card-badges">
        <LabelBadge label={job.classLabel} />
        <SponsorStatusBadge status={job.sponsorshipStatus} />
        <ResumeBadge variant={job.bestResume} />
        <span className="chip">{job.roleBucket}</span>
        <span className="chip">{job.remoteType}</span>
        {job.classLabelIsPlaceholder && <span className="chip chip-placeholder">class placeholder</span>}
        {job.bestResumeIsPlaceholder && <span className="chip chip-placeholder">resume pending</span>}
        {job.overallScoreIsPlaceholder && <span className="chip chip-placeholder">score pending</span>}
      </div>

      <section>
        <p className="section-label">Top Reasons</p>
        <ul className="evidence-list">
          {job.topReasons.length === 0 && (
            <li>
              <StateNotice tone="placeholder" title="Top reasons pending" inline />
            </li>
          )}
          {job.topReasons.slice(0, 3).map((reason) => (
            <li key={reason}>{reason}</li>
          ))}
        </ul>
      </section>

      {job.weakAreas.length > 0 && (
        <section>
          <p className="section-label">Weak Areas</p>
          <ul className="evidence-list">
            {job.weakAreas.slice(0, 2).map((area) => (
              <li key={area}>{area}</li>
            ))}
          </ul>
        </section>
      )}

      <section className="job-card-flags">
        <p className="section-label">Red Flags</p>
        <RedFlagList flags={job.redFlagsSummary} />
      </section>

      <p className="meta-line">
        <strong>Decision source:</strong> {job.decisionMetadata.decisionSource} | <strong>Alert eligibility:</strong>{" "}
        {job.notificationReadiness.alertEligibility}
      </p>

      <div className="job-card-actions">
        <Link href={`/jobs/${job.id}`} className="btn btn-primary">
          Open Decision Detail
        </Link>
        <Link href={`/jobs/${job.id}#feedback-actions`} className="btn btn-secondary">
          Quick Feedback
        </Link>
        {job.applyLink && (
          <a href={job.applyLink} target="_blank" rel="noreferrer" className="btn btn-secondary">
            Apply Link
          </a>
        )}
      </div>
    </article>
  );
}
