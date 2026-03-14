import Link from "next/link";
import { DataStatusBanner } from "@/components/shared/DataStatusBanner";
import { FeedbackOutcomeSummaryCard } from "@/components/shared/FeedbackOutcomeSummaryCard";
import { LabelBadge } from "@/components/shared/LabelBadge";
import { Panel } from "@/components/shared/Panel";
import { ResumeBadge } from "@/components/shared/ResumeBadge";
import { SponsorStatusBadge } from "@/components/shared/SponsorStatusBadge";
import { StateNotice } from "@/components/shared/StateNotice";
import type { ApiResult } from "@/lib/types/api-results";
import type { ExportArchiveCenterVM } from "@/lib/types/view-models";

interface ArchivePageProps {
  result: ApiResult<ExportArchiveCenterVM>;
}

export function ArchivePage({ result }: ArchivePageProps): JSX.Element {
  if (!result.ok) {
    return (
      <div className="page-stack">
        <Panel title="Export & Archive Center Unavailable">
          <StateNotice
            tone="error"
            title="Failed to load export/archive data"
            detail={result.error}
          />
        </Panel>
      </div>
    );
  }

  const center = result.data;

  return (
    <div className="page-stack">
      <DataStatusBanner source={result.source} warning={result.warning} />

      <Panel
        title="Export & Archive Center"
        subtitle="Preview export artifacts and archive snapshots without pretending to be a document management system."
      >
        <div className="inline-actions">
          <Link className="btn btn-secondary" href="/">
            Back to Dashboard
          </Link>
          <Link className="btn btn-secondary" href="/jobs">
            Back to Jobs List
          </Link>
          <Link className="btn btn-secondary" href="/notifications">
            Back to Notifications
          </Link>
        </div>
        <p className="meta-line">{center.latestVsArchiveHint}</p>
      </Panel>

      <Panel
        title="Exported Decision Summaries"
        subtitle="Lightweight preview for review/demo/archive workflows."
      >
        {center.latestExport && (
          <article className="overview-card">
            <p className="section-label">Latest Export</p>
            <p>
              <strong>{center.latestExport.exportId}</strong>
            </p>
            <p className="meta-line">
              <strong>Format / Scope:</strong> {center.latestExport.format} / {center.latestExport.scope}
            </p>
            <p className="meta-line">
              <strong>Generated:</strong> {new Date(center.latestExport.generatedAt).toLocaleString()}
            </p>
            <p className="meta-line">
              <strong>Items:</strong> {center.latestExport.itemCount ?? "Pending"}
            </p>
            {center.latestExport.downloadUrl ? (
              <a className="btn btn-secondary" href={center.latestExport.downloadUrl} target="_blank" rel="noreferrer">
                Open Export Artifact
              </a>
            ) : (
              <StateNotice
                tone="placeholder"
                title="Download URL not exposed yet"
                detail="Current export view is preview-first and backend download links are optional."
                inline
              />
            )}
          </article>
        )}

        {center.exportSummaries.length === 0 && (
          <StateNotice
            tone="empty"
            title="No export summaries available"
            detail="Export records will appear after backend export foundation is enabled."
            inline
          />
        )}

        {center.exportSummaries.length > 0 && (
          <ol className="decision-list">
            {center.exportSummaries.map((summary) => (
              <li key={summary.exportId}>
                <strong>{summary.exportId}</strong> · {summary.format} · {summary.scope}
                <p className="meta-line">
                  <strong>Generated:</strong> {new Date(summary.generatedAt).toLocaleString()} |{" "}
                  <strong>Items:</strong> {summary.itemCount ?? "Pending"}
                </p>
                <p className="meta-line">
                  <strong>Includes:</strong> {summary.includes.join(", ") || "Not specified"}
                </p>
                <ul className="evidence-list">
                  {summary.previewLines.slice(0, 3).map((line) => (
                    <li key={`${summary.exportId}-${line}`}>{line}</li>
                  ))}
                </ul>
              </li>
            ))}
          </ol>
        )}
      </Panel>

      <Panel
        title="Archive Snapshot Previews"
        subtitle="Latest vs archived distinction for decision retrospectives."
      >
        {center.archivedDecisions.length === 0 && (
          <StateNotice
            tone="empty"
            title="No archived decision snapshots"
            detail="Archive snapshots will appear when v8 archive foundation emits records."
            inline
          />
        )}

        {center.archivedDecisions.length > 0 && (
          <div className="jobs-grid">
            {center.archivedDecisions.map((snapshot) => (
              <article key={snapshot.snapshotId} className="job-card">
                <header className="job-card-head">
                  <div>
                    <h3>{snapshot.title}</h3>
                    <p>
                      {snapshot.company} · Archived {new Date(snapshot.archivedAt).toLocaleString()}
                    </p>
                  </div>
                  <div className="job-card-score">
                    <span>Archived Score</span>
                    <strong>{snapshot.score === null ? "Pending" : `${snapshot.score}%`}</strong>
                  </div>
                </header>
                <div className="job-card-badges">
                  <LabelBadge label={snapshot.classLabel} />
                  <SponsorStatusBadge status={snapshot.sponsorshipStatus} />
                  <ResumeBadge variant={snapshot.bestResume} />
                  <span className="chip">{snapshot.source}</span>
                </div>
                <p className="meta-line">
                  <strong>Reason summary:</strong> {snapshot.reasonSummary}
                </p>
                <div className="inline-actions">
                  <Link className="btn btn-secondary" href={`/jobs/${snapshot.jobId}`}>
                    Open Latest Job View
                  </Link>
                </div>
              </article>
            ))}
          </div>
        )}
      </Panel>

      <Panel
        title="Digest Snapshot Archive"
        subtitle="Review current digest and prior digest snapshots side by side."
      >
        {center.digestSnapshots.length === 0 && (
          <StateNotice
            tone="empty"
            title="No digest snapshots available"
            detail="Digest archive will populate after multiple digest cycles."
            inline
          />
        )}
        {center.digestSnapshots.length > 0 && (
          <ol className="decision-list">
            {center.digestSnapshots.map((digest, index) => (
              <li key={digest.digestId}>
                <strong>{index === 0 ? "Latest" : "Archived"}:</strong> {digest.digestId}
                <p className="meta-line">
                  <strong>Generated:</strong> {new Date(digest.generatedAt).toLocaleString()} |{" "}
                  <strong>Items:</strong> {digest.items.length}
                </p>
                <ul className="evidence-list">
                  {digest.items.slice(0, 3).map((item) => (
                    <li key={`${digest.digestId}-${item.jobId}`}>
                      <Link href={`/jobs/${item.jobId}`}>{item.title}</Link> · {item.classLabel} · {item.score}% ·{" "}
                      {item.bestResume}
                    </li>
                  ))}
                </ul>
              </li>
            ))}
          </ol>
        )}
      </Panel>

      <Panel title="Feedback History Summary">
        <FeedbackOutcomeSummaryCard summary={center.feedbackSummary} />
      </Panel>

      <Panel
        title="Future-Ready Boundaries"
        subtitle="Honest scope statement: what works now vs what is prepared for future expansion."
      >
        <div className="meta-grid-2">
          <div>
            <p className="section-label">Current Scope</p>
            <ul className="evidence-list">
              {center.boundaries.currentScope.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
          <div>
            <p className="section-label">Future-Ready</p>
            <ul className="evidence-list">
              {center.boundaries.futureReady.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </div>
        <p className="section-label">Not Supported</p>
        <ul className="evidence-list">
          {center.boundaries.notSupported.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
        <p className="meta-line">
          <strong>Ownership mode:</strong> {center.boundaries.ownershipMode} |{" "}
          <strong>Export support:</strong> {center.boundaries.exportSupport} |{" "}
          <strong>Archive support:</strong> {center.boundaries.archiveSupport}
        </p>
        <div className="chip-row">
          {center.boundaries.featureFlags.map((flag) => (
            <span key={flag.key} className={`chip ${flag.enabled ? "" : "chip-placeholder"}`}>
              {flag.key}: {flag.enabled ? "on" : "off"}
            </span>
          ))}
        </div>
        {center.boundaries.notes.length > 0 && (
          <ul className="evidence-list">
            {center.boundaries.notes.map((note) => (
              <li key={note}>{note}</li>
            ))}
          </ul>
        )}
      </Panel>

      {center.isPlaceholder && (
        <StateNotice
          tone="placeholder"
          title="Export/archive data is partially fallback-derived"
          detail="Current backend may not expose all v8 endpoints; UI keeps preview semantics explicit."
        />
      )}
    </div>
  );
}
