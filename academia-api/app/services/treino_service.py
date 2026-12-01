
from pydantic import TypeAdapter
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import cache
from app.models.treinador import Treinador
from app.models.treino import Treino
from app.models.usuario import Usuario
from app.schemas.treino import NovoTreino, TreinoResposta

PREFIXO_DA_LISTA = "treinos:lista:"

_adaptador_da_lista = TypeAdapter(list[TreinoResposta])


class UsuarioNaoEhTreinador(Exception):
    pass


def criar_treino(sessao: Session, usuario: Usuario, dados: NovoTreino) -> Treino:
    treinador = sessao.scalar(
        select(Treinador).where(Treinador.usuarios_id == usuario.id)
    )
    if treinador is None:
        raise UsuarioNaoEhTreinador()

    novo_treino = Treino(
        nome=dados.nome,
        descricao=dados.descricao,
        nivel=dados.nivel,
        duracao_minutos=dados.duracao_minutos,
        treinadores_id=treinador.id,
    )
    sessao.add(novo_treino)
    sessao.commit()
    sessao.refresh(novo_treino)

    cache.apagar_por_prefixo(PREFIXO_DA_LISTA)

    return novo_treino


def listar_treinos(
    sessao: Session, nivel: str | None, limite: int, deslocamento: int
) -> list[TreinoResposta]:
    chave = f"{PREFIXO_DA_LISTA}{nivel or 'todos'}:{limite}:{deslocamento}"

    texto_guardado = cache.ler_do_cache(chave)
    if texto_guardado is not None:
        return _adaptador_da_lista.validate_json(texto_guardado)

    consulta = select(Treino).order_by(Treino.id)
    if nivel is not None:
        consulta = consulta.where(Treino.nivel == nivel)
    consulta = consulta.limit(limite).offset(deslocamento)
    treinos = list(sessao.scalars(consulta))

    lista = [TreinoResposta.model_validate(treino) for treino in treinos]
    cache.guardar_no_cache(chave, _adaptador_da_lista.dump_json(lista).decode())

    return lista


def buscar_treino(sessao: Session, treino_id: int) -> Treino | None:
    return sessao.get(Treino, treino_id)