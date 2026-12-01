
from pydantic import BaseModel, EmailStr, Field


class LoginEntrada(BaseModel):
    email: EmailStr
    senha: str = Field(max_length=128)


class TokenResposta(BaseModel):
    access_token: str
    token_type: str = "bearer"