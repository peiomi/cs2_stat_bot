from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import PlayerPositionSnapshot
from ..schemas.player_position_snapshot_schema import (
    PlayerPositionSnapshotCreate,
    PlayerPositionSnapshotResponse
)

router = APIRouter(
    prefix="/matches{match_id}/rounds/{round_number}", 
    tags=["Player Position Snapshots"]
)

def get_player_pos_or_404(
    event_id: int,
    player_id: int,
    db: Session
):

    type_id = None
    event_type = "logic that figures out event type"
    if event_type == "kill_event":
        type_id = PlayerPositionSnapshot.kill_event_id
    elif event_type == "grenade_event":
        type_id = PlayerPositionSnapshot.grenade_event_id

    event_pos = (
        db.query(PlayerPositionSnapshot)
        .filter(
            type_id == event_id,
            PlayerPositionSnapshot.player_id == player_id
        )
        .first()
    )

    if not event_pos:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Player position not found"
        )

    return event_pos

@router.get("/kill-events/{event_id}/player-positions", response_model=list[PlayerPositionSnapshotResponse])
def get_kill_player_positions(
    kill_event_id: int,
    db: Session = Depends(get_db)
):

    event_pos = (
        db.query(PlayerPositionSnapshot)
        .filter(PlayerPositionSnapshot.kill_event_id == kill_event_id)
        .all()
    )

    return event_pos

@router.get("/kill-events/{event_id}/player-positions/{player_id}", response_model=PlayerPositionSnapshotResponse)
def get_kill_player_position(
    event_id: int,
    player_id: int,
    db: Session = Depends(get_db)
):

    return get_player_pos_or_404(event_id, player_id, db)

