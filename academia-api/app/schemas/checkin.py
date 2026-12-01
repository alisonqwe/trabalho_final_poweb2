
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CheckinResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    data_hora: datetime
    membros_id: int