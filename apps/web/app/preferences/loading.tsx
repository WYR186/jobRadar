import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";

export default function PreferencesLoading(): JSX.Element {
  return (
    <div className="page-stack">
      <Panel title="Loading Preferences">
        <StateNotice
          tone="info"
          title="Loading preferences..."
          detail="Loading filters, risk settings, and notification configuration."
        />
      </Panel>
    </div>
  );
}
