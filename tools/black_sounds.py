#!/usr/bin/env python3
"""What those nobody remembers sound like. They are wet, they have joints, and they have a throat.

    python3 tools/black_sounds.py            # all of it
    python3 tools/black_sounds.py shriek     # just these

Each is put together from what would really make it: a throat is a buzz with a mouth round it
that changes shape; goo is a great many bubbles, each of them a note that goes up as it bursts;
a joint is a click with a bone to ring in; and wood lets go a fibre at a time, and then all at
once. Any of them may use these; what came out of the miller's dog has all of them.
"""

import sys

import numpy as np

from sounds import OUT, RATE, mix, span
from story_sounds import hall, level_off, save

FRAME = 1024


def by(t, *points):
    """A line through (when, what)."""
    return np.interp(t, *zip(*points))


def through(source, mouth):
    """SOURCE, with a mouth round it: `mouth(k, hz)` is how much of each pitch gets out, K of the way along."""
    hop, window = FRAME // 4, np.hanning(FRAME)
    hz = np.fft.rfftfreq(FRAME, 1 / RATE)
    padded = np.concatenate([np.zeros(FRAME), source, np.zeros(FRAME)])
    out = np.zeros(len(padded))
    for at in range(0, len(padded) - FRAME, hop):
        k = np.clip((at - FRAME / 2) / len(source), 0, 1)
        out[at : at + FRAME] += np.fft.irfft(np.fft.rfft(padded[at : at + FRAME] * window) * mouth(k, hz), FRAME) * window
    return out[FRAME : FRAME + len(source)] / 1.5


def vowels(*shapes):
    """A mouth that goes from one shape to the next: each is the pitches it rings at."""
    at = np.linspace(0, 1, len(shapes))

    def mouth(k, hz):
        out = 0.02 * np.ones(len(hz))
        for n in range(len(shapes[0])):
            middle = np.interp(k, at, [s[n] for s in shapes])
            out += 1.0 / (1 + ((hz - middle) / (60 + middle * 0.09)) ** 2) / (1 + n * 0.45)
        return out * (hz > 40)

    return mouth


def wavers(n, every, pick):
    """Something new every so many samples, and a line from each to the next."""
    at = np.arange(0, n + every, every)
    return np.interp(np.arange(n), at, pick(len(at)))


def buzz(hz, rng, rough=0.05, breath=0.3):
    """What a throat does before there is a mouth: never twice quite the same, and it breaks."""
    n = len(hz)
    wander = (wavers(n, 1500, rng.standard_normal) + 0.3 * wavers(n, 260, rng.standard_normal)) * rough
    phase = np.cumsum(hz * (1 + wander)) / RATE
    saw = 2 * (phase % 1) - 1
    # Every other time it does not quite close.
    saw *= 0.75 + 0.25 * np.sign(np.sin(np.pi * phase))
    return saw - np.roll(saw, 1) * 0.6 + rng.standard_normal(n) * breath


def bubbles(seconds, many, rng, low=180, high=1500, shape=None, long_=0.02):
    """Goo. SHAPE is how thick they come, along the way."""
    out = np.zeros(int(seconds * RATE))
    t = np.linspace(0, 1, 400)
    thick = np.ones(400) if shape is None else np.maximum(np.interp(t, *zip(*shape)), 1e-6)
    for at in rng.choice(t, many * 2, p=thick / thick.sum()) * seconds:
        hz = low * (high / low) ** rng.beta(1.6, 2.4)
        lasts = long_ * (400 / hz) ** 0.45 * rng.uniform(0.6, 1.6)
        b = span(lasts * 4)
        one = np.sin(2 * np.pi * hz * (b + b**2 / lasts * rng.uniform(0.02, 0.1))) * np.exp(-b / lasts) * np.minimum(1, b / 0.0015) * np.linspace(1, 0, len(b)) ** 0.5
        start = int(at * RATE)
        one = one[: len(out) - start] * rng.uniform(0.15, 1) ** 1.5 * (500 / hz) ** 0.35
        out[start : start + len(one)] += one
    return ends(out, 0.0005, 0.03)


def band(seconds, low, high, rng):
    """Noise between two pitches, and not much outside them."""
    n = int(seconds * RATE)
    hz = np.maximum(np.fft.rfftfreq(n, 1 / RATE), 1)
    out = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) / np.sqrt(1 + (low / hz) ** 6) / np.sqrt(1 + (hz / high) ** 6), n)
    return out / np.abs(out).max()


def rings(pitches, seconds, rng, dull=1.0):
    """Something hard, struck: a bone, a claw, a plank. PITCHES are (hz, how long, how loud)."""
    t = span(seconds)
    out = sum(a * np.sin(2 * np.pi * hz * rng.uniform(0.97, 1.03) * t + rng.uniform(0, 6)) * np.exp(-t / (die * dull)) for hz, die, a in pitches)
    return (out + band(seconds, 700, 9000, rng) * np.exp(-t / 0.0025) * 1.2) * np.minimum(1, t / 0.0004)


def joint(rng, size=1.0):
    """A knuckle; and with a bigger SIZE, a jaw."""
    return rings([(1900 / size, 0.006 * size, 1), (3100 / size, 0.004 * size, 0.7), (760 / size, 0.011 * size, 0.8), (5200 / size, 0.002, 0.5)], 0.09 * size**0.5, rng)


def plank(rng, size=1.0):
    return rings([(240 / size, 0.04, 1), (410 / size, 0.03, 0.8), (690 / size, 0.02, 0.6), (1260 / size, 0.01, 0.4)], 0.25, rng)


def weight(start, end, seconds, hard=1.0):
    """What is felt and not heard."""
    t = span(seconds)
    hz = end + (start - end) * np.exp(-t / (seconds * 0.16))
    return np.tanh(np.sin(2 * np.pi * np.cumsum(hz) / RATE) * 1.6 * hard) * np.exp(-t / (seconds * 0.28)) * np.minimum(1, t / 0.002) * np.linspace(1, 0, len(t)) ** 0.5


def creaks(seconds, slow, fast, rng, size=1.0):
    """Wood, or a sinew, that is pulled at: it sticks and slips, and oftener and oftener."""
    out, at = np.zeros(int(seconds * RATE)), 0.0
    while at < seconds - 0.05:
        k = at / seconds
        one = rings([(310 / size, 0.012, 1), (870 / size, 0.008, 0.8), (1900 / size, 0.004, 0.6)], 0.06, rng) * (0.3 + 0.7 * k)
        start = int(at * RATE)
        one = one[: len(out) - start]
        out[start : start + len(one)] += one
        at += 1 / (slow * (fast / slow) ** k) * rng.uniform(0.75, 1.3)
    return out


def scattered(seconds, many, rng, one, shape=None):
    """A great many of ONE, as thick as SHAPE says."""
    t = np.linspace(0, 1, 400)
    thick = np.ones(400) if shape is None else np.maximum(np.interp(t, *zip(*shape)), 1e-6)
    return mix(seconds, *[(at, one() * rng.uniform(0.3, 1)) for at in rng.choice(t, many, p=thick / thick.sum()) * (seconds - 0.1)])


def outdoors(dry, far=0.0):
    """A yard with a wall on the other side of it, and a hill behind that."""
    out = np.concatenate([ends(loudly(dry, 1.3), 0.0005, 0.05), np.zeros(int(0.35 * RATE))])
    for after, loud in ((0.071, 0.2), (0.118, 0.13), (0.19, 0.1), (0.29, 0.06)):
        n = int(after * RATE)
        late = np.concatenate([np.zeros(n), out[:-n]])
        out = out + np.convolve(late, np.ones(9) / 9, "same") * loud * (1 + far * 3)
    return hall(out, 2.4, 0.14 + 0.4 * far, 3600 - 2000 * far)


def muffled(dry, above):
    """From the other side of something."""
    hz = np.fft.rfftfreq(len(dry), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(dry) / (1 + (hz / above) ** 4), len(dry))


def loudly(x, how):
    return np.tanh(x / max(np.abs(x).max(), 1e-9) * how) / np.tanh(how)


def ends(x, attack=0.004, release=0.03):
    t = np.arange(len(x)) / RATE
    return x * np.minimum(1, t / attack) * np.clip((t[-1] - t) / release, 0, 1)


AH, OH, EE, UH = (760, 1250, 2700, 3900), (430, 820, 2500, 3500), (320, 2350, 3100, 4200), (560, 1050, 2300, 3300)


def sounds():
    out = {}

    def gag(i):
        # It tries to get it up. It is a big dog, and there is something in the way.
        rng = np.random.default_rng(40 + i)
        s = (0.55, 0.78)[i]
        t = span(s)
        hz = by(t, (0, 70), (s * 0.35, (150, 190)[i]), (s * 0.6, 110), (s, 48))
        flaps = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(by(t, (0, 16), (s, 38))) / RATE) + 0.2)
        throat = through(buzz(hz, rng, 0.12, 0.5), vowels(OH, UH, AH, OH)) * np.sin(np.pi * t / s) ** 0.6 * (0.35 + 0.65 * flaps)
        return outdoors(mix(s + 0.35, (0, loudly(throat, 2.2)), (s * 0.3, bubbles(0.55, 60, rng, 140, 1100) * 0.5), (s * 0.55, weight(110, 45, 0.25) * 0.5)))

    def jaw():
        # And then it goes further than a jaw does.
        rng = np.random.default_rng(50)
        pull = loudly(creaks(0.55, 14, 90, rng, 0.8), 2) * by(span(0.55), (0, 0.15), (0.55, 0.7))
        cracks = [(at, joint(rng, size) * loud) for at, size, loud in ((0.18, 1.2, 0.35), (0.33, 1.4, 0.5), (0.53, 2.6, 1.5), (0.57, 1.7, 1.0), (0.64, 2.0, 1.1), (0.78, 1.2, 0.5), (0.9, 1.1, 0.3))]
        return outdoors(mix(1.3, (0, pull), *cracks, (0.53, weight(150, 50, 0.3) * 0.9), (0.55, bubbles(0.6, 70, rng, 200, 1900) * 0.6)))

    def slithers():
        # As long as the dog is, and then some. It is wet all the way.
        rng = np.random.default_rng(51)
        t = span(1.0)
        skin = band(1.0, 500, 2600, rng) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(by(t, (0, 9), (0.7, 26), (1, 14))) / RATE)) * by(t, (0, 0), (0.25, 0.5), (0.7, 0.8), (1, 0))
        return outdoors(mix(1.2, (0, skin * 0.7), (0, bubbles(1.0, 190, rng, 160, 1700, [(0, 0.3), (0.6, 1), (1, 0.2)]) * 0.9), (0.1, scattered(0.9, 9, rng, lambda: joint(rng, 1.0)) * 0.6)))

    def hand(i):
        # One of them put down, with somebody's weight behind it.
        rng = np.random.default_rng(60 + i)
        slap = band(0.16, 180, 1500 + 400 * i, rng) * np.exp(-span(0.16) / 0.022)
        nails = [(0.012 + k * rng.uniform(0.008, 0.02), rings([(1500, 0.004, 1), (2700, 0.003, 0.8), (620, 0.008, 0.6)], 0.05, rng) * rng.uniform(0.2, 0.5)) for k in range(5)]
        return outdoors(mix(0.5, (0, slap * 1.3), (0, weight(130 - 12 * i, 42, 0.3) * 1.0), *nails, (0.02, bubbles(0.35, 28, rng, 220, 1600) * 0.45)))

    def squeezes():
        # A head, through where a head does not go; and then it is through.
        rng = np.random.default_rng(52)
        t = span(1.15)
        strain = through(buzz(by(t, (0, 52), (0.9, 96), (1.15, 60)), rng, 0.2, 0.9), vowels(OH, OH, UH)) * by(t, (0, 0), (0.3, 0.5), (1.0, 1), (1.15, 0))
        rub = loudly(creaks(1.1, 22, 130, rng, 1.6), 1.6) * by(span(1.1), (0, 0.1), (1.1, 0.5))
        pop = np.sin(2 * np.pi * np.cumsum(by(span(0.14), (0, 190), (0.05, 620), (0.14, 300))) / RATE) * np.exp(-span(0.14) / 0.035)
        return outdoors(mix(1.7, (0, loudly(strain, 1.8) * 0.7), (0, rub * 0.6), (0, bubbles(1.15, 150, rng, 130, 1000, [(0, 0.2), (1, 1)]) * 0.8), (1.12, pop * 1.3), (1.14, bubbles(0.5, 90, rng, 200, 2000, [(0, 1), (1, 0.1)])), (1.12, weight(140, 46, 0.3) * 0.8)))

    def strands():
        # What it still hung by.
        rng = np.random.default_rng(53)
        parts = []
        for at, hz in ((0.0, 210), (0.13, 260), (0.2, 180), (0.34, 320)):
            t = span(0.22)
            twang = np.sin(2 * np.pi * np.cumsum(hz * (1 + 1.6 * np.exp(-t / 0.03))) / RATE) * np.exp(-t / 0.05)
            parts += [(at, twang), (at, band(0.05, 900, 6000, rng) * np.exp(-span(0.05) / 0.008)), (at + 0.03, bubbles(0.25, 18, rng, 300, 2200) * 0.6)]
        return outdoors(mix(0.9, *parts))

    def splits():
        # It has no face. It opens one.
        rng = np.random.default_rng(54)
        rip = scattered(0.62, 70, rng, lambda: joint(rng, rng.uniform(0.7, 1.5)), [(0, 0.15), (0.3, 0.4), (1, 1)])
        skin = band(0.62, 900, 5200, rng) * by(span(0.62), (0, 0), (0.55, 0.6), (0.62, 0)) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 31 * span(0.62))))
        t = span(0.75)
        air = through(rng.standard_normal(len(t)), vowels(EE, AH)) * by(t, (0, 0), (0.7, 1), (0.75, 0))
        return outdoors(mix(0.95, (0, rip * 1.1), (0, skin * 0.5), (0.1, loudly(air, 1) * 0.5), (0.1, bubbles(0.6, 60, rng, 300, 2200) * 0.5)))

    def shriek(seconds, seed, falls=False, pitch=1.0):
        # Everybody it ever was, and none of them together. Under it there is something very large.
        rng = np.random.default_rng(seed)
        t = span(seconds)
        k = t / seconds
        voices = np.zeros(len(t))
        for base, off, loud, mouth in ((247, 0.0, 0.8, (UH, AH, AH, OH)), (415, 0.03, 1, (OH, AH, EE, AH)), (587, 0.015, 1, (EE, AH, AH, UH)), (932, 0.05, 0.6, (AH, EE, AH, OH))):
            rise = by(k, (0, 0.55), (0.07 + off, 1.3), (0.2, 1.12), (0.55, 1.2), (1, 0.62))
            shake = 1 + 0.035 * np.sin(2 * np.pi * rng.uniform(6, 11) * t + rng.uniform(0, 6)) * by(k, (0, 0), (0.4, 1), (1, 2))
            hz = base * pitch * rise * shake
            if falls:
                hz = hz * by(k, (0, 1), (0.25, 0.97), (1, 0.55))
            one = through(buzz(hz, rng, 0.022, 0.07), vowels(*mouth))
            # It breaks: now and then there is only the half of it.
            broken = wavers(len(t), RATE // 20, lambda many: rng.uniform(0.5, 1, many))
            voices += one / np.abs(one).max() * loud * broken
        under = through(buzz(by(k, (0, 38), (0.1, 62), (1, 34)), rng, 0.15, 0.6), vowels((180, 420, 900, 1600), (260, 640, 1200, 2100), (150, 380, 800, 1400)))
        edge = band(seconds, 2600, 9000, rng) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(by(t, (0, 90), (seconds, 48))) / RATE))
        whole = voices / 1.6 + under / np.abs(under).max() * 0.5 + edge * 0.16
        shape = by(k, (0, 0), (0.035, 1), (0.5, 0.95), (1, 0)) ** 1.15
        if falls:
            shape = shape * by(k, (0, 1), (0.3, 0.9), (1, 0.12))
        return outdoors(ends(loudly(whole, 1.7) * shape), 0.75 if falls else 0.12)

    def claws(i, above=None):
        # Three or four of its hands, on wood. No two times are alike.
        rng = np.random.default_rng(70 + i + (20 if above else 0))
        parts, at = [], 0.0
        for _ in range(3 + i % 2):
            size = rng.uniform(0.8, 1.35)
            parts.append((at, plank(rng, size) * rng.uniform(0.35, 0.7)))
            for k in range(rng.integers(2, 5)):
                parts.append((at + k * rng.uniform(0.006, 0.014), rings([(1300, 0.005, 1), (2400, 0.003, 0.9), (4100, 0.002, 0.5)], 0.04, rng) * rng.uniform(0.3, 0.9)))
            at += rng.uniform(0.028, 0.062)
        whole = mix(0.34, *parts, (0.01, weight(120, 55, 0.14) * 0.35))
        return ends(muffled(whole, above) if above else whole, 0.0005, 0.06)

    def pours():
        # It lets itself through between the boards.
        rng = np.random.default_rng(55)
        t = span(0.9)
        gulps = [(at, np.sin(2 * np.pi * np.cumsum(by(span(0.17), (0, lo), (0.17, lo * 2.6))) / RATE) * np.sin(np.pi * span(0.17) / 0.17) ** 0.7) for at, lo in ((0.05, 120), (0.21, 95), (0.36, 110), (0.5, 80))]
        sucks = band(0.9, 250, 1400, rng) * by(t, (0, 0), (0.15, 0.7), (0.6, 0.5), (0.9, 0))
        return outdoors(mix(1.1, *gulps, (0, sucks * 0.6), (0, bubbles(0.95, 200, rng, 130, 1300, [(0, 1), (0.6, 0.8), (1, 0.1)]) * 0.9), (0.1, loudly(creaks(0.6, 12, 40, rng, 1.4), 1.5) * 0.3)))

    def seethes():
        # There, where it is going black. It is exactly as long as there is to get away.
        rng = np.random.default_rng(56)
        t = span(0.62)
        swell = through(buzz(by(t, (0, 46), (0.62, 118)), rng, 0.15, 0.8), vowels(OH, UH)) * (t / 0.62) ** 1.3
        return ends(mix(0.66, (0, bubbles(0.62, 150, rng, 160, 1900, [(0, 0.15), (1, 1)])), (0, loudly(swell, 1.5) * 0.7), (0.0, loudly(creaks(0.6, 10, 75, rng, 1.2), 1.6) * by(span(0.6), (0, 0.15), (0.6, 0.6)))), 0.01, 0.02)

    def bursts():
        # Up through it, both of them.
        rng = np.random.default_rng(57)
        t = span(0.4)
        rush = through(rng.standard_normal(len(t)), vowels((400, 900, 1800, 2600), (900, 2000, 3800, 5600))) * by(t, (0, 0), (0.04, 1), (0.4, 0)) ** 1.5
        return outdoors(mix(0.9, (0, plank(rng, 1.3) * 1.3), (0.01, plank(rng, 0.8)), (0, weight(170, 48, 0.34, 1.4) * 1.1), (0, loudly(rush, 1.5) * 0.8), (0.03, bubbles(0.6, 110, rng, 200, 2100, [(0, 1), (1, 0.08)]) * 0.9), (0.1, scattered(0.5, 14, rng, lambda: joint(rng, 0.9)) * 0.5)))

    def looms():
        # All of them find somewhere to stand, and it goes up, and up.
        rng = np.random.default_rng(58)
        t = span(1.3)
        groan = through(buzz(by(t, (0, 30), (0.5, 44), (1.0, 66), (1.3, 58)), rng, 0.1, 0.4), vowels((150, 340, 800, 1500), (240, 620, 1300, 2200), UH)) * by(t, (0, 0), (0.25, 0.8), (1.0, 1), (1.3, 0))
        steps = [(0.3 + k * 0.055, hand(k % 3)[: int(0.4 * RATE)] * 0.75) for k in range(8)]
        return outdoors(mix(1.6, (0, loudly(groan, 2.4)), *steps, (0.4, scattered(0.7, 26, rng, lambda: joint(rng, 1.5)) * 0.9), (0, loudly(creaks(0.5, 12, 60, rng, 1.5), 1.5) * 0.5)))

    def slams():
        # Everything there is of it, at once.
        rng = np.random.default_rng(59)
        crunch = scattered(0.5, 34, rng, lambda: plank(rng, rng.uniform(0.6, 1.8)), [(0, 1), (0.2, 0.3), (1, 0.03)])
        return outdoors(mix(1.4, (0, weight(120, 30, 0.9, 1.8) * 1.6), (0, plank(rng, 2.0) * 1.6), (0, crunch), (0, band(0.3, 90, 1200, rng) * np.exp(-span(0.3) / 0.05) * 1.3), (0.04, bubbles(0.8, 120, rng, 140, 1500, [(0, 1), (1, 0.05)]) * 0.8)), 0.1)

    def breaks():
        # It held a hare. First it says so; then a fibre at a time; and then all five.
        rng = np.random.default_rng(61)
        tells = loudly(creaks(0.3, 30, 190, rng, 1.9), 2) * by(span(0.3), (0, 0.4), (0.3, 0.9))
        splinters = scattered(1.5, 90, rng, lambda: rings([(rng.uniform(500, 2600), 0.007, 1), (rng.uniform(1500, 5200), 0.004, 0.8)], 0.08, rng), [(0, 0.4), (0.12, 1), (0.4, 0.35), (1, 0.02)])
        booms = [(0.28 + at, plank(rng, size) * loud) for at, size, loud in ((0, 2.4, 2.0), (0.07, 1.6, 1.4), (0.15, 2.0, 1.6), (0.24, 1.3, 1.1), (0.41, 1.7, 0.9), (0.62, 1.2, 0.5), (0.9, 1.4, 0.35))]
        return outdoors(loudly(mix(2.2, (0, tells), (0.24, splinters * 1.2), *booms, (0.28, weight(140, 34, 0.8, 1.6) * 1.4), (0.3, band(0.7, 120, 2400, rng) * np.exp(-span(0.7) / 0.14) * 0.9)), 2.6), 0.15)

    def lands():
        # A good while after. It is a long way down, and the hills have it for longer.
        rng = np.random.default_rng(62)
        dry = mix(1.0, (0, weight(90, 28, 0.8, 1.4) * 1.5), (0, band(0.4, 60, 420, rng) * np.exp(-span(0.4) / 0.07)), (0.05, muffled(scattered(0.6, 16, rng, lambda: plank(rng, 2.2), [(0, 1), (1, 0.1)]), 500)))
        whole = np.concatenate([dry, np.zeros(int(2.2 * RATE))])
        for after, loud in ((0.34, 0.4), (0.71, 0.24), (1.2, 0.14)):
            n = int(after * RATE)
            whole[n:] += muffled(np.concatenate([dry, np.zeros(int(2.2 * RATE))]), 260)[:-n] * loud
        return ends(hall(whole, 4.5, 0.5, 700), 0.002, 0.8)

    def rattles():
        # At the back of the neck.
        rng = np.random.default_rng(63)
        t = span(0.85)
        ticks = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(by(t, (0, 17), (0.5, 34), (0.85, 21))) / RATE) - 0.3)
        air = through(rng.standard_normal(len(t)) + buzz(by(t, (0, 60), (0.85, 44)), rng, 0.2, 0) * 0.5, vowels(UH, AH, OH)) * (0.25 + 0.75 * ticks) * by(t, (0, 0), (0.2, 1), (0.6, 0.8), (0.85, 0))
        return ends(mix(0.9, (0, loudly(air, 1.4)), (0, scattered(0.8, 20, rng, lambda: joint(rng, 0.8)) * 0.35)))

    def beats():
        # Of whoever is being run after. It is heard from the inside.
        rng = np.random.default_rng(64)
        skin = lambda: band(0.09, 50, 300, rng) * np.exp(-span(0.09) / 0.02)  # noqa: E731
        return ends(mix(0.5, (0, weight(84, 40, 0.3, 1.2)), (0, skin() * 0.7), (0.16, weight(70, 36, 0.3) * 0.7), (0.16, skin() * 0.4)), 0.001, 0.05)

    for i in range(2):
        out[f"gag-{i}"] = lambda i=i: gag(i)
    for i in range(3):
        out[f"hand-{i}"] = lambda i=i: hand(i)
        out[f"under-{i}"] = lambda i=i: claws(i, 620)
    for i in range(4):
        out[f"claws-{i}"] = lambda i=i: claws(i)
    out["jaw"], out["slithers"], out["squeezes"], out["strands"], out["splits"] = jaw, slithers, squeezes, strands, splits
    out["shriek"] = lambda: shriek(2.1, 31)
    out["shriek-short"] = lambda: shriek(0.9, 37, pitch=1.12)
    out["falling"] = lambda: shriek(2.6, 43, falls=True, pitch=1.05)
    out["pours"], out["seethes"], out["bursts"], out["looms"], out["slams"] = pours, seethes, bursts, looms, slams
    out["gives-way"], out["lands"], out["rattles"], out["beats"] = breaks, lands, rattles, beats
    return out


def main():
    wanted = sys.argv[1:]
    for name, make in sounds().items():
        if not wanted or name in wanted:
            save(OUT / f"{name}.wav", level_off(make(), 0.85))


if __name__ == "__main__":
    main()
