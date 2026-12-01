
from sqlalchemy import Column, ForeignKey, Table

from app.core.database import Base

membros_has_treinos = Table(
    "membros_has_treinos",
    Base.metadata,
    Column("membros_id", ForeignKey("membros.id"), primary_key=True),
    Column("treinos_id", ForeignKey("treinos.id"), primary_key=True),
)

treinadores_has_especialidades = Table(
    "treinadores_has_especialidades",
    Base.metadata,
    Column("treinadores_id", ForeignKey("treinadores.id"), primary_key=True),
    Column("especialidades_id", ForeignKey("especialidades.id"), primary_key=True),
)