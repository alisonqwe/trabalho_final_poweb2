
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.membro import Membro
from app.models.usuario import Usuario
from app.schemas.membro import MembroResposta


class PerfilDeMembroNaoEncontrado(Exception):
    pass


def _montar_resposta(membro: Membro, usuario: Usuario) -> MembroResposta:
    return MembroResposta(
        id=membro.id,
        nome=usuario.nome,
        email=usuario.email,
        telefone=membro.telefone,
        data_nascimento=membro.data_nascimento,
        data_matricula=membro.data_matricula,
    )


def listar_membros(
    sessao: Session, limite: int, deslocamento: int
) -> list[MembroResposta]:
    consulta = (
        select(Membro, Usuario)
        .join(Usuario, Membro.usuarios_id == Usuario.id)
        .order_by(Membro.id)
        .limit(limite)
        .offset(deslocamento)
    )
    return [_montar_resposta(membro, usuario) for membro, usuario in sessao.execute(consulta)]


def buscar_perfil(sessao: Session, usuario: Usuario) -> MembroResposta:
    membro = sessao.scalar(select(Membro).where(Membro.usuarios_id == usuario.id))
    if membro is None:
        raise PerfilDeMembroNaoEncontrado()
    return _montar_resposta(membro, usuario)