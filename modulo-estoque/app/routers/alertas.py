from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import AuthenticatedUser, require_core_token
from app.models.produto import Produto
from app.schemas.movimentacao import InventarioCreate, MovimentacaoResponse
from app.services.estoque_service import registrar_inventario

router = APIRouter(
    prefix="/estoque",
    tags=["Alertas"],
    dependencies=[Depends(require_core_token)],
)


@router.get("/alertas")
def listar_alertas(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Produto).filter(
        Produto.ativo.is_(True),
        Produto.saldo_atual < Produto.estoque_minimo,
    )
    total = query.count()
    produtos = query.offset((page - 1) * size).limit(size).all()
    return {
        "total": total,
        "page": page,
        "size": size,
        "produtos": [
            {
                "id": produto.id,
                "nome": produto.nome,
                "sku": produto.sku,
                "unidade": produto.unidade,
                "saldoAtual": produto.saldo_atual,
                "estoqueMinimo": produto.estoque_minimo,
            }
            for produto in produtos
        ],
    }


@router.post("/inventario/{prod_id}", response_model=MovimentacaoResponse, status_code=201)
def inventario(
    prod_id: int,
    dados: InventarioCreate,
    db: Session = Depends(get_db),
    usuario: AuthenticatedUser = Depends(require_core_token),
):
    return registrar_inventario(
        db, produto_id=prod_id, dados=dados, usuario_id=usuario.usuario_id
    )
