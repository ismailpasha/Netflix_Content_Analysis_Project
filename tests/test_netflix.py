import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data import explode_column, load_data


class TestNetflixProject(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = load_data()

    def test_title_count(self):
        self.assertEqual(len(self.df), 8807)

    def test_genres_split(self):
        genres = explode_column(self.df, "listed_in")
        self.assertGreater(len(genres), len(self.df))

    def test_rating_groups(self):
        self.assertTrue(set(self.df["rating_group"].unique()) <=
                        {"Kids", "Family / PG", "Teen", "Adult", "Not rated"})

    def test_movie_duration(self):
        movies = self.df[self.df["type"] == "Movie"]
        self.assertGreater(movies["duration_min"].median(), 60)
        self.assertLess(movies["duration_min"].median(), 130)


if __name__ == "__main__":
    unittest.main()
