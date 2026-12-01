
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import configuracoes

motor_do_banco = create_engine(configuracoes.url_do_banco, pool_pre_ping=True)

fabrica_de_sessoes = sessionmaker(
    bind=motor_do_banco,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    pass


def obter_sessao():
    sessao = fabrica_de_sessoes()
    try:
        yield sessao
    finally:
        sessao.close()