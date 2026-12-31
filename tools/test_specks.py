import json
import unittest
from pathlib import Path

import scenes
import specks

TEXTURES = Path(__file__).resolve().parent.parent / "assets" / "textures"


class WhatIsThrown(unittest.TestCase):
    def test_every_part_that_is_thrown_is_in_its_picture(self):
        kinds = [("speck-spark", {}), ("speck-shard", {}), ("speck-billow", {}), ("speck-crumb", {}),
                 ("speck-puff", {}), ("speck-puff", {"size": 0.3, "colors": scenes.DUST}), ("speck-puff", {"gravity": [0, -9]})]
        for kind, more in kinds:
            thrown = scenes.flecks(kind, **more)["sindri.particles"]
            texture = Path(thrown["texture"]).name
            self.assertTrue((TEXTURES / texture).exists(), texture)
            if names := thrown.get("frames"):
                sheet = json.loads((TEXTURES / texture).with_suffix(".sheet").read_text())
                self.assertEqual(names, sheet["grid"]["names"], kind)

    def test_a_cloud_is_worn_away_as_it_goes(self):
        for size in (24, 64):
            cloud = specks.cloud(size)
            there = [int(cloud[:, i * size:(i + 1) * size, 3].sum()) for i in range(specks.STAGES)]
            self.assertEqual(there[2:], sorted(there[2:], reverse=True))
            self.assertGreater(there[0], there[-1] * 3)

    def test_powder_hangs_and_earth_comes_down(self):
        powder = scenes.flecks("speck-puff", size=0.3, colors=scenes.DUST, gravity=[0, -8])["sindri.particles"]
        earth = scenes.flecks("speck-puff", size=0.3, colors=[[0.3, 0.2, 0.1, 1]], gravity=[0, -8])["sindri.particles"]
        self.assertEqual((powder["gravity"], powder.get("landing")), ([0, -2], None))
        self.assertEqual((earth["gravity"], earth["landing"]), ([0, -8], "bounce"))


if __name__ == "__main__":
    unittest.main()
