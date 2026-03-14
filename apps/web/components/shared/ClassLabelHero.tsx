import { LabelBadge } from "@/components/shared/LabelBadge";
import { Panel } from "@/components/shared/Panel";
import { ResumeBadge } from "@/components/shared/ResumeBadge";
import { SponsorStatusBadge } from "@/components/shared/SponsorStatusBadge";
import type { SponsorshipStatus } from "@/lib/types/contracts";
import type { JobClassLabel, ResumeVariant } from "@/lib/types/view-models";

interface ClassLabelHeroProps {
  title: string;
  company: string;
  location: string;
  classLabel: JobClassLabel;
  classLabelIsPlaceholder: boolean;
  overallScore: number | null;
  overallScoreIsPlaceholder: boolean;
  sponsorStatus: SponsorshipStatus;
  bestResume: ResumeVariant | "unknown";
  bestResumeIsPlaceholder: boolean;
  applyLink: string | null;
}

export function ClassLabelHero({
  title,
  company,
  location,
  classLabel,
  classLabelIsPlaceholder,
  overallScore,
  overallScoreIsPlaceholder,
  sponsorStatus,
  bestResume,
  bestResumeIsPlaceholder,
  applyLink
}: ClassLabelHeroProps): JSX.Element {
  return (
    <Panel>
      <div className="detail-head">
        <div>
          <h2>{title}</h2>
          <p>
            {company} · {location}
          </p>
        </div>
        <div className="detail-score">
          <span>Overall Score</span>
          <strong>{overallScore === null ? "Pending" : `${overallScore}%`}</strong>
        </div>
      </div>

      <div className="job-card-badges">
        <LabelBadge label={classLabel} />
        <SponsorStatusBadge status={sponsorStatus} />
        <ResumeBadge variant={bestResume} />
        {classLabelIsPlaceholder && <span className="chip chip-placeholder">provisional class label</span>}
        {overallScoreIsPlaceholder && <span className="chip chip-placeholder">score not available yet</span>}
        {bestResumeIsPlaceholder && <span className="chip chip-placeholder">resume route pending</span>}
      </div>

      <p className="meta-line">
        Decision tier, sponsor risk, and resume route are the primary signals for apply/skip choice.
      </p>

      <div className="hero-actions">
        {applyLink ? (
          <a className="btn btn-primary" href={applyLink} target="_blank" rel="noreferrer">
            Open Original Posting
          </a>
        ) : (
          <span className="chip chip-placeholder">apply link unavailable</span>
        )}
        <a className="btn btn-secondary" href="#feedback-actions">
          Add Feedback
        </a>
      </div>
    </Panel>
  );
}
