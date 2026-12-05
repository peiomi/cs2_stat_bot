import unittest
from unittest.mock import MagicMock, patch
from pipeline import PostgresLoader, DemoProcessor, Queries
import pandas as pd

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


if __name__ == "__main__":
    unittest.main()