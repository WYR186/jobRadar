import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";
import type { ResumeRecommendationVM } from "@/lib/types/view-models";

interface ResumeRecommendationCardProps {
  recommendation: ResumeRecommendationVM;
  anchorId?: string;
}

export function ResumeRecommendationCard({
  recommendation,
  anchorId
}: ResumeRecommendationCardProps): JSX.Element {
  return (
    <Panel id={anchorId} title="Resume Recommendation">
      <p>
        <strong>Recommended Resume:</strong> {recommendation.recommendedVariant.toUpperCase()}
      </p>
      {recommendation.recommendedResumeId && (
        <p className="meta-line">
          <strong>Resume ID:</strong> {recommendation.recommendedResumeId}
        </p>
      )}
      <p className="meta-line">
        <strong>Why this resume:</strong> {recommendation.whyThisResume}
      </p>
      <p className="meta-line">
        <strong>Route summary:</strong> {recommendation.routeScoreSummary}
      </p>
      {recommendation.isPlaceholder && (
        <StateNotice
          tone="placeholder"
          title="Resume route is provisional"
          detail="Recommendation is currently inferred until route score payload is fully available."
          inline
        />
      )}

      <p className="section-label">Alternative Resumes</p>
      <ul className="evidence-list">
        {recommendation.alternatives.length === 0 && (
          <li>
            <StateNotice tone="empty" title="No alternative routes returned" inline />
          </li>
        )}
        {recommendation.alternatives.map((alternative) => (
          <li key={`${alternative.variant}-${alternative.resumeId ?? "na"}`}>
            {alternative.variant.toUpperCase()} | score: {alternative.score === null ? "N/A" : `${alternative.score}%`} | {" "}
            {alternative.active ? "active" : "inactive"}
          </li>
        ))}
      </ul>
    </Panel>
  );
}
