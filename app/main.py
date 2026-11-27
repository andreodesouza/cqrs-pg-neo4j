import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.routers import auth_router, write_router, read_router

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="Livraria CQRS — PostgreSQL (3FN) & Neo4j")


@app.exception_handler(Exception)
async def tratar_erro_inesperado(request: Request, exc: Exception):
    logger.exception("Erro interno em %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Erro interno no servidor."},
    )


app.include_router(auth_router.router)
app.include_router(write_router.router)
app.include_router(read_router.router)