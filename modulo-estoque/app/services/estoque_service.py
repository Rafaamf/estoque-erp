from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.movimentacao import MovimentacaoEstoque, TipoMovimentacao
from app.models.produto import Produto
from app.schemas.movimentacao import EntradaCreate, InventarioCreate, SaidaCreate


def _produto_ativo(db: Session, produto_id: int) -> Produto | None:
    return (
        db.query(Produto)
        .filter(Produto.id == produto_id, Produto.ativo.is_(True))
        .first()
    )


def _commit_movimentacao(db: Session, mov: MovimentacaoEstoque) -> MovimentacaoEstoque:
    db.add(mov)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(mov)
    return mov


def registrar_entrada(
    db: Session, dados: EntradaCreate, usuario_id: str
) -> MovimentacaoEstoque:
    produto = _produto_ativo(db, dados.produto_id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")

    produto.saldo_atual += dados.quantidade
    mov = MovimentacaoEstoque(
        produto_id=dados.produto_id,
        tipo=TipoMovimentacao.entrada.value,
        quantidade=dados.quantidade,
        usuario_id=usuario_id,
    )
    return _commit_movimentacao(db, mov)


def registrar_saida(
    db: Session, dados: SaidaCreate, usuario_id: str
) -> MovimentacaoEstoque:
    produto = _produto_ativo(db, dados.produto_id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")

    if produto.saldo_atual - dados.quantidade < 0:
        raise HTTPException(
            status_code=422, detail=f"Saldo insuficiente. Disponivel: {produto.saldo_atual}"
        )

    produto.saldo_atual -= dados.quantidade
    mov = MovimentacaoEstoque(
        produto_id=dados.produto_id,
        tipo=TipoMovimentacao.saida.value,
        quantidade=dados.quantidade,
        justificativa=dados.motivo,
        usuario_id=usuario_id,
    )
    return _commit_movimentacao(db, mov)


def registrar_inventario(
    db: Session, produto_id: int, dados: InventarioCreate, usuario_id: str
) -> MovimentacaoEstoque:
    produto = _produto_ativo(db, produto_id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")

    produto.saldo_atual = dados.saldo_ajustado
    mov = MovimentacaoEstoque(
        produto_id=produto_id,
        tipo=TipoMovimentacao.inventario.value,
        quantidade=dados.saldo_ajustado,
        justificativa=dados.justificativa,
        saldo_ajustado=dados.saldo_ajustado,
        usuario_id=usuario_id,
    )
    return _commit_movimentacao(db, mov)
