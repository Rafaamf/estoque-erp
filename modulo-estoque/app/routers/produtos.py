from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_core_token
from app.models.produto import Produto
from app.schemas.produto import ProdutoCreate, ProdutoResponse, ProdutoUpdate

router = APIRouter(
    prefix="/estoque/produtos",
    tags=["Produtos"],
    dependencies=[Depends(require_core_token)],
)


def _status(produto: Produto) -> str:
    return "Reposicao" if produto.saldo_atual < produto.estoque_minimo else "Normal"


def _produto_ativo(db: Session, produto_id: int) -> Produto | None:
    return (
        db.query(Produto)
        .filter(Produto.id == produto_id, Produto.ativo.is_(True))
        .first()
    )


@router.get("/", response_model=List[ProdutoResponse])
def listar_produtos(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    sku: str | None = None,
    db: Session = Depends(get_db),
):
    offset = (page - 1) * size
    query = db.query(Produto).filter(Produto.ativo.is_(True))
    if sku:
        query = query.filter(Produto.sku == sku)
    produtos = query.offset(offset).limit(size).all()
    for produto in produtos:
        produto.status = _status(produto)
    return produtos


@router.post("/", response_model=ProdutoResponse, status_code=201)
def cadastrar_produto(dados: ProdutoCreate, db: Session = Depends(get_db)):
    existente = db.query(Produto).filter(Produto.sku == dados.sku).first()
    if existente:
        raise HTTPException(status_code=400, detail="SKU ja cadastrado")

    produto = Produto(**dados.model_dump())
    db.add(produto)
    db.commit()
    db.refresh(produto)
    produto.status = _status(produto)
    return produto


@router.get("/{id}", response_model=ProdutoResponse)
def detalhar_produto(id: int, db: Session = Depends(get_db)):
    produto = _produto_ativo(db, id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")
    produto.status = _status(produto)
    return produto


@router.put("/{id}", response_model=ProdutoResponse)
def atualizar_produto(id: int, dados: ProdutoUpdate, db: Session = Depends(get_db)):
    produto = _produto_ativo(db, id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")

    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(produto, campo, valor)
    db.commit()
    db.refresh(produto)
    produto.status = _status(produto)
    return produto


@router.delete("/{id}", status_code=204)
def excluir_produto(id: int, db: Session = Depends(get_db)):
    produto = _produto_ativo(db, id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")

    produto.ativo = False
    db.commit()
