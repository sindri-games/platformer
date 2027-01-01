"""That one area turns into the next, and does not just stop."""

import json
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

import cellars
import doors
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

    def test_nobody_sees_the_ground_stop_at_the_top(self):
        for level in levels.every():
            scene = json.loads((Path(__file__).resolve().parent.parent / "assets" / f"{level.slug}.scene").read_text())
            camera = next(e for e in scene["entities"] if e["id"] == "camera")
            self.assertLessEqual(camera["components"]["sindri.camera.behavior"]["confine"]["max"][1], level.height, level.name)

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


def goes(f):
    """From where to where along the ground one of the small ones can be met."""
    x, more = f["at"][0], f["more"]
    if f["kind"] in ("pike", "cat", "goat", "ooze", "wolf", "crawler", "stag", "crows", "swollen", "stilts", "bear", "fox"):
        return more[0], more[1]
    if f["kind"] == "mouths":
        return more[1], more[2]
    reach = more[0] if f["kind"] in ("heap", "drift", "likeyou", "hill", "shreds") else 1
    return x - reach, x + reach


class SmallOnes(unittest.TestCase):
    def test_none_is_where_the_hare_comes_in_or_sits_down(self):
        for slug, level in LEVELS.items():
            quiet = [("the hearth", *level.hearth)] if level.hearth else []
            quiet += [(f"the way in from {e['to']}", *levels.arrival(level, e)[:2]) for e in level.exits if e["side"] in ("left", "right")]
            for f in level.small:
                low, high = goes(f)
                for name, x, y in quiet:
                    if abs(y - f["at"][1] - 0.5) < 4:
                        with self.subTest(area=slug, small=f["kind"], at=f["at"], by=name, x=x):
                            self.assertFalse(low - 3 < x < high + 3)


    def test_what_keeps_to_the_ground_has_level_ground(self):
        for slug, level in LEVELS.items():
            for f in level.small:
                if f["kind"] not in ("ooze", "wolf", "stag", "crows", "swollen", "stilts", "bear", "fox", "mouths"):
                    continue
                y = int(f["at"][1])
                low, high = goes(f)
                for x in range(int(low), int(high) + 1):
                    with self.subTest(area=slug, small=f["kind"], x=x):
                        self.assertIn(level.at(x, level.height - y), "#%-")  # boards, if they are let in level with it
                        self.assertNotIn(level.at(x, level.height - 1 - y), "#%^")


class Ground(unittest.TestCase):
    def test_no_hole_is_too_low_to_be_anything(self):
        """One tile high, with a roof, and no way on: nobody would build it, and nobody can say what it is."""
        for slug, level in LEVELS.items():
            solid = [[ch in levels.SOLID for ch in row] for row in level.rows]
            for r in range(1, level.height - 1):
                for c in range(1, level.width - 1):
                    if solid[r][c] or not (solid[r - 1][c] and solid[r + 1][c]):
                        continue
                    with self.subTest(area=slug, x=c, y=level.height - 1 - r):
                        self.assertFalse(solid[r][c - 1] or solid[r][c + 1])


class BarsStandInHoles(unittest.TestCase):
    def test_they_fill_a_way_and_nothing_goes_round_them(self):
        """Solid along both sides, or a hare without the flame would be past them."""
        for level in levels.every():
            solid = lambda x, y: any(sx <= x < sx + w and sy <= y < sy + h for sx, sy, w, h in level.solids)
            for x, y, w, h in (b["box"] for b in level.bars):
                x, y, w, h = map(int, (x, y, w, h))
                upright = all(solid(x + i, y - 1) and solid(x + i, y + h) for i in range(w))
                flat = all(solid(x - 1, y + i) and solid(x + w, y + i) for i in range(h))
                with self.subTest(area=level.slug, at=(x, y)):
                    self.assertTrue(upright or flat)


class Looks(unittest.TestCase):
    def test_each_is_on_the_floor_and_fits_the_page(self):
        for slug, level in LEVELS.items():
            for look in level.looks:
                x, y = look["at"]
                with self.subTest(area=slug, at=look["at"]):
                    under = level.rows[level.height - int(y)][int(x)]
                    floors = [*level.solids, *level.ledges]
                    self.assertTrue(under in levels.SOLID or under in "-=%" or floors, under)
                    self.assertNotIn(level.rows[level.height - 1 - int(y)][int(x)], levels.SOLID)
                    self.assertLessEqual(len(look["pages"]), 3)
                    for page in look["pages"]:
                        self.assertLessEqual(len(page), 3)
                        for line in page:
                            self.assertLessEqual(len(line), 40, line)

    def test_up_means_one_thing_at_a_time(self):
        """A lit hearth is looked up at to travel by."""
        for slug, level in LEVELS.items():
            hearths = [level.hearth] if level.hearth else []
            for look in level.looks:
                for x, y in hearths:
                    with self.subTest(area=slug, at=look["at"]):
                        self.assertFalse(abs(look["at"][0] - x) < 2.1 and abs(look["at"][1] - y) < 2)


# What is on a wall, or hangs from something, or has come down and lies as it fell.
OFF_THE_FLOOR = {
    "banners", "beacon-down", "blackboard", "cards", "chalk-home", "coats", "cold-lantern", "dog-claws", "great-bell", "heave-0", "heave-1", "ladder", "ladle", "lamps-hung", "lookout-down", "pegs", "pots",
    "roots-0", "roots-1", "scratches", "shared-pot", "snapped-ladder", "tally", "trunk-great", "walkway-remains", "washing", "window-lamp",
    "clocks", "ladder-short", "pipes-0", "pipes-1", "ropes-0", "ropes-1", "string-wall",
}  # fmt: skip
UNDER_THE_ICE = {"ice-lamp", "plank-posts"}


class ThingsStandOnSomething(unittest.TestCase):
    def stands(self, level, x, y, what):
        """Ground right under it, or water it lies in; and it is not in the ground itself."""
        at = lambda up: level.rows[level.height - 1 - up][int(x)]  # noqa: E731
        with self.subTest(area=level.slug, what=what, at=(x, y)):
            foot = round(y)
            # Under the mountain it may be drawn, and only be there by light.
            drawn = any(a <= x <= a + w and b + h == foot for a, b, w, h in level.drawn)
            # Or a lid, which has solid ice right under it once it has gone.
            drawn = drawn or any(d["by"] == "woken" and d["box"][0] <= x <= d["box"][0] + d["box"][2] and d["box"][1] + d["box"][3] == foot and at(foot - 2) == "=" for d in level.doors)
            self.assertTrue(drawn or at(foot - 1) in set(levels.SOLID) | set("-=%~w"), "nothing under it")
            self.assertNotIn(at(foot), levels.SOLID, "in the ground")

    def test_what_is_left_standing_about(self):
        for level in LEVELS.values():
            for s in level.scenery:
                if s["kind"] not in OFF_THE_FLOOR | UNDER_THE_ICE:
                    self.stands(level, s["x"], s["y"], s["kind"])

    def test_who_is_there(self):
        for level in LEVELS.values():
            for kind, x, y in level.faded:
                if kind not in OFF_THE_FLOOR:
                    self.stands(level, x, y, kind)
            for _, kind, x, y, _ in level.somebody:
                self.stands(level, x, y, kind)
            for s in level.shades:
                if not s["kind"].endswith(("sleep", "sit")):  # those are on beds and benches
                    self.stands(level, s["x"], s["y"], s["kind"])
            for k in level.keepsakes:
                self.stands(level, k["x"], k["y"], k["kind"])
            for look in level.looks:
                self.stands(level, *look["at"], "look")
            for bird in level.birds:
                self.stands(level, bird["x"], bird["y"], "bird")

    def test_what_waits_on_the_floor_is_on_it(self):
        """And not in under it. Those who fly, or hang from something, are not asked."""
        for level in LEVELS.values():
            for f in level.small:
                if f["kind"] not in {"owl", "hanger", "drop", "veil", "crawler", "shreds", "bulge", "pike"}:
                    self.stands(level, *f["at"], f["kind"])

    def test_a_look_has_something_to_say(self):
        for level in LEVELS.values():
            for look in level.looks:
                for page in look["pages"]:
                    with self.subTest(area=level.slug, at=look["at"]):
                        self.assertGreater(len(" ".join(page).strip()), 8)


class Rooms(unittest.TestCase):
    def test_every_way_out_is_seen_from_both_sides(self):
        for level in LEVELS.values():
            lit = {(round(d["transform_3d"]["position"][0]), round(d["transform_3d"]["position"][1])) for d in cellars.doors(level) if d["id"].endswith(("-a", "-b"))}
            for a, b, along, x, y, long in doors.ways(level):
                with self.subTest(area=level.slug, between=(a, b), at=(x, y)):
                    self.assertGreaterEqual(long, 2, "nobody gets through there")
                    middle = (x, y + long / 2) if along else (x + long / 2, y)
                    near = [p for p in lit if abs(p[0] - middle[0]) <= 1.5 and abs(p[1] - middle[1]) <= 1.5]
                    self.assertTrue(near)

    def test_what_is_painted_can_be(self):
        for level in LEVELS.values():
            for chamber in level.chambers:
                self.assertIn(chamber["kind"], {"", *cellars.ROOMS})


class Trees(unittest.TestCase):
    def test_all_of_them_stand_in_something(self):
        """The trunk of a picture need not be in the middle of it: it is the trunk that has to be over ground."""
        assets = Path(__file__).resolve().parent.parent / "assets"
        for slug, level in LEVELS.items():
            entities = {e["id"]: e for e in json.loads((assets / f"{slug}.scene").read_text())["entities"]}
            for i, s in enumerate(level.scenery):
                if s["kind"] not in ("pine-dead", "tree-green", "trunk-great"):
                    continue
                entity = entities[f"scenery-{i}"]
                sprite = entity["components"]["sindri.sprite"]
                there = np.array(Image.open(assets / sprite["texture"]).convert("RGBA"))[:, :, 3] > 40
                foot = np.where(there[np.where(there.any(1))[0][-1]])[0]
                off = (foot.mean() + 0.5 - there.shape[1] / 2) * sprite["size"][0] / there.shape[1]
                x = s["x"] + off * entity["transform_3d"]["scale"][0]
                with self.subTest(area=slug, tree=(s["x"], s["y"])):
                    self.assertNotIn(level.at(int(x), level.height - round(s["y"])), " .", f"nothing under it at {x:.1f}")


class WhatTheyLeave(unittest.TestCase):
    ON_THE_WAY = ("bells", "school", "wick", "still", "mill")  # as the hare comes, the first time

    def test_it_is_nearer_the_nearer_it_is(self):
        """From the wood to the miller's dog there is less and less time since it was by."""
        before = 0
        for slug in self.ON_THE_WAY:
            wet = [b["wet"] for b in LEVELS[slug].black if b["kind"] in ("hand", "tracks")]
            with self.subTest(area=slug):
                self.assertTrue(wet)
                self.assertGreaterEqual(min(wet), before)
            before = max(wet)
        self.assertEqual(before, 1)

    def test_tracks_are_on_the_ground(self):
        for slug, level in LEVELS.items():
            solid = lambda x, y: level.rows[level.height - 1 - int(y)][int(x)] in "#%="  # noqa: E731
            for b in level.black:
                with self.subTest(area=slug, x=b["x"], kind=b["kind"]):
                    if b["kind"] == "tracks":
                        for x in np.arange(b["x"] - 2.9, b["x"] + 3, 0.5):
                            self.assertTrue(solid(x, b["y"] - 1) and not solid(x, b["y"]), x)

    def test_there_is_none_up_where_it_comes_through_the_boards(self):
        """In the trough the black says where to get away from. It may not be anywhere there before that."""
        self.assertFalse([b for b in LEVELS["mill"].black if b["y"] > 12])


if __name__ == "__main__":
    unittest.main()
