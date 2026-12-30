import discord

from .demo_processor import DemoProcessor
from .event_extractor import EventExtractor
from .player_stats_extractor import PlayerStatsExtractor
from .postgres_loader import PostgresLoader

from app.models import User

class Pipeline():
    def __init__(self, source: str | discord.Attachment, user: User):
        self.processor = DemoProcessor(source)
        self.postgres = PostgresLoader()
        self.user = user
        self.extractor = EventExtractor()
        self.player_stats = PlayerStatsExtractor()

    async def run(self):
        processed_demo = await self.parser.process_demo()
        players = self.processor.process_players()
        self.postgres.load_players(players)

        map_name = self.processor.process_map()
        cs_map = self.postgres.load_map(map_name)

        processed_match = self.processor.process_match(cs_map.id)
        if not processed_match:
            raise Exception("couldn't process match")

        cs_match = self.postgres.load_match(processed_match[0])
        rounds = self.postgres.load_rounds(cs_match.id, processed_match[1])

        player_stats = self.player_stats.extract(processed_demo, cs_match.id, self.user)
        self.postgres.load_player_match_stats(player_stats)

        kill_events = self.extractor.extract_kills(processed_demo, cs.match.id, rounds, self.user)
        kills = self.postgres.load_kill_events(kill_events)
        for kill in kills:
            positions = self.extractor.get_positions(processed_demo, kill)
            self.postgres.load_snapshots(positions)

        grenade_events = self.extractor.extract_nades(processed_demo, cs.match.id, rounds, self.user)
        nades = self.postgres.load_nade_events(grenade_events)
        for nade in nades:
            positions = self.extractor.get_positions(processed_demo, nade)
            self.postgres.load_snapshots(positions)
        