import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";

export default function ResumesLoading(): JSX.Element {
  return (
    <div className="page-stack">
      <Panel title="Loading Resumes">
        <StateNotice
          tone="info"
          title="Loading resume manager..."
          detail="Fetching resume inventory and variant metadata."
        />
      </Panel>
    </div>
  );
}
