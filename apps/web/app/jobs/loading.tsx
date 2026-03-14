import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";

export default function JobsLoading(): JSX.Element {
  return (
    <div className="page-stack">
      <Panel title="Loading Jobs">
        <StateNotice
          tone="info"
          title="Loading jobs decision list..."
          detail="Fetching latest jobs, scoring signals, and sponsor context."
        />
      </Panel>
    </div>
  );
}
