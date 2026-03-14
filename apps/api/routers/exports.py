"""Export / archive API routes — Phase 9 foundation."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from apps.api.dependencies import get_session, get_user_scope
from core.services.export_service import ExportService
from core.services.user_scope import UserScope
from infra.config import get_settings

router = APIRouter()

SUPPORTED_TARGETS = ("decisions", "digest", "feedback", "portfolio_snapshot")
SUPPORTED_FORMATS = ("json", "csv", "markdown")


@router.get("/targets", summary="List supported export targets/formats")
def list_export_capabilities():
    settings = get_settings()
    return {
        "enabled": settings.enable_export_api,
        "targets": SUPPORTED_TARGETS,
        "formats": SUPPORTED_FORMATS,
        "default_archive_dir": settings.export_archive_dir,
    }


@router.get("/{target}", summary="Generate export payload for one target")
def export_target(
    target: str,
    export_format: str = Query("json", alias="format"),
    limit: int = Query(100, ge=1, le=500),
    persist: bool = Query(False, description="Write export artifact to archive dir"),
    output_dir: str | None = Query(None, description="Optional output directory override"),
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    settings = get_settings()
    if not settings.enable_export_api:
        raise HTTPException(status_code=404, detail="Export API disabled by configuration")

    svc = ExportService(db, user_id=user_scope.user_id)
    try:
        artifact = svc.build_export(target=target, export_format=export_format, limit=limit)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    persisted_path = None
    if persist:
        base_dir = output_dir or settings.export_archive_dir
        persisted_path = svc.write_artifact(artifact, output_dir=base_dir)

    return {
        "target": artifact.target,
        "format": artifact.export_format,
        "filename": artifact.filename,
        "mime_type": artifact.mime_type,
        "user_scope": artifact.user_id,
        "generated_at": artifact.generated_at,
        "row_count": artifact.row_count,
        "metadata": artifact.metadata,
        "persisted_path": persisted_path,
        "content": artifact.content,
    }
