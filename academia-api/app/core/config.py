
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracoes(BaseSettings):
    MYSQL_DATABASE: str
    MYSQL_USER: str
    MYSQL_PASSWORD: str
    CHAVE_SECRETA_JWT: str
    EXPIRACAO_DO_TOKEN_MINUTOS: int = 30
    ALGORITMO_JWT: str = "HS256"
    REDIS_PASSWORD: str
    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORTA: int = 6380

    VALIDADE_DO_CACHE_SEGUNDOS: int = 60


    BANCO_HOST: str = "127.0.0.1"
    BANCO_PORTA: int = 3307

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def url_do_banco(self) -> str:
        senha_protegida = quote_plus(self.MYSQL_PASSWORD)
        return (
            f"mysql+pymysql://{self.MYSQL_USER}:{senha_protegida}"
            f"@{self.BANCO_HOST}:{self.BANCO_PORTA}/{self.MYSQL_DATABASE}"
        )


configuracoes = Configuracoes()