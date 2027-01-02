#!/usr/bin/env python3
"""The others of those nobody remembers, and whoever they have got into: what is heard of each.

    python3 tools/forgotten_sounds.py           # all of it
    python3 tools/forgotten_sounds.py unfolds   # just these

Made of what `black_sounds.py` has, which is where to read how. What tells of something is as long
as there is to get away from it, and that is in the scripts: change the one and change the other.
"""

import sys

import numpy as np

from black_sounds import AH, EE, OH, UH, band, bubbles, buzz, by, creaks, ends, joint, loudly, muffled, plank, rings, scattered, through, vowels, weight
from sounds import OUT, RATE, mix, span
from story_sounds import hall, level_off, save

SMALL = (700, 1900, 3300, 4800)  # a mouth there is not much room in
DEEP = (190, 480, 1000, 1700)


def goo(*how, **more):
    """It is under all of it, and never over it."""
    out = bubbles(*how, **more)
    return out / max(np.abs(out).max(), 1e-9)


THIN = 22050  # There is nothing in these that is higher than that can say, and it is a third less to fetch.


def thinner(x):
    """The same, in fewer pieces."""
    n = int(len(x) * THIN / RATE)
    return np.fft.irfft(np.fft.rfft(x)[: n // 2 + 1], n) * n / len(x)


def near(dry, room=0.12):
    """Not out on a hill, as the great one is: wherever this is, it is close."""
    out = np.concatenate([ends(loudly(dry, 1.3), 0.0005, 0.03), np.zeros(int(0.12 * RATE))])
    return ends(hall(out, 0.9, room, 2600), 0.0005, 0.06)


def throat(t, hz, mouth, rng, rough=0.1, breath=0.3, wet=0.0):
    """Somebody's, and with WET there is goo in it: then it does not get out whole."""
    out = through(buzz(by(t, *hz), rng, rough, breath), vowels(*mouth))
    if wet:
        rate = np.cumsum(by(t, (0, 21), (t[-1], 33)) * (1 + 0.3 * np.interp(t, np.linspace(0, t[-1], 12), rng.standard_normal(12)))) / RATE
        out = out * (1 - wet + wet * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate) + 0.1)))
    return out / np.abs(out).max()


def crickle(rng):
    """Something burnt, and thin."""
    return rings([(rng.uniform(1800, 4200), 0.003, 1), (rng.uniform(4000, 8000), 0.002, 0.7)], 0.03, rng)


def slap(seconds, high, rng):
    return band(seconds, 160, high, rng) * np.exp(-span(seconds) / (seconds * 0.16))


def sounds():
    out = {}

    def add(name, seed, room=0.12):
        def so(make):
            out[name] = lambda: near(make(np.random.default_rng(seed)), room)
            return make

        return so

    # --- All of them ----------------------------------------------------------------------------

    for i in range(3):

        @add(f"stung-{i}", 200 + i)
        def stung(rng, i=i):
            # It is warm, and that hurts. Nobody has touched it for a long time.
            s = 0.22 + 0.04 * i
            t = span(s)
            gives = throat(t, ((0, (330, 270, 390)[i]), (0.05, (520, 430, 560)[i]), (s, 150)), (UH, EE, UH), rng, 0.12, 0.4, 0.3) * by(t, (0, 0), (0.015, 1), (s, 0))
            return mix(0.34, (0, gives * 0.7), (0, slap(0.14, 2400, rng) * 0.9), (0.01, goo(0.28, 34, rng, 260, 2200, [(0, 1), (1, 0.1)]) * 0.8), (0.03, joint(rng, 1.1) * 0.5))

    @add("drains", 210)
    def drains(rng):
        # There is somebody there again, and the rest of it has nothing to hold on to.
        t = span(0.8)
        sighs = through(rng.standard_normal(len(t)), vowels(AH, UH, OH)) * by(t, (0, 0), (0.08, 1), (0.8, 0))
        return mix(0.95, (0, sighs / np.abs(sighs).max() * 0.45), (0, goo(0.9, 130, rng, 150, 1500, [(0, 1), (0.4, 0.5), (1, 0.03)])), (0, slap(0.25, 900, rng) * 0.8))

    for i in range(2):

        @add(f"splats-{i}", 212 + i)
        def splats(rng, i=i):
            return mix(0.4, (0, slap(0.2, 1300 + 500 * i, rng) * 1.4), (0, weight(150 - 30 * i, 60, 0.16) * 0.7), (0.015, goo(0.34, 46, rng, 240, 2000, [(0, 1), (1, 0.05)])))

    @add("gathers", 214)
    def gathers(rng):
        # All of it goes in to the middle, and that is how long there is: 0.55 s.
        t = span(0.55)
        sucks = band(0.55, 200, 1100, rng) * (t / 0.55) ** 1.5
        swell = throat(t, ((0, 44), (0.55, 104)), (OH, UH), rng, 0.15, 0.7) * (t / 0.55) ** 1.4
        return mix(0.55, (0, goo(0.55, 120, rng, 170, 1800, [(0, 0.1), (1, 1)])), (0, sucks * 0.6), (0, swell * 0.55))

    @add("opens", 215, 0.18)
    def opens(rng):
        # Its back, from the neck down; and out of there comes whatever there is room for.
        tears = scattered(0.45, 60, rng, lambda: joint(rng, rng.uniform(0.9, 2.0)), [(0, 0.3), (0.5, 0.7), (1, 1)])
        skin = band(0.45, 700, 4200, rng) * by(span(0.45), (0, 0.1), (0.4, 0.8), (0.45, 0)) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 27 * span(0.45))))
        arms = [(0.42 + k * 0.05, slap(0.1, 1800, rng) * 0.6) for k in range(5)]
        return mix(1.15, (0, tears), (0, skin * 0.6), (0.4, joint(rng, 3.0) * 1.5), (0.4, weight(150, 46, 0.35, 1.3)), *arms, (0.4, goo(0.7, 130, rng, 170, 1900, [(0, 1), (1, 0.05)]) * 1.1))

    @add("lashes", 216)
    def lashes(rng):
        # As many arms as there are, and all of them at once.
        t = span(0.2)
        air = band(0.2, 500, 3000, rng) * np.sin(np.pi * t / 0.2) ** 2
        slaps = [(0.15 + k * rng.uniform(0.012, 0.03), slap(0.12, rng.uniform(1200, 2600), rng) * rng.uniform(0.6, 1.2)) for k in range(5)]
        return mix(0.48, (0, air * 0.8), *slaps, (0.15, weight(140, 52, 0.22)), (0.17, goo(0.28, 30, rng, 250, 1900) * 0.7), *[(k * 0.035, joint(rng, 0.9) * 0.6) for k in range(4)])

    # --- Each of them ---------------------------------------------------------------------------

    for i in range(2):

        @add(f"oozes-{i}", 220 + i)
        def oozes(rng, i=i):
            # Along the floor, and there is always some of it that comes after.
            t = span(0.5)
            drags = band(0.5, 260, 1500, rng) * np.sin(np.pi * t / 0.5) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * (9 + 4 * i) * t))
            return mix(0.56, (0, drags * 0.6), (0, goo(0.52, 70, rng, 200, 1300, [(0, 0.2), (0.5, 1), (1, 0.2)])))

    @add("spikes", 222)
    def spikes(rng):
        # And then it has bones, after all.
        up = [(k * 0.012, rings([(rng.uniform(900, 2600), 0.012, 1), (rng.uniform(2600, 5200), 0.006, 0.8)], 0.09, rng) * rng.uniform(0.5, 1)) for k in range(8)]
        return mix(0.45, *up, (0, slap(0.14, 3200, rng)), (0, weight(190, 70, 0.18) * 0.8), (0.06, goo(0.35, 40, rng, 260, 2200, [(0, 1), (1, 0.1)]) * 0.7))

    @add("cricks", 223)
    def cricks(rng):
        # Its head comes round, and goes on coming round. It is 0.5 s before it lets go.
        turns = [(at, joint(rng, size) * loud) for at, size, loud in ((0.0, 1.2, 0.5), (0.07, 1.0, 0.4), (0.15, 1.5, 0.7), (0.21, 1.1, 0.5), (0.3, 1.8, 0.9), (0.34, 1.3, 0.6), (0.44, 2.3, 1.3))]
        t = span(0.5)
        breath = through(rng.standard_normal(len(t)), vowels(UH, EE)) * (t / 0.5) ** 1.5
        return mix(0.56, *turns, (0, breath / np.abs(breath).max() * 0.35))

    @add("drops", 224)
    def drops(rng):
        # With all there is of it out in front.
        t = span(0.34)
        cry = throat(t, ((0, 260), (0.06, 430), (0.34, 250)), (EE, AH, UH), rng, 0.09, 0.5, 0.2) * by(t, (0, 0), (0.03, 1), (0.34, 0))
        return mix(0.4, (0, cry * 0.8), (0, scattered(0.3, 9, rng, lambda: joint(rng, 0.9)) * 0.7), (0, band(0.34, 400, 2200, rng) * (t / 0.34) * 0.5))

    @add("draws-in", 225, 0.3)
    def draws_in(rng):
        # What goes in, and nothing comes out. It has no mouth to do it with.
        t = span(0.68)
        air = through(rng.standard_normal(len(t)), vowels(OH, UH, AH)) * (t / 0.68) ** 1.8
        under = throat(t, ((0, 62), (0.68, 148)), (OH, AH), rng, 0.06, 0.2) * (t / 0.68) ** 2
        return mix(0.7, (0, air / np.abs(air).max()), (0, under * 0.6))

    @add("reaches", 226)
    def reaches(rng):
        # An arm, and then more of it, and then more of it than there is.
        t = span(0.24)
        return mix(0.44, *[(k * 0.05, joint(rng, 1.4 + 0.2 * k) * (0.5 + 0.15 * k)) for k in range(4)], (0, band(0.24, 350, 2000, rng) * np.sin(np.pi * t / 0.24) * 0.9), (0.2, slap(0.16, 1500, rng)), (0.2, weight(130, 56, 0.2) * 0.7))

    @add("gropes", 227)
    def gropes(rng):
        # Up through the floor, and they feel about. 0.42 s.
        return mix(0.46, (0, scattered(0.42, 26, rng, lambda: joint(rng, rng.uniform(0.6, 1.1)), [(0, 0.3), (1, 1)])), (0, goo(0.42, 50, rng, 200, 1400, [(0, 1), (1, 0.5)]) * 0.8), (0, scattered(0.42, 12, rng, lambda: crickle(rng)) * 0.5))

    @add("grips", 228)
    def grips(rng):
        holds = [(k * 0.022, slap(0.09, 1500, rng) * rng.uniform(0.6, 1)) for k in range(5)]
        return mix(0.55, *holds, (0, weight(120, 50, 0.2) * 0.9), (0.08, loudly(creaks(0.34, 30, 80, rng, 1.5), 1.6) * by(span(0.34), (0, 0.6), (0.34, 0.1))), (0.02, goo(0.3, 24, rng, 200, 1300) * 0.6))

    for i in range(2):

        @add(f"flutters-{i}", 230 + i)
        def flutters(rng, i=i):
            # Dry, these. It is what is left when something has burnt.
            s = 0.34
            t = span(s)
            beats = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(by(t, (0, 46 + 9 * i), (s, 24))) / RATE)
            return mix(s + 0.04, (0, band(s, 1500, 7500, rng) * beats**2 * by(t, (0, 0), (0.05, 1), (s, 0)) * 0.7), (0, scattered(s, 40, rng, lambda: crickle(rng))))

    @add("flocks", 232)
    def flocks(rng):
        # All at once, and through. There is somebody whispering in there, and it is not one.
        s = 0.62
        t = span(s)
        beats = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(by(t, (0, 40), (0.3, 72), (s, 40))) / RATE)
        rush = band(s, 600, 6500, rng) * beats * np.sin(np.pi * t / s) ** 1.4
        whispers = sum(through(rng.standard_normal(len(t)), vowels(*[(AH, EE, OH, UH)[k] for k in rng.integers(0, 4, 5)])) for _ in range(3)) * np.sin(np.pi * t / s)
        return mix(s + 0.04, (0, rush), (0, whispers / np.abs(whispers).max() * 0.7), (0, scattered(s, 70, rng, lambda: crickle(rng), [(0, 0.3), (0.5, 1), (1, 0.2)]) * 0.9))

    for i in range(2):

        @add(f"wallows-{i}", 234 + i)
        def wallows(rng, i=i):
            # A foot, or what it has for one, with all of that on top.
            t = span(0.15)
            suck = np.sin(2 * np.pi * np.cumsum(by(t, (0, 110 + 25 * i), (0.15, 300))) / RATE) * np.sin(np.pi * t / 0.15)
            return mix(0.38, (0, slap(0.18, 700, rng)), (0, weight(95, 44, 0.2) * 0.9), (0.12, suck * 0.35), (0.02, goo(0.3, 34, rng, 130, 900) * 0.8))

    @add("heaves", 236)
    def heaves(rng):
        # It has to come up. 0.6 s, and it does not want to.
        t = span(0.6)
        flaps = 0.45 + 0.55 * np.sign(np.sin(2 * np.pi * np.cumsum(by(t, (0, 13), (0.6, 34))) / RATE) + 0.2)
        gag = throat(t, ((0, 58), (0.3, 86), (0.6, 150)), (OH, OH, UH, AH), rng, 0.14, 0.6) * flaps * (0.25 + 0.75 * (t / 0.6))
        return mix(0.62, (0, loudly(gag, 2)), (0, goo(0.6, 90, rng, 130, 1100, [(0, 0.2), (1, 1)]) * 0.8))

    @add("spews", 237)
    def spews(rng):
        t = span(0.34)
        gush = through(rng.standard_normal(len(t)), vowels(DEEP, AH, UH)) * by(t, (0, 0), (0.02, 1), (0.34, 0))
        return mix(0.55, (0, loudly(gush, 1.6)), (0, throat(t, ((0, 170), (0.34, 70)), (AH, OH), rng, 0.2, 0.6, 0.6) * by(t, (0, 1), (0.34, 0)) * 0.7), (0, goo(0.5, 110, rng, 200, 2000, [(0, 1), (1, 0.1)])))

    @add("fills", 238)
    def fills(rng):
        # Now there is no more room in it. 0.95 s to be somewhere else.
        t = span(0.95)
        k = t / 0.95
        skin = loudly(creaks(0.95, 9, 120, rng, 1.1), 1.8) * (0.2 + 0.8 * k)
        hum = throat(t, ((0, 52), (0.95, 230)), (OH, UH, AH), rng, 0.06, 0.3) * k**1.5
        return mix(0.95, (0, skin * 0.7), (0, hum * 0.8), (0, goo(0.95, 170, rng, 180, 2200, [(0, 0.1), (1, 1)]) * 0.7))

    @add("pops", 239, 0.22)
    def pops(rng):
        # All of it.
        falls = [(rng.uniform(0.25, 0.95), slap(0.1, rng.uniform(900, 2200), rng) * rng.uniform(0.15, 0.5)) for _ in range(12)]
        return mix(1.2, (0, slap(0.3, 2600, rng) * 1.6), (0, weight(170, 38, 0.5, 1.6) * 1.4), (0, joint(rng, 2.6)), (0.02, goo(1.1, 210, rng, 150, 2100, [(0, 1), (0.3, 0.35), (1, 0.03)]) * 1.2), *falls)

    @add("unfolds", 240)
    def unfolds(rng):
        # One joint and then the next, and there are more than there should be. 0.5 s.
        opens_ = [(0.5 * (k / 9) ** 0.8, joint(rng, 1.0 + 0.16 * k) * (0.45 + 0.07 * k)) for k in range(10)]
        return mix(0.58, *opens_, (0, loudly(creaks(0.5, 20, 60, rng, 0.8), 1.5) * 0.35), (0.3, goo(0.24, 20, rng, 300, 1800) * 0.5))

    @add("slashes", 241)
    def slashes(rng):
        t = span(0.2)
        return mix(0.4, (0, band(0.2, 700, 4200, rng) * np.sin(np.pi * t / 0.2) ** 2), *[(0.15 + k * 0.012, rings([(1400, 0.005, 1), (2900, 0.003, 0.9)], 0.05, rng) * 0.8) for k in range(4)], (0.15, slap(0.14, 1500, rng) * 0.9), (0.15, weight(120, 50, 0.2) * 0.8))

    @add("turns-round", 242, 0.3)
    def turns_round(rng):
        # Somebody breathes in, the wrong way round, and it is whoever is there that breathes.
        t = span(0.7)
        small = throat(t, ((0, 180), (0.5, 300), (0.7, 340)), (SMALL, EE, SMALL), rng, 0.05, 1.2, 0.3) * (t / 0.7) ** 2.2
        return mix(0.75, (0, small * 0.7), (0, goo(0.7, 70, rng, 300, 2200, [(0, 0.1), (1, 1)]) * 0.7), (0, weight(80, 46, 0.6) * 0.5))

    @add("like-jump", 243)
    def like_jump(rng):
        # What the hare did, a little while ago, from in under something.
        t = span(0.2)
        hop = np.sin(2 * np.pi * np.cumsum(by(t, (0, 420), (0.2, 170))) / RATE) * np.sin(np.pi * t / 0.2) ** 1.5
        return mix(0.26, (0, hop * 0.5), (0, muffled(band(0.2, 300, 2600, rng) * np.sin(np.pi * t / 0.2), 1400)), (0.02, goo(0.2, 26, rng, 300, 1900) * 0.9), (0, joint(rng, 0.7) * 0.5))

    @add("like-lands", 244)
    def like_lands(rng):
        return mix(0.26, (0, muffled(slap(0.14, 1400, rng), 1500)), (0, weight(110, 60, 0.12) * 0.6), (0.01, goo(0.22, 26, rng, 260, 1700) * 0.9))

    @add("strides", 245, 0.25)
    def strides(rng):
        # A leg as high as a room, and it has not been moved for a while.
        groans = loudly(creaks(0.42, 16, 46, rng, 2.2), 2) * np.sin(np.pi * span(0.42) / 0.42) ** 0.6
        return mix(0.55, (0, groans), (0.02, joint(rng, 2.4)), (0.36, joint(rng, 2.8) * 0.8), (0, weight(70, 48, 0.4) * 0.4))

    @add("stamps", 246, 0.22)
    def stamps(rng):
        # It is thin as a stick, and everything there is of it stands on that.
        return mix(0.6, (0, weight(150, 34, 0.45, 1.5) * 1.3), (0, rings([(520, 0.02, 1), (1150, 0.012, 0.9), (2300, 0.006, 0.6)], 0.16, rng) * 1.1), (0, slap(0.2, 1500, rng)), (0.03, scattered(0.35, 12, rng, lambda: crickle(rng), [(0, 1), (1, 0.1)]) * 0.4))

    @add("topples", 247, 0.25)
    def topples(rng):
        # Both of the knees.
        snaps = [(at, joint(rng, size) * loud) for at, size, loud in ((0, 3.0, 1.3), (0.09, 2.2, 0.9), (0.2, 2.6, 1.1), (0.27, 1.6, 0.6))]
        t = span(0.45)
        cry = throat(t, ((0, 230), (0.45, 92)), (AH, UH, OH), rng, 0.1, 0.4, 0.3) * by(t, (0, 0), (0.06, 1), (0.45, 0.2))
        return mix(0.55, *snaps, (0, cry * 0.6), (0, band(0.45, 200, 1300, rng) * (t / 0.45) * 0.5))

    @add("stirs", 248)
    def stirs(rng):
        # A sheet, and there is no wind. 0.5 s.
        t = span(0.5)
        folds = band(0.5, 500, 4200, rng) * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * np.cumsum(by(t, (0, 5), (0.5, 17))) / RATE))) * (0.3 + 0.7 * t / 0.5)
        breath = through(rng.standard_normal(len(t)), vowels(OH, AH)) * (t / 0.5) ** 2
        return mix(0.5, (0, folds), (0, breath / np.abs(breath).max() * 0.6), (0.1, scattered(0.4, 6, rng, lambda: joint(rng, 1.0)) * 0.5))

    @add("smothers", 249)
    def smothers(rng):
        # From inside it. Somebody else is in here, with their mouth to one's ear.
        t = span(1.25)
        goes = by(t, (0, 0), (0.12, 1), (0.5, 0.15), (0.62, 0), (0.75, 0.9), (1.15, 0.1), (1.25, 0))
        breath = through(rng.standard_normal(len(t)), vowels(AH, UH, OH, EE, UH, OH)) * goes
        voice = throat(t, ((0, 120), (0.6, 90), (1.25, 104)), (OH, UH, OH), rng, 0.08, 0.5, 0.4) * goes
        return mix(1.3, (0, muffled(breath / np.abs(breath).max(), 1700)), (0, muffled(voice, 900) * 0.5), (0, goo(1.2, 50, rng, 250, 1100) * 0.4))

    @add("calls", 250, 0.4)
    def calls(rng):
        # Seven of them, and a mouth is all they have. They do not know any words. It is 1.3 s.
        t = span(1.3)
        k = t / 1.3
        all_ = np.zeros(len(t))
        for n, hz in enumerate((196, 208, 233, 294, 311, 392, 415)):
            late = rng.uniform(0, 0.16)
            one = throat(t, ((0, hz * 0.8), (0.3, hz), (0.9, hz * 1.03), (1.3, hz * 1.16)), (OH, UH, AH, AH) if n % 2 else (UH, OH, AH, EE), rng, 0.03, 0.18)
            all_ += one * by(k, (0, 0), (late, 0), (late + 0.25, 0.8), (0.93, 1), (1, 0)) * rng.uniform(0.6, 1)
        return mix(1.45, (0, loudly(all_, 1.2)), (0, goo(1.3, 60, rng, 200, 1200) * 0.3))

    # --- Whoever they have got into: what it always said, and somebody else saying it ------------

    def worn(name, seed, seconds, hz, mouth, shape, wet=0.55, under=0.5, rough=0.13, breath=0.5, room=0.15):
        @add(name, seed, room)
        def made(rng):
            t = span(seconds)
            its_own = throat(t, hz, mouth, rng, rough, breath, wet)
            # And it has somebody in there with it, who is a little late.
            theirs = throat(t, [(at, pitch * 0.53) for at, pitch in hz], [tuple(f * 0.72 for f in m) for m in mouth], rng, rough * 1.5, breath, 0.2)
            late = np.concatenate([np.zeros(int(0.03 * RATE)), theirs])[: len(t)]
            loud = by(t, *shape)
            return mix(seconds + 0.05, (0, loudly(its_own + late * under, 1.8) * loud), (0, goo(seconds, int(70 * seconds) + 10, rng, 160, 1300) * 0.5))

    worn("worn-growl", 260, 0.95, ((0, 62), (0.5, 84), (0.95, 70)), (DEEP, UH, DEEP), ((0, 0), (0.12, 0.8), (0.7, 1), (0.95, 0)))
    worn("worn-bark", 261, 0.3, ((0, 150), (0.05, 250), (0.3, 110)), (UH, AH, OH), ((0, 0), (0.015, 1), (0.14, 0.7), (0.3, 0)), 0.4)
    worn("worn-hurts", 262, 0.45, ((0, 420), (0.1, 620), (0.45, 330)), (EE, UH, EE), ((0, 0), (0.03, 1), (0.45, 0)), 0.25, 0.3, 0.06, 0.25)
    worn("worn-bellow", 263, 0.95, ((0, 130), (0.2, 215), (0.7, 185), (0.95, 100)), (OH, AH, AH, OH), ((0, 0), (0.08, 1), (0.7, 0.9), (0.95, 0)), 0.5, 0.7)
    worn("worn-roar", 264, 1.3, ((0, 58), (0.2, 104), (0.9, 88), (1.3, 50)), (OH, AH, AH, DEEP), ((0, 0), (0.1, 1), (0.9, 0.95), (1.3, 0)), 0.5, 0.8, 0.16, 0.8, 0.25)
    worn("worn-breath", 265, 0.55, ((0, 48), (0.55, 92)), (DEEP, OH, UH), ((0, 0), (0.5, 1), (0.55, 0)), 0.7, 0.5, 0.2, 1.6)
    worn("worn-hiss", 266, 0.45, ((0, 190), (0.45, 260)), (EE, SMALL, EE), ((0, 0), (0.06, 0.9), (0.38, 1), (0.45, 0)), 0.3, 0.25, 0.1, 3.0)
    worn("worn-yap", 267, 0.24, ((0, 300), (0.04, 560), (0.24, 260)), (UH, EE, UH), ((0, 0), (0.01, 1), (0.24, 0)), 0.35, 0.4)
    worn("worn-caw", 268, 0.4, ((0, 380), (0.08, 440), (0.4, 290)), (AH, SMALL, AH), ((0, 0), (0.03, 1), (0.25, 0.8), (0.4, 0)), 0.6, 0.6, 0.15, 0.8)
    return out


def main():
    wanted = sys.argv[1:]
    for name, make in sounds().items():
        if not wanted or name in wanted:
            save(OUT / f"{name}.wav", level_off(thinner(make()), 0.85), THIN)


if __name__ == "__main__":
    main()
