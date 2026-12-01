
import logging

import redis

from app.core.config import configuracoes

registro = logging.getLogger("academia.cache")

_cliente = redis.Redis(
    host=configuracoes.REDIS_HOST,
    port=configuracoes.REDIS_PORTA,
    password=configuracoes.REDIS_PASSWORD,
    decode_responses=True,
    socket_connect_timeout=1,
    socket_timeout=1,
)


def ler_do_cache(chave: str) -> str | None:
    try:
        return _cliente.get(chave)
    except redis.RedisError:
        registro.warning("Cache indisponível ao ler a chave %s", chave)
        return None


def guardar_no_cache(chave: str, texto: str, segundos: int | None = None) -> None:
    validade = segundos or configuracoes.VALIDADE_DO_CACHE_SEGUNDOS
    try:
        _cliente.set(chave, texto, ex=validade)
    except redis.RedisError:
        registro.warning("Cache indisponível ao guardar a chave %s", chave)


def apagar_por_prefixo(prefixo: str) -> None:
    try:
        for chave in _cliente.scan_iter(match=f"{prefixo}*"):
            _cliente.delete(chave)
    except redis.RedisError:
        registro.warning("Cache indisponível ao apagar o prefixo %s", prefixo)