
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Checkin(Base):
    __tablename__ = "checkins"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    data_hora: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    membros_id: Mapped[int] = mapped_column(
        ForeignKey("membros.id"), nullable=False
    )