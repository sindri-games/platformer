"""What is played is there to be played: a sound that is not in the project's
list is left out of the game, and is silent there without a word said."""

import json
import pathlib
import re
import unittest
import wave

HERE = pathlib.Path(__file__).resolve().parent.parent
# How long there is to get away after each of these, in the scripts.
TELLS = {"gathers": 0.55, "cricks": 0.5, "gropes": 0.42, "heaves": 0.6, "fills": 0.95, "unfolds": 0.5, "stirs": 0.5, "calls": 1.3, "draws-in": 0.68}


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

    def test_what_is_heard_from_where_it_is_is_there(self):
        there = {file.stem for file in (HERE / "assets/audio").iterdir()}
        for script in sorted((HERE / "assets/scripts").glob("*.decay")):
            for sound, several in re.findall(r'(?:is_heard\("|"audio/)([\w-]+)"(,| \+)', script.read_text()):
                with self.subTest(script=script.name, sound=sound):
                    self.assertTrue(any(name.startswith(sound) for name in there) if several == " +" else sound in there)

    def test_what_tells_of_something_is_as_long_as_there_is_to_get_away(self):
        for sound, seconds in TELLS.items():
            with self.subTest(sound=sound), wave.open(str(HERE / f"assets/audio/{sound}.wav")) as file:
                lasts = file.getnframes() / file.getframerate()
                self.assertGreaterEqual(lasts, seconds - 0.05)
                self.assertLess(lasts, seconds + 0.35)  # and what the room has of it

    def test_whose_each_recording_is_is_written_down(self):
        there = {file.stem for file in (HERE / "art/sounds").glob("*.ogg")}
        self.assertEqual(there, set(json.loads((HERE / "art/sounds/list.json").read_text())))
        self.assertEqual(there, set(re.findall(r"freesound\.org/s/(\d+)", (HERE / "docs/sounds.md").read_text())))
        used = set(re.findall(r"\b\d{4,6}\b", "".join((HERE / f"tools/{tool}.py").read_text() for tool in ("recorded_sounds", "black_sounds"))))
        self.assertLessEqual(there, used)


if __name__ == "__main__":
    unittest.main()
