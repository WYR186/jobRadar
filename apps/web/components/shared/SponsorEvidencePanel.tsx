import { Panel } from "@/components/shared/Panel";
import { SponsorStatusBadge } from "@/components/shared/SponsorStatusBadge";
import { StateNotice } from "@/components/shared/StateNotice";
import type { SponsorshipStatus } from "@/lib/types/contracts";

interface SponsorEvidencePanelProps {
  status: SponsorshipStatus;
  confidence: number | null;
  evidenceSpans: string[];
  isPlaceholder: boolean;
}

export function SponsorEvidencePanel({
  status,
  confidence,
  evidenceSpans,
  isPlaceholder
}: SponsorEvidencePanelProps): JSX.Element {
  return (
    <Panel title="Sponsor Status & Evidence">
      <div className="job-card-badges">
        <SponsorStatusBadge status={status} />
        {confidence !== null && <span className="chip">confidence {Math.round(confidence * 100)}%</span>}
      </div>

      <ul className="evidence-list">
        {evidenceSpans.length === 0 && (
          <li>
            <StateNotice
              tone="placeholder"
              title="Sponsor evidence spans unavailable"
              detail="Showing sponsor verdict without direct textual evidence snippets."
              inline
            />
          </li>
        )}
        {evidenceSpans.map((span) => (
          <li key={span}>{span}</li>
        ))}
      </ul>

      {isPlaceholder && (
        <StateNotice
          tone="placeholder"
          title="Partial evidence mode"
          detail="Evidence spans are partial; currently showing best available extraction signals."
          inline
        />
      )}
    </Panel>
  );
}
