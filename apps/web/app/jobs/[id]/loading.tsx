import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";

export default function JobDetailLoading(): JSX.Element {
  return (
    <div className="page-stack">
      <Panel title="Loading Job Detail">
        <StateNotice
          tone="info"
          title="Loading flagship decision detail..."
          detail="Preparing sponsor risk, score breakdown, and evidence sections."
        />
      </Panel>
    </div>
  );
}
