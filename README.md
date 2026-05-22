# Estoque ERP - Modulo de Estoque

API FastAPI independente para produtos, alertas, inventario e movimentacoes de
estoque. O modulo usa banco proprio PostgreSQL/Supabase e valida os JWTs no
servico Core antes de executar qualquer rota `/estoque/*`.

## Estrutura

```text
modulo-estoque/
  app/                 API, rotas, modelos, schemas e servicos
  tests/               testes automatizados com SQLite em memoria
  .env.example         variaveis sem segredos
  openapi.json         contrato OpenAPI exportado
database/
  schema.sql           tabelas e constraints PostgreSQL
  seed.sql             dados de exemplo
  views.sql            view de alertas
docs/
  contrato-compras.md  contrato de integracao do G5
```

## Requisitos

- Python 3.11+.
- PostgreSQL ou projeto Supabase para execucao real.
- Core acessivel para validar `POST /auth/verify` nas rotas protegidas.

## Configuracao

Crie `modulo-estoque/.env` a partir de `modulo-estoque/.env.example`:

```env
DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST:5432/postgres?sslmode=require
CORE_URL=http://localhost:8000
CORE_VERIFY_PATH=/auth/verify
CORE_VERIFY_TIMEOUT_SECONDS=5
FRONTEND_URL=http://localhost:3000
```

Se a senha do banco tiver `@`, use `%40` na URL. Para Supabase, a API tambem
adiciona `sslmode=require` quando essa opcao nao vier na URL.

## Banco

Execute `database/schema.sql`, `database/seed.sql` e `database/views.sql` nessa
ordem. Veja [README_banco.md](./README_banco.md) para o resumo do banco.

## Execucao

```bash
cd modulo-estoque
pip install -r requirements.txt
py -m uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload
```

- Health: `GET http://localhost:8003/health`
- Swagger: `http://localhost:8003/docs`
- OpenAPI em runtime: `http://localhost:8003/openapi.json`
- OpenAPI versionado: `modulo-estoque/openapi.json`

## Autenticacao e auditoria

`GET /health` e publico. Todas as rotas `/estoque/*` exigem
`Authorization: Bearer <jwt>` ou `X-Service-Token: <jwt>`.

A dependencia de seguranca repassa o token para
`POST {CORE_URL}{CORE_VERIFY_PATH}` com o header `Authorization`. O Core deve
responder com status `2xx` para o token ser aceito. Depois da confirmacao do
Core, o modulo le do JWT a primeira claim disponivel entre `usuario_id`,
`usuarioId`, `user_id` e `sub`. Esse valor e gravado como `usuario_id` em toda
movimentacao.

## Endpoints

- `GET /estoque/produtos?page=1&size=10&sku=CAM-001`
- `POST /estoque/produtos`
- `GET /estoque/produtos/{id}`
- `PUT /estoque/produtos/{id}`
- `DELETE /estoque/produtos/{id}` desativa o produto com `ativo = false`
- `POST /estoque/movimentacoes/entrada`
- `POST /estoque/movimentacoes/saida`
- `GET /estoque/movimentacoes/{produto_id}?page=1&size=10`
- `GET /estoque/alertas?page=1&size=10`
- `POST /estoque/inventario/{produto_id}`

Listagens recebem `page` a partir de `1` e `size` entre `1` e `100`.

### Exemplos

Criar produto:

```json
{
  "nome": "Camiseta ERP Universitario",
  "sku": "CAM-001",
  "unidade": "un",
  "saldoAtual": 50,
  "estoqueMinimo": 10
}
```

Entrada de estoque:

```json
{ "produtoId": 1, "quantidade": 5 }
```

Inventario:

```json
{ "saldoAjustado": 7, "justificativa": "contagem fisica" }
```

## Erros

Erros da API seguem o formato:

```json
{ "detail": "Produto nao encontrado", "code": "NOT_FOUND" }
```

Erros de validacao usam `VALIDATION_ERROR`; falta de token usa `UNAUTHORIZED`;
falha de comunicacao com o Core usa `SERVICE_UNAVAILABLE`.

## Integracao com Compras G5

Compras deve usar `POST /estoque/movimentacoes/entrada` depois de uma compra
confirmada. O payload, resposta, codigos de erro e comportamento transacional
estao documentados em [docs/contrato-compras.md](./docs/contrato-compras.md).

## Testes

Os testes substituem a autenticacao do Core e usam SQLite em memoria:

```bash
cd modulo-estoque
pytest -q --cov=app --cov-report=term-missing
```

## Deploy

### Docker local

O container pode ser testado com Compose depois de criar
`modulo-estoque/.env`:

```bash
docker compose up --build
```

A API fica em `http://localhost:8003`. O `Dockerfile` usa a variavel `PORT`
quando ela existir, como ocorre em provedores de hospedagem.

### Render

O repositorio inclui `render.yaml` para criar um Web Service Docker com health
check em `/health`.

1. Envie o repositorio para GitHub, GitLab ou Bitbucket.
2. No Render, crie um Blueprint a partir do repositorio ou um Web Service com
   runtime Docker.
3. Se usar o Web Service manualmente, use:
   - Dockerfile: `modulo-estoque/Dockerfile`
   - Docker build context: `modulo-estoque`
   - Health check path: `/health`
4. Cadastre no Render as variaveis `DATABASE_URL`, `CORE_URL` e
   `FRONTEND_URL`. O Blueprint solicita esses valores sem versionar segredos.
5. Depois do deploy, valide `GET /health`, `/docs` e `/openapi.json` na URL
   publica do servico.

O Render precisa alcancar o Supabase por `DATABASE_URL` e o Core por
`CORE_URL`. Sem um Core hospedado que responda `POST /auth/verify`, as rotas
`/estoque/*` protegidas retornam erro de autenticacao ou indisponibilidade;
`/health` continua servindo para o health check.
