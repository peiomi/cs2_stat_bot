from pydantic import BaseModel, ConfigDict
from ..util import Side

class RoundBase(BaseModel):
    round_number: int
    winning_side: Side
    start_tick: int
    end_tick: int

class RoundCreate(RoundBase):
    pass

class RoundResponse(RoundBase):
    id: int
    match_id: int

    model_config = ConfigDict(from_attributes=True)