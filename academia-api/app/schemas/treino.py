
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class NovoTreino(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=2, max_length=100)
    descricao: str | None = Field(default=None, max_length=5000)

    nivel: Literal["iniciante", "intermediario", "avancado"]

    duracao_minutos: int | None = Field(default=None, ge=1, le=600)


class TreinoResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    descricao: str | None
    nivel: str
    duracao_minutos: int | None
    criado_em: datetime
    treinadores_id: int