import Link from "next/link";
import { ClassLabelHero } from "@/components/shared/ClassLabelHero";
import { DataStatusBanner } from "@/components/shared/DataStatusBanner";
import { FeedbackActionsPanel } from "@/components/shared/FeedbackActionsPanel";
import { FeedbackOutcomeSummaryCard } from "@/components/shared/FeedbackOutcomeSummaryCard";
import { JobHistoryChangePanel } from "@/components/shared/JobHistoryChangePanel";
import { Panel } from "@/components/shared/Panel";
import { RedFlagPanel } from "@/components/shared/RedFlagPanel";
import { ResumeRecommendationCard } from "@/components/shared/ResumeRecommendationCard";
import { ScoreBreakdownCard } from "@/components/shared/ScoreBreakdownCard";
import { SponsorEvidencePanel } from "@/components/shared/SponsorEvidencePanel";
import { StateNotice } from "@/components/shared/StateNotice";
import { TopReasonsPanel } from "@/components/shared/TopReasonsPanel";
import type { ApiResult } from "@/lib/types/api-results";
import type { JobDetailVM } from "@/lib/types/view-models";

interface JobDetailPageProps {
  result: ApiResult<JobDetailVM>;
}

export function JobDetailPage({ result }: JobDetailPageProps): JSX.Element {
  if (!result.ok) {
    return (
      <div className="page-stack">
        <Panel title="Job Decision Detail Unavailable">
          <StateNotice
            tone="error"
            title="Failed to load decision detail"
            detail={result.error}
          />
        </Panel>
      </div>
    );
  }

  const job = result.data;

  return (
    <div className="page-stack">
      <DataStatusBanner source={result.source} warning={result.warning} />

      <Panel
        title="Showcase Step: Flagship Decision Detail"
        subtitle="Explain sponsor risk, apply recommendation, and next action from one page."
      >
        <div className="inline-actions">
          <Link className="btn btn-secondary" href="#resume-recommendation">
            Jump to Resume Recommendation
          </Link>
          <Link className="btn btn-secondary" href="#feedback-actions">
            Jump to Feedback Action
          </Link>
          <Link className="btn btn-secondary" href="/notifications">
            Next: Notifications & Digest
          </Link>
          <Link className="btn btn-secondary" href="/archive">
            Next: Export & Archive
          </Link>
        </div>
      </Panel>

      <ClassLabelHero
        title={job.title}
        company={job.company}
        location={job.location}
        classLabel={job.classLabel}
        classLabelIsPlaceholder={job.classLabelIsPlaceholder}
        overallScore={job.overallScore}
        overallScoreIsPlaceholder={job.overallScoreIsPlaceholder}
        sponsorStatus={job.sponsorshipStatus}
        bestResume={job.resumeRecommendation.recommendedVariant}
        bestResumeIsPlaceholder={job.resumeRecommendation.isPlaceholder}
        applyLink={job.applyLink}
      />

      <Panel
        title="Decision Narrative"
        subtitle="The core recommendation summary to support apply/skip decisions."
      >
        <p>{job.summary}</p>
        <p className="meta-line">
          <strong>Summary source:</strong> {job.summarySource}
        </p>
        {job.summarySource === "fallback" && (
          <StateNotice
            tone="placeholder"
            title="Summary is in fallback mode"
            detail="Decision/extraction summary fields are incomplete; showing best available narrative."
            inline
          />
        )}
      </Panel>

      <Panel
        title="Apply Recommendation Snapshot"
        subtitle="Fast answer: why this job is or is not worth applying to."
      >
        <div className="meta-grid-2">
          <div>
            <p className="section-label">Positive Signals</p>
            <ul className="evidence-list">
              {job.topReasons.slice(0, 3).length === 0 && (
                <li>
                  <StateNotice tone="placeholder" title="Positive signals pending" inline />
                </li>
              )}
              {job.topReasons.slice(0, 3).map((reason) => (
                <li key={`positive-${reason}`}>{reason}</li>
              ))}
            </ul>
          </div>
          <div>
            <p className="section-label">Risk Signals</p>
            <ul className="evidence-list">
              {job.redFlags.slice(0, 3).length === 0 && (
                <li>
                  <StateNotice tone="success" title="No major risk flags in current payload" inline />
                </li>
              )}
              {job.redFlags.slice(0, 3).map((flag) => (
                <li key={`risk-${flag}`}>{flag}</li>
              ))}
            </ul>
          </div>
        </div>
        <p className="meta-line">
          <strong>Worth applying signal:</strong>{" "}
          {job.decisionMetadata.worthApplying === null
            ? "Not explicitly provided by backend yet"
            : String(job.decisionMetadata.worthApplying)}
        </p>
      </Panel>

      <div className="detail-layout">
        <div className="detail-column">
          <SponsorEvidencePanel
            status={job.sponsorshipStatus}
            confidence={job.sponsorConfidence}
            evidenceSpans={job.sponsorEvidenceSpans}
            isPlaceholder={job.sponsorEvidenceIsPlaceholder}
          />

          <ScoreBreakdownCard breakdown={job.scoreBreakdown} placeholder={job.scoreBreakdownPlaceholder} />

          <TopReasonsPanel
            reasons={job.topReasons}
            weakAreas={job.weakAreas}
            missingAreas={job.missingAreas}
          />

          <Panel title="Skills & Fit Surfaces">
            <p className="section-label">Required Skills</p>
            <ul className="evidence-list">
              {job.requiredSkills.length === 0 && (
                <li>
                  <StateNotice tone="empty" title="No required skills returned" inline />
                </li>
              )}
              {job.requiredSkills.map((skill) => (
                <li key={`required-${skill}`}>{skill}</li>
              ))}
            </ul>

            <p className="section-label">Preferred Skills</p>
            <ul className="evidence-list">
              {job.preferredSkills.length === 0 && (
                <li>
                  <StateNotice tone="empty" title="No preferred skills returned" inline />
                </li>
              )}
              {job.preferredSkills.map((skill) => (
                <li key={`preferred-${skill}`}>{skill}</li>
              ))}
            </ul>

            {job.skillsArePlaceholder && (
              <StateNotice
                tone="placeholder"
                title="Skill categories are provisional"
                detail="Required/preferred split is inferred from available extraction fields."
                inline
              />
            )}

            <p className="meta-line">
              <strong>Domains:</strong> {job.domains.join(", ") || "N/A"}
            </p>
            <p className="meta-line">
              <strong>Tech stack:</strong> {job.techStack.join(", ") || "N/A"}
            </p>
          </Panel>
        </div>

        <div className="detail-column">
          <ResumeRecommendationCard
            anchorId="resume-recommendation"
            recommendation={job.resumeRecommendation}
          />

          <RedFlagPanel flags={job.redFlags} />

          <Panel
            title="Notification Context"
            subtitle="How this job maps to alert/digest behavior."
          >
            <div className="kv-grid">
              <p>
                <strong>Alert eligibility:</strong> {job.notificationReadiness.alertEligibility}
              </p>
              <p>
                <strong>Digest inclusion:</strong> {job.notificationReadiness.digestInclusion}
              </p>
              <p>
                <strong>Mode impact:</strong> {job.notificationReadiness.modeImpact}
              </p>
            </div>

            <p className="section-label">Recent Notification History</p>
            {job.notificationReadiness.recentHistory.length === 0 && (
              <StateNotice tone="empty" title="No notification records for this job" inline />
            )}
            {job.notificationReadiness.recentHistory.length > 0 && (
              <ul className="evidence-list">
                {job.notificationReadiness.recentHistory.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            )}

            {job.notificationReadiness.isPlaceholder && (
              <StateNotice
                tone="placeholder"
                title="Notification history is partially derived"
                detail="Per-job notification linkage is not fully exposed by backend contracts yet."
                inline
              />
            )}
          </Panel>

          <Panel title="Feedback Actions">
            <FeedbackActionsPanel
              jobId={job.id}
              recommendedResumeId={job.resumeRecommendation.recommendedResumeId}
              initialHistory={job.feedbackContext.history}
              endpointStatus={job.feedbackContext.endpointStatus}
            />
            {job.feedbackContext.historyIsPlaceholder && (
              <StateNotice
                tone="placeholder"
                title="Feedback history is provisional"
                detail="Current history is partial or fallback-derived."
                inline
              />
            )}
          </Panel>

          <Panel
            title="Feedback Outcome Summary"
            subtitle="Recent action outcomes for retrospective and trend tracking."
          >
            <FeedbackOutcomeSummaryCard summary={job.feedbackSummary} compact />
          </Panel>
        </div>
      </div>

      <Panel
        title="History & Change View"
        subtitle="Latest vs previous recommendation signals and recent processing timeline."
      >
        <div className="inline-actions">
          <Link className="btn btn-secondary" href="/archive">
            Open Archive Snapshot Center
          </Link>
        </div>
        <JobHistoryChangePanel history={job.historyView} />
      </Panel>

      <Panel title="Realism Notes">
        <ul className="evidence-list">
          {job.realismNotes.length === 0 && (
            <li>
              <StateNotice tone="empty" title="No realism notes returned" inline />
            </li>
          )}
          {job.realismNotes.map((note) => (
            <li key={note}>{note}</li>
          ))}
        </ul>
      </Panel>

      <Panel title="Extraction & Decision Metadata">
        <div className="meta-grid-2">
          <div>
            <p className="section-label">Extraction Metadata</p>
            <div className="kv-grid">
              <p>
                <strong>Has extraction:</strong> {String(job.extractionMetadata.hasExtraction)}
              </p>
              <p>
                <strong>Has raw text:</strong> {String(job.extractionMetadata.hasRawText)}
              </p>
              <p>
                <strong>Extraction method:</strong> {job.extractionMetadata.extractionMethod ?? "N/A"}
              </p>
              <p>
                <strong>Extractor version:</strong> {job.extractionMetadata.extractorVersion ?? "N/A"}
              </p>
              <p>
                <strong>Pipeline version:</strong> {job.extractionMetadata.pipelineVersion ?? "N/A"}
              </p>
              <p>
                <strong>Evidence count:</strong> {job.extractionMetadata.evidenceCount ?? "N/A"}
              </p>
              <p>
                <strong>Last processed:</strong> {job.extractionMetadata.lastProcessedAt ?? "N/A"}
              </p>
            </div>
          </div>

          <div>
            <p className="section-label">Decision Metadata</p>
            <div className="kv-grid">
              <p>
                <strong>Decision source:</strong> {job.decisionMetadata.decisionSource}
              </p>
              <p>
                <strong>Scoring version:</strong> {job.decisionMetadata.scoringVersion ?? "N/A"}
              </p>
              <p>
                <strong>Priority:</strong> {job.decisionMetadata.priority ?? "N/A"}
              </p>
              <p>
                <strong>Worth applying:</strong>{" "}
                {job.decisionMetadata.worthApplying === null
                  ? "N/A"
                  : String(job.decisionMetadata.worthApplying)}
              </p>
              <p>
                <strong>Scored at:</strong> {job.decisionMetadata.scoredAt ?? "N/A"}
              </p>
              <p>
                <strong>Extraction status:</strong> {job.decisionMetadata.extractionStatus ?? "N/A"}
              </p>
            </div>
          </div>
        </div>
      </Panel>

      <Panel title="Raw Notes / Contract Explanations">
        {job.rawNotes.length === 0 && (
          <StateNotice
            tone="empty"
            title="No raw notes returned"
            detail="Raw backend notes are optional and may be omitted."
            inline
          />
        )}
        {job.rawNotes.length > 0 && (
          <ul className="evidence-list">
            {job.rawNotes.map((note) => (
              <li key={note}>{note}</li>
            ))}
          </ul>
        )}
      </Panel>
    </div>
  );
}
