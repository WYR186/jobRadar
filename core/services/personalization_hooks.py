"""
Personalization Hooks — Phase 6.

Placeholder hooks that scoring_service.py can call to adjust scores
and thresholds based on user history and preferences.

All hooks are currently no-ops or simple DB lookups.
No ML involved — this is the scaffold for future personalization.
"""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from infra.logging_config import get_logger

logger = get_logger(__name__)

# Default thresholds (used when user_prefs is absent or unset)
DEFAULT_REALTIME_MIN_SCORE: float = 0.75
DEFAULT_DIGEST_MIN_SCORE: float = 0.50
DEFAULT_STRETCH_NOTIFY_MIN: float = 0.50


# ---------------------------------------------------------------------------
# Output schemas
# ---------------------------------------------------------------------------

class ScoreCalibration(BaseModel):
    """
    Additive score adjustments derived from user history.

    These are intended to be added to the raw dimension scores before
    computing the overall score. Default is 0.0 (no adjustment).

    Future ML hook: replace constant returns with model predictions.
    """
    model_config = ConfigDict(from_attributes=True)

    eligibility_boost: float = 0.0
    tech_fit_boost: float = 0.0
    relevance_boost: float = 0.0


class CompanyMemory(BaseModel):
    """
    What we know about a company from the user's feedback history.

    known_sponsor: Derived from feedback outcomes (None if no data).
    past_applied: Whether the user has applied to this company before.
    past_outcome: The latest outcome string if known (offer/rejected/etc.).
    """
    model_config = ConfigDict(from_attributes=True)

    known_sponsor: Optional[bool]     # None = no data
    past_applied: bool
    past_outcome: Optional[str]       # offer | rejected | withdrawn | ...


class EffectiveThresholds(BaseModel):
    """
    Notification and digest thresholds after applying user preferences.

    Reads from user_prefs where set, falls back to defaults.
    """
    model_config = ConfigDict(from_attributes=True)

    realtime_min_score: float = DEFAULT_REALTIME_MIN_SCORE
    digest_min_score: float = DEFAULT_DIGEST_MIN_SCORE
    stretch_notify_min: float = DEFAULT_STRETCH_NOTIFY_MIN


# ---------------------------------------------------------------------------
# Hook container
# ---------------------------------------------------------------------------

class PersonalizationHooks:
    """
    Stateless service object for personalization lookups.

    All methods accept a db session and user_prefs (or company name).
    None of them mutate state.

    Future ML integration point: swap the constant-return implementations
    with calls to a trained calibration model.
    """

    def get_score_calibration(self, db: Session, user_prefs) -> ScoreCalibration:
        """
        Return additive score boosts for this user's preferences.

        Currently a no-op (all boosts = 0.0).

        Future: train a regression on feedback outcomes to predict
        per-user per-job-family score adjustments.

        Args:
            db: Active SQLAlchemy session.
            user_prefs: UserPreferences schema object or None.

        Returns:
            ScoreCalibration with all boosts at 0.0 (default, no-op).
        """
        # TODO Phase 7+: implement ML-based calibration
        logger.debug("get_score_calibration_noop")
        return ScoreCalibration(
            eligibility_boost=0.0,
            tech_fit_boost=0.0,
            relevance_boost=0.0,
        )

    def get_company_memory(self, db: Session, company_name: str, user_id: str = "default") -> CompanyMemory:
        """
        Look up what we know about a company from feedback history.

        Queries FeedbackEvent table for the given company name (via Job join).
        Returns None-valued fields when no history exists.

        Args:
            db: Active SQLAlchemy session.
            company_name: The company name string to look up.

        Returns:
            CompanyMemory populated from feedback events.
        """
        from infra.db.models.user import FeedbackEvent
        from infra.db.models.job import Job

        # Find jobs at this company where we have feedback
        jobs_at_company = (
            db.query(Job.id)
            .filter(Job.company_name == company_name)
            .subquery()
        )

        events = (
            db.query(FeedbackEvent)
            .filter(
                FeedbackEvent.job_id.in_(jobs_at_company),
                FeedbackEvent.user_id == user_id,
            )
            .order_by(FeedbackEvent.created_at.desc())
            .all()
        )

        if not events:
            return CompanyMemory(
                known_sponsor=None,
                past_applied=False,
                past_outcome=None,
            )

        # Did the user apply to any job here?
        applied_actions = {"applied", "oa_received", "phone_screen", "interview",
                           "final_round", "offer", "rejected", "withdrawn"}
        past_applied = any(e.action in applied_actions for e in events)

        # Latest outcome (most recent terminal or in-progress stage)
        latest_event = events[0]  # already ordered by created_at desc
        past_outcome = latest_event.action if latest_event else None

        # Infer sponsor status from classification_snapshot + outcome
        # If any application resulted in offer, company probably sponsors
        # If clearance/blocked feedback exists, probably does not
        known_sponsor: Optional[bool] = None
        for e in events:
            if e.classification_snapshot == "Blocked":
                # A blocked job here might indicate no-sponsor
                known_sponsor = False
                break
            if e.action == "offer":
                # Got an offer — company sponsored (or at least didn't block)
                known_sponsor = True
                break

        return CompanyMemory(
            known_sponsor=known_sponsor,
            past_applied=past_applied,
            past_outcome=past_outcome,
        )

    def get_effective_thresholds(self, db: Session, user_prefs) -> EffectiveThresholds:
        """
        Return notification and digest score thresholds for this user.

        Reads from user_prefs if set, otherwise returns hardcoded defaults:
          - realtime_min_score: 0.75
          - digest_min_score:   0.50
          - stretch_notify_min: 0.50

        Args:
            db: Active SQLAlchemy session.
            user_prefs: UserPreferences schema object or None.

        Returns:
            EffectiveThresholds with user-customized or default values.
        """
        if user_prefs is None:
            logger.debug("get_effective_thresholds_using_defaults")
            return EffectiveThresholds(
                realtime_min_score=DEFAULT_REALTIME_MIN_SCORE,
                digest_min_score=DEFAULT_DIGEST_MIN_SCORE,
                stretch_notify_min=DEFAULT_STRETCH_NOTIFY_MIN,
            )

        # user_prefs may have a notify_above_score set — use that as the
        # realtime threshold, leave digest and stretch at defaults.
        realtime_min = getattr(user_prefs, "notify_above_score", DEFAULT_REALTIME_MIN_SCORE) or DEFAULT_REALTIME_MIN_SCORE
        digest_min = getattr(user_prefs, "digest_min_score", DEFAULT_DIGEST_MIN_SCORE) or DEFAULT_DIGEST_MIN_SCORE
        stretch_min = getattr(user_prefs, "stretch_notify_min", DEFAULT_STRETCH_NOTIFY_MIN) or DEFAULT_STRETCH_NOTIFY_MIN

        logger.debug(
            "get_effective_thresholds",
            realtime_min=realtime_min,
            digest_min=digest_min,
            stretch_min=stretch_min,
        )
        return EffectiveThresholds(
            realtime_min_score=float(realtime_min),
            digest_min_score=float(digest_min),
            stretch_notify_min=float(stretch_min),
        )
