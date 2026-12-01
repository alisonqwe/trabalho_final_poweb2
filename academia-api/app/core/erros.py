
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as ErroHTTP

registro = logging.getLogger("academia.erros")


def _resposta_de_erro(codigo, mensagem, campos=None, cabecalhos=None):
    corpo = {"erro": {"codigo": codigo, "mensagem": mensagem}}
    if campos:
        corpo["erro"]["campos"] = campos
    return JSONResponse(status_code=codigo, content=corpo, headers=cabecalhos)


async def tratar_erro_http(requisicao: Request, erro: ErroHTTP):
    return _resposta_de_erro(
        erro.status_code, str(erro.detail), cabecalhos=erro.headers
    )


async def tratar_erro_de_validacao(requisicao: Request, erro: RequestValidationError):
    campos = []
    for item in erro.errors():
        partes = [str(p) for p in item["loc"] if p not in ("body", "query", "path")]
        campos.append({"campo": ".".join(partes) or "corpo", "mensagem": item["msg"]})
    return _resposta_de_erro(422, "Dados inválidos.", campos=campos)


async def tratar_erro_inesperado(requisicao: Request, erro: Exception):
    registro.exception(
        "Erro inesperado em %s %s", requisicao.method, requisicao.url.path
    )
    return _resposta_de_erro(500, "Erro interno do servidor.")


def registrar_tratadores_de_erro(aplicacao: FastAPI):
    aplicacao.add_exception_handler(ErroHTTP, tratar_erro_http)
    aplicacao.add_exception_handler(RequestValidationError, tratar_erro_de_validacao)
    aplicacao.add_exception_handler(Exception, tratar_erro_inesperado)