from app.database import SessionLocal
from app.models import DiscordUser, Player, PlayerMatchStats, Match
from app.util import CSRank
from .queries import Queries

class PlayerStatsExtractor():
    def __init__(self):
        self.db = SessionLocal()
        self.player = None # i dont remember why im keeping track of player here
        self.query = Queries(self.db)  

    def extract(self, demo, match_id: int, user: DiscordUser) -> PlayerMatchStats:
        self.player = self.query.get_player_by_id(user.player_id)
        
        PLAYER_STEAMID = self.player.steam_id

        max_tick = demo.parse_event("round_end")["tick"].max()
        wanted_fields = ["kills_total", "deaths_total", "assists_total", "headshot_kills_total", "rank", "damage_total", "total_rounds_played"]
        df = demo.parse_ticks(wanted_fields, ticks=[max_tick])

        player_df = df[df["steamid"].astype(str) == str(PLAYER_STEAMID)]
        if player_df.empty:
            raise Exception("could not extract player stats")

        stats = player_df.iloc[0].to_dict()

        rank_val = stats["rank"]

        if rank_val <= 18:
            rank_enum = CSRank(rank_val)
            rank_str = rank_enum.display_name
        else:
            rank_str = str(rank_val)

        player_stats = PlayerMatchStats(
            player_id=user.player_id,
            match_id=match_id,
            kills=stats["kills_total"],
            deaths=stats["deaths_total"],
            assists=stats["assists_total"],
            hs_kills=stats["headshot_kills_total"],
            adr=stats["damage_total"] // stats["total_rounds_played"],
            rating=rank_val
        )

        return player_stats
