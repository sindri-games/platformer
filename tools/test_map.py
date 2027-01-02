import json
import unittest
from pathlib import Path

from PIL import Image

MAP = Path(__file__).resolve().parent.parent / "site" / "map"


class TheMapOfTheWorld(unittest.TestCase):
    def test_its_picture_is_there_and_whole(self):
        # It was empty on the website once: whatever drew it had been stopped half way.
        with Image.open(MAP / "map.webp") as picture:
            picture.load()
            self.assertEqual(picture.size, (3200, 1800))

    def test_what_is_put_on_it_is_on_it(self):
        world = json.loads((MAP / "world.json").read_text())
        for area in world["areas"]:
            left, top, right, bottom = area["box"]
            self.assertTrue(0 <= left < right <= 3200 and 0 <= top < bottom <= 1800, area["id"])


if __name__ == "__main__":
    unittest.main()
