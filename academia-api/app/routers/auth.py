from app.core.dependencias import usuario_logado
from app.models.usuario import Usuario

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.auth import LoginEntrada, TokenResposta

from app.core.database import obter_sessao
from app.schemas.usuario import CadastroDeMembro, UsuarioResposta
from app.services import usuario_service

roteador_auth = APIRouter(prefix="/auth", tags=["Autenticação"])


@roteador_auth.post(
    "/cadastro",
    response_model=UsuarioResposta,
    status_code=status.HTTP_201_CREATED,
)
def cadastrar_membro(
    dados: CadastroDeMembro,
    sessao: Session = Depends(obter_sessao),
):
    try:
        usuario_criado = usuario_service.cadastrar_membro(sessao, dados)
    except usuario_service.EmailJaCadastrado:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="E-mail já cadastrado.",
        )

    return usuario_criado

@roteador_auth.post("/login", response_model=TokenResposta)
def entrar(
    dados: LoginEntrada,
    sessao: Session = Depends(obter_sessao),
):
    try:
        token = usuario_service.fazer_login(sessao, dados)
    except usuario_service.CredenciaisInvalidas:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha inválidos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenResposta(access_token=token)

@roteador_auth.get("/eu", response_model=UsuarioResposta)
def quem_sou_eu(usuario: Usuario = Depends(usuario_logado)):
    return usuario