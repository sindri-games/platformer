"""What is played is there to be played: a sound that is not in the project's
list is left out of the game, and is silent there without a word said."""

import pathlib
import re
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent


class Sounds(unittest.TestCase):
    def test_each_that_is_played_goes_with_the_game(self):
        goes = set(re.findall(r'"(audio/[^"]+)"', (HERE / "sindri.toml").read_text()))
        for script in sorted((HERE / "assets/scripts").glob("*.decay")):
            for sound in re.findall(r'"(audio/[^"{]+\.(?:wav|ogg))"', script.read_text()):
                with self.subTest(script=script.name, sound=sound):
                    self.assertIn(sound, goes)
                    self.assertTrue((HERE / "assets" / sound).exists())

    def test_what_there_is_goes_with_the_game(self):
        # Some are asked for by a name that is put together: `"audio/claws-" + n`.
        goes = set(re.findall(r'"(audio/[^"]+)"', (HERE / "sindri.toml").read_text()))
        self.assertEqual(goes, {f"audio/{file.name}" for file in (HERE / "assets/audio").iterdir()})


if __name__ == "__main__":
    unittest.main()
