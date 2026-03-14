from sqlalchemy.orm import Session
from infra.db.session import get_db
from fastapi import Depends, Header

from core.services.user_scope import UserScope, resolve_user_scope


def get_session(db: Session = Depends(get_db)) -> Session:
    return db


def get_user_scope(
    x_jobradar_user_id: str | None = Header(default=None, alias="X-JobRadar-User-Id"),
) -> UserScope:
    """
    Resolve optional lightweight user scope.

    This is a readiness hook and does not perform authentication.
    """
    return resolve_user_scope(x_jobradar_user_id)
