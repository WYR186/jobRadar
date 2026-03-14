import type { ResumeVariant } from "@/lib/types/view-models";

interface ResumeBadgeProps {
  variant: ResumeVariant | "unknown";
}

export function ResumeBadge({ variant }: ResumeBadgeProps): JSX.Element {
  const label = variant === "unknown" ? "Resume TBD" : `${variant.toUpperCase()} Resume`;
  return <span className="badge badge-resume">{label}</span>;
}
