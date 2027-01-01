import unittest
from unittest.mock import patch, MagicMock, mock_open
from pipeline.demo_processor import DemoProcessor
from app.models import Player

class TestDemoProcessor(unittest.IsolatedAsyncioTestCase):
    def test_process_players_requires_process_demo(self):
        processor = DemoProcessor("fake url")

        with self.assertRaises(ValueError):
            processor.process_players()


    @patch("pipeline.demo_processor.shutil.copyfileobj")
    @patch("pipeline.demo_processor.bz2.open")
    @patch("builtins.open")
    @patch("pipeline.demo_processor.DemoParser")
    @patch("pipeline.demo_processor.requests.get")
    async def test_process_demo_sets_demo(self, mock_get, mock_demo, mock_open, mock_bz2_open, mock_copyfileobj):
        mock_get.return_value.content = b"fake data"

        processor = DemoProcessor("https://example.com/test.dem.bz2")
        processor.get_file_hash = MagicMock(return_value="hashy")

        await processor.process_demo()

        self.assertIsNotNone(processor.demo)
        self.assertEqual(processor.demo, mock_demo.return_value)
        self.assertEqual(
            processor.demo_name,
            "test.dem"
        )

        mock_demo.assert_called_once_with(
            "test.dem"
        )

    
    def test_process_players_posts_each_player(self):
        processor = DemoProcessor("url")

        player1 = MagicMock()
        player1.steamid = "123"
        player1.name = "boberthy"

        player2 = MagicMock()
        player2.steamid = "124"
        player2.name = "boberton"

        processor.demo = MagicMock()
        processor.demo.parse_player_info.return_value = [player1, player2]

        players = processor.process_players()

        self.assertEqual(players[0].steamid, "123")
        self.assertEqual(players[0].name, "boberthy")

        self.assertEqual(players[1].steamid, "124")
        self.assertEqual(players[1].name, "boberton")

    def test_file_hashing_same_name_diff_demo(self):
        demo_file1 = mock_open(read_data="peiomi winner winner chicken dinner".encode("utf-8"))
        processor1 = DemoProcessor(demo_file1)
        with patch("builtins.open", demo_file1):
            with open("demo.dem", "r") as f:
                content = f.read()
                hashed_demo1 = processor1.get_file_hash("demo.dem")

        demo_file2 = mock_open(read_data="peiomi now level 10 faceit 20k global elite master chef".encode("utf-8"))
        processor2 = DemoProcessor(demo_file2)
        with patch("builtins.open", demo_file2):
            with open("demo.dem", "r") as f:
                content = f.read()
                hashed_demo2 = processor2.get_file_hash("demo.dem")

        self.assertNotEqual(hashed_demo1, hashed_demo2)

    def test_file_hashing_same_demo_diff_name(self):
        demo_file1 = mock_open(read_data="peiomi winner winner chicken dinner".encode("utf-8"))
        processor1 = DemoProcessor(demo_file1)
        with patch("builtins.open", demo_file1):
            with open("demo1.dem", "r") as f:
                content = f.read()
                hashed_demo1 = processor1.get_file_hash("demo1.dem")

        demo_file2 = mock_open(read_data="peiomi winner winner chicken dinner".encode("utf-8"))
        processor2 = DemoProcessor(demo_file2)
        with patch("builtins.open", demo_file2):
            with open("demo2.dem", "r") as f:
                content = f.read()
                hashed_demo2 = processor2.get_file_hash("demo2.dem")

        self.assertEqual(hashed_demo1, hashed_demo2)



   

if __name__ == "__main__":
    unittest.main()