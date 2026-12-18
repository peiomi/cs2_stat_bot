from pydantic import BaseModel, ConfigDict

class PlayerPositionSnapshotBase(BaseModel):
    team: str
    x: float
    y: float
    z: float

class PlayerPositionSnapshotCreate(PlayerPositionSnapshotBase):
    player_id: int
    kill_event_id: int | None = None
    grenade_event_id: int | None = None

class PlayerPositionSnapshotResponse(PlayerPositionSnapshotBase):
    id: int
    player_id: int
    kill_event_id: int | None = None
    grenade_event_id: int | None = None

    model_config = ConfigDict(from_attributes=True)
