import type { JobClassLabel } from "@/lib/types/view-models";

interface LabelBadgeProps {
  label: JobClassLabel;
}

const CLASS_TO_STYLE: Record<JobClassLabel, string> = {
  Qualified: "badge-qualified",
  Stretch: "badge-stretch",
  "Low Chance": "badge-low"
};

export function LabelBadge({ label }: LabelBadgeProps): JSX.Element {
  return <span className={`badge ${CLASS_TO_STYLE[label]}`}>{label}</span>;
}
