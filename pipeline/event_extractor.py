import pandas as pd

from app import SessionLocal
from .queries import Queries
from app.models import DiscordUser, KillEvent, GrenadeEvent, PlayerPositionSnapshot
from app.util import GrenadeType, Side

class EventExtractor():
    def __init__(self):
        self.db = SessionLocal()
        self.query = Queries(self.db)

    def extract_kills(self, demo, match_id: int, user: DiscordUser) -> List[KillEvent]:
        kill_events = []
        player = self.query.get_player_by_id(user.player_id)

        PLAYER_STEAMID = player.steam_id

        df = demo.parse_event(
            "player_death", 
            player=["last_place_name", "steamid", "X", "Y", "Z", "team_num"], 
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

            if killer and killer.steam_id == PLAYER_STEAMID:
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
                is_trade=False,
                x=x,
                y=y,
                z=z,
            )
            kill_events.append(event)

        self._mark_trades(df, player_df, kill_events, PLAYER_STEAMID)

        return kill_events

    def _mark_trades(self, df, player_df, kill_events, player_steamid):
        # cs is 64 tick, not sure about faceit 
        trade_window_ticks = 5 * 64
        player = self.query.get_player_by_steamid(player_steamid)

        df = df.sort_values("tick").reset_index(drop=True)

        for _, player_kill_event in player_df.iterrows():
            # in the df NaN is used for missing vals
            if pd.isna(player_kill_event["attacker_steamid"]):
                continue

            curr_tick = player_kill_event["tick"]
            curr_round = player_kill_event["total_rounds_played"]

            is_trade = False

            # events where player is killer
            if player_kill_event["attacker_steamid"] == player_steamid:

                potential_trades = df[
                    (df["attacker_steamid"] == player_kill_event["user_steamid"])
                    & (df["tick"] < curr_tick)
                    & (df["tick"] >= curr_tick - trade_window_ticks)
                    & (df["total_rounds_played"] == curr_round)
                ]

                for _, prev_kill in potential_trades.iterrows():

                    # original victim needs to be on current player's team
                    if prev_kill["user_team_num"] == player_kill_event["attacker_team_num"]:
                        is_trade = True
                        break

            # events where player is victim
            elif player_kill_event["user_steamid"] == player_steamid:

                potential_trades = df[
                    (df["user_steamid"] == player_kill_event["attacker_steamid"])
                    & (df["tick"] > curr_tick)
                    & (df["tick"] <= curr_tick + trade_window_ticks)
                    & (df["total_rounds_played"] == curr_round)
                ]

                for _, next_kill in potential_trades.iterrows():
                    if next_kill["attacker_team_num"] == player_kill_event["user_team_num"]:
                        is_trade = True
                        break

            # i will figure out a better solution than looping thru events every time 
            # but this is all i can wrap my head around rn v_v
            if is_trade:
                for event in kill_events:
                    if event.tick == curr_tick and (event.killer_id == player.id or event.victim_id == player.id):
                        event.is_trade = True
                        break


    def extract_nades(self, demo, match_id: int, user: DiscordUser) -> List[GrenadeEvent]:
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

        he_events = []
        molotov_events = []

        inferno_expires_df = filtered_events.get("inferno_expire")

        grenade_types = {
            "flashbang_detonate": GrenadeType.FLASHBANG,
            "hegrenade_detonate": GrenadeType.HE,
            "smokegrenade_detonate": GrenadeType.SMOKE,
            "inferno_startburn": GrenadeType.MOLOTOV,
            "decoy_detonate": GrenadeType.DECOY
        }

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

                    # blind time is average blind time of all blinded players 
                    # havent decided if it should be this or average of ALL players blinded & not blinded
                    event.blind_time = (
                        total_blind_time / players_blinded
                        if players_blinded > 0
                        else 0
                    )

                elif grenade_type == GrenadeType.HE:
                    he_events.append({
                        "round": row["total_rounds_played"],
                        "tick": int(row["tick"]),
                        "entityid": row["entityid"],
                        "event": event
                    })

                elif grenade_type == GrenadeType.MOLOTOV:
                    expiration = inferno_expires_df[
                        (
                            inferno_expires_df["entityid"]
                            == row["entityid"]
                        ) &
                        (
                            inferno_expires_df["total_rounds_played"]
                            == row["total_rounds_played"]
                        ) &
                        (
                            inferno_expires_df["tick"]
                            > row["tick"]
                        )
                    ].sort_values("tick")

                    if expiration.empty:
                        end_tick = None
                    else:
                        end_tick = int(
                            expiration.iloc[0]["tick"]
                        )

                    molotov_events.append({
                        "round": row["total_rounds_played"],
                        "start_tick": int(row["tick"]),
                        "end_tick": end_tick,
                        "entityid": row["entityid"],
                        "event": event
                    })

                grenade_events.append(event)

        # calculate he damage
        for _, dmg_row in he_dmg_df.iterrows():
            dmg_tick = int(dmg_row["tick"])
            dmg_round = int(dmg_row["total_rounds_played"])
            damage = int(dmg_row["dmg_health"])

            matching_hes = [
                grenade for grenade in he_events
                if grenade["round"] == dmg_round and grenade["tick"] == dmg_tick
            ]

            all_he_detonations = filtered_events.get("hegrenade_detonate")

            same_tick_hes = all_he_detonations[
                (all_he_detonations["tick"] == dmg_tick) &
                (
                    all_he_detonations["total_rounds_played"]
                    == dmg_round
                )
            ]

            if len(matching_hes) == 1 and len(same_tick_hes) == 1:

                matching_hes[0]["event"].damage += damage

            else:
                raise ValueError(
                    f"There shouldn't be more than 1 HE thrown by 1 player at the same time,"
                    f"couldn't assign HE damage at tick {dmg_tick}, round {dmg_round + 1}"
                )

        # calculate molly damage
        for _, dmg_row in molotov_dmg_df.iterrows():
            dmg_tick = int(dmg_row["tick"])
            dmg_round = int(dmg_row["total_rounds_played"])
            damage = int(dmg_row["dmg_health"])

            matching_molotovs = [
                molotov for molotov in molotov_events
                if (
                    molotov["round"] == dmg_round
                    and molotov["start_tick"] <= dmg_tick
                    and (
                        molotov["end_tick"] is None
                        or dmg_tick <= molotov["end_tick"]
                    )
                )
            ]

            if len(matching_molotovs) == 1:
                matching_molotovs[0]["event"].damage += damage

            else:
                raise ValueError(
                    f"There shouldn't be more than 1 molly thrown by 1 player at the same time,"
                    f"couldn't assign molly damage at tick {dmg_tick}, round {dmg_round + 1}"
                )

        return grenade_events

    def get_positions(self, demo, event):
        snapshots = []
        positions = demo.parse_ticks(["X", "Y", "Z", "is_alive", "team_num"], ticks=[event.tick])
        for _, pos_row in positions.iterrows():
            if pos_row["team_num"] < 2:
                continue

            snapshot = PlayerPositionSnapshot(
                player_id=self.query.get_player(pos_row["user_steamid"]),
                kill_event_id=None,
                grenade_event_id=None,
                team=Side.CT if pos_row["team_num"] == 3 else Side.T,
                x=pos_row["user_x"],
                y=pos_row["user_y"],
                z=pos_row["user_z"]
            )

            if isinstance(event, GrenadeEvent):
                snapshot.grenade_event_id=event.id
            elif isinstance(event, KillEvent):
                snapshot.kill_event_id=event.id

            snapshots.append(snapshot)

        return snapshots


        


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