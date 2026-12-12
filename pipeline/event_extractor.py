from app import SessionLocal
from .queries import Queries
from app.models import DiscordUser, KillEvent, GrenadeEvent

class EventExtractor():
    def __init__(self):
        self.db = SessionLocal()
        self.query = Queries(self.db)

    def extract_kills(self, demo, match_id: int, rounds, user: DiscordUser) -> List[KillEvent]:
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

            if killer.steam_id == PLAYER_STEAMID:
                x=row["attacker_X"]
                y=row["attacker_Y"]
                z=row["attacker_Z"]
            elif victim.steam_id == PLAYER_STEAMID:
                x=row["user_X"]
                y=row["user_Y"]
                z=row["user_Z"]

            round_obj = self.query.get_round(match_id, row["total_rounds_played"])

            event = KillEvent(
                round_id=round_obj.id,
                match_id=match.id,
                killer_id=killer.id if killer else None,
                victim_id=victim.id,
                weapon=row["weapon"],
                is_headshot=row["headshot"],
                x=x,
                y=y,
                z=z,
            )
            kill_events.append(event)

        return kill_events

    def extract_nades(self, demo, match_id: int, rounds, user: DiscordUser) -> List[GrenadeEvent]:
        grenade_events = []
        player = self.query.get_player_by_id(user.player_id)

        PLAYER_STEAMID = player.steam_id

        # tysm demoparser2 peeps for the examples
        event_names = [
            "flashbang_detonate", "hegrenade_detonate", "smokegrenade_detonate", 
            "player_hurt", "player_blind", "inferno_startburn", "decoy_detonate"
        ]

        begin_new_match_df = next((df for event_name, df in all_events if event_name == 'begin_new_match'), None)
        match_start_tick = begin_new_match_df['tick'].iloc[0] if begin_new_match_df is not None else 0

        filtered_events = {
            event_name: df[df['tick'] >= match_start_tick]
            for event_name, df in all_events
        }
        
        flash_events = filtered_events.get("player_blind")
        player_hurt_events = filtered_events.get("player_hurt")

        flash_detonate_events = filtered_events.get("flashbang_detonate")
        flash_detonate_df = flash_detonate_events[
            flash_detonate_events["user_steamid"].astype(str) == str(PLAYER_STEAMID)
            ]

        he_detonate_events = filtered_events.get("hegrenade_detonate")
        he_detonate_df = he_detonate_events[
            he_detonate_events["user_steamid"].astype(str) == str(PLAYER_STEAMID)
        ]

        smoke_detonate_events = filtered_events.get("smokegrenade_detonate")
        smoke_detonate_df = smoke_detonate_events[
            smoke_detonate_events["user_steamid"].astype(str) == str(PLAYER_STEAMID)
        ]

        molly_starts_burn_events = filtered_events.get("inferno_startburn")
        molly_starts_burn_df = molly_starts_burn_events[
            molly_starts_burn_events["user_steamid"].astype(str) == str(PLAYER_STEAMID)
        ]

        decoy_detonates_events = filtered_events.get("decoy_detonate")
        decoy_detonates_df = decoy_detonates_events[
            decoy_detonates_events["user_steamid"].astype(str) == str(PLAYER_STEAMID)
        ]


        """ for _, row in player_df.iterrows():

            event = GrenadeEvent(
                round_id=,
                match_id=match_id,
                player_id=player.id,
                grenade_type=,
                damage=,
                blind_time=,
                x=,
                y=,
                z=
            )
            grenade_event.append(event) """

        return grenade_events


# props 
""" 
round_start
['game_time', 'round', 'tick']

smokegrenade_detonate
['entityid', 'game_time', 'tick', 'user_name', 'user_steamid', 'x', 'y', 'z']

need to add ticks to events models so i can find position of enemies at the time of 
smoke detonation to show successful blocking by smokes 

same with mollies -> even if it didnt damage anyone it could've blocked them from entering 

hegrenade_detonate
['entityid', 'game_time', 'tick', 'user_name', 'user_steamid', 'x', 'y', 'z']

decoy_detonate
['entityid', 'game_time', 'tick', 'user_name', 'user_steamid', 'x', 'y', 'z']

player_blind
['attacker_name', 'attacker_steamid', 'blind_duration', 'entityid', 'game_time', 'tick', 'user_name', 'user_steamid']

player_hurt
['armor', 'attacker_name', 'attacker_steamid', 'dmg_armor', 'dmg_health', 'game_time', 'health', 'hitgroup', 'tick', 'user_name', 'user_steamid', 'weapon']

flashbang_detonate
['entityid', 'game_time', 'tick', 'user_name', 'user_steamid', 'x', 'y', 'z']

begin_new_match
['game_time', 'tick']

round_end
['game_time', 'reason', 'round', 'tick', 'winner']

inferno_startburn
['entityid', 'game_time', 'tick', 'user_name', 'user_steamid', 'x', 'y', 'z' 

"""