from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.routers import alertas, movimentacoes, produtos

app = FastAPI(
    title="Modulo Estoque - ERP Universitario",
    description="API REST para controle de estoque e almoxarifado",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _error_response(status_code: int, detail: str, code: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"detail": detail, "code": code},
    )


def _http_error_code(status_code: int) -> str:
    return {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        409: "CONFLICT",
        422: "UNPROCESSABLE_ENTITY",
        503: "SERVICE_UNAVAILABLE",
    }.get(status_code, "HTTP_ERROR")


@app.exception_handler(StarletteHTTPException)
def http_exception_handler(_: Request, exc: StarletteHTTPException):
    detail = exc.detail if isinstance(exc.detail, str) else "Erro na requisicao"
    return _error_response(exc.status_code, detail, _http_error_code(exc.status_code))


@app.exception_handler(RequestValidationError)
def validation_exception_handler(_: Request, __: RequestValidationError):
    return _error_response(422, "Dados invalidos", "VALIDATION_ERROR")


@app.exception_handler(Exception)
def generic_exception_handler(_: Request, __: Exception):
    return _error_response(500, "Erro interno", "INTERNAL_ERROR")


app.include_router(produtos.router)
app.include_router(movimentacoes.router)
app.include_router(alertas.router)


@app.get("/health")
def health():
    return {"status": "ok", "modulo": "estoque"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8003, reload=True)
