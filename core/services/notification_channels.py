"""
Notification channel dispatchers (Phase 9 readiness).

Lightweight abstraction layer:
- keeps current console/slack/email behavior
- avoids introducing a heavy provider framework
- centralizes channel capability checks in one place
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from core.schemas.notification import NotificationPayload, NotificationChannel
from infra.config import Settings
from infra.logging_config import get_logger

logger = get_logger(__name__)


class NotificationDispatcher(Protocol):
    channel: str

    def send(self, payload: NotificationPayload) -> bool:
        """Dispatch payload and return True on success."""


@dataclass
class ConsoleDispatcher:
    channel: str = NotificationChannel.CONSOLE.value

    def send(self, payload: NotificationPayload) -> bool:
        reasons_str = " | ".join(payload.key_reasons[:3])
        logger.info(
            "JOB NOTIFICATION",
            classification=payload.classification,
            title=payload.title,
            company=payload.company,
            score=f"{payload.total_score:.0%}",
            sponsor=payload.sponsor_verdict,
            resume=payload.recommended_resume,
            reasons=reasons_str,
            apply=payload.job_url or "N/A",
        )
        return True


@dataclass
class SlackDispatcher:
    settings: Settings
    channel: str = NotificationChannel.SLACK.value

    def send(self, payload: NotificationPayload) -> bool:
        if not self.settings.slack_webhook_url:
            logger.info("slack_not_configured_skipping", job_id=payload.job_id)
            return False
        # Placeholder behavior preserved for current branch scope.
        logger.info("slack_dispatch_placeholder", job_id=payload.job_id)
        return True


@dataclass
class EmailDispatcher:
    settings: Settings
    channel: str = NotificationChannel.EMAIL.value

    def send(self, payload: NotificationPayload) -> bool:
        if not self.settings.email_smtp_host:
            logger.info("email_not_configured_skipping", job_id=payload.job_id)
            return False
        # Placeholder behavior preserved for current branch scope.
        logger.info("email_dispatch_placeholder", job_id=payload.job_id)
        return True


def build_notification_dispatchers(settings: Settings) -> dict[str, NotificationDispatcher]:
    """
    Build dispatchers keyed by channel.

    Dispatchers are enabled by config-level channel whitelist. Provider
    secrets are still checked at send-time for slack/email placeholders.
    """
    dispatchers: dict[str, NotificationDispatcher] = {}
    enabled = set(settings.effective_notification_channels)

    if NotificationChannel.CONSOLE.value in enabled:
        dispatchers[NotificationChannel.CONSOLE.value] = ConsoleDispatcher()
    if NotificationChannel.SLACK.value in enabled:
        dispatchers[NotificationChannel.SLACK.value] = SlackDispatcher(settings=settings)
    if NotificationChannel.EMAIL.value in enabled:
        dispatchers[NotificationChannel.EMAIL.value] = EmailDispatcher(settings=settings)

    if not dispatchers:
        # Safety fallback in case config is mis-set.
        dispatchers[NotificationChannel.CONSOLE.value] = ConsoleDispatcher()
    return dispatchers
