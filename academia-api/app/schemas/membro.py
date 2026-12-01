
from datetime import date

from pydantic import BaseModel, EmailStr


class MembroResposta(BaseModel):
    id: int
    nome: str
    email: EmailStr
    telefone: str | None
    data_nascimento: date | None
    data_matricula: date