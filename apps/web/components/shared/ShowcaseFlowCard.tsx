import Link from "next/link";
import { Panel } from "@/components/shared/Panel";

interface ShowcaseStep {
  label: string;
  href: string;
  note: string;
}

interface ShowcaseFlowCardProps {
  representativeJobId: string | null;
}

export function ShowcaseFlowCard({ representativeJobId }: ShowcaseFlowCardProps): JSX.Element {
  const jobHref = representativeJobId ? `/jobs/${representativeJobId}` : "/jobs";

  const steps: ShowcaseStep[] = [
    {
      label: "1. Dashboard Overview",
      href: "/",
      note: "Start with action-needed and sponsor-sensitive highlights."
    },
    {
      label: "2. Decision Jobs List",
      href: "/jobs",
      note: "Show ranked opportunities with class label, score, and best resume."
    },
    {
      label: "3. Showcase Job Detail",
      href: jobHref,
      note: "Open a representative job to explain sponsor evidence and decision rationale."
    },
    {
      label: "4. Resume Recommendation",
      href: `${jobHref}#resume-recommendation`,
      note: "Explain recommended resume route and alternatives."
    },
    {
      label: "5. Notifications & Digest",
      href: "/notifications",
      note: "Demonstrate alert/digest loop and signal prioritization."
    },
    {
      label: "6. Feedback Action",
      href: `${jobHref}#feedback-actions`,
      note: "Close loop by recording applied/skip/interview outcomes."
    },
    {
      label: "7. Export & Archive Review",
      href: "/archive",
      note: "Show export previews, digest snapshots, and archive-ready decision summaries."
    }
  ];

  return (
    <Panel
      id="showcase-flow"
      title="Showcase Flow"
      subtitle="Recommended demo path for reviewer-friendly storytelling."
    >
      <ol className="decision-list">
        {steps.map((step) => (
          <li key={step.label}>
            <strong>{step.label}</strong>
            <p className="meta-line">{step.note}</p>
            <div className="inline-actions">
              <Link className="btn btn-secondary" href={step.href}>
                Open Step
              </Link>
            </div>
          </li>
        ))}
      </ol>
    </Panel>
  );
}
