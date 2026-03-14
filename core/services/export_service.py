"""
Export / archive foundation (Phase 9).

Purpose:
- Keep export logic inside shared core services
- Provide archive-ready JSON/CSV/Markdown payloads
- Remain personal-first while adding low-risk multi-user readiness hooks
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
import io
import json
from pathlib import Path
from typing import Callable, Protocol

from sqlalchemy import func
from sqlalchemy.orm import Session

from infra.db.models.job import Job
from infra.db.models.notification import Digest
from infra.db.models.scoring import JobScore
from infra.db.models.user import FeedbackEvent


class ExportRenderer(Protocol):
    def render(
        self,
        *,
        target: str,
        user_id: str,
        generated_at: datetime,
        rows: list[dict],
        metadata: dict,
    ) -> str:
        """Render export rows into one output string."""


@dataclass
class ExportArtifact:
    target: str
    export_format: str
    user_id: str
    generated_at: datetime
    filename: str
    mime_type: str
    content: str
    row_count: int
    metadata: dict


class JsonRenderer:
    def render(
        self,
        *,
        target: str,
        user_id: str,
        generated_at: datetime,
        rows: list[dict],
        metadata: dict,
    ) -> str:
        return json.dumps(
            {
                "target": target,
                "user_id": user_id,
                "generated_at": generated_at.isoformat(),
                "metadata": metadata,
                "records": rows,
            },
            ensure_ascii=False,
            indent=2,
            default=str,
        )


class CsvRenderer:
    def render(
        self,
        *,
        target: str,
        user_id: str,
        generated_at: datetime,
        rows: list[dict],
        metadata: dict,
    ) -> str:
        if not rows:
            return "target,user_id,generated_at\n" f"{target},{user_id},{generated_at.isoformat()}\n"

        fieldnames = _csv_fieldnames(rows)
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: _to_scalar(v) for k, v in row.items()})
        return buf.getvalue()


class MarkdownRenderer:
    def render(
        self,
        *,
        target: str,
        user_id: str,
        generated_at: datetime,
        rows: list[dict],
        metadata: dict,
    ) -> str:
        lines = [
            f"# Export: {target}",
            "",
            f"- user_id: `{user_id}`",
            f"- generated_at: `{generated_at.isoformat()}`",
            f"- row_count: `{len(rows)}`",
        ]
        if metadata:
            lines.append(f"- metadata: `{json.dumps(metadata, default=str, ensure_ascii=False)}`")

        if not rows:
            lines.extend(["", "_No rows available for this export target._"])
            return "\n".join(lines)

        columns = list(rows[0].keys())
        lines.extend(
            [
                "",
                "| " + " | ".join(columns) + " |",
                "| " + " | ".join(["---"] * len(columns)) + " |",
            ]
        )
        for row in rows:
            values = [_to_markdown_cell(row.get(col)) for col in columns]
            lines.append("| " + " | ".join(values) + " |")
        return "\n".join(lines)


class ExportService:
    """Builds export payloads for archive/review/demo handoff."""

    def __init__(self, db: Session, user_id: str = "default"):
        self.db = db
        self.user_id = user_id or "default"
        self._renderers: dict[str, ExportRenderer] = {
            "json": JsonRenderer(),
            "csv": CsvRenderer(),
            "markdown": MarkdownRenderer(),
        }
        self._target_loaders: dict[str, Callable[[int], tuple[list[dict], dict]]] = {
            "decisions": self._load_decisions,
            "digest": self._load_digest,
            "feedback": self._load_feedback,
            "portfolio_snapshot": self._load_portfolio_snapshot,
        }

    def build_export(self, target: str, export_format: str, limit: int = 100) -> ExportArtifact:
        normalized_target = target.strip().lower()
        normalized_format = export_format.strip().lower()

        if normalized_target not in self._target_loaders:
            raise ValueError(f"Unsupported export target: {target}")
        if normalized_format not in self._renderers:
            raise ValueError(f"Unsupported export format: {export_format}")

        generated_at = datetime.utcnow()
        rows, metadata = self._target_loaders[normalized_target](limit)
        content = self._renderers[normalized_format].render(
            target=normalized_target,
            user_id=self.user_id,
            generated_at=generated_at,
            rows=rows,
            metadata=metadata,
        )

        ext = "md" if normalized_format == "markdown" else normalized_format
        filename = (
            f"jobradar_{normalized_target}_{self.user_id}_"
            f"{generated_at.strftime('%Y%m%dT%H%M%SZ')}.{ext}"
        )
        return ExportArtifact(
            target=normalized_target,
            export_format=normalized_format,
            user_id=self.user_id,
            generated_at=generated_at,
            filename=filename,
            mime_type=_mime_type_for(normalized_format),
            content=content,
            row_count=len(rows),
            metadata=metadata,
        )

    def write_artifact(self, artifact: ExportArtifact, output_dir: str) -> str:
        """Persist artifact to disk for archive-ready handoff."""
        base = Path(output_dir).expanduser().resolve()
        base.mkdir(parents=True, exist_ok=True)
        output_path = base / artifact.filename
        output_path.write_text(artifact.content, encoding="utf-8")
        return str(output_path)

    # ------------------------------------------------------------------
    # Target loaders
    # ------------------------------------------------------------------

    def _load_decisions(self, limit: int) -> tuple[list[dict], dict]:
        rows: list[dict] = []
        results = (
            self.db.query(JobScore, Job)
            .join(Job, Job.id == JobScore.job_id)
            .filter(
                JobScore.user_id == self.user_id,
                Job.owner_user_id == self.user_id,
            )
            .order_by(JobScore.scored_at.desc())
            .limit(limit)
            .all()
        )
        for score, job in results:
            rows.append(
                {
                    "job_id": score.job_id,
                    "title": job.title,
                    "company": job.company_name,
                    "classification": score.classification_label,
                    "overall_score": round(score.total_score or 0.0, 4),
                    "worth_applying": bool(score.worth_applying),
                    "best_resume_variant": score.recommended_resume_variant,
                    "sponsorship_status": job.sponsorship_status,
                    "apply_url": job.apply_url or job.source_url,
                    "scored_at": score.scored_at.isoformat() if score.scored_at else None,
                }
            )
        metadata = {"kind": "decision_export", "limit": limit}
        return rows, metadata

    def _load_digest(self, limit: int) -> tuple[list[dict], dict]:
        digest = (
            self.db.query(Digest)
            .filter(Digest.user_id == self.user_id)
            .order_by(Digest.generated_at.desc())
            .first()
        )
        if not digest:
            return [], {"kind": "digest_export", "status": "no_digest"}

        payload = digest.payload_json or {}
        rows: list[dict] = []
        for bucket_key in ("qualified_entries", "stretch_entries"):
            bucket = "qualified" if bucket_key == "qualified_entries" else "stretch"
            for entry in payload.get(bucket_key, [])[:max(limit, 1)]:
                rows.append(
                    {
                        "digest_id": digest.id,
                        "bucket": bucket,
                        "job_id": entry.get("job_id"),
                        "title": entry.get("title"),
                        "company": entry.get("company"),
                        "classification": entry.get("classification"),
                        "overall_score": entry.get("overall_score"),
                        "best_resume": entry.get("best_resume"),
                        "sponsorship_status": entry.get("sponsorship_status"),
                        "top_reasons": ", ".join(entry.get("top_reasons", [])[:3]),
                    }
                )

        metadata = {
            "kind": "digest_export",
            "digest_id": digest.id,
            "period_start": digest.period_start.isoformat() if digest.period_start else None,
            "period_end": digest.period_end.isoformat() if digest.period_end else None,
            "generated_at": digest.generated_at.isoformat() if digest.generated_at else None,
            "qualified_count": digest.qualified_count,
            "stretch_count": digest.stretch_count,
            "low_chance_count": digest.low_chance_count,
            "blocked_count": digest.blocked_count,
        }
        return rows, metadata

    def _load_feedback(self, limit: int) -> tuple[list[dict], dict]:
        events = (
            self.db.query(FeedbackEvent)
            .filter(FeedbackEvent.user_id == self.user_id)
            .order_by(FeedbackEvent.created_at.desc())
            .limit(limit)
            .all()
        )
        rows = [
            {
                "event_id": event.id,
                "job_id": event.job_id,
                "event_type": event.action,
                "stage": event.stage,
                "resume_used": event.resume_used,
                "score_snapshot": event.score_snapshot,
                "classification_snapshot": event.classification_snapshot,
                "notes": event.notes,
                "created_at": event.created_at.isoformat() if event.created_at else None,
            }
            for event in events
        ]
        metadata = {"kind": "feedback_export", "limit": limit}
        return rows, metadata

    def _load_portfolio_snapshot(self, limit: int) -> tuple[list[dict], dict]:
        jobs_total = (
            self.db.query(func.count(Job.id))
            .filter(Job.owner_user_id == self.user_id)
            .scalar()
        ) or 0
        scores_total = (
            self.db.query(func.count(JobScore.id))
            .filter(JobScore.user_id == self.user_id)
            .scalar()
        ) or 0
        feedback_total = (
            self.db.query(func.count(FeedbackEvent.id))
            .filter(FeedbackEvent.user_id == self.user_id)
            .scalar()
        ) or 0

        class_counts = (
            self.db.query(JobScore.classification_label, func.count(JobScore.id))
            .filter(JobScore.user_id == self.user_id)
            .group_by(JobScore.classification_label)
            .all()
        )

        top_scores = (
            self.db.query(JobScore, Job)
            .join(Job, Job.id == JobScore.job_id)
            .filter(
                JobScore.user_id == self.user_id,
                Job.owner_user_id == self.user_id,
            )
            .order_by(JobScore.total_score.desc())
            .limit(min(limit, 10))
            .all()
        )

        rows: list[dict] = [
            {"section": "summary", "metric": "jobs_total", "value": jobs_total},
            {"section": "summary", "metric": "scores_total", "value": scores_total},
            {"section": "summary", "metric": "feedback_total", "value": feedback_total},
        ]
        for label, count in class_counts:
            rows.append(
                {
                    "section": "classification_count",
                    "metric": label or "unknown",
                    "value": count,
                }
            )
        for idx, (score, job) in enumerate(top_scores, start=1):
            rows.append(
                {
                    "section": "top_scored_job",
                    "metric": f"rank_{idx}",
                    "value": round(score.total_score or 0.0, 4),
                    "job_id": job.id,
                    "title": job.title,
                    "company": job.company_name,
                    "classification": score.classification_label,
                }
            )

        metadata = {"kind": "portfolio_snapshot_export"}
        return rows, metadata


def _csv_fieldnames(rows: list[dict]) -> list[str]:
    keys: list[str] = []
    seen: set[str] = set()
    for row in rows:
        for key in row.keys():
            if key in seen:
                continue
            seen.add(key)
            keys.append(key)
    return keys


def _to_scalar(value):
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False, default=str)
    return value


def _to_markdown_cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False, default=str).replace("|", "\\|")
    return str(value).replace("|", "\\|")


def _mime_type_for(export_format: str) -> str:
    if export_format == "json":
        return "application/json"
    if export_format == "csv":
        return "text/csv"
    if export_format == "markdown":
        return "text/markdown"
    return "text/plain"
