# Regras de negócio dos treinos.

from pydantic import TypeAdapter
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import cache
from app.models.treinador import Treinador
from app.models.treino import Treino
from app.models.usuario import Usuario
from app.schemas.treino import NovoTreino, TreinoResposta

# Todas as cópias da lista no cache começam com este prefixo.
# É ele que permite apagar todas de uma vez na invalidação.
PREFIXO_DA_LISTA = "treinos:lista:"

# Converte a lista de respostas em JSON (para guardar) e de volta (para ler).
_adaptador_da_lista = TypeAdapter(list[TreinoResposta])


class UsuarioNaoEhTreinador(Exception):
    # A rota vai transformá-lo em HTTP 403.
    pass


def criar_treino(sessao: Session, usuario: Usuario, dados: NovoTreino) -> Treino:
    # Descobre qual treinador é este usuário (a linha dele em "treinadores").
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
        treinadores_id=treinador.id,  # vem do token, nunca do cliente
    )
    sessao.add(novo_treino)
    sessao.commit()
    sessao.refresh(novo_treino)

    # Invalidação explícita: as listas guardadas ficaram velhas, então apagamos.
    cache.apagar_por_prefixo(PREFIXO_DA_LISTA)

    return novo_treino


def listar_treinos(
    sessao: Session, nivel: str | None, limite: int, deslocamento: int
) -> list[TreinoResposta]:
    # Cada combinação de filtro e página tem a sua própria cópia no cache.
    chave = f"{PREFIXO_DA_LISTA}{nivel or 'todos'}:{limite}:{deslocamento}"

    # 1. O cache tem a resposta? Então devolvemos sem tocar no banco (cache hit).
    texto_guardado = cache.ler_do_cache(chave)
    if texto_guardado is not None:
        return _adaptador_da_lista.validate_json(texto_guardado)

    # 2. Não tem (cache miss): consultamos o banco.
    consulta = select(Treino).order_by(Treino.id)
    if nivel is not None:
        consulta = consulta.where(Treino.nivel == nivel)
    consulta = consulta.limit(limite).offset(deslocamento)
    treinos = list(sessao.scalars(consulta))

    # 3. Guardamos no cache para os próximos pedidos (vale por 60 segundos).
    lista = [TreinoResposta.model_validate(treino) for treino in treinos]
    cache.guardar_no_cache(chave, _adaptador_da_lista.dump_json(lista).decode())

    return lista


def buscar_treino(sessao: Session, treino_id: int) -> Treino | None:
    # Devolve None se o treino não existir (a rota transforma em 404).
    return sessao.get(Treino, treino_id)