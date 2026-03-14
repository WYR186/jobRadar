import hashlib
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from sqlalchemy.orm import Session

from apps.api.dependencies import get_session, get_user_scope
from core.services.user_scope import UserScope
from infra.db.models.resume import Resume

router = APIRouter()

ALLOWED_VARIANTS = {"swe", "ml", "data", "systems"}
ALLOWED_MIME_TYPES = {
    "text/plain",
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",  # docx
    "application/msword",  # doc
}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post("/upload", summary="Upload a resume")
async def upload_resume(
    variant: str = Form(..., description="Resume variant: swe | ml | data | systems"),
    file: UploadFile = File(...),
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    if variant not in ALLOWED_VARIANTS:
        raise HTTPException(status_code=422, detail=f"variant must be one of: {sorted(ALLOWED_VARIANTS)}")

    content = await file.read()

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Max 5MB.")

    content_hash = hashlib.sha256(content).hexdigest()
    mime_type = file.content_type or "application/octet-stream"

    # Dedup: same content hash means same file
    existing = (
        db.query(Resume)
        .filter(
            Resume.user_id == user_scope.user_id,
            Resume.content_hash == content_hash,
        )
        .first()
    )
    if existing:
        return {
            "resume_id": existing.id,
            "variant": existing.variant,
            "filename": existing.filename,
            "status": "duplicate",
            "message": "Identical file already uploaded",
        }

    resume_id = str(uuid.uuid4())
    raw_text = None
    if mime_type == "text/plain":
        try:
            raw_text = content.decode("utf-8")
        except UnicodeDecodeError:
            raw_text = content.decode("latin-1", errors="replace")

    resume = Resume(
        id=resume_id,
        user_id=user_scope.user_id,
        variant=variant,
        filename=file.filename,
        file_path=f"uploads/resumes/{resume_id}/{file.filename}",
        raw_text=raw_text,
        content_hash=content_hash,
        file_size=len(content),
        mime_type=mime_type,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    return {
        "resume_id": resume_id,
        "variant": variant,
        "filename": file.filename,
        "file_size": len(content),
        "mime_type": mime_type,
        "status": "uploaded",
        "message": "Resume uploaded. Parse queued for future processing.",
        "user_scope": user_scope.user_id,
    }


@router.get("", summary="List all active resumes")
def list_resumes(
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    resumes = (
        db.query(Resume)
        .filter(
            Resume.user_id == user_scope.user_id,
            Resume.is_active == True,
        )
        .order_by(Resume.created_at.desc())
        .all()
    )
    return {
        "user_scope": user_scope.user_id,
        "items": [
            {
                "id": r.id,
                "variant": r.variant,
                "filename": r.filename,
                "file_size": r.file_size,
                "mime_type": r.mime_type,
                "is_active": r.is_active,
                "created_at": r.created_at,
            }
            for r in resumes
        ]
    }


@router.get("/{resume_id}", summary="Get resume detail")
def get_resume(
    resume_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id,
            Resume.user_id == user_scope.user_id,
        )
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return {
        "id": resume.id,
        "variant": resume.variant,
        "filename": resume.filename,
        "file_size": resume.file_size,
        "mime_type": resume.mime_type,
        "content_hash": resume.content_hash,
        "is_active": resume.is_active,
        "has_raw_text": resume.raw_text is not None,
        "has_features": resume.features is not None,
        "created_at": resume.created_at,
        "updated_at": resume.updated_at,
    }


@router.patch("/{resume_id}/deactivate", summary="Deactivate a resume")
def deactivate_resume(
    resume_id: str,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id,
            Resume.user_id == user_scope.user_id,
        )
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    resume.is_active = False
    db.commit()
    return {"resume_id": resume_id, "is_active": False}
