import { Panel } from "@/components/shared/Panel";
import { RedFlagList } from "@/components/shared/RedFlagList";

interface RedFlagPanelProps {
  flags: string[];
}

export function RedFlagPanel({ flags }: RedFlagPanelProps): JSX.Element {
  return (
    <Panel title="Red Flags">
      <RedFlagList flags={flags} />
    </Panel>
  );
}
