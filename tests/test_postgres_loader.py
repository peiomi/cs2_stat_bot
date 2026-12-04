import unittest
from unittest.mock import MagicMock, patch
from pipeline import PostgresLoader, DemoProcessor
import pandas as pd

class TestPostgresLoader(unittest.TestCase):
    
    def test_load_player(self):
        loader = PostgresLoader()
        processor = DemoProcessor("url")

        processor.demo = MagicMock()
        processor.demo.parse_player_info.return_value = pd.DataFrame({
            "steamid": ["iseuhfishdfbn8ef900"],
            "name": ["bobsie"]
        })

        players = processor.process_players()
        loaded_players = loader.load_players(players)

        self.assertIsNotNone(loaded_players[0].id)


if __name__ == "__main__":
    unittest.main()