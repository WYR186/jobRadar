import type { NotificationMode } from "@/lib/types/view-models";

interface NotificationModeCardProps {
  mode: NotificationMode;
}

const MODE_TEXT: Record<NotificationMode, string> = {
  "real-time": "Immediate alerts for high-signal jobs.",
  digest: "Batch updates suitable for low-noise review windows.",
  hybrid: "Immediate alerts plus digest summary for triage."
};

export function NotificationModeCard({ mode }: NotificationModeCardProps): JSX.Element {
  return (
    <article className="mode-card">
      <p className="eyebrow">Current Mode</p>
      <h3>{mode}</h3>
      <p>{MODE_TEXT[mode]}</p>
    </article>
  );
}
