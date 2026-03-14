import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";

export default function DashboardLoading(): JSX.Element {
  return (
    <div className="page-stack">
      <Panel title="Loading Dashboard">
        <StateNotice
          tone="info"
          title="Loading decision overview..."
          detail="Fetching latest decision, digest, and alert context."
        />
      </Panel>
    </div>
  );
}
