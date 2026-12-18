from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, Float, CheckConstraint
from sqlalchemy.orm import relationship
from ..database import Base

class PlayerPositionSnapshot(Base):
    __tablename__ = "player_position_snapshots"

    id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey("players.id"))
    kill_event_id = Column(Integer, ForeignKey("kill_events.id"), nullable=True)
    grenade_event_id = Column(Integer, ForeignKey("grenade_events.id"), nullable=True)
    team = Column(String, nullable=False)
    x = Column(Float)
    y = Column(Float)
    z = Column(Float)

    # __table_args__ arg has to be a tuple so trailing comma importanto
    # can also be dict or None
    __table_args__ = (
        CheckConstraint(
            """
            (kill_event_id IS NOT NULL AND grenade_event_id IS NULL)
            OR
            (kill_event_id IS NULL AND grenade_event_id IS NOT NULL)
            """,
            name="check_single_event"
        ),
    )

    kill_event = relationship(
        "KillEvent",
        back_populates="player_positions"
    )

    grenade_event = relationship(
        "GrenadeEvent",
        back_populates="player_positions"
    )

    player = relationship(
        "Player",
        back_populates="player_position"
    )