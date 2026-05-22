from dataclasses import dataclass
from typing import Any

import httpx
from fastapi import Header, HTTPException
from jose import JWTError, jwt

from app.core.config import settings


@dataclass(frozen=True)
class AuthenticatedUser:
    usuario_id: str
    claims: dict[str, Any]


def _extract_token(
    authorization: str | None, x_service_token: str | None
) -> str | None:
    if authorization and authorization.lower().startswith("bearer "):
        return authorization.split(" ", 1)[1].strip() or None
    if x_service_token:
        return x_service_token.strip() or None
    return None


def require_core_token(
    authorization: str | None = Header(None, alias="Authorization"),
    x_service_token: str | None = Header(None, alias="X-Service-Token"),
) -> AuthenticatedUser:
    token = _extract_token(authorization, x_service_token)
    if not token:
        raise HTTPException(status_code=401, detail="Nao autorizado")

    try:
        response = httpx.post(
            f"{settings.CORE_URL.rstrip('/')}{settings.CORE_VERIFY_PATH}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=settings.CORE_VERIFY_TIMEOUT_SECONDS,
        )
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503, detail="Core indisponivel para validar o token"
        ) from exc

    if response.status_code in {401, 403}:
        raise HTTPException(status_code=401, detail="Token invalido")
    if response.is_error:
        raise HTTPException(
            status_code=503, detail="Core nao confirmou a autenticacao"
        )

    try:
        claims = jwt.get_unverified_claims(token)
    except JWTError as exc:
        raise HTTPException(status_code=401, detail="Token invalido") from exc

    usuario_id = (
        claims.get("usuario_id")
        or claims.get("usuarioId")
        or claims.get("user_id")
        or claims.get("sub")
    )
    if usuario_id is None:
        raise HTTPException(status_code=401, detail="Token sem usuario_id")

    return AuthenticatedUser(usuario_id=str(usuario_id), claims=claims)
