"""
Notification Router v1 — Phase 5.

Decides HOW a job should be notified based on:
  - Classification (Qualified / Stretch / Low Chance / Blocked)
  - Overall score vs user thresholds
  - Sponsor status
  - User preferences (channels, mode)

Routing rules:
  BLOCKED / LOW CHANCE → DASHBOARD_ONLY (no push)
  QUALIFIED + score >= notify_above_score → REALTIME (immediate push)
  QUALIFIED + score < notify_above_score → DIGEST
  STRETCH + score >= stretch_digest_threshold (0.50) → DIGEST
  STRETCH + low score → DASHBOARD_ONLY

Channel selection:
  - Default: console (always available)
  - Slack / Email: if configured in user_preferences
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from core.schemas.notification import NotificationMode, NotificationChannel
from core.schemas.scoring import ClassificationLabel
from infra.config import get_settings

# Thresholds
REALTIME_MIN_SCORE = 0.60      # Must be above this for realtime
DIGEST_MIN_SCORE = 0.45        # Must be above this for digest (not dashboard-only)
STRETCH_DIGEST_THRESHOLD = 0.50


@dataclass
class RoutingDecision:
    mode: NotificationMode
    channels: list[str]
    reason: str
    should_notify: bool   # False = dashboard only, no push


def decide_routing(
    classification: str,
    overall_score: float,
    sponsorship_status: str,
    user_notify_threshold: float = 0.60,
    user_channels: list[str] | None = None,
) -> RoutingDecision:
    """
    Decide how to route a notification for a scored job.

    Returns RoutingDecision with mode, channels, and human-readable reason.
    """
    label = classification.lower().replace(" ", "_")
    channels = _resolve_channels(user_channels)

    # BLOCKED: never notify
    if label == "blocked":
        return RoutingDecision(
            mode=NotificationMode.DASHBOARD_ONLY,
            channels=[],
            reason="Blocked — sponsorship denied or hard restriction",
            should_notify=False,
        )

    # LOW CHANCE: dashboard only
    if label == "low_chance":
        return RoutingDecision(
            mode=NotificationMode.DASHBOARD_ONLY,
            channels=[],
            reason="Low Chance — not worth pushing notification",
            should_notify=False,
        )

    # QUALIFIED: realtime if above user threshold, else digest
    if label == "qualified":
        if overall_score >= user_notify_threshold:
            return RoutingDecision(
                mode=NotificationMode.REALTIME,
                channels=channels,
                reason=f"Qualified with score {overall_score:.0%} >= threshold {user_notify_threshold:.0%}",
                should_notify=True,
            )
        else:
            return RoutingDecision(
                mode=NotificationMode.DIGEST,
                channels=channels,
                reason=f"Qualified but score {overall_score:.0%} < threshold {user_notify_threshold:.0%} — add to digest",
                should_notify=True,
            )

    # STRETCH: digest if above stretch threshold
    if label == "stretch":
        if overall_score >= STRETCH_DIGEST_THRESHOLD:
            return RoutingDecision(
                mode=NotificationMode.DIGEST,
                channels=channels,
                reason=f"Stretch with score {overall_score:.0%} >= {STRETCH_DIGEST_THRESHOLD:.0%} — add to digest",
                should_notify=True,
            )
        else:
            return RoutingDecision(
                mode=NotificationMode.DASHBOARD_ONLY,
                channels=[],
                reason=f"Stretch with low score {overall_score:.0%} — dashboard only",
                should_notify=False,
            )

    # Unknown classification
    return RoutingDecision(
        mode=NotificationMode.DASHBOARD_ONLY,
        channels=[],
        reason=f"Unknown classification '{classification}' — dashboard only",
        should_notify=False,
    )


def _resolve_channels(user_channels: list[str] | None) -> list[str]:
    """Return channels allowed by both user preferences and runtime config."""
    settings = get_settings()
    config_enabled = set(settings.effective_notification_channels)

    if not user_channels:
        resolved = [NotificationChannel.CONSOLE.value]
    else:
        valid = {c.value for c in NotificationChannel}
        resolved = [c for c in user_channels if c in valid and c in config_enabled]

    if NotificationChannel.CONSOLE.value not in resolved:
        if NotificationChannel.CONSOLE.value in config_enabled:
            resolved.insert(0, NotificationChannel.CONSOLE.value)
    if not resolved:
        resolved = [NotificationChannel.CONSOLE.value]
    return resolved
