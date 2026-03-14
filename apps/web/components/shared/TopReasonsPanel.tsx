import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";

interface TopReasonsPanelProps {
  reasons: string[];
  weakAreas: string[];
  missingAreas: string[];
}

export function TopReasonsPanel({ reasons, weakAreas, missingAreas }: TopReasonsPanelProps): JSX.Element {
  return (
    <Panel title="Decision Reasons & Gap Analysis">
      <p className="section-label">Top Reasons</p>
      <ul className="evidence-list">
        {reasons.length === 0 && (
          <li>
            <StateNotice
              tone="placeholder"
              title="Top reasons unavailable"
              detail="Decision explanation fields are not fully populated yet."
              inline
            />
          </li>
        )}
        {reasons.map((reason) => (
          <li key={reason}>{reason}</li>
        ))}
      </ul>

      <p className="section-label">Weak Areas</p>
      <ul className="evidence-list">
        {weakAreas.length === 0 && (
          <li>
            <StateNotice tone="empty" title="No weak areas detected" inline />
          </li>
        )}
        {weakAreas.map((area) => (
          <li key={area}>{area}</li>
        ))}
      </ul>

      <p className="section-label">Missing Areas</p>
      <ul className="evidence-list">
        {missingAreas.length === 0 && (
          <li>
            <StateNotice tone="empty" title="No missing areas returned" inline />
          </li>
        )}
        {missingAreas.map((area) => (
          <li key={area}>{area}</li>
        ))}
      </ul>
    </Panel>
  );
}
