import httpx
import pytest
from fastapi import HTTPException
from jose import jwt

from app.core.security import require_core_token


def test_require_core_token_valida_no_core_e_extrai_usuario(monkeypatch):
    token = jwt.encode({"usuario_id": "u-123"}, "segredo", algorithm="HS256")
    chamadas = []

    def fake_post(url, *, headers, timeout):
        chamadas.append((url, headers, timeout))
        return httpx.Response(200)

    monkeypatch.setattr("app.core.security.httpx.post", fake_post)

    usuario = require_core_token(f"Bearer {token}", None)

    assert usuario.usuario_id == "u-123"
    assert chamadas[0][0].endswith("/auth/verify")
    assert chamadas[0][1] == {"Authorization": f"Bearer {token}"}


def test_require_core_token_rejeita_sem_token():
    with pytest.raises(HTTPException) as exc_info:
        require_core_token(None, None)

    assert exc_info.value.status_code == 401
