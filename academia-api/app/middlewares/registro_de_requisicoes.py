
import logging
import time
import uuid

from fastapi import Request

registro = logging.getLogger("academia.requisicoes")


async def registrar_requisicao(requisicao: Request, proxima):
    id_da_requisicao = uuid.uuid4().hex[:12]
    inicio = time.perf_counter()
    ip = requisicao.client.host if requisicao.client else "desconhecido"

    try:
        resposta = await proxima(requisicao)
    except Exception:
        registro.error(
            "id=%s %s %s -> erro inesperado ip=%s",
            id_da_requisicao, requisicao.method, requisicao.url.path, ip,
        )
        raise

    duracao_ms = (time.perf_counter() - inicio) * 1000
    registro.info(
        "id=%s %s %s -> %s (%.0f ms) ip=%s",
        id_da_requisicao, requisicao.method, requisicao.url.path,
        resposta.status_code, duracao_ms, ip,
    )
    resposta.headers["X-Request-ID"] = id_da_requisicao
    return resposta