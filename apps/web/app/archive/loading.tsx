import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";

export default function ArchiveLoading(): JSX.Element {
  return (
    <div className="page-stack">
      <Panel title="Loading Export & Archive Center">
        <StateNotice
          tone="info"
          title="Preparing export previews and archive snapshots"
          detail="Collecting latest export summaries, digest snapshots, feedback outcomes, and boundary hints."
        />
      </Panel>
    </div>
  );
}
