import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from apps.api.dependencies import get_session, get_user_scope
from core.services.user_scope import UserScope
from infra.config import get_settings
from infra.db.models.user import UserPreferences as UserPreferencesModel

router = APIRouter()


class PreferencesUpdate(BaseModel):
    """Partial update model for user preferences. All fields optional."""
    # Visa
    require_sponsorship: Optional[bool] = None
    visa_status: Optional[str] = None  # F1-OPT | H1B | GC | USC

    # Role targeting
    target_job_types: Optional[list[str]] = None   # intern | new_grad | full_time
    target_domains: Optional[list[str]] = None     # swe | ml | data | systems
    target_locations: Optional[list[str]] = None
    remote_ok: Optional[bool] = None

    # Score thresholds
    min_score_threshold: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    notify_above_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)

    # Blocklists
    blocked_companies: Optional[list[str]] = None
    blocked_keywords: Optional[list[str]] = None

    # Notification
    notification_channels: Optional[list[str]] = None  # console | slack | email


@router.get("", summary="Get user preferences (auto-creates default)")
def get_preferences(
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    prefs = (
        db.query(UserPreferencesModel)
        .filter(UserPreferencesModel.user_id == user_scope.user_id)
        .first()
    )
    if not prefs:
        prefs = _create_default_preferences(db, user_scope.user_id)
    return _serialize_prefs(prefs)


@router.patch("", summary="Update user preferences (partial update)")
def update_preferences(
    updates: PreferencesUpdate,
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    prefs = (
        db.query(UserPreferencesModel)
        .filter(UserPreferencesModel.user_id == user_scope.user_id)
        .first()
    )
    if not prefs:
        prefs = _create_default_preferences(db, user_scope.user_id)

    update_data = updates.model_dump(exclude_none=True)
    for key, value in update_data.items():
        if hasattr(prefs, key):
            setattr(prefs, key, value)

    db.commit()
    db.refresh(prefs)
    return _serialize_prefs(prefs)


@router.post("/reset", summary="Reset preferences to defaults")
def reset_preferences(
    db: Session = Depends(get_session),
    user_scope: UserScope = Depends(get_user_scope),
):
    prefs = (
        db.query(UserPreferencesModel)
        .filter(UserPreferencesModel.user_id == user_scope.user_id)
        .first()
    )
    if prefs:
        db.delete(prefs)
        db.commit()
    prefs = _create_default_preferences(db, user_scope.user_id)
    return _serialize_prefs(prefs)


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _create_default_preferences(db: Session, user_id: str) -> UserPreferencesModel:
    settings = get_settings()
    prefs = UserPreferencesModel(
        id=str(uuid.uuid4()),
        user_id=user_id,
        require_sponsorship=True,
        visa_status="F1-OPT",
        target_job_types=["intern", "new_grad"],
        target_domains=["swe", "ml", "data", "systems"],
        target_locations=[],
        remote_ok=True,
        min_score_threshold=0.4,
        notify_above_score=0.6,
        blocked_companies=[],
        blocked_keywords=[],
        notification_channels=settings.effective_notification_channels,
    )
    db.add(prefs)
    db.commit()
    db.refresh(prefs)
    return prefs


def _serialize_prefs(prefs: UserPreferencesModel) -> dict:
    return {
        "user_id": prefs.user_id,
        "schema_version": prefs.schema_version,
        # Visa
        "require_sponsorship": prefs.require_sponsorship,
        "visa_status": prefs.visa_status,
        # Role targeting
        "target_job_types": prefs.target_job_types,
        "target_domains": prefs.target_domains,
        "target_locations": prefs.target_locations,
        "remote_ok": prefs.remote_ok,
        # Thresholds
        "min_score_threshold": prefs.min_score_threshold,
        "notify_above_score": prefs.notify_above_score,
        # Blocklists
        "blocked_companies": prefs.blocked_companies,
        "blocked_keywords": prefs.blocked_keywords,
        # Notification
        "notification_channels": prefs.notification_channels,
        # Meta
        "updated_at": prefs.updated_at,
        # Placeholder fields — filled by scoring/notification layers
        "_placeholders": {
            "risk_tolerance": "not yet implemented — Phase 3",
            "role_buckets": "not yet implemented — Phase 3",
        },
    }
