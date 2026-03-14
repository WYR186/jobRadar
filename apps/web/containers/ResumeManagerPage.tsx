import { DataStatusBanner } from "@/components/shared/DataStatusBanner";
import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";
import type { ApiResult } from "@/lib/types/api-results";
import type { ResumeItemVM } from "@/lib/types/view-models";

interface ResumeManagerPageProps {
  result: ApiResult<ResumeItemVM[]>;
}

export function ResumeManagerPage({ result }: ResumeManagerPageProps): JSX.Element {
  if (!result.ok) {
    return (
      <div className="page-stack">
        <Panel title="Resume Manager Unavailable">
          <StateNotice
            tone="error"
            title="Failed to load resume list"
            detail={result.error}
          />
        </Panel>
      </div>
    );
  }

  const resumes = result.data;

  return (
    <div className="page-stack">
      <DataStatusBanner source={result.source} warning={result.warning} />

      <Panel
        title="Resume Manager"
        subtitle="Keep multiple resume variants ready for fast recommendation routing."
      >
        <div className="upload-placeholder">
          <p className="section-label">Upload Entry Placeholder</p>
          <p>Drag-and-drop upload flow will connect to `/resumes/upload` in the next phase.</p>
        </div>
      </Panel>

      <Panel title="Resume List">
        <div className="resume-grid">
          {resumes.map((resume) => (
            <article key={resume.id} className="resume-card">
              <header>
                <h3>{resume.fileName}</h3>
                <span className={`badge ${resume.status === "active" ? "badge-qualified" : "badge-low"}`}>
                  {resume.status}
                </span>
              </header>
              <p className="meta-line">
                <strong>Type:</strong> {resume.variant.toUpperCase()}
              </p>
              <p className="meta-line">
                <strong>Last Updated:</strong> {new Date(resume.updatedAt).toLocaleString()}
              </p>
              <p className="meta-line">
                <strong>Target Roles:</strong> {resume.targetRoles.join(", ") || "Placeholder"}
              </p>
              <p className="meta-line">
                <strong>Skills:</strong> {resume.skillTags.join(", ") || "Placeholder"}
              </p>
              <p className="meta-line">
                <strong>Experience:</strong>{" "}
                {resume.yearsExperience === null ? "N/A" : `${resume.yearsExperience} years`}
              </p>
              {resume.dataCompletenessNotes.map((note) => (
                <p key={note} className="meta-line">
                  <strong>Note:</strong> {note}
                </p>
              ))}
            </article>
          ))}
        </div>
        {resumes.length === 0 && (
          <StateNotice
            tone="empty"
            title="No resumes found"
            detail="Upload at least one resume variant to enable route recommendations."
            inline
          />
        )}
      </Panel>

      <Panel title="Simple Preview Metadata Area">
        <StateNotice
          tone="placeholder"
          title="Preview module not implemented yet"
          detail="Future work: inline PDF preview, extracted bullets, and section-level diff against requirements."
          inline
        />
      </Panel>
    </div>
  );
}
