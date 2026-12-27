"""That one area turns into the next, and does not just stop."""

import unittest
from pathlib import Path

import levels

LEVELS = {p.stem: levels.load(p) for p in (Path(__file__).parent.parent / "levels").glob("*.txt")}


class WaysOut(unittest.TestCase):
    def test_none_of_them_is_open_sky(self):
        """Up and out, or down and out, is a hole in something, or behind a bank of cloud."""
        for slug, level in LEVELS.items():
            if level.clouds:
                continue
            for e in level.exits:
                if e["side"] not in ("top", "bottom"):
                    continue
                row = level.rows[0 if e["side"] == "top" else -1]
                with self.subTest(area=slug, to=e["to"]):
                    self.assertIn(row[int(e["low"]) - 1], levels.SOLID, "nothing on the left of it")
                    self.assertIn(row[int(e["high"])], levels.SOLID, "nothing on the right of it")

    def test_the_world_does_not_just_stop(self):
        """There is always something to see that is in the way. What the hare would bump into with nothing there is a mistake."""
        for slug, level in LEVELS.items():
            with self.subTest(area=slug):
                self.assertEqual(level.bare_sides(), [])

    def test_open_sky_is_open_from_both_sides(self):
        for slug, level in LEVELS.items():
            for e in level.exits:
                back = next(b for b in LEVELS[e["to"]].exits if b["to"] == slug)
                if not e["far"]:
                    with self.subTest(area=slug, to=e["to"]):
                        self.assertEqual(level.open_above(e), LEVELS[e["to"]].open_above(back))

    def test_where_two_kinds_of_weather_meet_both_sides_know(self):
        for slug, level in LEVELS.items():
            for m in level.meets:
                with self.subTest(area=slug, region=m["region"]):
                    over = [e["to"] for e in level.exits if e["side"] == m["side"] and LEVELS[e["to"]].region == m["region"]]
                    self.assertTrue(over, "no way out there leads to it")
                    self.assertTrue(any(back["region"] == level.region for to in over for back in LEVELS[to].meets), "it does not meet this in turn")

    def test_it_turns_all_the_way_over_by_the_way_out(self):
        meets = dict(region="meadow", box=(10, 4, 20, 8), side="left")
        self.assertEqual(levels.turned(meets, 10, 5), 1)
        self.assertEqual(levels.turned(meets, 30, 5), 0)
        self.assertEqual(levels.turned(meets, 9, 5), 0)
        self.assertEqual(levels.turned({**meets, "side": "top"}, 12, 12), 1)


if __name__ == "__main__":
    unittest.main()
