import type { SponsorshipStatus } from "@/lib/types/contracts";

interface SponsorStatusBadgeProps {
  status: SponsorshipStatus;
}

const STATUS_LABELS: Record<SponsorshipStatus, string> = {
  confirmed: "Sponsor Confirmed",
  likely: "Likely Sponsor",
  unknown: "Sponsor Unknown",
  unlikely: "Unlikely Sponsor",
  denied: "Sponsor Denied"
};

const STATUS_STYLE: Record<SponsorshipStatus, string> = {
  confirmed: "badge-sponsor-confirmed",
  likely: "badge-sponsor-likely",
  unknown: "badge-sponsor-unknown",
  unlikely: "badge-sponsor-unlikely",
  denied: "badge-sponsor-denied"
};

export function SponsorStatusBadge({ status }: SponsorStatusBadgeProps): JSX.Element {
  return <span className={`badge ${STATUS_STYLE[status]}`}>{STATUS_LABELS[status]}</span>;
}
