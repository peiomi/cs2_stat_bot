from demoparser2 import DemoParser 
import requests
import bz2
import shutil
import discord
from pathlib import Path
from pandas import DataFrame
import hashlib

from app.models import Match, Round

class DemoProcessor():
    def __init__(self, source: str | discord.Attachment):
        self.source = source
        self.demo = None
        self.demo_name = ""
        self.file_hash = ""

    async def process_demo(self) -> DemoParser:
        if isinstance(self.source, str):
            response = requests.get(self.source)
            response.raise_for_status()

            compressed_name = Path(self.source).name
            with open(compressed_name, "wb") as f:
                f.write(response.content)

            self.demo_name = compressed_name.removesuffix(".bz2")

            with bz2.open(compressed_name, "rb") as source:
                with open(self.demo_name, "wb") as dest:
                    shutil.copyfileobj(source, dest)

        elif isinstance(self.source, discord.Attachment):
            if self.source.filename.endswith(".dem"):
                self.demo_name = self.source.filename

                await self.source.save(self.demo_name)

            elif self.source.filename.endswith(".dem.bz2"):
                compressed_name = self.source.filename

                await self.source.save(compressed_name)

                self.demo_name = compressed_name.removesuffix(".bz2")

                with bz2.open(compressed_name, "rb") as source:
                    with open(self.demo_name, "wb") as dest:
                        shutil.copyfileobj(source, dest)

            else:
                raise ValueError("File must be .dem or .dem.bz2")

        self.file_hash = self.get_file_hash(self.demo_name)

        self.demo = DemoParser(self.demo_name)

        return self.demo

    # doing this to prevent duplicate demos
    def get_file_hash(self, filename: str) -> str:
        sha256 = hashlib.sha256()

        with open(filename, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)

        return sha256.hexdigest()

    def process_players(self) -> DataFrame:
        if self.demo is None:
            raise ValueError("process_demo() must be called first")

        players = self.demo.parse_player_info()
        
        return players

    def process_map(self) -> str:
        if self.demo is None:
            raise ValueError("process_demo() must be called first")

        header = self.demo.parse_header()
        map_name = header["map_name"]

        return map_name

    def process_match(self, map_id: int) -> tuple[Match, list[dict]]:
        if self.demo is None:
            raise ValueError("process_demo() must be called first")

        cs_match = Match(
            file_hash=self.file_hash,
            map_id=map_id,
            demo_filename=self.demo_name
        )
        
        winning_team = None
        
        df_rounds = self.demo.parse_event("round_end")
        if df_rounds.empty or "winner" not in df_rounds.columns:
            raise Exception("could not process rounds")

        team_a_score = 0 # t-start
        team_b_score = 0 # ct-start

       
        TEAM_MAP = { 2: "t", 3: "ct"}
        rounds = []

        for idx, row in df_rounds.iterrows():
            round_num = idx + 1
            winner_side = row.get("winner")

            team_a_side = self._get_team_a_side(round_num)

    
            if winner_side == team_a_side:
                team_a_score +=1
            elif winner_side in (2, 3): 
                team_b_score +=1

            round_data = {
                "round_number": round_num,
                "winning_side": TEAM_MAP.get(winner_side)
            }
            rounds.append(round_data)

        if team_a_score > team_b_score:
            winning_team = "t-start"
        elif team_b_score > team_a_score:
            winning_team = "ct-start"

        if winning_team:
            cs_match.winning_team=winning_team
            
        return (cs_match, rounds)

    def _get_team_a_side(self, round_num: int) -> int:
        if round_num <= 24:
            return 2 if round_num <= 12 else 3

        else:
            ot_round = round_num - 25
            return 2 if (ot_round % 6) < 3 else 3
    
        
# just for experimenting w demoparser2
if __name__ == "__main__":
    demo = DemoParser("003853913717792047283_0996826481.dem")
    PLAYER_STEAMID = 76561199082149020

    all_events = demo.list_game_events()
    print(all_events)

    event_names = [
        "begin_new_match", "round_start", "round_end", "flashbang_detonate",
        "hegrenade_detonate",  "molotov_detonate", "smokegrenade_detonate", 
        "player_hurt", "player_blind", "inferno_startburn", "decoy_detonate"
    ]


    begin_new_match_df = next((df for event_name, df in all_events if event_name == 'begin_new_match'), None)
    match_start_tick = begin_new_match_df['tick'].iloc[0] if begin_new_match_df is not None else 0

    filtered_events = [(event_name, df[df['tick'] >= match_start_tick]) for event_name, df in all_events]
    for event_name, df in filtered_events:
        print(event_name)
        print(df.columns.tolist())
    

    player_hurt_df = demo.parse_event("player_hurt", player=["weapon"])
    print(set(player_hurt_df["weapon"].unique()))


    wanted_props = [ "player_name", "player_steamid"]
    tick_values = set()
    for _, df in filtered_events:
        tick_values.update(df['tick'].unique())
    all_ticks = demo.parse_ticks(wanted_props, ticks=list(tick_values))

    all_ticks_map = {}
    for tick in all_ticks.itertuples():
        if tick.tick not in all_ticks_map:
            all_ticks_map[tick.tick] = []
        all_ticks_map[tick.tick].append(tick)

    game_end_events = next((df for event_name, df in filtered_events if event_name == 'round_end'), None)
    game_end_tick = max(game_end_events['tick']) if game_end_events is not None else 0
    scoreboard = all_ticks_map.get(game_end_tick, [])


