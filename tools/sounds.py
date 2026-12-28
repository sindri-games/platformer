#!/usr/bin/env python3
"""Makes every sound effect, from nothing but arithmetic.

    python3 tools/sounds.py

The music, and what the world sounds like, is in `story_sounds.py`.
"""

import wave
from pathlib import Path

import numpy as np

RATE = 32000
OUT = Path(__file__).resolve().parent.parent / "assets" / "audio"
RNG = np.random.default_rng(8)


def span(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def glide(start, end, seconds, curve=1.0):
    """The phase of a tone sliding from one pitch to another."""
    t = np.linspace(0, 1, int(seconds * RATE)) ** curve
    return np.cumsum(start * (end / start) ** t) / RATE * 2 * np.pi


def soft_square(phase, edge=3.0):
    return np.tanh(np.sin(phase) * edge) * 0.8


def fade(length, attack=0.004, power=2.0):
    n = np.arange(length)
    return np.minimum(1, n / (attack * RATE)) * (1 - n / length) ** power


def hiss(seconds, low, high):
    """Noise between two pitches."""
    n = int(seconds * RATE)
    spectrum = np.fft.rfft(RNG.standard_normal(n))
    hz = np.fft.rfftfreq(n, 1 / RATE)
    spectrum *= np.exp(-((np.log(np.maximum(hz, 1)) - np.log((low * high) ** 0.5)) / np.log(high / low) * 1.8) ** 2)
    out = np.fft.irfft(spectrum, n)
    return out / np.abs(out).max()


def mix(seconds, *parts):
    out = np.zeros(int(seconds * RATE))
    for at, part in parts:
        i = int(at * RATE)
        part = part[: len(out) - i]
        out[i : i + len(part)] += part
    return out


def bell(hz, seconds, bright=0.4):
    t = span(seconds)
    out = np.sin(2 * np.pi * hz * t) + bright * np.sin(2 * np.pi * hz * 2.0 * t) * np.exp(-t * 9) + bright * 0.6 * np.sin(2 * np.pi * hz * 3.01 * t) * np.exp(-t * 16)
    return out * fade(len(t), 0.002, 2.6)


def note(steps):
    return 440 * 2 ** (steps / 12)


def tone(start, end, seconds, power=1.6, edge=2.0, curve=0.6):
    p = glide(start, end, seconds, curve)
    return soft_square(p, edge) * fade(len(p), 0.004, power)


def noise(seconds, low, high, power=2.0, attack=0.002):
    n = hiss(seconds, low, high)
    return n * fade(len(n), attack, power)


def rumble(seconds, low, high, flutter):
    """A growl: a rough low tone, chopped up."""
    t = span(seconds)
    p = glide(low, high, seconds)
    return np.tanh((np.sin(p) + 0.6 * np.sin(2.02 * p)) * 2.5) * (0.55 + 0.45 * np.sin(2 * np.pi * flutter * t) ** 3) * np.sin(np.pi * np.minimum(1, t / seconds)) ** 0.5


def bark(seconds, start, end):
    p = glide(start, end, seconds, 0.7)
    return np.tanh((np.sin(p) + 0.8 * np.sin(2 * p) + 0.5 * np.sin(3 * p)) * 1.8) * fade(len(p), 0.008, 1.4)


def bowwow(seconds):
    """A howl: up, held, and let fall."""
    t = span(seconds) / seconds
    hz = 210 + 190 * np.minimum(1, t * 5) - 130 * np.clip((t - 0.7) / 0.3, 0, 1) + 5 * np.sin(t * 50)
    p = np.cumsum(hz) / RATE * 2 * np.pi
    return (np.sin(p) + 0.35 * np.sin(2 * p) + 0.12 * np.sin(3 * p)) * np.minimum(1, t * 12) * np.minimum(1, (1 - t) * 4)


def whine(seconds):
    t = span(seconds) / seconds
    hz = 760 + 260 * np.sin(np.pi * t) + 14 * np.sin(t * 90)
    p = np.cumsum(hz) / RATE * 2 * np.pi
    return (np.sin(p) + 0.2 * np.sin(2 * p)) * np.sin(np.pi * t) ** 0.8


def sounds():
    major = [0, 2, 4, 7, 9, 12, 14, 16]
    out = {
        "jump": mix(0.2, (0, tone(260, 560, 0.17) * 0.7), (0, noise(0.09, 900, 3500) * 0.25)),
        "walljump": mix(0.22, (0, tone(330, 720, 0.18) * 0.7), (0, noise(0.07, 1400, 6000) * 0.5)),
        "dash": mix(0.3, (0, noise(0.28, 500, 5200, 1.6, 0.012)), (0, tone(820, 190, 0.2, 1.8, 1.2) * 0.5)),
        "spark": mix(0.3, (0, tone(420, 1180, 0.2, 1.5) * 0.6), (0.03, bell(note(22), 0.25) * 0.5), (0, noise(0.1, 1500, 7000) * 0.3)),
        "gift": mix(2.0, *[(i * 0.11, bell(note(s), 1.4, 0.5) * 0.34) for i, s in enumerate([-2, 3, 7, 10, 14, 15, 19])], (0, noise(0.8, 300, 2400, 1.5, 0.2) * 0.4)),
        "land": mix(0.14, (0, tone(150, 70, 0.1, 2) * 0.9), (0, noise(0.12, 300, 2200) * 0.6)),
        "step": noise(0.05, 500, 2600, 1.6, 0.008) * 0.7,  # the first of each foot in snow
        "out": mix(0.5, (0, noise(0.45, 900, 7000, 1.3) * 0.8), (0, tone(520, 90, 0.35, 1.2) * 0.6)),
        "rekindle": mix(0.42, (0, noise(0.3, 300, 2600, 1.4, 0.08) * 0.6), (0.06, tone(220, 660, 0.24, 1.4, 1.2) * 0.5)),
        "melt": mix(0.5, (0, noise(0.2, 2500, 9000) * 0.9), *[(0.02 + i * 0.035, bell(note(s), 0.22) * 0.35) for i, s in enumerate([31, 26, 34, 22, 29])], (0.05, noise(0.4, 600, 3000, 1.5, 0.05) * 0.4)),
        "crack": mix(0.28, *[(at, noise(0.045, 1800, 8000, 3) * k) for at, k in [(0, 1), (0.05, 0.5), (0.11, 0.8), (0.19, 0.4)]]),
        "shatter": mix(0.45, (0, noise(0.3, 1800, 9000, 2.4)), *[(0.03 + i * 0.05, bell(note(s), 0.16) * 0.3) for i, s in enumerate([24, 33, 28, 20])]),
        "spring": mix(0.4, (0, tone(180, 900, 0.3, 1.2, 1.3, 0.8) * (1 + 0.35 * np.sin(span(0.3)[: int(0.3 * RATE)] * 2 * np.pi * 26)) * 0.75)),
        "coal": mix(0.4, (0, bell(note(10), 0.3, 0.6) * 0.6), (0.05, bell(note(17), 0.32, 0.6) * 0.6), (0, noise(0.2, 500, 2500, 1.6) * 0.35)),
        "stomp": mix(0.25, (0, tone(420, 120, 0.12, 1.4) * 0.8), (0.01, noise(0.18, 1500, 7000) * 0.7)),
        "heart": mix(1.2, *[(i * 0.075, bell(note(s), 0.8, 0.5) * 0.45) for i, s in enumerate([3, 7, 10, 15, 19])]),
        "brazier": mix(0.7, (0, noise(0.6, 250, 2400, 1.3, 0.05)), (0.05, bell(note(-2), 0.6) * 0.4), (0.12, bell(note(5), 0.55) * 0.4)),
        "hearth": mix(2.6, (0, noise(1.6, 160, 1800, 1.4, 0.12) * 0.9), *[(0.1 + i * 0.13, bell(note(s), 2.0, 0.4) * 0.3) for i, s in enumerate([-9, -2, 3, 7, 10, 15])], *[(1.0, bell(note(s), 1.6, 0.3) * 0.26) for s in (3, 7, 10, 15, 19)]),
        "choose": mix(0.14, (0, bell(note(12), 0.12) * 0.7), (0.03, bell(note(19), 0.1) * 0.5)),
    }
    out.update({
        "flare": mix(0.34, (0, noise(0.32, 260, 3200, 1.5, 0.018)), (0, tone(300, 90, 0.2, 1.8, 1.1) * 0.7), (0.01, noise(0.08, 3000, 9000, 2.5) * 0.25)),
        "warmed": mix(0.4, (0, tone(210, 90, 0.14, 1.6) * 0.8), (0, noise(0.22, 700, 4200, 1.8) * 0.6), (0.03, bell(note(5), 0.3) * 0.35)),
        "growl": mix(0.75, (0, rumble(0.72, 74, 92, 27) * 0.9), (0, noise(0.7, 160, 700, 1.0, 0.1) * 0.4)),
        "bark": mix(0.42, (0, bark(0.2, 330, 150) * 1.0), (0, noise(0.12, 400, 2200, 2.0) * 0.5), (0.2, bark(0.17, 290, 140) * 0.55)),
        "howl": mix(1.7, (0, bowwow(1.6) * 0.9)),
        "bump": mix(0.6, (0, tone(110, 38, 0.4, 1.8, 3.0) * 1.1), (0, noise(0.35, 120, 1500, 1.8)), (0.05, noise(0.5, 2000, 8000, 2.0, 0.05) * 0.35)),
        "whine": mix(0.6, (0, whine(0.5))),
        # Cloth: shaken once, dragged, and come down all together.
        "flap": mix(0.45, (0, noise(0.12, 90, 900, 1.6, 0.02) * 0.9), (0.09, noise(0.1, 700, 4200, 2.6) * 0.8), (0.17, noise(0.25, 140, 1100, 2.0, 0.01) * 0.6)),
        "rustle": mix(0.9, *[(at, noise(0.26, 500, 3600, 1.4, 0.09) * k) for at, k in ((0, 0.5), (0.16, 0.8), (0.37, 0.6), (0.58, 0.35))], (0, noise(0.85, 90, 420, 1.0, 0.3) * 0.45)),
        "whump": mix(0.6, (0, tone(96, 40, 0.3, 1.8, 1.4) * 0.8), (0, noise(0.4, 90, 800, 1.8, 0.01) * 1.0), (0.04, noise(0.5, 1200, 5200, 1.6, 0.08) * 0.25)),
    })
    for i, s in enumerate(major):
        out[f"cinder-{i + 1}"] = mix(0.3, (0, bell(note(12 + s), 0.12, 0.6) * 0.7), (0.045, bell(note(19 + s), 0.24, 0.5) * 0.6))
    # Iron: breathing, dragged, set down, struck, and at last alight.
    out.update({
        "breath": mix(1.5, (0, noise(1.45, 300, 2600, 0.8, 0.12) * 0.7), (0, noise(1.4, 90, 420, 0.9, 0.2) * 0.6)),
        "scrape": mix(0.6, (0, noise(0.42, 1300, 6200, 1.1, 0.06) * 0.6), (0.08, noise(0.34, 300, 1500, 1.4, 0.05) * 0.5), (0.42, noise(0.14, 200, 1600, 3) * 0.6)),
        "tread": mix(0.55, (0, tone(88, 42, 0.26, 1.8, 1.6) * 0.8), (0.01, bell(174, 0.42, 0.9) * 0.22), (0, noise(0.16, 160, 1400, 2.6) * 0.6)),
        "clang": mix(1.1, *[(0, bell(hz, 1.0, 0.8) * k) for hz, k in ((207, 0.4), (331, 0.28), (553, 0.2), (911, 0.12))], (0, noise(0.1, 700, 6000, 2.6) * 0.7), (0, tone(120, 50, 0.24, 1.8, 1.4) * 0.6)),
        "hinge": mix(0.7, (0, tone(410, 610, 0.5, 0.9, 3.2, 1.4) * noise(0.5, 14, 60, 0.6, 0.05)[: int(0.5 * RATE)] * 1.6), (0.5, bell(233, 0.2, 0.8) * 0.35), (0.5, noise(0.1, 300, 2400, 2.6) * 0.5)),
        "wheeze": mix(0.9, *[(at, noise(0.2, 240, 1300, 1.2, 0.07) * k) for at, k in ((0, 0.4), (0.24, 0.6), (0.48, 0.9))]),
        "thud": mix(0.25, (0, tone(130, 60, 0.16, 2.0, 1.4) * 0.8), (0, noise(0.1, 300, 1900, 2.6) * 0.6)),
        "roar": mix(3.0, (0, noise(2.9, 60, 340, 0.9, 0.5) * 1.0), (0.1, noise(2.6, 300, 1900, 1.0, 0.5) * 0.6), (0, noise(0.3, 160, 1500, 1.8, 0.05) * 0.7), *[(0.5 + i * 0.16, bell(note(s), 1.8, 0.4) * 0.16) for i, s in enumerate([-9, -2, 3, 7, 10])]),
    })
    # Each foot, on whatever it is: snow gives, boards knock, stone clicks, grass brushes and iron rings.
    first = out.pop("step")
    for i in (0, 1):
        k = 1 + i * 0.12
        out.update({
            f"step-snow-{i}": mix(0.13, (0, first), (0.035, noise(0.08, 1500 * k, 6000, 2.0, 0.012) * 0.8)),
            f"step-wood-{i}": mix(0.14, (0, tone(210 * k, 150 * k, 0.08, 2.4, 1.6) * 0.9), (0, noise(0.03, 400, 2200, 3) * 0.6), (0.01, tone(94 * k, 80, 0.1, 2.2, 1.2) * 0.6)),
            f"step-stone-{i}": mix(0.1, (0, noise(0.022, 1500 * k, 6500, 3) * 0.9), (0.004, tone(620 * k, 480 * k, 0.04, 2.6, 1.2) * 0.3)),
            f"step-grass-{i}": mix(0.14, (0, noise(0.12, 1800 * k, 7000, 1.5, 0.03) * 0.6), (0.02, noise(0.05, 200, 900, 2.2) * 0.5)),
            f"step-iron-{i}": mix(0.22, (0, noise(0.025, 900, 5000, 3) * 0.7), *[(0, bell(hz * k, 0.18, 0.7) * loud) for hz, loud in ((392, 0.3), (941, 0.2))]),
        })
    out["wings"] = mix(0.7, *[(j * 0.085, noise(0.07, 300, 2200 - j * 90, 1.8, 0.015) * (1 - j * 0.11)) for j in range(8)])
    out["caw"] = mix(0.9, *[(at, tone(560, 430, 0.24, 1.0, 5.0) * (0.6 + 0.4 * np.sign(np.sin(span(0.24) * 2 * np.pi * 74))) * loud) for at, loud in ((0, 0.8), (0.34, 0.6))], (0, noise(0.24, 900, 3000, 1.2, 0.02) * 0.4))
    out["creak"] = mix(1.3, (0, tone(148, 196, 0.8, 0.8, 4.0, 1.5) * noise(0.8, 10, 44, 0.5, 0.1)[: int(0.8 * RATE)] * 1.8), (0.86, tone(96, 70, 0.2, 2.0, 1.6) * 0.5), (0.9, noise(0.2, 200, 1300, 2.0, 0.02) * 0.3))
    # What the dog is tied with: dragged, and giving way.
    out["chain"] = mix(0.5, *[(at, bell(hz, 0.12, 0.8) * k) for at, hz, k in ((0, 1720, 0.3), (0.05, 2310, 0.22), (0.11, 1490, 0.3), (0.19, 2050, 0.2), (0.26, 1640, 0.16))], (0, noise(0.34, 1500, 6000, 1.3, 0.02) * 0.4))
    out["snap"] = mix(1.4, (0, noise(0.12, 300, 7000, 2.4) * 1.0), (0, tone(150, 42, 0.4, 1.8, 2.4) * 1.0), *[(0.02 + i * 0.07, bell(hz, 0.5 - i * 0.06, 0.8) * 0.3) for i, hz in enumerate((620, 1430, 1110, 1980, 1650, 2300))], *[(at, noise(0.05, 600, 4200, 3) * k) for at, k in ((0.1, 0.8), (0.17, 0.5), (0.3, 0.4))])
    # Fire with all the air it wants: gone, through iron, and taking again.
    out["blue"] = mix(0.42, (0, noise(0.4, 900, 7600, 1.5, 0.008) * 0.8), (0, tone(300, 1240, 0.24, 1.5, 1.2, 1.3) * 0.55), (0.02, bell(note(19), 0.3, 0.4) * 0.3))
    out["through"] = mix(0.8, *[(i * 0.03, bell(hz, 0.7 - i * 0.1, 0.5) * 0.26) for i, hz in enumerate((622, 932, 1244, 1865))], (0, noise(0.3, 2600, 9000, 1.6, 0.02) * 0.5))
    out["great"] = mix(1.3, (0, noise(1.1, 90, 2600, 1.6, 0.02) * 1.0), (0, tone(190, 38, 0.7, 1.6, 1.8) * 1.0), (0.02, noise(0.25, 1800, 8000, 2.2, 0.01) * 0.45), *[(0.05 + i * 0.05, bell(note(s), 0.9, 0.4) * 0.2) for i, s in enumerate((3, 10, 15))])
    out["kindle"] = mix(0.5, (0, noise(0.24, 400, 3400, 1.4, 0.06) * 0.6), (0.05, bell(note(15), 0.4, 0.4) * 0.4), (0.13, bell(note(22), 0.32, 0.4) * 0.3))
    # Something was hit: a snap, a thump under it, and what it was lit with.
    out["struck-small"] = mix(0.26, (0, noise(0.035, 1500, 9000, 2.2) * 0.8), (0, tone(260, 70, 0.13, 1.5, 2.4) * 0.9), (0.01, noise(0.16, 500, 3600, 2.2) * 0.5))
    out["struck"] = mix(0.5, (0, noise(0.045, 1200, 9000, 2) * 0.9), (0, tone(190, 42, 0.26, 1.3, 2.8) * 1.3), (0.012, noise(0.3, 260, 3000, 2) * 0.7), (0.05, noise(0.35, 2500, 8000, 2.6) * 0.2))
    out["struck-last"] = mix(1.4, (0, noise(0.06, 1000, 9000, 2) * 1.0), (0, tone(150, 30, 0.7, 1.2, 3) * 1.4), (0.02, noise(0.8, 160, 2400, 1.8) * 0.8), (0.24, noise(0.9, 1800, 7000, 1.8, 0.05) * 0.3), (0.24, bell(note(-7), 1.1) * 0.25))
    out["struck-cold"] = mix(0.55, (0, noise(0.04, 2500, 9500, 2) * 0.9), (0, tone(150, 38, 0.3, 1.3, 2.6) * 1.2), (0.03, noise(0.12, 3500, 9500, 2.4) * 0.45), (0.09, noise(0.1, 3000, 9000, 2.8) * 0.3), (0.02, bell(note(19), 0.4) * 0.2))
    out["glance"] = mix(0.16, (0, tone(420, 300, 0.05, 2.4, 1.2) * 0.6), (0, noise(0.09, 900, 2600, 2.6) * 0.5))
    # A bell that was heard in every house, a pencil on a desk, and a bell as big as a thumb.
    out["school-bell"] = mix(2.2, (0, noise(0.02, 1500, 7000, 2) * 0.35), *[(0, bell(hz, 2.1 - k * 0.3, 0.45) * loud) for k, (hz, loud) in enumerate(((466, 0.5), (932, 0.32), (1109, 0.24), (1398, 0.16), (2330, 0.1)))])
    out["count"] = mix(0.16, (0, tone(720, 610, 0.05, 2.6, 1.2) * 0.8), (0, noise(0.02, 1800, 6000, 3) * 0.7), (0.004, tone(210, 170, 0.09, 2.2, 1.2) * 0.5))
    out["jingle"] = mix(0.7, *[(at, bell(hz, 0.45, 0.35) * k) for at, hz, k in ((0, 2637, 0.4), (0.07, 3136, 0.34), (0.16, 2637, 0.26), (0.24, 3520, 0.2), (0.36, 2637, 0.12))])
    # The lamplighter's hook, on iron and off it again, and the air as it goes by.
    out["hook"] = mix(0.5, (0, noise(0.03, 1800, 8000, 3) * 0.6), *[(0.004, bell(hz, 0.4, 0.5) * k) for hz, k in ((1180, 0.34), (1770, 0.2), (2660, 0.12))], (0.03, tone(210, 150, 0.16, 1.6, 2) * 0.4))
    out["unhook"] = mix(0.3, (0, bell(1580, 0.2, 0.7) * 0.24), (0, noise(0.2, 500, 4200, 1.6, 0.03) * 0.5), (0, tone(300, 560, 0.14) * 0.3))
    out["swoop"] = mix(0.5, (0, noise(0.46, 260, 2100, 1.1, 0.2) * 0.8))
    # Boards, one after another, as a weight goes over them.
    out["boards"] = mix(0.75, *[(at, tone(hz, hz * 0.7, 0.1, 1.8, 2) * k) for at, hz, k in ((0, 190, 1.0), (0.07, 250, 0.7), (0.13, 170, 0.8), (0.2, 280, 0.5), (0.29, 210, 0.45), (0.4, 240, 0.25))], *[(at, noise(0.04, 700, 4200, 2.4) * k) for at, k in ((0, 0.6), (0.07, 0.4), (0.13, 0.45), (0.2, 0.3), (0.29, 0.25))])
    # Ice that has something in it that is coming out: it ticks, and cracks, and
    # sings, all of it faster and higher; and then it does come out.
    ticks = [2.5 * (1 - (1 - i / 34) ** 1.7) for i in range(34)]
    out["strains"] = mix(3.1, (0.3, tone(52, 118, 2.3, 0.15, 1.6, 1.6) * np.linspace(0.05, 0.8, int(2.3 * RATE))), (0.3, hiss(2.3, 1200, 6500) * np.linspace(0, 0.75, int(2.3 * RATE)) ** 2),
                         *[(0.1 + at, noise(0.07, 1500 + 60 * i, 9000, 3.0) * (0.3 + 0.02 * i)) for i, at in enumerate(ticks)], *[(0.3 + at, bell(note(8 + (i * 5) % 17), 0.3, 0.5) * 0.012 * i) for i, at in enumerate(ticks[::2])])
    out["lets-out"] = mix(3.6, (0, noise(0.09, 700, 9000, 2) * 1.0), (0, tone(120, 24, 1.3, 1.1, 2.4) * 1.5), (0, noise(1.9, 90, 2200, 2.0, 0.01) * 1.0), *[(0.02 + i * 0.045, noise(0.16, 2200, 9500, 2.6) * (0.55 - i * 0.03)) for i in range(14)],
                          *[(0.1 + i * 0.03, bell(note(s), 3.2 - i * 0.2, 0.3) * 0.3) for i, s in enumerate((-21, -9, -2, 3, 7, 10, 15))])
    # Loose earth, gone into, and come out of; and a leaf that has had news.
    out["dig"] = mix(0.5, (0, noise(0.3, 180, 1700, 1.4, 0.01) * 1.0), (0, tone(170, 62, 0.2, 1.4, 1.6) * 0.8), *[(at, noise(0.05, 900, 4200, 2.4) * k) for at, k in ((0.05, 0.4), (0.12, 0.3), (0.2, 0.25), (0.3, 0.15))])
    out["dug"] = mix(0.55, (0, noise(0.22, 260, 3000, 1.6, 0.01) * 1.0), (0, tone(90, 300, 0.16, 1.3, 1.4) * 0.7), *[(0.1 + i * 0.05, noise(0.05, 1400, 6000, 2.6) * (0.4 - i * 0.05)) for i in range(7)])
    out["unrolls"] = mix(0.7, (0, noise(0.4, 700, 5200, 1.3, 0.12) * 0.55), (0, tone(220, 520, 0.3, 1.4, 1.2) * 0.35), *[(0.06 + i * 0.06, bell(note(s), 0.4, 0.3) * 0.2) for i, s in enumerate((3, 8, 12, 15))])
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, wave_ in sounds().items():
        loud = np.clip(wave_ / np.abs(wave_).max() * 0.85, -1, 1)
        with wave.open(str(OUT / f"{name}.wav"), "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(RATE)
            file.writeframes((loud * 32767).astype("<i2").tobytes())
    print(f"{len(sounds())} sounds")


if __name__ == "__main__":
    main()
