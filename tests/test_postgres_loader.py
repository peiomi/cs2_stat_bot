import unittest
import pandas as pd

from unittest.mock import MagicMock, patch
from pipeline.postgres_loader import PostgresLoader
from pipeline.demo_processor import DemoProcessor
from pipeline.queries import Queries
from app.models import (
    DiscordUser, Player, GuildMembership, Guild, 
    Map, Match, Round, PlayerMatchStats, KillEvent, 
    GrenadeEvent, PlayerPositionSnapshot
)
from app.util import GrenadeType

# i feel like this is dumb but its actually helping me debug the module  

class TestPostgresLoader(unittest.TestCase):
    
    def test_load_player(self):
        loader = PostgresLoader()
        query = Queries(loader.db)
        processor = DemoProcessor("url")

        processor.demo = MagicMock()
        processor.demo.parse_player_info.return_value = pd.DataFrame({
            "steamid": ["iseuhfishdfbn8ef90"],
            "name": ["bobsie"]
        })

        players = processor.process_players()
        loaded_players = loader.load_players(players)
        player = loaded_players[0]

        self.assertIsNotNone(player.id)
        query.delete_player(player)

    def test_load_user(self):
        loader = PostgresLoader()
        query = Queries(loader.db)

        player = Player(
            steam_id="11111111111111111",
            player_name="ya mama"
        )
        loaded_player = loader.load_player(player)

        user = DiscordUser(
            username="sweet p",
            discord_user_id="5555555",
            player_id=loaded_player.id
        )
        loaded_user = loader.load_user(user, loaded_player)

        self.assertIsNotNone(loaded_user.id)
        query.delete_user(loaded_user)
        query.delete_player(loaded_player)

    def test_load_guild(self):
        loader = PostgresLoader()
        query = Queries(loader.db)

        guild = Guild(
            guild_id="discordserverid",
            name="trash cans"
        )
        loaded_guild = loader.load_guild(guild)

        self.assertIsNotNone(loaded_guild.id)
        query.delete_guild(loaded_guild)

    def test_load_guild_memebership(self):
        loader = PostgresLoader()
        query = Queries(loader.db)

        player = Player(
            steam_id="1111111111111",
            player_name="ya mama"
        )
        loaded_player = loader.load_player(player)

        user = DiscordUser(
            username="sweet p",
            discord_user_id="5555",
            player_id=loaded_player.id
        )
        loaded_user = loader.load_user(user, loaded_player)

        guild = Guild(
            guild_id="discordserverid1111111",
            name="1k elo"
        )
        loaded_guild = loader.load_guild(guild)

        membership = GuildMembership(
            nickname="ya mama",
            guild_id=loaded_guild.id,
            discord_user_id=loaded_user.id,
            member_role="lurker"
        )
        loaded_membership = loader.load_guild_member(membership)

        self.assertIsNotNone(loaded_membership.id)
        query.delete_guild_member(loaded_membership)
        query.delete_user(loaded_user)
        query.delete_player(loaded_player)
        query.delete_guild(loaded_guild)

    def test_load_map(self):
        loader = PostgresLoader()
        query = Queries(loader.db)

        loaded_map = loader.load_map(map_name="anoobis")

        self.assertIsNotNone(loaded_map.id)
        query.delete_map(loaded_map)

    def test_load_match(self):
        loader = PostgresLoader()
        query = Queries(loader.db)

        loaded_map = loader.load_map(map_name="cache_me_outside")

        cs_match = Match(
            file_hash="hashimoto",
            map_id=loaded_map.id,
            demo_filename="i_forgot_why_i_even_have_this_field",
            winning_team="ct_start"
        )
        loaded_match = loader.load_match(cs_match)

        self.assertIsNotNone(loaded_match.id)
        query.delete_match(loaded_match)
        query.delete_map(loaded_map)

    def test_load_rounds(self):
        loader = PostgresLoader()
        query = Queries(loader.db)

        loaded_map = loader.load_map(map_name="dust_sux")
        cs_match = Match(
            file_hash="hashimoto",
            map_id=loaded_map.id,
            demo_filename="i_forgot_why_i_even_have_this_field",
            winning_team="ct_start"
        )
        loaded_match = loader.load_match(cs_match)

        rounds = [
            {"round_number": 1, "winning_side": "t", "start_tick": 0, "end_tick": 1},
            {"round_number": 2, "winning_side": "t", "start_tick": 2, "end_tick": 3},
            {"round_number": 3, "winning_side": "ct", "start_tick": 4, "end_tick": 5}
        ]

        loaded_rounds = loader.load_rounds(loaded_match.id, rounds)

        self.assertIsNotNone(loaded_rounds[0].id)
        self.assertEqual(loaded_rounds[0].round_number, 1)
        self.assertEqual(loaded_rounds[0].winning_side, "t")
        self.assertEqual(loaded_rounds[0].start_tick, 0)
        self.assertEqual(loaded_rounds[0].end_tick, 1)

        self.assertIsNotNone(loaded_rounds[1].id)
        self.assertEqual(loaded_rounds[1].round_number, 2)
        self.assertEqual(loaded_rounds[1].winning_side, "t")
        self.assertEqual(loaded_rounds[1].start_tick, 2)
        self.assertEqual(loaded_rounds[1].end_tick, 3)

        self.assertIsNotNone(loaded_rounds[2].id)
        self.assertEqual(loaded_rounds[2].round_number, 3)
        self.assertEqual(loaded_rounds[2].winning_side, "ct")
        self.assertEqual(loaded_rounds[2].start_tick, 4)
        self.assertEqual(loaded_rounds[2].end_tick, 5)

        query.delete_rounds(loaded_rounds)
        query.delete_match(loaded_match)
        query.delete_map(loaded_map)


    def test_load_player_match_stats(self):
        loader = PostgresLoader()
        query = Queries(loader.db)

        player = Player(
            steam_id="1111111111111",
            player_name="ya mama"
        )
        loaded_player = loader.load_player(player)

        loaded_map = loader.load_map(map_name="infernade_sim")
        cs_match = Match(
            file_hash="hashimoto",
            map_id=loaded_map.id,
            demo_filename="i_forgot_why_i_even_have_this_field",
            winning_team="ct_start"
        )
        loaded_match = loader.load_match(cs_match)

        player_stats = PlayerMatchStats(
            player_id=loaded_player.id,
            match_id=loaded_match.id,
            starting_side="t",
            kills=20,
            deaths=0,
            assists=5,
            hs_kills=15,
            adr=90,
            rating="20000"
        )

        loaded_stats = loader.load_player_match_stats(player_stats)
        self.assertIsNotNone(loaded_stats.id)

        query.delete_player_stats(loaded_stats)
        query.delete_player(loaded_player)
        query.delete_match(loaded_match)
        query.delete_map(loaded_map)

    def test_load_events(self):
        loader = PostgresLoader()
        query = Queries(loader.db)

        killer = Player(
            steam_id="9999",
            player_name="cute name"
        )
        loaded_killer = loader.load_player(killer)
        victim = Player(
            steam_id="6969",
            player_name="dum name"
        )
        loaded_victim = loader.load_player(victim)

        loaded_map = loader.load_map(map_name="nuke")
        cs_match = Match(
            file_hash="hashimoto",
            map_id=loaded_map.id,
            demo_filename="i_forgot_why_i_even_have_this_field",
            winning_team="ct_start"
        )
        loaded_match = loader.load_match(cs_match)
        rounds = [
            {"round_number": 1, "winning_side": "t", "start_tick": 0, "end_tick": 1}
        ]

        loaded_rounds = loader.load_rounds(loaded_match.id, rounds)

        kill_event = KillEvent(
            round_id=loaded_rounds[0].id,
            killer_id=loaded_killer.id,
            victim_id=loaded_victim.id,
            weapon="he",
            is_headshot=False,
            tick=2,
            is_trade=False,
            x=234.5,
            y=6578.9,
            z=0.0
        )
        nade_event = GrenadeEvent(
            round_id=loaded_rounds[0].id,
            player_id=loaded_killer.id,
            grenade_type=GrenadeType.HE,
            damage=55,
            blind_time=0,
            tick=3,
            x=234.5,
            y=6578.9,
            z=0.0
        )

        loaded_kill_events = loader.load_kill_events([kill_event])
        loaded_nade_events = loader.load_nade_events([nade_event])
        self.assertIsNotNone(loaded_kill_events[0].id)
        self.assertIsNotNone(loaded_nade_events[0].id)

        query.delete_kill_event(loaded_kill_events[0])
        query.delete_nade_event(loaded_nade_events[0])
        query.delete_rounds(loaded_rounds)
        query.delete_player(loaded_killer)
        query.delete_player(loaded_victim)
        query.delete_match(loaded_match)
        query.delete_map(loaded_map)


    def test_load_snapshots(self):
        loader = PostgresLoader()
        query = Queries(loader.db)

        killer = Player(
            steam_id="9999",
            player_name="cute name"
        )
        loaded_killer = loader.load_player(killer)
        victim = Player(
            steam_id="6969",
            player_name="dum name"
        )
        loaded_victim = loader.load_player(victim)

        loaded_map = loader.load_map(map_name="nuke")
        cs_match = Match(
            file_hash="hashimoto",
            map_id=loaded_map.id,
            demo_filename="i_forgot_why_i_even_have_this_field",
            winning_team="ct_start"
        )
        loaded_match = loader.load_match(cs_match)
        rounds = [
            {"round_number": 1, "winning_side": "t", "start_tick": 0, "end_tick": 1}
        ]

        loaded_rounds = loader.load_rounds(loaded_match.id, rounds)

        kill_event = KillEvent(
            round_id=loaded_rounds[0].id,
            killer_id=loaded_killer.id,
            victim_id=loaded_victim.id,
            weapon="he",
            is_headshot=False,
            tick=2,
            is_trade=False,
            x=234.5,
            y=6578.9,
            z=0.0
        )
        nade_event = GrenadeEvent(
            round_id=loaded_rounds[0].id,
            player_id=loaded_killer.id,
            grenade_type=GrenadeType.HE,
            damage=55,
            blind_time=0,
            tick=3,
            x=234.5,
            y=6578.9,
            z=0.0
        )

        loaded_kill_events = loader.load_kill_events([kill_event])
        loaded_nade_events = loader.load_nade_events([nade_event])

        snapshots = [
            PlayerPositionSnapshot(
                player_id=loaded_killer.id,
                kill_event_id=loaded_kill_events[0].id,
                grenade_event_id=None,
                team="ct",
                x=234.5,
                y=6578.9,
                z=0.0
            ),
            PlayerPositionSnapshot(
                player_id=loaded_victim.id,
                kill_event_id=loaded_kill_events[0].id,
                grenade_event_id=None,
                team="t",
                x=1.1,
                y=2.2,
                z=0.0
            ),
            PlayerPositionSnapshot(
                player_id=loaded_killer.id,
                kill_event_id=None,
                grenade_event_id=loaded_nade_events[0].id,
                team="ct",
                x=3.4,
                y=1.0,
                z=0.0
            )
        ]

        loaded_snapshots = loader.load_snapshots(snapshots)

        for s in loaded_snapshots:
            self.assertIsNotNone(s.id)

        query.delete_snapshots(loaded_snapshots)
        query.delete_kill_event(loaded_kill_events[0])
        query.delete_nade_event(loaded_nade_events[0])
        query.delete_rounds(loaded_rounds)
        query.delete_player(loaded_killer)
        query.delete_player(loaded_victim)
        query.delete_match(loaded_match)
        query.delete_map(loaded_map)



if __name__ == "__main__":
    unittest.main()