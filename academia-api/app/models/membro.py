
from datetime import date

from sqlalchemy import Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Membro(Base):
    __tablename__ = "membros"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

   
    telefone: Mapped[str | None] = mapped_column(String(20), nullable=True)

    
    data_nascimento: Mapped[date | None] = mapped_column(Date, nullable=True)


    data_matricula: Mapped[date] = mapped_column(Date, nullable=False)

    usuarios_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id"), unique=True, nullable=False
    )