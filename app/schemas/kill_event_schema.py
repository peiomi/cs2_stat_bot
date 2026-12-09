from pydantic import BaseModel, ConfigDict

class KillEventBase(BaseModel):
    weapon: str
    is_headshot: bool
    x: float 
    y: float 
    z: float = 0.0
    tick: int

class KillEventCreate(KillEventBase):
    killer_id: int | None = None
    victim_id: int

class KillEventResponse(KillEventBase):
    id: int
    match_id: int
    round_id: int
    killer_id: int | None
    victim_id: int

    model_config = ConfigDict(from_attributes=True)