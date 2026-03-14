"""Resume service — business logic for resume operations."""
from __future__ import annotations

from typing import Optional
from sqlalchemy.orm import Session

from infra.db.models.resume import Resume
from infra.logging_config import get_logger

logger = get_logger(__name__)


class ResumeService:
    def __init__(self, db: Session):
        self.db = db

    def list_active(self, user_id: str = "default") -> list[Resume]:
        return (
            self.db.query(Resume)
            .filter(
                Resume.user_id == user_id,
                Resume.is_active == True,
            )
            .all()
        )

    def get_by_id(self, resume_id: str, user_id: str = "default") -> Optional[Resume]:
        return (
            self.db.query(Resume)
            .filter(
                Resume.id == resume_id,
                Resume.user_id == user_id,
            )
            .first()
        )

    def get_by_variant(self, variant: str, user_id: str = "default") -> Optional[Resume]:
        """Return the most recently uploaded active resume for a given variant."""
        return (
            self.db.query(Resume)
            .filter(
                Resume.user_id == user_id,
                Resume.variant == variant,
                Resume.is_active == True,
            )
            .order_by(Resume.created_at.desc())
            .first()
        )

    def deactivate(self, resume_id: str, user_id: str = "default") -> bool:
        resume = self.get_by_id(resume_id, user_id=user_id)
        if not resume:
            return False
        resume.is_active = False
        self.db.commit()
        return True
