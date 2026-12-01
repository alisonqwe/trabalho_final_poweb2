from fastapi import FastAPI
from app.routers.auth import roteador_auth
from app.routers.treinos import roteador_treinos
from app.routers.checkins import roteador_checkins
from app.core.erros import registrar_tratadores_de_erro
from app.core.logs import configurar_logs
from app.middlewares.registro_de_requisicoes import registrar_requisicao
from app.routers.membros import roteador_membros

aplicacao = FastAPI(
    title="API da Academia",
    version="0.1.0",
)

aplicacao.include_router(roteador_auth)
aplicacao.include_router(roteador_treinos)
aplicacao.include_router(roteador_checkins)
registrar_tratadores_de_erro(aplicacao)
aplicacao.middleware("http")(registrar_requisicao)
aplicacao.include_router(roteador_membros)


@aplicacao.get("/saude")
def verificar_saude_da_api():
    return {"status": "ok"}

