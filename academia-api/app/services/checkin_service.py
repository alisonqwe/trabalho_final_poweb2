
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.checkin import Checkin
from app.models.membro import Membro
from app.models.usuario import Usuario


class UsuarioNaoEhMembro(Exception):
    pass


class CheckinJaRegistradoHoje(Exception):
    pass


def _buscar_membro_do_usuario(sessao: Session, usuario: Usuario) -> Membro:
    membro = sessao.scalar(select(Membro).where(Membro.usuarios_id == usuario.id))
    if membro is None:
        raise UsuarioNaoEhMembro()
    return membro


def registrar_checkin(sessao: Session, usuario: Usuario) -> Checkin:
    membro = _buscar_membro_do_usuario(sessao, usuario)

    checkin_de_hoje = sessao.scalar(
        select(Checkin).where(
            Checkin.membros_id == membro.id,
            func.date(Checkin.data_hora) == func.curdate(),
        )
    )
    if checkin_de_hoje is not None:
        raise CheckinJaRegistradoHoje()

    novo_checkin = Checkin(membros_id=membro.id)
    sessao.add(novo_checkin)
    sessao.commit()
    sessao.refresh(novo_checkin)
    return novo_checkin


def listar_do_membro(
    sessao: Session, usuario: Usuario, limite: int, deslocamento: int
) -> list[Checkin]:
    membro = _buscar_membro_do_usuario(sessao, usuario)
    consulta = (
        select(Checkin)
        .where(Checkin.membros_id == membro.id)
        .order_by(Checkin.data_hora.desc(), Checkin.id.desc())
        .limit(limite)
        .offset(deslocamento)
    )
    return list(sessao.scalars(consulta))


def listar_todos(
    sessao: Session, membro_id: int | None, limite: int, deslocamento: int
) -> list[Checkin]:
    consulta = select(Checkin).order_by(Checkin.data_hora.desc(), Checkin.id.desc())

    if membro_id is not None:
        consulta = consulta.where(Checkin.membros_id == membro_id)

    return list(sessao.scalars(consulta.limit(limite).offset(deslocamento)))