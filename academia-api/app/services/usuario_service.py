
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.seguranca import (
    criar_token_de_acesso,
    gerar_hash_da_senha,
    verificar_senha,
)
from app.schemas.auth import LoginEntrada
from app.models.membro import Membro
from app.models.usuario import Usuario
from app.schemas.usuario import CadastroDeMembro


class EmailJaCadastrado(Exception):
    pass


def cadastrar_membro(sessao: Session, dados: CadastroDeMembro) -> Usuario:
    email_normalizado = dados.email.lower()

    usuario_existente = sessao.scalar(
        select(Usuario).where(Usuario.email == email_normalizado)
    )
    if usuario_existente is not None:
        raise EmailJaCadastrado()

    novo_usuario = Usuario(
        nome=dados.nome,
        email=email_normalizado,
        senha_hash=gerar_hash_da_senha(dados.senha),
        papel="member",
    )
    sessao.add(novo_usuario)

    sessao.flush()

    novo_membro = Membro(
        telefone=dados.telefone,
        data_nascimento=dados.data_nascimento,
        data_matricula=date.today(),
        usuarios_id=novo_usuario.id,
    )
    sessao.add(novo_membro)

    sessao.commit()
    sessao.refresh(novo_usuario)

    return novo_usuario


class CredenciaisInvalidas(Exception):
    pass


_HASH_FALSO = gerar_hash_da_senha("senha-que-ninguem-usa")


def fazer_login(sessao: Session, dados: LoginEntrada) -> str:
    usuario = sessao.scalar(
        select(Usuario).where(Usuario.email == dados.email.lower())
    )

    hash_para_conferir = usuario.senha_hash if usuario else _HASH_FALSO
    senha_confere = verificar_senha(dados.senha, hash_para_conferir)

    if usuario is None or not senha_confere:
        raise CredenciaisInvalidas()

    return criar_token_de_acesso(usuario.id, usuario.papel)