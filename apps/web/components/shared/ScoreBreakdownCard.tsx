import { Panel } from "@/components/shared/Panel";
import { ScoreBreakdown } from "@/components/shared/ScoreBreakdown";
import { StateNotice } from "@/components/shared/StateNotice";
import type { ScoreBreakdownVM } from "@/lib/types/view-models";

interface ScoreBreakdownCardProps {
  breakdown: ScoreBreakdownVM | null;
  placeholder: string | null;
}

export function ScoreBreakdownCard({ breakdown, placeholder }: ScoreBreakdownCardProps): JSX.Element {
  return (
    <Panel title="Score Breakdown">
      {breakdown ? (
        <ScoreBreakdown breakdown={breakdown} />
      ) : (
        <StateNotice
          tone="placeholder"
          title="Score breakdown unavailable"
          detail={placeholder ?? "Score dimensions are not available from current payload."}
          inline
        />
      )}
    </Panel>
  );
}
