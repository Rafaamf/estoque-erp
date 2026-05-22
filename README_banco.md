# Entrega Banco de Dados - Modulo Estoque

Os arquivos SQL do modulo ficam em `database/` e podem ser executados no
PostgreSQL/Supabase nesta ordem:

```sql
\i database/schema.sql
\i database/seed.sql
\i database/views.sql
```

No SQL Editor do Supabase, execute o conteudo dos tres arquivos na mesma ordem.

## Arquivos

- `database/schema.sql`: cria `produtos` e `movimentacoes_estoque`.
- `database/seed.sql`: cadastra produtos e movimentacoes de exemplo.
- `database/views.sql`: cria `vw_alertas_estoque` para produtos ativos abaixo do minimo.

## Regras no banco

- `sku` e unico.
- Produtos sao desativados por `ativo = false`.
- `saldo_atual` e `estoque_minimo` nunca sao negativos.
- Movimentacoes aceitam apenas `entrada`, `saida` e `inventario`.
- Toda movimentacao guarda o `usuario_id` de auditoria.
- O historico de movimentacoes referencia um produto existente.

O banco usa `snake_case`; a API converte os campos expostos em `camelCase`.
