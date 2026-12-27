"""That one area turns into the next, and does not just stop."""

import unittest

import numpy as np

import land
import levels

LEVELS = {level.slug: level for level in levels.every()}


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

    def test_where_two_kinds_of_place_meet_both_sides_know(self):
        for slug, level in LEVELS.items():
            for m in level.meets:
                with self.subTest(area=slug, to=m["to"]):
                    self.assertEqual(LEVELS[m["to"]].region, m["region"])
                    self.assertIn(slug, [back["to"] for back in LEVELS[m["to"]].meets])

    def test_two_kinds_of_place_never_meet_at_a_line(self):
        """But for the fall through the cloud, which is all there is to see, and the house, which stands in the snow it looks out on."""
        for slug, level in LEVELS.items():
            for e in level.exits:
                there = LEVELS[e["to"]]
                if e["far"] or level.region == there.region or (level.clouds and there.clouds) or "house" in (level.region, there.region):
                    continue
                with self.subTest(area=slug, to=e["to"]):
                    self.assertIn(e["to"], [m["to"] for m in level.meets])

    def test_a_border_is_one_stretch_of_country(self):
        """Half and half where two areas join, the same patches on either side of it, and nothing of the other at the far end."""
        for slug, level in LEVELS.items():
            for m in level.meets:
                e = land.way_to(level, m)
                if e["side"] not in ("right", "top"):
                    continue
                there = LEVELS[e["to"]]
                n = next(n for n in there.meets if n["to"] == slug)
                back = land.way_to(there, n)
                here, beyond = land.between(level, m), land.between(there, n)
                a, b, _, h = land.between_box(level, m)
                c, d, _, k = land.between_box(there, n)
                with self.subTest(area=slug, to=there.slug):
                    # The ground under a way out, or the rock on both sides of one that goes up.
                    if e["side"] == "right":
                        spots = [(16 * (e["low"] - r), 16 * (back["low"] - r)) for r in range(1, 4)]
                        mine = np.concatenate([here[16 * (b + h) - y : 16 * (b + h) - y + 16, -1] for y, _ in spots])
                        theirs = np.concatenate([beyond[16 * (d + k) - y : 16 * (d + k) - y + 16, 0] for _, y in spots])
                    else:
                        wide = 16 * (e["high"] - e["low"] + 4)
                        mine = here[0, 16 * (e["low"] - 2 - a) :][:wide]
                        theirs = beyond[-1, 16 * (back["low"] - 2 - c) :][:wide]
                    # All but the speckled rims of the patches: strangers would agree on half.
                    self.assertGreater(np.mean(mine != theirs), 0.75, "a patch stops at the border")
                    far = [here[:, :8] if e["side"] == "right" else here[-8:], beyond[:, -8:] if back["side"] == "left" else beyond[:8]]
                    self.assertLess(max(np.mean(one) for one in far), 0.02, "it is still going over where it ends")


if __name__ == "__main__":
    unittest.main()
