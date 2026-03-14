import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";

export default function NotificationsLoading(): JSX.Element {
  return (
    <div className="page-stack">
      <Panel title="Loading Notifications">
        <StateNotice
          tone="info"
          title="Loading notifications center..."
          detail="Gathering latest digest, alert history, and mode context."
        />
      </Panel>
    </div>
  );
}
