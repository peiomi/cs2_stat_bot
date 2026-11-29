import discord
from . import (
    DemoProcessor,
    RoundExtractor,
    KillExtractor,
    GrenadeExtractor,
    PlayerStatsExtractor,
    PostgresLoader
)

class Pipeline():
    def __init__(self, source: str | discord.Attachment):
        self.processor = DemoProcessor(source)
        self.rounds = RoundExtractor()
        self.kills = KillExtractor()
        self.grenades = GrenadeExtractor()
        self.player_stats = PlayerStatsExtractor()
        self.postgres = PostgresLoader()

    async def run(self):
        # real code
        processed_demo = await self.parser.process_demo()
        players = self.processor.process_players()
        self.postgres.load_players(players)

        map_name = self.processor.process_map()
        cs_map = self.postgres.load_map(map_name)

        processed_match = self.processor.process_match(cs_map.id)
        if processed_match:
            cs_match = self.postgres.load_match(processed_match)

        # fake TODO code 
        rounds = self.rounds.extract(processed_demo)
        kill_events = self.kills.extract(processed_demo)
        grenade_events = self.grenades.extract(processed_demo)
        player_stats = self.player_stats.extract(processed_demo)

        self.postgres.load(
            rounds=rounds,
            kill_events=kill_events,
            grenade_events=grenade_events,
            player_stats=player_stats
        )

if __name__ == "__main__":
    pipeline = Pipeline()
    pipeline.run()