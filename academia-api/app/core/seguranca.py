from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import configuracoes
from pwdlib import PasswordHash

_gerenciador_de_hash = PasswordHash.recommended()


def gerar_hash_da_senha(senha_em_texto: str) -> str:
    return _gerenciador_de_hash.hash(senha_em_texto)


def verificar_senha(senha_em_texto: str, hash_guardado: str) -> bool:
    return _gerenciador_de_hash.verify(senha_em_texto, hash_guardado)


class TokenInvalido(Exception):
    pass


def criar_token_de_acesso(usuario_id: int, papel: str) -> str:
    momento_de_expiracao = datetime.now(timezone.utc) + timedelta(
        minutes=configuracoes.EXPIRACAO_DO_TOKEN_MINUTOS
    )

    conteudo_do_token = {
        "sub": str(usuario_id),
        "papel": papel,
        "exp": momento_de_expiracao,
    }

    return jwt.encode(
        conteudo_do_token,
        configuracoes.CHAVE_SECRETA_JWT,
        algorithm=configuracoes.ALGORITMO_JWT,
    )


def ler_token_de_acesso(token: str) -> dict:
    try:
        return jwt.decode(
            token,
            configuracoes.CHAVE_SECRETA_JWT,
            algorithms=[configuracoes.ALGORITMO_JWT],
            options={"require": ["exp", "sub"]},
        )
    except jwt.PyJWTError:
        raise TokenInvalido()