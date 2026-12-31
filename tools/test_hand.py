"""What `hand.py` takes in, and what it will not."""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

import hand
import land
import levels
import people


def box(w, h, under=0, colour=(200, 40, 40)):
    """Something standing in a clear picture."""
    image = np.zeros((h, w, 4), dtype=np.uint8)
    image[1 : h - under, 1 : w - 1] = (*colour, 255)
    return image


def standing():
    """A scene with a lamp in it, two frames of it, that gives light."""
    return {"road": {"entities": [{"id": "lamp-0", "components": {
        "sindri.sprite": {"texture": "textures/lamp.png#dead", "size": [2, 5], "offset": [0, 2.5]},
        "sindri.light2d": {"offset": [0, 4]}, "sindri.particles": {"texture": "textures/speck-spark.png", "offset": [0, 4]}}}]}}


class Hand(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(setattr, hand, "ART", hand.ART)
        hand.ART = Path(folder.name)

    def put(self, name, image, more=None):
        path = hand.ART / name
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(image).save(path)
        if more:
            path.with_suffix(".json").write_text(json.dumps(more))

    def take(self, documents=None, **drawn):
        drawn = {"lamp": np.concatenate([box(32, 80)] * 2, axis=1), "speck-spark": box(4, 4), **drawn}
        documents = documents or standing()
        taken = hand.take(drawn, {}, {"lamp": (2, 1)}, documents, {})
        return drawn, documents["road"]["entities"][0]["components"], taken

    def refused(self, why, **drawn):
        with self.assertRaises(hand.Misfit) as wrong:
            self.take(**drawn)
        self.assertIn(why, str(wrong.exception))

    def test_nothing_there_changes_nothing(self):
        drawn, parts, taken = self.take()
        self.assertEqual(taken, set())
        self.assertEqual(parts, standing()["road"]["entities"][0]["components"])
        self.assertEqual(drawn["lamp"].shape, (80, 64, 4))

    def test_a_taller_one_keeps_its_feet_where_they_were(self):
        self.put("pictures/lamp.png", np.concatenate([box(40, 96)] * 2, axis=1))
        drawn, parts, _ = self.take()
        self.assertEqual(drawn["lamp"].shape, (96, 80, 4))
        self.assertEqual(parts["sindri.sprite"]["size"], [2.5, 6])
        self.assertEqual(parts["sindri.sprite"]["offset"], [0, 3])
        self.assertEqual(parts["sindri.light2d"]["offset"], [0, 4.8])

    def test_what_hangs_keeps_its_top(self):
        self.put("pictures/lamp.png", np.concatenate([box(32, 96)] * 2, axis=1))
        hanging = standing()
        hanging["road"]["entities"][0]["components"]["sindri.sprite"]["offset"] = [0, -2.5]
        _, parts, _ = self.take(hanging)
        self.assertEqual(parts["sindri.sprite"]["offset"], [0, -3])

    def test_it_can_say_where_its_light_is(self):
        self.put("pictures/lamp.png", np.concatenate([box(32, 80)] * 2, axis=1), {"light": [24, 16]})
        _, parts, _ = self.take()
        self.assertEqual(parts["sindri.light2d"]["offset"], [0.5, 4])
        self.assertEqual(parts["sindri.particles"]["offset"], [0, 4])

    def test_what_does_not_fit_is_refused(self):
        self.put("pictures/lamp.png", np.concatenate([box(32, 80, under=9)] * 2, axis=1))
        self.refused("would float")
        self.put("pictures/lamp.png", np.concatenate([box(32, 80), box(32, 80) * 0], axis=1))
        self.refused("nothing in frame 1")
        self.put("pictures/lamp.png", box(65, 80))
        self.refused("does not come apart")
        self.put("pictures/lamp.png", np.full((80, 64, 4), 255, dtype=np.uint8))
        self.refused("transparent background")

    def test_a_name_that_is_not_known_is_refused_and_the_nearest_said(self):
        self.put("pictures/lamps.png", box(32, 80))
        self.refused("there is lamp")

    def test_a_strip_is_one_size_and_meets_itself(self):
        hill = np.zeros((448, 1280, 4), dtype=np.uint8)
        hill[300:] = 255
        self.put("pictures/road-far.png", hill[:, :900])
        self.refused("has to be 1280x448", **{"road-far": hill})
        broken = hill.copy()
        broken[100:, 1000:] = 255
        self.put("pictures/road-far.png", broken)
        self.refused("does not meet itself", **{"road-far": hill})

    def test_what_is_laid_over_another_comes_with_it(self):
        self.put("pictures/kiln.png", box(60, 40))
        both = {"kiln": box(60, 40), "kiln-glow": box(60, 40)}
        self.refused("kiln-glow.png is laid over or under it", **both)
        self.put("pictures/kiln-glow.png", box(60, 40))
        self.assertEqual(self.take(**both)[2], {"kiln", "kiln-glow"})

    def test_the_bumps_of_what_was_there_go_with_it(self):
        self.put("pictures/lip-0.png", box(32, 32))
        drawn = self.take(**{"lip-0": box(32, 32), "lip-0_n": np.full((32, 32, 4), 9, dtype=np.uint8)})[0]
        self.assertEqual(drawn["lip-0_n"][5, 5].tolist(), [128, 128, 255, 255])

    def test_new_scenery_has_a_layer_and_a_name_of_its_own(self):
        self.put("scenery/pine-great.png", box(60, 90), {"layer": -4})
        self.assertEqual(hand.kinds()["pine-great"][1], -4)
        hand.check_kinds({"pine-dead": None})
        with self.assertRaisesRegex(hand.Misfit, "prop-pine-great"):
            hand.check_kinds({"pine-great": None})

    def test_a_new_sky_needs_all_four(self):
        self.put("pictures/dusk-sky.png", np.full((400, 640, 4), 255, dtype=np.uint8))
        with self.assertRaisesRegex(hand.Misfit, "dusk-near.png: is not there"):
            hand.new_sky("dusk")

    def a_place(self):
        rows = [" " * 12] * 3 + ["   ######   "] * 2 + ["#" * 12] * 5
        return levels.Level(9, "road", "A PLACE", "snowfield", {}, rows)

    def test_ground_is_laid_from_the_pieces_there_are(self):
        level = self.a_place()
        drawn, _ = land.ground(level)
        self.put("ground/snowfield/rock.png", np.full((8, 8, 4), (10, 200, 10, 255), dtype=np.uint8))
        laid, _ = land.ground(level)
        # The same shape, and still under snow that was drawn, but another stone.
        self.assertTrue((laid[..., 3] == drawn[..., 3]).all())
        self.assertEqual(laid[5 * 16 + 1, 8].tolist(), drawn[5 * 16 + 1, 8].tolist())
        top = np.zeros((12, 32, 4), dtype=np.uint8)
        top[2:] = (250, 0, 250, 255)
        top[:2, 5] = (0, 250, 250, 255)
        self.put("ground/snowfield/top-0.png", top, {"surface": 2})
        laid, _ = land.ground(level)
        self.assertEqual(laid[3 * 16 + 9, 6 * 16].tolist(), [250, 0, 250, 255])
        self.assertEqual(laid[3 * 16 + 10, 6 * 16].tolist(), [10, 200, 10, 255])
        self.assertEqual(laid[3 * 16 - 1, 3 * 32 + 5].tolist(), [0, 250, 250, 255])
        self.assertEqual(laid[3 * 16 - 1, 3 * 32 + 6, 3], 0)

    def test_floors_have_boards_of_their_own_and_thin_snow_without(self):
        rows = [" " * 12] * 3 + ["   %%%%%%   "] * 3 + ["#" * 12] * 4
        level = levels.Level(9, "road", "A PLACE", "snowfield", {}, rows)
        under = lambda laid, colour: int((laid[3 * 16 : 6 * 16, 6 * 16, :3] == colour).all(axis=1).sum())  # noqa: E731
        self.put("ground/snowfield/timber.png", np.full((8, 8, 4), (90, 40, 10, 255), dtype=np.uint8))
        self.put("ground/snowfield/top-0.png", np.full((40, 32, 4), (250, 0, 250, 255), dtype=np.uint8))
        outside, _ = land.ground(level)
        level.rooms.append((3, 7, 6, 3))
        inside, _ = land.ground(level)
        self.assertLess(under(inside, (250, 0, 250)), under(outside, (250, 0, 250)))
        # A floor is as deep as it was drawn, whatever it is laid on.
        self.put("ground/snowfield/indoor-0.png", np.full((40, 32, 4), (0, 90, 250, 255), dtype=np.uint8))
        laid, _ = land.ground(level)
        self.assertEqual((under(laid, (0, 90, 250)), under(laid, (90, 40, 10))), (40, 8))
        # But it ends where the house does.
        self.put("ground/snowfield/indoor-0.png", np.full((60, 32, 4), (0, 90, 250, 255), dtype=np.uint8))
        laid, _ = land.ground(level)
        self.assertEqual(int((laid[3 * 16 :, 6 * 16, :3] == (0, 90, 250)).all(axis=1).sum()), 48)

    def test_the_ice_of_a_lake_is_laid_from_its_surface_and_nothing_lies_on_it(self):
        rows = [" " * 12] * 3 + ["###%%%%%%###"] * 2 + ["###      ###"] * 3 + ["#" * 12] * 2
        ice = np.full((32, 16, 4), (40, 90, 160, 120), dtype=np.uint8)
        ice[0] = (250, 0, 0, 255)
        self.put("ground/lake/timber.png", ice)
        self.put("ground/lake/top-0.png", np.full((12, 32, 4), (250, 0, 250, 255), dtype=np.uint8))
        laid, _ = land.ground(levels.Level(9, "still", "A LAKE", "lake", {}, rows))
        self.assertEqual(laid[3 * 16, 6 * 16].tolist(), [250, 0, 0, 255])
        self.assertTrue((laid[3 * 16 + 1 : 5 * 16, 6 * 16] == (40, 90, 160, 120)).all())
        self.assertEqual(laid[3 * 16 + 4, 16].tolist(), [250, 0, 250, 255])

    def test_ends_stick_out_over_a_drop_on_both_sides(self):
        self.put("ground/snowfield/end.png", np.full((6, 12, 4), (250, 0, 0, 255), dtype=np.uint8), {"over": 5})
        laid, _ = land.ground(self.a_place())
        for x, there in ((3 * 16 - 5, True), (3 * 16 - 6, False), (9 * 16 + 4, True), (9 * 16 + 5, False)):
            self.assertEqual(laid[3 * 16 + 2, x].tolist() == [250, 0, 0, 255], there, x)

    def test_pieces_that_do_not_fit_are_refused(self):
        def why(name, image, text):
            self.put(f"ground/snowfield/{name}.png", image)
            with self.assertRaisesRegex(hand.Misfit, text):
                hand.check_ground({"snowfield"})
            (hand.ART / f"ground/snowfield/{name}.png").unlink()

        why("rocks", box(8, 8), "is not one of")
        why("rock", box(8, 8), "can be seen through")
        why("icicle-0", box(8, 8), "has to be 16x16")
        slant = np.zeros((20, 32, 4), dtype=np.uint8)
        for x in range(32):
            slant[: 4 + x // 3, x] = 255
        why("top-0", slant, "do not meet")
        with self.assertRaisesRegex(hand.Misfit, "no area has that ground"):
            hand.check_ground({"caves"})

    def test_who_is_in_the_hand_is_painted_twice_and_stands_there_without_a_face(self):
        known = box(58, 68)
        known[12, 30] = (20, 10, 10, 255)  # an eye
        self.put("hand/index-tip-known.png", known)
        with self.assertRaisesRegex(hand.Misfit, "both are needed"):
            people.painted()
        self.put("hand/index-tip-held.png", box(58, 68))
        self.assertEqual(["index-tip"], list(people.painted()))
        nobody = people.faceless(known)
        self.assertTrue((nobody[12, 30] == nobody[12, 28]).all())
        self.put("hand/toe-1-held.png", box(58, 68))
        self.put("hand/thumb-tip-held.png", box(40, 68))
        with self.assertRaisesRegex(hand.Misfit, "(?s)no such place|has to be 58x68"):
            people.painted()


if __name__ == "__main__":
    unittest.main()
