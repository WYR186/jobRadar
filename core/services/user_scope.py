"""
User scope helpers (Phase 9 readiness).

This module intentionally does NOT implement authentication.
It only provides lightweight owner/user scoping defaults so routes and
services can stay explicit about data boundaries.
"""
from __future__ import annotations

from dataclasses import dataclass
import re

from infra.config import get_settings

USER_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


@dataclass(frozen=True)
class UserScope:
    """Resolved user scope used by API/service boundaries."""

    user_id: str
    source: str = "default"  # default | header


def default_user_id() -> str:
    """Return configured default user identifier."""
    return get_settings().default_user_id


def normalize_user_id(raw_user_id: str | None) -> str:
    """
    Normalize user id into a safe scoped identifier.

    Invalid values fall back to configured default to avoid widening access
    from malformed headers.
    """
    default = default_user_id()
    if raw_user_id is None:
        return default

    candidate = str(raw_user_id).strip()
    if not candidate:
        return default
    if not USER_ID_PATTERN.fullmatch(candidate):
        return default
    return candidate


def resolve_user_scope(raw_user_id: str | None) -> UserScope:
    """
    Resolve effective user scope from optional caller-provided id.

    Header-driven scoping can be disabled via config to lock runtime in
    strict single-user mode while keeping boundary-aware code paths.
    """
    settings = get_settings()
    if settings.enable_user_scope_header:
        normalized = normalize_user_id(raw_user_id)
        source = "header" if raw_user_id and normalized != settings.default_user_id else "default"
        return UserScope(user_id=normalized, source=source)
    return UserScope(user_id=settings.default_user_id, source="default")


def is_owner_scope(owner_user_id: str | None, scope: UserScope) -> bool:
    """Check whether a resource owner matches the requested user scope."""
    return normalize_user_id(owner_user_id) == scope.user_id
