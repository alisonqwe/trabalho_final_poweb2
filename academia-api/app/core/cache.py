# Cache compartilhado (Redis). Todas as instâncias da API usam o mesmo cache.
#
# Decisão de projeto: se o Redis cair, a API NÃO cai. Os erros do cache são
# registrados e a API segue funcionando, só que consultando o banco (mais lenta).

import logging

import redis

from app.core.config import configuracoes

registro = logging.getLogger("academia.cache")

# Timeouts curtos: se o Redis não responder, a API desiste rápido
# em vez de travar o pedido do cliente.
_cliente = redis.Redis(
    host=configuracoes.REDIS_HOST,
    port=configuracoes.REDIS_PORTA,
    password=configuracoes.REDIS_PASSWORD,
    decode_responses=True,  # devolve texto, e não bytes
    socket_connect_timeout=1,
    socket_timeout=1,
)


def ler_do_cache(chave: str) -> str | None:
    try:
        return _cliente.get(chave)
    except redis.RedisError:
        registro.warning("Cache indisponível ao ler a chave %s", chave)
        return None  # tratamos como "não achei" e a API vai ao banco


def guardar_no_cache(chave: str, texto: str, segundos: int | None = None) -> None:
    validade = segundos or configuracoes.VALIDADE_DO_CACHE_SEGUNDOS
    try:
        # ex = validade em segundos: depois disso o Redis apaga sozinho (o TTL).
        _cliente.set(chave, texto, ex=validade)
    except redis.RedisError:
        registro.warning("Cache indisponível ao guardar a chave %s", chave)


def apagar_por_prefixo(prefixo: str) -> None:
    # Invalidação: apaga todas as cópias cuja chave começa com o prefixo.
    try:
        for chave in _cliente.scan_iter(match=f"{prefixo}*"):
            _cliente.delete(chave)
    except redis.RedisError:
        registro.warning("Cache indisponível ao apagar o prefixo %s", prefixo)