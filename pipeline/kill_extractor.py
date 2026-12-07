from app.database import SessionLocal
from .queries import Queries
from app.models import DiscordUser, KillEvent

class KillExtractor():
    def __init__(self):
        self.db = SessionLocal()
        self.query = Queries(self.db)

    def extract(self, demo, match_id: int, rounds, user: DiscordUser) -> List[KillEvent]:
        kill_events = []
        player = self.query.get_player_by_id(user.player_id)

        PLAYER_STEAMID = player.steam_id

        df = demo.parse_event(
            "player_death", 
            player=["last_place_name", "steamid", "X", "Y", "Z"], 
            other=["total_rounds_played", "is_warmup_period"]
        )

        df = df[df["is_warmup_period"] == False]

        player_df = df[
            (df["attacker_steamid"] == PLAYER_STEAMID)
            |
            (df["user_steamid"] == PLAYER_STEAMID)
        ]

        for _, row in player_df.iterrows():

            killer = self.query.get_player_by_steamid(
                row["attacker_steamid"]
            )

            victim = self.query.get_player_by_steamid(
                row["user_steamid"]
            )

            round_obj = self.query.get_round(match_id, row["total_rounds_played"])

            event = KillEvent(
                round_id=round_obj.id,
                match_id=match.id,
                killer_id=killer.id if killer else None,
                victim_id=victim.id,
                weapon=row["weapon"],
                is_headshot=row["headshot"],
                x=row["attacker_X"],
                y=row["attacker_Y"],
                z=row["attacker_Z"],
            )
            kill_events.append(event)

        return kill_events

