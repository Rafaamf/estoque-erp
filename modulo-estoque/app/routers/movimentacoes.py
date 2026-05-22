from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import AuthenticatedUser, require_core_token
from app.models.movimentacao import MovimentacaoEstoque
from app.schemas.movimentacao import EntradaCreate, MovimentacaoResponse, SaidaCreate
from app.services.estoque_service import registrar_entrada, registrar_saida

router = APIRouter(
    prefix="/estoque/movimentacoes",
    tags=["Movimentacoes"],
    dependencies=[Depends(require_core_token)],
)


@router.post("/entrada", response_model=MovimentacaoResponse, status_code=201)
def entrada(
    dados: EntradaCreate,
    db: Session = Depends(get_db),
    usuario: AuthenticatedUser = Depends(require_core_token),
):
    return registrar_entrada(db, dados, usuario.usuario_id)


@router.post("/saida", response_model=MovimentacaoResponse, status_code=201)
def saida(
    dados: SaidaCreate,
    db: Session = Depends(get_db),
    usuario: AuthenticatedUser = Depends(require_core_token),
):
    return registrar_saida(db, dados, usuario.usuario_id)


@router.get("/{prod_id}", response_model=List[MovimentacaoResponse])
def historico(
    prod_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    offset = (page - 1) * size
    return (
        db.query(MovimentacaoEstoque)
        .filter(MovimentacaoEstoque.produto_id == prod_id)
        .order_by(MovimentacaoEstoque.criado_em.desc())
        .offset(offset)
        .limit(size)
        .all()
    )
