from pydantic import BaseModel, ConfigDict

class MatchBase(BaseModel):
    winning_team: str | None = None
    demo_filename: str
    file_hash: str

class MatchCreate(MatchBase):
    map_id: int

class MatchResponse(MatchBase):
    id: int
    map_id: int

    model_config = ConfigDict(from_attributes=True)