
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Treinador(Base):
    __tablename__ = "treinadores"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    
    cref: Mapped[str | None] = mapped_column(String(20), unique=True, nullable=True)

   
    telefone: Mapped[str | None] = mapped_column(String(20), nullable=True)

    usuarios_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id"), unique=True, nullable=False
    )