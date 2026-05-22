# Contrato Estoque para Compras G5

## Entrada de estoque

Compras chama a API de Estoque quando uma compra confirmada precisa aumentar o
saldo do produto.

- Metodo: `POST`
- Rota: `/estoque/movimentacoes/entrada`
- Autenticacao: `Authorization: Bearer <jwt>` emitido pelo Core
- Content-Type: `application/json`

Payload:

```json
{
  "produtoId": 1,
  "quantidade": 5
}
```

Resposta `201 Created`:

```json
{
  "id": 10,
  "produtoId": 1,
  "tipo": "entrada",
  "quantidade": 5,
  "saldoAjustado": null,
  "usuarioId": "id-do-usuario-do-jwt",
  "criado_em": "2026-05-22T18:30:00Z"
}
```

## Erros esperados

- `401 UNAUTHORIZED`: token ausente, recusado pelo Core ou sem identificador de usuario.
- `404 NOT_FOUND`: `produtoId` nao corresponde a produto ativo.
- `422 VALIDATION_ERROR`: payload invalido ou `quantidade <= 0`.
- `503 SERVICE_UNAVAILABLE`: Core nao confirmou a autenticacao.

Formato de erro:

```json
{
  "detail": "Produto nao encontrado",
  "code": "NOT_FOUND"
}
```

## Consistencia

A entrada altera `produtos.saldo_atual` e cria a linha em
`movimentacoes_estoque` no mesmo commit do banco. Se a API retornar erro antes
do commit ou o commit falhar, o modulo executa rollback da sessao e Compras deve
tratar a chamada como nao aplicada. Compras pode registrar a falha e tentar
novamente conforme sua politica de confirmacao.
