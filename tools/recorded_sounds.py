#!/usr/bin/env python3
"""Makes what is heard, out of recordings of real things: not the music, and not `black_sounds.py`.

    python3 tools/recorded_sounds.py            # all of it; needs ffmpeg
    python3 tools/recorded_sounds.py lamp dash  # just these

The recordings are in `art/sounds`, each under its number at freesound.org, and only the part of it
that is used. Whose they are is in `docs/sounds.md`. A sound is a few of them laid over each other:
`cut` is a piece of one, and `mix` lays them.
"""

import json
import subprocess
import sys
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np

from story_sounds import TUNE, scale

RATE = 44100
GOES_AT = 32000  # what the game is given
HERE = Path(__file__).resolve().parent.parent
FROM = HERE / "art" / "sounds"
OUT = HERE / "assets" / "audio"
LIST = json.loads((FROM / "list.json").read_text())


@lru_cache(maxsize=None)
def recording(number):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(FROM / f"{number}.ogg"), "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<f4").astype(float)


def band(x, low=None, high=None):
    n = len(x) + RATE // 5
    spectrum, hz = np.fft.rfft(x, n), np.fft.rfftfreq(n, 1 / RATE)
    if low:
        spectrum = spectrum / np.sqrt(1 + (low / np.maximum(hz, 1)) ** 6)
    if high:
        spectrum = spectrum / np.sqrt(1 + (hz / high) ** 6)
    return np.fft.irfft(spectrum, n)[: len(x)]


def cut(number, start, seconds, gain=1.0, steps=0.0, low=None, high=None, at=0.0, rise=0.003, fall=None, back=False):
    """SECONDS of a recording, from START in it: GAIN loud, STEPS semitones up, with only what is between
    LOW and HIGH in it, and heard from AT. BACK is the wrong way round."""
    x, faster = recording(number), 2 ** (steps / 12)
    i = int((start - LIST[str(number)]["from"]) * RATE)
    x = x[i : i + int(seconds * RATE * faster) + 2]
    x = np.interp(np.arange(0, len(x) - 1, faster), np.arange(len(x)), x)
    x = band(x, low or 45, high)
    x = x / (np.abs(x).max() + 1e-9) * gain
    if back:
        x = x[::-1].copy()
    up, down = int(rise * RATE), min(int((min(seconds * 0.5, 0.25) if fall is None else fall) * RATE), len(x))
    if up:
        x[:up] *= np.linspace(0, 1, up)[: len(x)]
    x[-down:] *= np.linspace(1, 0, down) ** 1.5
    return at, x


def mix(*parts, room=0.0, drive=0.0):
    """All of them together. ROOM is how much of the place is heard, and DRIVE how hard it is hit."""
    n = max(int(at * RATE) + len(x) for at, x in parts)
    out = np.zeros(n + int(RATE * (0.5 if room else 0.02)))
    for at, x in parts:
        i = int(at * RATE)
        out[i : i + len(x)] += x
    if room:
        k = int(RATE * 0.45)
        tail = band(np.random.default_rng(3).standard_normal(k) * np.exp(-np.arange(k) / RATE * 11), 300, 3800)
        tail /= np.sqrt((tail**2).sum())
        out = out + np.fft.irfft(np.fft.rfft(out, len(out) + k) * np.fft.rfft(tail, len(out) + k))[: len(out)] * room
    if drive:
        out = np.tanh(out / np.abs(out).max() * (1 + drive))
    there = np.nonzero(np.abs(out) > np.abs(out).max() * 0.002)[0][-1] + 1
    out = out[:there]
    out[-200:] *= np.linspace(1, 0, 200)[-len(out[-200:]) :]
    return out


def steps_to(hz, of):
    return 12 * np.log2(hz / of)


# What can be played on: a bowl, a little bar of steel, a piano and a bell, each with the note it has.
def bowl(hz, seconds, gain, at=0.0, rise=0.003):
    return cut(411481, 0.03, seconds, gain, steps_to(hz, 182), at=at, rise=rise, fall=seconds * 0.8)


def bar(hz, seconds, gain, at=0.0):
    return cut(373364, 0.0, seconds, gain, steps_to(hz, 1054), at=at, fall=seconds * 0.8)


def piano(hz, seconds, gain, at=0.0):
    return cut(35816, 0.41, seconds, gain, steps_to(hz, 260), at=at, fall=seconds * 0.7)


def bronze(hz, seconds, gain, at=0.0):
    return cut(144494, 0.0, seconds, gain, steps_to(hz, 295), at=at, fall=seconds * 0.7)


def note(steps):
    return 440 * 2 ** (steps / 12)


def steps():
    """What the hare runs on. There are several of each, or it is a clock that is heard and not a foot."""
    snow = ((405634, 0, 0.28), (405633, 0.01, 0.27), (405633, 0.57, 0.28), (405632, 0.1, 0.22), (405632, 0.62, 0.28), (405632, 1.05, 0.25))
    wood = ((168258, 0.83), (168258, 2.74), (168258, 3.42), (168258, 4.08), (168258, 4.73), (168258, 5.38))
    stone = ((422756, 0.03), (422756, 0.52), (422762, 0.03), (422762, 0.36))
    grass = ((422739, 0.04, 0.3), (422739, 0.79, 0.3), (422745, 0.0, 0.3), (422745, 0.5, 0.3))
    iron = ((421134, 0.0, 0), (421147, 0.02, 1), (421134, 0.0, 1.6), (421147, 0.02, -1))
    return {
        "snow": [lambda a=a: mix(cut(*a, 1, 2, 120)) for a in snow],
        "wood": [lambda a=a: mix(cut(*a, 0.16, 1, 1, 70)) for a in wood],
        "stone": [lambda a=a: mix(cut(*a, 0.12, 1, 1, 90)) for a in stone],
        "grass": [lambda a=a: mix(cut(*a, 1, 0, 200), cut(405634, 0, 0.1, 0.12, 0, 200)) for a in grass],
        "iron": [lambda n=n, start=start, up=up: mix(cut(n, start, 0.26, 1, up, 90)) for n, start, up in iron],
    }


def strains():
    """Ice with something in it that is coming out: it ticks, and cracks, all of it faster and louder."""
    cracks = ((263905, 1.0, 0.16), (262635, 0.53, 0.16), (329744, 5.0, 0.2), (177214, 0.98, 0.14), (263905, 0.49, 0.25))
    pick = np.random.default_rng(6)
    parts = [cut(366090, 0, 3.0, 0.75, 2, rise=2.6, fall=0.08), cut(177214, 1.28, 0.5, 0.35, -5, at=2.6)]
    for i in range(22):
        at = 2.95 * (1 - (1 - i / 22) ** 1.7)
        parts.append(cut(*cracks[int(pick.integers(len(cracks)))], 0.18 + 0.035 * i, float(pick.uniform(-4, 3)), 200, at=at))
    return mix(*parts, room=0.25)


def lets_out():
    """And then it does come out."""
    bits = [cut(406076 if i % 2 else 406073, 0, 0.14, 0.34 - i * 0.02, -2 + (i * 5) % 7, 200, at=0.5 + i * 0.13 + 0.05 * (i % 3)) for i in range(13)]
    low = [bowl(hz, 3.2, 0.2, 0.1 + i * 0.04) for i, hz in enumerate((note(-21), note(-9), note(-2), note(3)))]
    return mix(cut(177214, 1.28, 0.9, 1, -3), cut(263920, 0.06, 1.0, 0.8, -4, at=0.03), cut(430977, 0, 2.6, 0.9, -2, fall=1.8), cut(174788, 0.3, 0.3, 0.5, -3, at=0.3), *bits, *low, room=0.35)


def blown():
    """A great many of them, not quite together; and then it is out."""
    pick = np.random.default_rng(77)
    puffs = [cut(406645, 2.85, 0.5, 0.45, float(pick.uniform(-7, 0)), at=float(pick.uniform(0, 0.25)), rise=0.04) for _ in range(8)]
    return mix(*puffs, cut(425704, 0.1, 0.5, 0.8, -7, at=0.55), cut(237406, 0, 1.4, 0.3, -2, 400, at=0.65, fall=1.2), room=0.35)


def gives():
    """What was holding, and then was not."""
    cracks = [cut(177214, start, 0.2, gain, -4, at=at) for at, start, gain in ((0, 0.98, 0.5), (0.16, 0.98, 0.3), (0.31, 1.28, 0.7))]
    stones = [cut(174788 if i % 2 else 223154, 0.3 if i % 2 else 0.01, 0.2, 0.5 - i * 0.04, -6 + i % 4, at=0.8 + i * 0.28 + 0.1 * (i % 3)) for i in range(9)]
    return mix(*cracks, cut(177214, 1.28, 0.8, 0.9, -6, at=0.5), cut(366090, 0, 3.9, 1, 0, at=0.5, rise=0.05, fall=2.5), cut(430977, 0, 2.5, 0.7, -4, at=0.52, fall=1.8), *stones, room=0.3)


def hare():
    """What it does, and what is done to it."""
    return {
        "jump": lambda: mix(cut(405633, 0.57, 0.2, 0.55, 5, 250), cut(402196, 0.06, 0.2, 1, 2)),
        "walljump": lambda: mix(cut(405634, 0, 0.18, 0.8, 4, 250), cut(402196, 0.06, 0.2, 1, 4)),
        "land": lambda: mix(cut(422630, 3.27, 0.3, 0.9, -3), cut(346692, 0.47, 0.2, 0.8)),
        "dash": lambda: mix(cut(386385, 0, 0.35, 0.8, -2), cut(425704, 0.1, 0.34, 1, 2)),
        "spark": lambda: mix(cut(386385, 0, 0.3, 1, 3), cut(402196, 0.06, 0.24, 0.8, 5)),
        "blue": lambda: mix(cut(386385, 0, 0.35, 0.8, 5), cut(425704, 0.1, 0.38, 1, 5), cut(396536, 0.4, 0.4, 0.15, 5, at=0.03, rise=0.05)),
        "flare": lambda: mix(cut(386163, 0, 0.5, 1, 1), cut(425704, 0.1, 0.4, 0.5), room=0.15),
        "great": lambda: mix(cut(386162, 0, 1.3, 1, -2, fall=0.8), cut(430977, 0, 1.3, 0.6, 0, fall=1.0), cut(425704, 0.1, 0.5, 0.6, -4), cut(394754, 3, 1.2, 0.3, 0, 300, at=0.15, rise=0.1, fall=0.9), room=0.25),
        "out": lambda: mix(cut(425704, 0.1, 0.32, 0.8, -3), cut(237406, 0, 0.6, 0.35, 0, 500, at=0.1, fall=0.5)),
        "rekindle": lambda: mix(cut(386385, 0, 0.42, 1, 0), cut(422741, 0.34, 0.35, 0.3, 0, 300, at=0.05)),
        "coal": lambda: mix(cut(422741, 0.34, 0.3, 0.8, 2, 200), cut(386385, 0, 0.3, 0.6, 2), bowl(587, 0.5, 0.25, 0.02)),
        "heart": lambda: mix(cut(386385, 0, 0.5, 0.5, -3), bowl(294, 1.4, 0.7), bowl(440, 1.3, 0.5, 0.11), bowl(587, 1.2, 0.35, 0.22), room=0.25),
        "gift": lambda: mix(cut(386163, 0, 0.5, 0.35, -2), *[bowl(note(s), 2.0, 0.5 - i * 0.03, i * 0.11) for i, s in enumerate((-2, 3, 7, 10, 14))], bar(note(15), 1.2, 0.16, 0.55), bar(note(19), 1.2, 0.14, 0.66), room=0.3),
        "struck": lambda: mix(cut(348243, 0, 0.3, 1, -1), cut(386379, 0, 0.35, 0.55, 0, 150), cut(405634, 0, 0.25, 0.4, -2, 300), room=0.2, drive=0.6),
        "struck-small": lambda: mix(cut(406071, 0, 0.16, 1, 0), cut(386379, 0, 0.2, 0.5, 4, 200)),
        "struck-cold": lambda: mix(cut(348243, 0, 0.3, 1, -1), cut(177214, 1.28, 0.4, 0.7, 1, 300), cut(406076, 0, 0.13, 0.4, 0, 300, at=0.07), room=0.2, drive=0.6),
        "struck-last": lambda: mix(cut(348243, 0, 0.4, 1, -4), cut(430977, 0, 1.4, 0.9, 0, fall=1.1), cut(386162, 0, 1.0, 0.6, -1, 120, fall=0.7), cut(405634, 0, 0.28, 0.4, -4, 300), bowl(147, 1.4, 0.3, 0.05), room=0.3, drive=0.7),
        "glance": lambda: mix(cut(346692, 0.46, 0.16, 1, 5, 150), cut(405633, 0.57, 0.14, 0.4, 2, 300)),
        "warmed": lambda: mix(cut(386385, 0, 0.35, 1, -1), cut(405755, 1.41, 0.4, 0.4, 0, 500, at=0.04, fall=0.35), bowl(440, 0.5, 0.25, 0.02)),
        "stomp": lambda: mix(cut(346692, 0.46, 0.25, 1, 2), cut(348243, 0, 0.16, 0.6, 2)),
        "spring": lambda: mix(cut(106130, 0.14, 0.3, 0.7, 2, 150), cut(402238, 0.28, 0.45, 1, 4)),
        "choose": lambda: mix(cut(257350, 0.095, 0.16, 1, -3)),
        "count": lambda: mix(cut(395282, 1.18, 0.1, 1, 7)),
        "hook": lambda: mix(cut(386214, 0, 0.5, 1, -2), cut(386213, 0, 0.3, 0.35, 0, 300, at=0.02)),
        "unhook": lambda: mix(cut(386214, 0, 0.12, 0.5, 3), cut(402196, 0.06, 0.28, 1, 0)),
        "swoop": lambda: mix(cut(402238, 0.28, 0.6, 1, -1)),
        "dig": lambda: mix(cut(223154, 0, 0.3, 1, -3), cut(422630, 3.27, 0.35, 0.6, -5), cut(166510, 0.01, 0.2, 0.5, -2, at=0.16)),
        "dug": lambda: mix(cut(422630, 3.27, 0.4, 0.9, -2), cut(223154, 0, 0.3, 0.9, 0), cut(402196, 0.06, 0.25, 0.4, -3), cut(166510, 0.01, 0.2, 0.35, 2, at=0.22), cut(223154, 0, 0.2, 0.25, 4, at=0.34)),
        **{f"cinder-{i + 1}": lambda s=s: mix(cut(422741, 0.34, 0.12, 0.5, 4, 400), bar(note(s), 0.4, 0.5, 0.01)) for i, s in enumerate((12, 14, 16, 19, 21, 24, 26, 28))},
    }


def things():
    """What stands about, and what comes of touching it."""
    return {
        "lamp": lambda: mix(cut(386385, 0, 0.5, 1, 2), cut(411481, 0.03, 1.8, 0.3, 12, at=0.05, fall=1.4), room=0.2),
        "wick": lambda: mix(cut(386385, 0, 0.35, 1, 3, high=2500), bowl(294, 0.7, 0.3, 0.05)),
        "kindle": lambda: mix(cut(386385, 0, 0.5, 1, 0), cut(422741, 0.34, 0.35, 0.3, 0, 300, at=0.06), bowl(440, 0.8, 0.3, 0.05), room=0.15),
        "brazier": lambda: mix(cut(386163, 0, 0.8, 1, -1, fall=0.5), cut(394754, 3, 1.0, 0.35, 0, 300, at=0.12, rise=0.1, fall=0.7), bowl(220, 1.1, 0.35, 0.05), room=0.2),
        "hearth": lambda: mix(cut(386164, 0, 2.2, 1, 0, fall=1.2), cut(411481, 0.03, 2.6, 0.45, 0, at=0.15, fall=2), cut(394754, 3, 2.6, 0.4, 0, 300, at=0.3, rise=0.5, fall=1.5), room=0.25),
        "roar": lambda: mix(cut(386162, 0, 2.6, 1, -5, fall=1.6), cut(323496, 0.15, 2.5, 0.6, -6, rise=0.2, fall=1.4), cut(394754, 8, 2.8, 0.4, -2, 200, at=0.2, rise=0.3, fall=1.6), bowl(147, 2.8, 0.3, 0.2), room=0.3),
        "breath": lambda: mix(cut(386164, 0.68, 1.5, 1, -3, rise=0.25, fall=0.9), cut(432056, 1, 1.4, 0.5, 2, rise=0.3, fall=0.8)),
        "melt": lambda: mix(cut(405755, 1.41, 0.6, 1, 0, 300, fall=0.5), cut(420220, 0, 0.12, 0.5, 0, at=0.05), cut(420220, 1.46, 0.1, 0.35, 3, at=0.22)),
        "thaw": lambda: mix(cut(405755, 1.41, 1.3, 0.8, -3, 200, rise=0.15, fall=1.0), cut(388284, 0.77, 0.9, 0.5, 0, at=0.5), cut(388284, 5.54, 0.9, 0.5, 2, at=1.3), *[cut(420220, 0, 0.12, 0.35, (i * 5) % 9 - 3, at=0.2 + i * 0.24 + 0.05 * (i % 3)) for i in range(9)], bowl(294, 2.2, 0.35, 0.1, 0.2), bowl(440, 2.0, 0.25, 0.3, 0.2), room=0.25),
        "crack": lambda: mix(cut(263905, 1.0, 0.3, 1), room=0.15),
        "shatter": lambda: mix(cut(177214, 1.28, 0.6, 1), cut(406076, 0, 0.13, 0.6, -3), room=0.2),
        "strains": strains,
        "lets-out": lets_out,
        "gives": gives,
        "through": lambda: mix(cut(386385, 0, 0.3, 0.7, 4), cut(375530, 0.1, 0.9, 0.35, 12, 300, fall=0.8), cut(386213, 0, 0.3, 0.3, 2, 400, at=0.02), room=0.2),
        "creak": lambda: mix(cut(273466, 0.3, 1.3, 1, -2, rise=0.05), room=0.15),
        "hinge": lambda: mix(cut(394673, 0.77, 0.6, 1, -5, rise=0.04, fall=0.1), cut(386102, 0, 0.3, 0.3, -7, at=0.52), room=0.15),
        "scrape": lambda: mix(cut(340606, 0.3, 0.6, 1, -8, rise=0.03), cut(406197, 0.3, 0.4, 0.6, 0, at=0.42), room=0.15),
        "boards": lambda: mix(cut(349265, 0.36, 0.4, 1, -2), cut(349267, 0.5, 0.2, 0.7, -2, at=0.2), cut(349265, 0.36, 0.3, 0.5, 1, at=0.38)),
        "chain": lambda: mix(cut(386213, 0, 0.45, 1, -3)),
        "snap": lambda: mix(cut(386215, 0, 0.5, 1, -5), cut(430977, 0, 1.0, 0.6, 1, fall=0.8), cut(386213, 0, 0.6, 0.8, -4, at=0.08), cut(386213, 0, 0.5, 0.45, -1, at=0.5), room=0.3),
        "clang": lambda: mix(cut(386102, 0, 1.4, 1, -9, fall=1), cut(369073, 0.01, 0.2, 0.4), room=0.25),
        "tread": lambda: mix(cut(430977, 0, 0.9, 0.9, -2, fall=0.7), cut(346692, 0.46, 0.5, 1, -7), cut(422630, 3.27, 0.4, 0.4, -8), room=0.2),
        "bump": lambda: mix(cut(346692, 0.46, 0.5, 1, -6), cut(430977, 0, 0.7, 0.6, 0, fall=0.5), cut(422630, 3.27, 0.5, 0.4, -4, at=0.03), room=0.15),
        "thud": lambda: mix(cut(346692, 0.46, 0.3, 1, -1)),
        "whump": lambda: mix(cut(346692, 0.46, 0.5, 1, -4), cut(345440, 0.01, 0.3, 0.7, -3)),
        "flap": lambda: mix(cut(280205, 6.95, 0.5, 1, 0, 160), drive=1.5),
        "rustle": lambda: mix(cut(280205, 2.46, 1.0, 1, 2, 200, rise=0.05), drive=1),
        "unrolls": lambda: mix(cut(106130, 0.14, 0.6, 1, -2, 150, rise=0.03, fall=0.4), cut(402238, 0.28, 0.6, 0.5, -2, at=0.05)),
        "school-bell": lambda: mix(cut(200318, 0.14, 2.2, 1, -8, fall=1.8), room=0.2),
        "jingle": lambda: mix(cut(127552, 0.14, 0.8, 1, 0, fall=0.6)),
        "draw": lambda: mix(cut(428338, 0.26, 0.3, 0.8, 1, 200), cut(428338, 1.42, 0.3, 1, 0, 200, at=0.34), cut(428338, 0.26, 0.2, 0.5, 4, 200, at=0.68)),
        **{f"bell-{i}": lambda s=s: mix(bronze(scale(s), 2.6, 1), cut(386102, 0, 0.1, 0.1, -5), room=0.2) for i, s in enumerate((0, 2, 3, 4, 7, 9))},
        "great-bell": lambda: mix(bronze(73.4, 8, 1), cut(375530, 0.1, 7, 0.5, -7, fall=5), room=0.5),
    }


def beasts():
    """Whoever lives here, and the air that goes round them."""
    return {
        "growl": lambda: mix(cut(434049, 5.65, 0.9, 1, -5, rise=0.04)),
        "bark": lambda: mix(cut(277058, 0, 0.35, 1, -4), room=0.2),
        "howl": lambda: mix(cut(398430, 1.02, 3.4, 1, -1, rise=0.1, fall=1.2), room=0.4),
        "whine": lambda: mix(cut(118970, 0.22, 0.7, 1, -3, 200, rise=0.03)),
        "wheeze": lambda: mix(*[cut(386573, 1.58, 0.28, gain, -3, 120, at=at, rise=0.04) for at, gain in ((0, 0.5), (0.27, 0.7), (0.55, 1))]),
        "caw": lambda: mix(cut(54973, 0, 0.42, 1, -1), room=0.2),
        "wings": lambda: mix(cut(330963, 0.69, 0.85, 1, 2)),
        "crunch-0": lambda: mix(cut(422630, 3.27, 0.42, 1, -4), cut(346692, 0.47, 0.2, 0.3, -5)),
        "crunch-1": lambda: mix(cut(422630, 2.53, 0.42, 1, -4), cut(346692, 0.47, 0.2, 0.3, -6)),
    }


def story():
    """What is heard once, or is nobody's."""
    return {
        # The same note, more or less, as the great bell's, from something that is not a bell.
        "answer": lambda: mix(cut(420716, 0.1, 7.6, 1, -11, high=900, rise=1.2, fall=3), cut(411898, 0.09, 6.8, 0.5, -9, high=700, at=0.5, rise=1.5, fall=2.5), room=0.6),
        "sleeps": lambda: mix(cut(394732, 0.35, 2.4, 0.45, -9, 70, 900, rise=0.5, fall=0.7), cut(396048, 0.38, 3.0, 1, -8, 50, 600, at=2.7, rise=0.3, fall=2.2), room=0.35),
        "eyes": lambda: mix(cut(256222, 4, 4.8, 0.5, 15, rise=2, fall=2.2), cut(256222, 4, 4.8, 0.45, 16, rise=2.4, fall=2), cut(350977, 0, 1.5, 0.5, -3, at=1.8, rise=0.3), cut(375551, 0.01, 2, 0.15, -12, at=1.2, rise=0.8), room=0.5),
        "rush": lambda: mix(cut(432056, 0, 5.9, 1, 0, rise=1.8, fall=0.8), cut(407013, 1, 5.9, 0.7, 3, 300, rise=2.5, fall=0.8)),
        "blown": blown,
        "shh": lambda: mix(cut(240381, 0.05, 1.1, 1, -1, rise=0.02), room=0.15),
        "hollow": lambda: mix(cut(252225, 0.3, 0.95, 0.8, -2, rise=0.5, fall=0.06), cut(411481, 0.03, 0.95, 0.7, 14, back=True, rise=0.3, fall=0.03), room=0.25),
        "indrawn": lambda: mix(cut(394732, 0.35, 2.3, 1, -7, rise=0.8, fall=0.1), cut(375530, 0.1, 2.3, 0.35, -5, back=True, rise=0.5, fall=0.05), room=0.25),
        "known": lambda: mix(piano(scale(4), 2.4, 0.8), piano(scale(7), 2.8, 0.9, 0.19), room=0.35),
        "keepsake": lambda: mix(*[piano(scale(s), 2.4, 0.9, i * 0.24) for i, s in enumerate((4, 2, 3, 0))], room=0.35),
        # What it had all but forgotten, by itself: the first of the lullaby.
        "let-go": lambda: mix(*[piano(scale(step + 7), long_ * 0.52 + 2.0, 0.85, at * 0.52) for at, step, long_ in TUNE[:7]], room=0.4),
    }


def airs():
    """What there is to hear in a place besides its song. Each meets itself: what goes past the end of it is heard at the start."""

    def around(seconds, *parts):
        out, n = np.zeros(int(seconds * RATE)), int(seconds * RATE)
        for at, x in parts:
            np.add.at(out, (int(at * RATE) + np.arange(len(x))) % n, x)
        return out

    def wind(at, which, gain=1.0, steps=-2.0, high=None):
        number, start, long_ = ((407013, 0.2, 12.0), (407014, 0.1, 8.5), (407010, 0.1, 13.4), (407012, 0.3, 12.0), (407011, 0.4, 8.2))[which]
        return cut(number, start, long_ / 2 ** (steps / 12), gain, steps, 90, high, at=at, rise=3, fall=3.5)

    def far(at, x, room=0.5):
        return at, mix(x, room=room)

    def drips():
        pick = np.random.default_rng(41)
        falls = [far(float(pick.uniform(0, 26)), cut(420220, 0, 0.14, float(pick.uniform(0.1, 0.5)), float(pick.uniform(-7, 5))), 0.9) for _ in range(13)]
        cave = [cut(392668, start, 12, 0.5, -1, 200, at=at, rise=3, fall=3.5) for at, start in ((0, 0.1), (9, 7), (17.5, 2))]
        return around(26, *falls, *cave, wind(4, 3, 0.25, -7, 500), wind(17, 2, 0.25, -7, 500))

    def iron():
        # Settling: it has been getting cold for years.
        ticks = [far(at, cut(number, 0, 0.5, gain, steps)) for at, number, gain, steps in ((1.3, 386214, 0.16, -3), (1.9, 386214, 0.08, 0), (6.2, 386219, 0.4, -6), (9.5, 386214, 0.1, 2), (13.1, 386219, 0.5, -9), (18.8, 386214, 0.13, -5), (21.0, 386102, 0.14, -14))]
        hum = [cut(413566, 0.1, 13, 0.5, -3, 50, 900, at=at, rise=3, fall=3.5) for at in (0, 9.5, 17)]
        return around(24, *ticks, *hum, wind(3, 3, 0.25, -8, 400), wind(14, 2, 0.25, -9, 400))

    def house():
        # The wind, from inside; and the boards.
        boards = [far(at, cut(273466, start, 0.8, gain, steps, rise=0.1), 0.3) for at, start, gain, steps in ((3.4, 0.3, 0.12, -6), (12.0, 0.9, 0.16, -8), (22.5, 0.5, 0.09, -4))]
        whistle = [cut(422866, 0.6, 4.5, 0.3, -5, 150, 1200, at=at, rise=1.5, fall=2) for at in (6, 17.5)]
        return around(28, *boards, *whistle, wind(0, 0, 1, -4, 700), wind(9, 2, 1, -4, 700), wind(20, 3, 1, -4, 700))

    def wood():
        # Boughs, and now and then a load of snow off one.
        boughs = [far(at, cut(273466, start, 1.1, gain, steps, rise=0.2), 0.4) for at, start, gain, steps in ((4.0, 0.3, 0.14, -9), (19.3, 0.7, 0.13, -11), (25.0, 0.5, 0.08, -7))]
        falls = [far(11.6, cut(422630, 2.53, 0.6, 0.3, -6)), far(12.1, cut(346692, 0.46, 0.5, 0.25, -5))]
        return around(30, *boughs, *falls, wind(0, 2, 1, -2, 1400), wind(10, 0, 0.9, -1, 1400), wind(20, 3, 1, -2, 1400))

    def meadow():
        # Whatever it is that sings in the grass all August, and somebody small in a tree.
        sings = [cut(395222, 0.1, 12, 0.5, -1, 400, at=at, rise=3, fall=3.5) for at in (0, 8.5, 16)]
        birds = [cut(379249, 0.1, 5.5, gain, 0, 1500, at=at, rise=1, fall=1.5) for at, gain in ((5, 0.3), (17, 0.2))]
        return around(24, *sings, *birds, wind(2, 3, 0.4, -3, 700), wind(13, 2, 0.4, -3, 700))

    return {
        "air-wind": lambda: around(30, wind(0, 0), wind(8, 1, 0.9), wind(14, 2), wind(23, 4, 0.8, -3)),
        "air-drips": drips,
        "air-iron": iron,
        "air-house": house,
        "air-wood": wood,
        "air-meadow": meadow,
    }


def sounds():
    out = {**hare(), **things(), **beasts(), **story()}
    for kind, several in steps().items():
        out.update({f"step-{kind}-{i}": make for i, make in enumerate(several)})
    return out


def loudness(x):
    """The loudest twentieth of a second of it, as an ear would have it."""
    heard, over = band(x, 200, 9000), int(RATE * 0.05)
    return np.sqrt(np.convolve(heard**2, np.ones(over) / over, "same").max())


def leveled(x, loud):
    """As loud as LOUD says; and what that would be too much for is pressed down and not cut off."""
    x = x / loudness(x) * 0.2
    most = np.abs(x).max()
    if most > 0.97:
        x = np.tanh(x / most * 1.6) / np.tanh(1.6) * 0.97
    x = x * loud / loudness(x)
    return x * min(1, 0.95 / np.abs(x).max())


def save(path, x):
    n = int(len(x) * GOES_AT / RATE)
    x = np.fft.irfft(np.fft.rfft(x)[: n // 2 + 1], n) * n / len(x)
    with wave.open(str(path), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(GOES_AT)
        file.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def save_air(path, x, loud):
    """LOUD is how loud all of it is, one second with the next."""
    x = x * loud / np.sqrt(np.mean(band(x, 200, 9000) ** 2))
    x = x * min(1, 0.95 / np.abs(x).max())
    made = ["-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-ar", str(GOES_AT), "-map_metadata", "-1", "-fflags", "+bitexact", "-c:a", "libvorbis", "-q:a", "2", str(path)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *made], check=True, input=x.astype("<f4").tobytes())


def main():
    levels = json.loads((FROM / "levels.json").read_text())
    wanted = sys.argv[1:]
    for name, make in sounds().items():
        if not wanted or name in wanted:
            save(OUT / f"{name}.wav", leveled(make(), levels["step-" + name.split("-")[1] if name.startswith("step-") else name]))
    for name, make in airs().items():
        if not wanted or name in wanted:
            save_air(OUT / f"{name}.ogg", make(), levels[name])


if __name__ == "__main__":
    main()
