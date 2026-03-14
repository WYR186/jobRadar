import { ScoreBar } from "@/components/shared/ScoreBar";
import type { ScoreBreakdownVM } from "@/lib/types/view-models";

interface ScoreBreakdownProps {
  breakdown: ScoreBreakdownVM;
}

export function ScoreBreakdown({ breakdown }: ScoreBreakdownProps): JSX.Element {
  return (
    <div className="score-grid">
      <ScoreBar label="Sponsorship Fit" value={breakdown.sponsorship} />
      <ScoreBar label="Skill Match" value={breakdown.skillMatch} />
      <ScoreBar label="Domain Match" value={breakdown.domainMatch} />
      <ScoreBar label="Level Match" value={breakdown.levelMatch} />
      <ScoreBar label="Recency" value={breakdown.recency} />

      <div className="reason-list">
        <p>
          <strong>Sponsorship reason:</strong> {breakdown.sponsorshipReason ?? "Not provided yet"}
        </p>
        <p>
          <strong>Skill reason:</strong> {breakdown.skillMatchReason ?? "Not provided yet"}
        </p>
        <p>
          <strong>Resume recommendation reason:</strong>{" "}
          {breakdown.recommendedResumeReason ?? "Not provided yet"}
        </p>
      </div>
    </div>
  );
}
