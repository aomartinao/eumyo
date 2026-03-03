from __future__ import annotations

import os
from dataclasses import dataclass
from enum import StrEnum

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer(auto_error=False)


class Role(StrEnum):
    ADMIN = "admin"
    REVIEWER = "reviewer"


@dataclass(frozen=True)
class AuthContext:
    token: str
    role: Role


def require_roles(*allowed_roles: Role):
    def dependency(
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    ) -> AuthContext:
        if _auth_disabled():
            return AuthContext(token="auth-disabled", role=Role.ADMIN)

        if credentials is None or credentials.scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Missing bearer token")

        token = credentials.credentials.strip()
        if not token:
            raise HTTPException(status_code=401, detail="Missing bearer token")

        roles_by_token = _parse_token_roles(os.getenv("EUMYO_API_TOKENS", ""))
        role = roles_by_token.get(token)
        if role is None:
            raise HTTPException(status_code=401, detail="Invalid bearer token")

        if allowed_roles and role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient role")

        return AuthContext(token=token, role=role)

    return dependency


def _auth_disabled() -> bool:
    raw = os.getenv("EUMYO_AUTH_DISABLED", "0").strip().lower()
    return raw in {"1", "true", "yes", "on"}


def _parse_token_roles(raw: str) -> dict[str, Role]:
    mapping: dict[str, Role] = {}
    if not raw.strip():
        return mapping

    for part in raw.split(","):
        if ":" not in part:
            continue
        token, role_name = part.split(":", 1)
        token = token.strip()
        role_name = role_name.strip().lower()
        if not token:
            continue
        try:
            mapping[token] = Role(role_name)
        except ValueError:
            continue

    return mapping
