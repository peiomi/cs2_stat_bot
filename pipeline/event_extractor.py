from app import SessionLocal
from .queries import Queries
from app.models import DiscordUser, KillEvent, GrenadeEvent
from app.util import GrenadeType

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

            round_num = row["total_rounds_played"] + 1
            round_obj = self.query.get_round(match_id, round_num)

            event = KillEvent(
                round_id=round_obj.id,
                killer_id=killer.id if killer else None,
                victim_id=victim.id,
                weapon=row["weapon"],
                is_headshot=row["headshot"],
                tick=row["tick"],
                is_trade=""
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
            "player_hurt", "player_blind", "inferno_startburn", "inferno_expire",
            "decoy_detonate", "begin_new_match"
        ]

        all_events = demo.parse_events(
            event_names, 
            player=["steamid", "X", "Y", "Z"], 
            other=["total_rounds_played", "is_warmup_period"]
        )

        begin_new_match_df = next((df for event_name, df in all_events if event_name == 'begin_new_match'), None)
        match_start_tick = (
            begin_new_match_df["tick"].iloc[0]
            if begin_new_match_df is not None and not begin_new_match_df.empty
            else 0
        )

        filtered_events = {
            event_name: df[
                (df["tick"] >= match_start_tick) &
                (df["is_warmup_period"] == False)
            ] 
            for event_name, df in all_events
            if event_name != "begin_new_match"
        }

        # blind events
        flash_events = filtered_events.get("player_blind")
        player_flash_df = flash_events[
            flash_events["attacker_steamid"].astype(str)
            == PLAYER_STEAMID
        ]

        # damage events
        player_hurt_events = filtered_events.get("player_hurt")
        dmg_df = player_hurt_events[player_hurt_events["attacker_steamid"].astype(str) == PLAYER_STEAMID]
        he_dmg_df = dmg_df[dmg_df["weapon"] == "hegrenade"]
        molotov_dmg_df = dmg_df[dmg_df["weapon"] == "inferno"]

        # molly expires events
        inferno_expires_df = filtered_events["inferno_expire"]

        dmg_ticks = set(molotov_dmg_df["tick"])

        all_ticks_map = {}

        if dmg_ticks:
            all_ticks = demo.parse_ticks(["X", "Y", "Z", "team_num"], ticks=list(dmg_ticks))

            for tick in all_ticks.itertuples():

                if tick.tick not in all_ticks_map:
                    all_ticks_map[tick.tick] = []

                all_ticks_map[tick.tick].append(tick)

        grenade_types = {
            "flashbang_detonate": GrenadeType.FLASHBANG,
            "hegrenade_detonate": GrenadeType.HE,
            "smokegrenade_detonate": GrenadeType.SMOKE,
            "inferno_startburn": GrenadeType.MOLOTOV,
            "decoy_detonate": GrenadeType.DECOY
        }

        # stores info for each molly: entityid, round #, start/end tick, event object
        molotov_intervals = []

        for event_name, grenade_type in grenade_types.items():
            df = filtered_events.get(event_name)
            if df is None or df.empty:
                continue

            player_df = df[df["user_steamid"].astype(str)== PLAYER_STEAMID]

            for _, row in player_df.iterrows():
                round_num = row["total_rounds_played"] + 1
                round_obj = self.query.get_round(match_id, round_num)

                event = GrenadeEvent(
                    round_id=round_obj.id,
                    player_id=player.id,
                    grenade_type=grenade_type,
                    damage=0,
                    blind_time=0,
                    tick=row["tick"],
                    x=row["x"],
                    y=row["y"],
                    z=row["z"]
                )

                if grenade_type == GrenadeType.FLASHBANG:
                    blinded_players = player_flash_df[
                        (player_flash_df["entityid"] == row["entityid"]) &
                        (player_flash_df["tick"] == row["tick"])
                    ]

                    total_blind_time = blinded_players["blind_duration"].sum()
                    players_blinded = blinded_players["user_steamid"].nunique()
                    event.blind_time = (
                        total_blind_time / players_blinded
                        if players_blinded > 0
                        else 0
                    )

                elif grenade_type == GrenadeType.HE:
                    nade_dmg = he_dmg_df[
                        (he_dmg_df["tick"] == row["tick"]) &
                        (he_dmg_df["total_rounds_played"] == row["total_rounds_played"])
                    ]

                    # seperate dmg from multiple HE detonating at once
                    same_tick_hes = filtered_events["hegrenade_detonate"]
                    same_tick_hes = same_tick_hes[
                        (
                            same_tick_hes["tick"] == row["tick"]
                        ) &
                        (
                            same_tick_hes["total_rounds_played"] == row["total_rounds_played"]
                        )
                    ]

                    if len(same_tick_hes) == 1:
                        event.damage = nade_dmg["dmg_health"].sum()

                elif grenade_type == GrenadeType.MOLOTOV:
                    expiration = inferno_expires_df[
                        (
                            inferno_expires_df["entityid"]
                            == row["entityid"]
                        ) &
                        (
                            inferno_expires_df["tick"]
                            > row["tick"]
                        ) &
                        (
                            inferno_expires_df["total_rounds_played"]
                            == row["total_rounds_played"]
                        )
                    ].sort_values("tick")

                    if not expiration.empty:

                        start_tick = int(row["tick"])
                        end_tick = int(
                            expiration.iloc[0]["tick"]
                        )

                        molotov_intervals.append({
                            "entityid": row["entityid"],
                            "round": row["total_rounds_played"],
                            "start_tick": start_tick,
                            "end_tick": end_tick,
                            "event": event
                        })

 
                grenade_events.append(event)

        # solution to seperate damage from multiple mollies 
        for _, dmg_row in molotov_dmg_df.iterrows():
            dmg_tick = dmg_row["tick"]
            dmg_round = dmg_row["total_rounds_played"]

            active_molotovs = [
                molotov for molotov in molotov_intervals
                if (
                    molotov["round"] == dmg_round
                    and molotov["start_tick"] <= dmg_tick <= molotov["end_tick"]
                )
            ]

            if len(active_molotovs) == 1:
                active_molotovs[0]["event"].damage += dmg_row["dmg_health"]

            elif len(active_molotovs) > 1:
                victim_steamid

        return grenade_events

    def get_positions(self, demo, ticks):
        positions = demo.parse_ticks(["X", "Y", "Z"], ticks)


        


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