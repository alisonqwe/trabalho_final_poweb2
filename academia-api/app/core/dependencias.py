
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import obter_sessao
from app.core.seguranca import TokenInvalido, ler_token_de_acesso
from app.models.usuario import Usuario

esquema_bearer = HTTPBearer(auto_error=False)


def _erro_nao_autenticado() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não autenticado.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def usuario_logado(
    credenciais: HTTPAuthorizationCredentials | None = Depends(esquema_bearer),
    sessao: Session = Depends(obter_sessao),
) -> Usuario:
    if credenciais is None:
        raise _erro_nao_autenticado()

    try:
        conteudo = ler_token_de_acesso(credenciais.credentials)
        usuario_id = int(conteudo["sub"])
    except (TokenInvalido, ValueError):
        raise _erro_nao_autenticado()

    usuario = sessao.get(Usuario, usuario_id)
    if usuario is None:
        raise _erro_nao_autenticado()

    return usuario

def exigir_papel(*papeis_permitidos: str):

    def verificar(usuario: Usuario = Depends(usuario_logado)) -> Usuario:
        if usuario.papel not in papeis_permitidos:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para esta ação.",
            )
        return usuario

    return verificar