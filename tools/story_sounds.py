#!/usr/bin/env python3
"""Makes the world's sounds, and its music, from nothing but arithmetic.

    python3 tools/story_sounds.py            # all of it; needs ffmpeg for the music
    python3 tools/story_sounds.py bell-0     # just these

The music is one lullaby. The house has it whole, slowly, on a felted piano;
the road has pieces of it; the wood has only its notes, on bells; the village
has the tune with the bass gone; and the hall, once it is lit, has all of it
back. In the north there is its bass, walking, and in the caves what is left of
it between the drips; the undercroft hums it; and where it is green it is two
steps up, and in the major. In the mill's yard its bass runs, and in the works it is
hammered. One of them is only the wind.
"""

import subprocess
import sys
import tempfile
import wave

import numpy as np

from sounds import OUT, RATE, fade, hiss, mix, noise, note, span, tone

RNG = np.random.default_rng(12)


def scale(step):
    """D minor, counted from the D above middle C."""
    octave, degree = divmod(step, 7)
    return 293.66 * 2 ** (octave + [0, 2, 3, 5, 7, 8, 10][degree] / 12)


def felt(hz, seconds, loud=1.0):
    """A piano with the soft pedal down, in another room."""
    t = span(seconds)
    out = np.zeros(len(t))
    for k, a in enumerate((1.0, 0.42, 0.16, 0.09, 0.03), 1):
        stretch = k * (1 + 0.0004 * k * k)
        for detune in (0.9993, 1.0006):
            out += a * np.sin(2 * np.pi * hz * stretch * detune * t) * np.exp(-t * (0.7 + 0.5 * k) * (hz / 300) ** 0.4)
    knock = hiss(0.05, 150, 900) * np.linspace(1, 0, int(0.05 * RATE)) ** 2 * 0.25
    out[: len(knock)] += knock
    return out * np.minimum(1, t / 0.006) * np.minimum(1, (seconds - t) / 0.08) * 0.4 * loud


def bowed(hz, seconds, loud=1.0):
    """Something held, low, that comes and goes."""
    t = span(seconds)
    wander = 1 + 0.002 * np.sin(2 * np.pi * 0.23 * t + hz)
    phase = 2 * np.pi * np.cumsum(hz * wander) / RATE
    out = sum(np.sin(phase * k) / k**1.7 for k in range(1, 6)) + 0.6 * np.sin(phase * 1.004)
    return out * np.sin(np.pi * t / seconds) ** 1.3 * 0.16 * loud


def struck(hz, seconds, loud=1.0, dark=1.0):
    """A bell: its hum, its strike and the overtones that are not in tune."""
    t = span(seconds)
    out = np.zeros(len(t))
    for ratio, a, die in ((0.5, 0.5, 0.5), (1.0, 1.0, 0.8), (1.19, 0.4, 1.1), (1.5, 0.3, 1.3), (2.0, 0.6, 1.6), (2.52, 0.22, 2.6), (3.01, 0.2, 3.4), (4.1, 0.12, 5.0)):
        out += a * np.sin(2 * np.pi * hz * ratio * t + ratio) * np.exp(-t * die * 4.2 / seconds * dark) * np.minimum(1, t / 0.002)
    return out * np.minimum(1, (seconds - t) / 0.2) * 0.3 * loud


def hall(dry, seconds=3.6, wet=0.45, dull=3200):
    """The room it is played in, which is large and has nobody in it."""
    n = int(seconds * RATE)
    tail = np.random.default_rng(5).standard_normal(n) * np.exp(-np.arange(n) / RATE * 6.9 / seconds)
    size = 1 << int(np.ceil(np.log2(len(dry) + n)))
    hz = np.fft.rfftfreq(size, 1 / RATE)
    out = np.fft.irfft(np.fft.rfft(dry, size) * np.fft.rfft(tail, size) / (1 + (hz / dull) ** 2) * (hz > 90), size)
    out *= np.abs(dry).max() / max(np.abs(out).max(), 1e-9)
    return dry * (1 - wet) + out[: len(dry)] * wet


def round_again(piece, tail):
    """Folds the last `tail` seconds back over the start, so that it loops without a seam."""
    n = int(tail * RATE)
    out = piece[:-n].copy()
    out[:n] += piece[-n:]
    return out


def wind(seconds, loud=1.0, high=900):
    """Wind, that rises and falls and never quite whistles. It meets itself."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    turn = 2 * np.pi * t / seconds
    low, mid, thin = (circle_noise(n, a, b) for a, b in ((90, 300), (250, high), (900, 1500)))
    swell = 0.5 + 0.28 * np.sin(turn * 3 + 1) + 0.22 * np.sin(turn * 7 + 2)
    gust = np.clip(0.4 * np.sin(turn * 2) + 0.4 * np.sin(turn * 5 + 4) + 0.1, 0, 1)
    return (low * 0.55 + mid * swell * 0.4 + thin * gust**2 * 0.18) * 0.32 * loud


def circle_noise(n, low, high):
    """Noise that ends where it began."""
    hz = np.fft.rfftfreq(n, 1 / RATE)
    shape = np.exp(-((np.log(np.maximum(hz, 1)) - np.log((low * high) ** 0.5)) / np.log(high / low) * 1.8) ** 2)
    out = np.fft.irfft(np.fft.rfft(RNG.standard_normal(n)) * shape, n)
    return out / np.abs(out).max()


# The lullaby: (beat, step, how long), three beats to a bar, sixteen bars.
TUNE = [(0, 4, 2), (2, 2, 1), (3, 4, 2), (5, 2, 1), (6, 3, 2), (8, 1, 1), (9, 0, 3),
        (12, 4, 2), (14, 5, 1), (15, 7, 2), (17, 5, 1), (18, 4, 6),
        (24, 4, 2), (26, 2, 1), (27, 4, 2), (29, 2, 1), (30, 3, 2), (32, 1, 1), (33, 0, 2), (35, -1, 1),
        (36, -2, 2), (38, 0, 1), (39, 1, 2), (41, -1, 1), (42, 0, 6)]
BASS = [0, 0, 3, 0, 0, 5, 2, 4, 0, 0, 3, 0, -2, 4, 0, 0]


def lullaby(beat, tune=1.0, bass=1.0, high=0, only=None, held=0.0, seconds_over=6.0):
    """The tune once through."""
    whole = 48 * beat + seconds_over
    parts = []
    for i, (at, step, long_) in enumerate(TUNE):
        if tune and (only is None or i in only):
            late = RNG.normal(0, 0.012)
            parts.append((max(0, at * beat + late), felt(scale(step + high), long_ * beat + 2.6, tune * RNG.uniform(0.82, 1.0))))
    for bar, root in enumerate(BASS):
        at = bar * 3 * beat
        if bass:
            parts.append((at, felt(scale(root - 14), 3 * beat + 1.6, bass * 0.8)))
            parts.append((at + beat, felt(scale(root - 7 + 2), 2 * beat + 1.2, bass * 0.34)))
            parts.append((at + 2 * beat, felt(scale(root - 7 + 4), beat + 1.4, bass * 0.34)))
        if held and bar % 2 == 0:
            parts.append((at, bowed(scale(root - 14), 6 * beat + 2.5, held)))
            parts.append((at, bowed(scale(root - 14 + 4), 6 * beat + 2.5, held * 0.6)))
    return mix(whole, *parts)


def music():
    def house():
        beat = 0.98
        once = lullaby(beat, 0.95, 0.75)
        return round_again(hall(once, 3.8, 0.5), 6.0) + wind(48 * beat, 0.30, 600)

    def road():
        # A phrase, and a long way to the next one.
        long_ = 84.0
        parts = []
        for at, notes in ((2, [(0, 4), (1.7, 2), (2.6, 4)]), (17, [(0, 3), (1.7, 1), (2.7, 0)]), (33, [(0, 7), (1.9, 5), (3.0, 4)]), (50, [(0, 4), (0.9, 5), (1.8, 7), (3.4, 8)]), (66, [(0, 0), (1.8, -1), (2.9, -2), (4.6, 0)])):
            parts += [(at + d, felt(scale(s), 5.5, 0.8)) for d, s in notes]
            parts.append((at, felt(scale(notes[-1][1] - 14), 6, 0.6)))
        for i, root in enumerate((0, -2, 3, 2, -4, 0)):
            parts.append((i * 14.0, bowed(scale(root - 14), 17, 1.1)))
            parts.append((i * 14.0 + 2, bowed(scale(root - 10), 15, 0.55)))
        return round_again(hall(mix(long_ + 6, *parts), 4.6, 0.55), 6.0) + wind(long_, 0.62)

    def wood():
        long_ = 72.0
        parts = []
        steps = [0, 4, 7, 2, 4, 9, 7, 3, 0, 5, 4, 11, 7, 2]
        at = 1.0
        for i, step in enumerate(steps):
            parts.append((at, struck(scale(step), 6.0, 0.30 + 0.1 * (i % 3 == 0))))
            if i % 4 == 2:
                parts.append((at + 0.42, struck(scale(step + 2), 5.0, 0.16)))
            at += (3.6, 5.8, 4.4, 6.6, 4.0)[i % 5]
        for i, root in enumerate((0, 1, -2, 0)):
            parts.append((i * 18.0, bowed(scale(root - 21), 21, 1.5)))
            parts.append((i * 18.0 + 5, bowed(scale(root - 13), 14, 0.35)))
        return round_again(hall(mix(long_ + 7, *parts), 5.6, 0.62, 4200), 7.0) + wind(long_, 0.34, 500)

    def wick():
        beat = 1.22
        # The tune alone, and here and there a note that nobody plays.
        once = lullaby(beat, 0.8, 0.0, only=[0, 1, 2, 4, 6, 7, 9, 11, 12, 14, 16, 18, 20, 22, 24], held=0.75, seconds_over=7.0)
        return round_again(hall(once, 5.0, 0.62), 7.0) + wind(48 * beat, 0.45)

    def warm():
        beat = 0.9
        low = lullaby(beat, 0.95, 0.85, held=0.8, seconds_over=7.0)
        above = lullaby(beat, 0.24, 0.0, high=7, seconds_over=7.0)
        chime = mix(48 * beat + 7, *[(at * beat, struck(scale(step + 7), 4.0, 0.11)) for at, step, _ in TUNE if at % 6 == 0])
        return round_again(hall(low + above + chime, 3.6, 0.46, 4200), 7.0) + circle_noise(int(48 * beat * RATE), 70, 420) * 0.035

    def windy():
        return wind(40.0, 1.5, 1100)

    def north():
        # The bass of it, walking, and the tune now and then, from further off each time.
        beat = 0.92
        low = lullaby(beat, 0.0, 0.95, held=0.55, seconds_over=7.0)
        tune = lullaby(beat, 0.6, 0.0, high=7, only=[0, 1, 2, 3, 4, 5, 6, 13, 14, 15, 16], seconds_over=7.0)
        return round_again(hall(low, 3.6, 0.42) + hall(tune, 5.6, 0.72), 7.0) + wind(48 * beat, 0.42)

    def caves():
        long_ = 66.0
        parts = []
        for i in range(34):  # what drips, and what it falls into
            at = i * 1.93 + (i * 7 % 5) * 0.31
            step = (7, 11, 9, 14, 8, 12, 7, 16)[i * 3 % 8]
            parts += [(at, struck(scale(step), 1.6, 0.13)), (at + 0.36, struck(scale(step), 1.3, 0.06)), (at + 0.72, struck(scale(step), 1.1, 0.03))]
        for at, notes in ((4, [(0, 4), (2.6, 2), (4.2, 4)]), (22, [(0, 3), (2.6, 1), (4.2, 0)]), (41, [(0, -2), (2.4, 0), (4.4, 1), (6.2, 0)])):
            parts += [(at + d, felt(scale(s), 6.0, 0.75)) for d, s in notes]
        for i, root in enumerate((0, 3, -2, 1)):
            parts += [(i * 16.5, bowed(scale(root - 21), 19.5, 1.5)), (i * 16.5 + 3, bowed(scale(root - 12), 14, 0.4))]
        return round_again(hall(mix(long_ + 7, *parts), 5.8, 0.6, 3600), 7.0)

    def works():
        # Something still goes round down there, very slowly.
        beat = 0.86
        long_ = 48 * beat
        thud = lambda: noise(0.55, 45, 160, 5, 0.01) * 0.9  # noqa: E731
        clank = lambda: struck(scale(-3), 1.0, 0.10, 0.7)  # noqa: E731
        turning = [(bar * 3 * beat + k * beat * 0.5, thud() * (1.0 if k == 0 else 0.45)) for bar in range(16) for k in (0, 1)]
        turning += [((bar * 3 + 2) * beat, clank()) for bar in range(1, 16, 2)]
        tune = lullaby(beat, 0.8, 0.0, high=-7, only=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 18, 19, 20, 21, 22, 23, 24], held=1.0, seconds_over=7.0)
        return round_again(hall(mix(long_ + 7, *turning) * 0.55 + tune, 3.4, 0.42, 3000), 7.0)

    def peak():
        beat = 0.68
        low = lullaby(beat, 0.95, 0.95, held=1.1, seconds_over=7.0)
        above = lullaby(beat, 0.4, 0.0, high=7, only=list(range(9, 25)), seconds_over=7.0)
        tolling = mix(48 * beat + 7, *[(bar * 3 * beat, struck(scale(-14), 5.0, 0.22, 0.8)) for bar in range(0, 16, 4)])
        return round_again(hall(low + above + tolling, 4.2, 0.5), 7.0) + wind(48 * beat, 0.8, 1000)

    def under():
        # Hummed, all together, and not loud enough to be heard outside.
        beat = 1.3
        voices = []
        for at, step, long_ in TUNE:
            for shift, loud in ((-7, 1.5), (-5, 0.5), (-14, 0.9)):
                voices.append((at * beat, bowed(scale(step + shift), long_ * beat + 1.1, loud)))
        return round_again(hall(mix(48 * beat + 7, *voices), 3.0, 0.4, 1800), 7.0)

    def green():
        # The same tune two steps up, where it turns out to be in the major.
        beat = 0.84
        def up(level, high, only=None):
            return mix(48 * beat + 7, *[(at * beat, felt(scale(step + 2 + high), long_ * beat + 2.6, level)) for i, (at, step, long_) in enumerate(TUNE) if only is None or i in only])
        roots = [2, 2, 5, 2, 2, 7, 4, 6, 2, 2, 5, 2, 0, 6, 2, 2]
        low = [(bar * 3 * beat + k * beat, felt(scale(root - 14 + (0, 7, 11)[k]), 3 * beat, (0.7, 0.3, 0.3)[k])) for bar, root in enumerate(roots) for k in range(3)]
        low += [(bar * 3 * beat, bowed(scale(roots[bar] - 7), 6 * beat + 2, 0.55)) for bar in range(0, 16, 2)]
        birds = [(at, struck(scale(s), 1.4, 0.06)) for at, s in ((5, 18), (5.3, 20), (13, 21), (13.2, 18), (22, 20), (22.3, 23), (22.5, 20), (31, 18), (31.4, 21), (37, 23))]
        return round_again(hall(up(0.95, 0) + up(0.25, 7) + mix(48 * beat + 7, *low, *birds), 3.6, 0.44, 5000), 7.0)

    def lake():
        beat = 1.14
        tune = lullaby(beat, 0.7, 0.0, high=7, held=0.9, seconds_over=8.0)
        lights = mix(48 * beat + 8, *[((at + 1) * beat, struck(scale(step + 14), 5.0, 0.07)) for at, step, _ in TUNE[::2]])
        return round_again(hall(tune + lights, 6.4, 0.66, 4000), 8.0)

    def yard():
        # The bass of it again, and it is running.
        beat = 0.36
        thump = noise(0.3, 50, 190, 4, 0.004)
        tick = noise(0.09, 900, 3600, 3, 0.002)
        parts = []
        for turn in range(4):
            for bar, root in enumerate(BASS):
                at = ((turn * 16 + bar) * 3) * beat
                for k, (step, loud) in enumerate(((-14, 1.0), (-7, 0.5), (-10, 0.62), (-7, 0.5), (-14, 0.8), (-7, 0.5))):
                    parts.append((at + k * beat / 2, felt(scale(root + step), 0.75, loud * 0.8)))
                parts += [(at, thump * 0.85), (at + 1.5 * beat, thump * 0.5)]
                if turn:
                    parts += [(at + 2 * beat, tick * 0.22), (at + 2.5 * beat, tick * 0.13)]
                if turn % 2 and bar % 2 == 0:
                    parts.append((at, bowed(scale(root - 7), 6 * beat + 1.2, 1.1)))
        # The tune over it at half the pace, so it takes two times through.
        for at, step, long_ in TUNE:
            parts.append(((96 + at * 2) * beat, struck(scale(step + 7), 2.4, 0.34)))
            parts.append(((96 + at * 2) * beat, felt(scale(step), long_ * beat * 2 + 0.6, 0.7)))
        return round_again(hall(mix(192 * beat + 4, *parts), 2.2, 0.3, 4200), 4.0) + wind(192 * beat, 0.3)

    def tied():
        # The same thing, walking up and down.
        beat = 0.5
        thump = noise(0.3, 50, 190, 4, 0.004)
        parts = []
        for turn in range(2):
            for bar, root in enumerate(BASS):
                at = (turn * 48 + bar * 3) * beat
                for k, (step, loud) in enumerate(((-14, 1.0), (-10, 0.4), (-7, 0.55))):
                    parts.append((at + k * beat, felt(scale(root + step), 1.1, loud * 0.8)))
                parts.append((at, thump * 0.8))
                if bar % 2:
                    parts.append((at + 2.5 * beat, struck(scale(7), 0.5, 0.12)))
                if turn and bar % 4 == 0:
                    parts.append((at, bowed(scale(root - 14), 12 * beat + 1.2, 1.2)))
        return round_again(hall(mix(96 * beat + 4, *parts), 2.6, 0.34, 3400), 4.0) + wind(96 * beat, 0.5)

    def whiteout():
        # Nothing of it left but the tune, a long way off, and what runs under it.
        beat = 0.36
        thump = noise(0.3, 45, 150, 4, 0.004)
        parts = []
        for bar in range(64):
            at = bar * 3 * beat
            parts += [(at, thump * 0.9), (at + 0.6 * beat, thump * 0.55)]
            if bar % 4 == 0:
                parts.append((at, bowed(scale(BASS[bar // 4 % 16] - 14), 12 * beat + 1.4, 1.5)))
        for at, step, long_ in TUNE:
            parts.append((at * 4 * beat, struck(scale(step + 7), 3.4, 0.4)))
        return round_again(hall(mix(192 * beat + 4, *parts), 4.4, 0.5, 3000), 4.0) + wind(192 * beat, 1.7, 1300)

    def torn():
        # Nobody's tune. Something with too many feet is running, and it is not going to stop.
        beat = 60 / 184
        low = noise(0.34, 38, 130, 4.2, 0.003) + mix(0.34, (0, tone(95, 38, 0.3, 2.2) * 0.9))
        knock = noise(0.12, 300, 1500, 3.2, 0.002)
        tick = noise(0.05, 2200, 7000, 3, 0.001)

        def strings(hz, seconds, loud, bite=1.0):
            # Bowed short, close to the bridge, by people who are in a hurry.
            t = span(seconds)
            out = np.zeros(len(t))
            for detune in (0.994, 1.0, 1.007):
                phase = 2 * np.pi * hz * detune * t
                out += sum(np.sin(phase * k + k) / k ** (1.25 / bite) for k in range(1, 11))
            return out * np.minimum(1, t / 0.008) * np.clip((seconds - t) / 0.05, 0, 1) * np.exp(-t * 3.2) * 0.07 * loud

        def shriek(hz, to, seconds, loud):
            # A great many of them, each on a note of its own, and all going the same way.
            t = span(seconds)
            rng = np.random.default_rng(int(hz))
            out = np.zeros(len(t))
            for _ in range(11):
                at = hz * rng.uniform(0.94, 1.07)
                way = at * (to / hz) ** ((t / seconds) ** 1.4) * (1 + 0.012 * np.sin(2 * np.pi * rng.uniform(5.5, 8) * t + rng.uniform(0, 6)))
                phase = 2 * np.pi * np.cumsum(way) / RATE
                out += np.sin(phase) + 0.5 * np.sin(2 * phase) + 0.33 * np.sin(3 * phase)
            return out * (t / seconds) ** 1.6 * np.clip((seconds - t) / 0.06, 0, 1) * 0.035 * loud

        d = 73.42
        half = lambda n: d * 2 ** (n / 12)  # noqa: E731
        # Eight to the bar, leaning on the wrong ones: three, three and two.
        figure = (0, 0, 1, 0, 0, 6, 0, 1)
        bars = 48
        parts = []
        for bar in range(bars):
            at = bar * 4 * beat
            part = bar // 8
            up = (0, 0, 1, 0, 3, 1)[part]
            for k, step in enumerate(figure):
                accent = k in (0, 3, 6)
                when = at + k * beat / 2
                if part or accent or bar > 3:
                    parts.append((when, strings(half(step + up), 0.2, 1.5 if accent else 0.85)))
                    parts.append((when, strings(half(step + up + 12), 0.14, 0.8 if accent else 0.4, 1.15)))
                if accent:
                    parts.append((when, low * (1.0 if k == 0 else 0.72)))
                if part:
                    parts.append((when, tick * (0.34 if accent else 0.17)))
                    parts.append((when + beat / 4, tick * 0.1))
            if part in (1, 3, 5) and bar % 2:  # they come down on it all together
                for k in (3, 6):
                    parts += [(at + k * beat / 2, strings(half(n + up), 0.3, 1.25, 1.2)) for n in (12, 13, 18, 19)]
                    parts.append((at + k * beat / 2, knock * 0.8))
            if part >= 2 and bar % 4 == 2:
                parts.append((at, shriek(half(36 + up), half(43 + up), 8 * beat, 1.25 if part > 3 else 0.9)))
            if part in (2, 4, 5):  # and what is behind it, going down by the least there is
                down = (24, 23, 22, 21, 20, 19, 18, 17)[bar % 8]
                parts += [(at, bowed(half(down), 4 * beat + 0.3, 3.0)), (at, bowed(half(down + 6), 4 * beat + 0.3, 1.9))]
            if bar % 8 == 7:  # one breath, and round again
                parts += [(at + (4 + i) * beat / 2, low * (0.7 + i * 0.12)) for i in range(4)]
                parts.append((at + 2 * beat, noise(2 * beat, 400, 5200, 0.2, 0.9 * 2 * beat) * 0.5))
        whole = bars * 4 * beat
        return np.tanh(round_again(hall(mix(whole + 3, *parts), 1.7, 0.24, 4600), 3.0) * 1.15) + wind(whole, 0.35, 1300)

    def covers(beat=0.3, drum=0.8):
        # Somebody turning a music box too fast, in a room full of people asleep.
        sigh = noise(0.7, 200, 1500, 1.2, 0.3)
        thump = noise(0.3, 45, 150, 4, 0.006)
        parts = []
        for turn in range(4):
            for bar, root in enumerate(BASS):
                at = (turn * 48 + bar * 3) * beat
                parts += [(at, felt(scale(root - 14), 1.1, 1.0)), (at + beat, felt(scale(root - 5), 0.7, 0.42)), (at + 2 * beat, felt(scale(root - 3), 0.7, 0.42)), (at, thump * drum)]
                if turn and bar % 2:
                    parts.append((at + beat * 0.5, sigh * 0.12))
                if turn > 1 and bar % 4 == 0:
                    parts.append((at, bowed(scale(root - 7), 12 * beat + 1.0, 1.2)))
            for at, step, long_ in TUNE:
                high = 14 if turn % 2 else 7
                parts.append(((turn * 48 + at) * beat, struck(scale(step + high), 1.3, 0.42)))
                if turn == 3:
                    parts.append(((turn * 48 + at) * beat, felt(scale(step), long_ * beat + 0.6, 0.6)))
        return round_again(hall(mix(192 * beat + 4, *parts), 2.0, 0.28, 4400), 4.0) + wind(192 * beat, 0.25)

    def shift():
        # Work goes better to a tune. Four to the bar, with a hammer in it.
        beat = 0.27
        fall = noise(0.32, 50, 210, 3.4, 0.004)
        rake = noise(0.3, 900, 4200, 1.3, 0.1)
        parts = []
        for turn in range(4):
            for bar, root in enumerate(BASS):
                at = (turn * 64 + bar * 4) * beat
                parts += [(at, fall * 1.0), (at + 2 * beat, fall * 0.6), (at, felt(scale(root - 14), 1.0, 1.0)), (at + 2 * beat, felt(scale(root - 14), 0.7, 0.6)), (at + 3 * beat, felt(scale(root - 10), 0.6, 0.45))]
                parts.append((at + beat, struck(scale(root - 7), 0.7, 0.2, 1.4)))
                if turn:
                    parts += [(at + beat * 3, rake * 0.14), (at + beat * 3.5, struck(scale(root), 0.4, 0.09, 1.6))]
                if turn > 1 and bar % 2 == 0:
                    parts.append((at, bowed(scale(root - 7), 8 * beat + 1.0, 1.2)))
            for at, step, long_ in TUNE:  # three beats of it to every four of theirs
                when = (turn * 64 + at // 3 * 4 + at % 3) * beat
                if turn % 2:
                    parts.append((when, struck(scale(step), 1.6, 0.42)))
                if turn > 1:
                    parts.append((when, felt(scale(step + 7), long_ * beat + 0.5, 0.45)))
        return round_again(hall(mix(256 * beat + 4, *parts), 2.4, 0.3, 3800), 4.0) + wind(256 * beat, 0.2)

    def ashes():
        # What a flame has of it: a note here and there, a long way up, and its own breath.
        beat = 1.5
        parts = [(at * beat, felt(scale(step + 7), long_ * beat + 3.5, 0.55)) for i, (at, step, long_) in enumerate(TUNE) if i % 3 == 0]
        parts += [(bar * 3 * beat, bowed(scale(root - 7), 6 * beat + 2.5, 0.8)) for bar, root in enumerate(BASS) if bar % 2 == 0]
        return round_again(hall(mix(48 * beat + 8, *parts), 5.0, 0.62, 2600), 8.0) + wind(48 * beat, 0.35)

    def forgotten():
        # The tune, from the end to the beginning, with most of it gone, over a pulse that is not quite steady.
        beat = 0.52
        parts = [(((48 - at) * 2 % 96) * beat, bowed(scale(step - 7), 2.2, 0.55)) for i, (at, step, _) in enumerate(TUNE) if i % 3 != 1]
        for bar in range(32):
            at = bar * 3 * beat
            parts += [(at, struck(41.2, 1.1, 0.9)), (at + 0.24, struck(38.9, 0.9, 0.55))]
            if bar % 4 == 3:
                parts.append((at + beat, struck(scale(8) * 1.03, 1.8, 0.2)))
            if bar % 8 == 0:
                parts += [(at, bowed(scale(-21), 25 * beat, 1.5)), (at, bowed(scale(-21) * 1.059, 25 * beat, 0.7))]
        return round_again(hall(mix(96 * beat + 6, *parts), 3.4, 0.5, 2200), 6.0) + wind(96 * beat, 0.3, 800)

    def company(beat=0.36, seen=False):
        # A box with a tune in it, for children to go round to; and it has been out in the snow. Something goes round with it.
        rng = np.random.default_rng(23)
        parts = []
        for turn in range(2):
            for i, (at, step, long_) in enumerate(TUNE):
                when = (turn * 48 + at) * beat
                off = 1 + (0.012 if i % 5 == 3 else 0.0) + float(rng.uniform(-0.002, 0.002))
                parts.append((when, struck(scale(step + 14) * off, 1.5, 0.26)))
                if i % 7 != 6:  # a tooth is missing
                    parts.append((when, struck(scale(step + 7) * off, 1.1, 0.13)))
            for bar, root in enumerate(BASS):
                when = (turn * 48 + bar * 3) * beat
                parts.append((when, struck(scale(root), 1.2, 0.2)))
                if seen:
                    parts += [(when, struck(scale(root - 21), 0.9, 0.95)), (when + 1.5 * beat, struck(scale(root - 21), 0.7, 0.6)), (when + beat, noise(0.09, 700, 3600, 2.2) * 0.16), (when + 2 * beat, noise(0.09, 700, 3600, 2.2) * 0.16)]
                    if bar % 2 == 0:
                        parts += [(when, bowed(scale(root - 14), 6 * beat + 0.8, 1.0)), (when, bowed(scale(root - 14) * 1.06, 6 * beat + 0.8, 0.35))]
                else:
                    if bar % 4 == 0:
                        parts += [(when, bowed(scale(-21), 12 * beat + 1.2, 1.1)), (when, bowed(scale(-21) * 1.059, 12 * beat + 1.2, 0.4))]
                    # Two steps. They are not in time.
                    if bar % 4 == 2:
                        parts += [(when + 0.11, noise(0.16, 500, 2800, 1.6, 0.03) * 0.22), (when + 0.11 + beat * 1.4, noise(0.16, 500, 2800, 1.6, 0.03) * 0.2)]
        return round_again(hall(mix(96 * beat + 4, *parts), 2.8, 0.36, 4200), 4.0) + wind(96 * beat, 0.3)

    def lesson(beat=0.33):
        # What was sung in a ring in the yard; tapped out on the desks, by whoever is left.
        parts = []
        tap = noise(0.05, 900, 4200, 3, 0.002)
        for turn in range(3):
            for bar, root in enumerate(BASS):
                at = (turn * 48 + bar * 3) * beat
                parts += [(at, felt(scale(root - 14), 1.0, 1.0)), (at + beat, felt(scale(root - 5), 0.6, 0.35)), (at + 2 * beat, felt(scale(root - 3), 0.6, 0.35))]
                # One. One, two. One, two, three.
                for k in range(bar % 4 if bar % 4 else 0):
                    parts.append((at + k * beat, tap * 0.42))
                if turn and bar % 4 == 3:
                    parts.append((at + 2 * beat, struck(scale(root + 7), 1.4, 0.12)))
                if turn == 2 and bar % 2 == 0:
                    parts.append((at, bowed(scale(root - 7), 6 * beat + 1.0, 1.1)))
            for i, (at, step, long_) in enumerate(TUNE):
                parts.append(((turn * 48 + at) * beat, struck(scale(step + 7), 1.0, 0.3)))
                if turn and i % 2 == 0:  # and somebody comes in late with it
                    parts.append(((turn * 48 + at + 3) * beat, struck(scale(step + 14), 0.8, 0.14)))
        return round_again(hall(mix(144 * beat + 4, *parts), 2.2, 0.34, 3800), 4.0) + wind(144 * beat, 0.3)

    def gorge(beat=0.86):
        # What he whistled on his way down with the lamps, and every bit of it answered from the other side.
        parts = []
        for i, (at, step, long_) in enumerate(TUNE):
            if i % 7 in (0, 1, 3, 4):
                parts += [(at * beat, felt(scale(step), long_ * beat + 3.2, 0.62)), ((at + 1.5) * beat, struck(scale(step + 7), 3.4, 0.1))]
        for bar in range(0, 16, 2):
            # Something long, that is let go of slowly.
            root = BASS[bar]
            parts += [(bar * 3 * beat, bowed(scale(root - 14), 6 * beat + 3.5, 1.2)), ((bar * 3 + 2) * beat, bowed(scale(root - 10) * 0.995, 4 * beat + 2.0, 0.55))]
        return round_again(hall(mix(48 * beat + 7, *parts), 5.0, 0.62, 2600), 7.0) + wind(48 * beat, 0.5, 500)

    def strung(beat=0.29):
        # The bass of it running over loose boards; and the tune, always a hand short of the note it wants.
        parts = []
        knock, low = tone(210, 140, 0.08, 1.8, 2), tone(120, 62, 0.16, 1.5, 2)
        for turn in range(3):
            for bar, root in enumerate(BASS):
                at = (turn * 48 + bar * 3) * beat
                parts += [(at, felt(scale(root - 14), 0.9, 1.2)), (at + 1.5 * beat, felt(scale(root - 10), 0.5, 0.5)), (at + 2 * beat, felt(scale(root - 7), 0.5, 0.6)), (at + 2.5 * beat, felt(scale(root - 10), 0.4, 0.4))]
                parts += [(at, low * 0.8), (at + beat, knock * 0.3), (at + 1.5 * beat, knock * 0.42), (at + 2.5 * beat, knock * 0.34)]
                if bar % 2 == 0:
                    parts.append((at, bowed(scale(root - 7 + turn * 2), 6 * beat + 0.8, 0.8 + turn * 0.4)))
                if bar % 4 == 3:
                    parts += [(at + k * beat / 2, knock * (0.2 + k * 0.08)) for k in range(6)]
            for at, step, long_ in TUNE:
                start = (turn * 48 + at) * beat
                parts += [(start, struck(scale(step - 1), 0.5, 0.16)), (start + 0.09, struck(scale(step), 1.3, 0.34))]
                if turn == 2:
                    parts.append((start, bowed(scale(step + 7), long_ * beat + 0.5, 0.5)))
        return round_again(hall(mix(144 * beat + 4, *parts), 2.6, 0.36, 3600), 4.0) + wind(144 * beat, 0.5)

    def holds(beat=0.42):
        # All of it from far down, a step at a time, with the lake groaning over it; and the tune as something that big would hum it.
        rng = np.random.default_rng(31)
        parts, foot, ice = [], tone(74, 34, 0.7, 1.1, 1.6), tone(190, 96, 1.6, 0.8, 5.0, 1.2)
        for turn in range(2):
            for bar, root in enumerate(BASS):
                at = (turn * 48 + bar * 3) * beat
                parts += [(at, foot * 1.5), (at + 2 * beat, foot * 0.7), (at, bowed(scale(root - 21), 3 * beat + 1.0, 1.5)), (at + beat, felt(scale(root - 14), 1.2, 0.8))]
                if turn or bar >= 8:
                    parts += [(at + k * beat, struck(scale(root - 7 + (0, 4, 2)[k]), 0.9, 0.3)) for k in range(3)]
                if bar % 4 == 2:
                    parts.append((at + float(rng.random()), ice * 0.28))
            for at, step, long_ in TUNE:
                start = (turn * 48 + at) * beat
                parts.append((start, bowed(scale(step - 7), long_ * beat + 0.8, 0.9)))
                if turn:
                    parts.append((start, bowed(scale(step), long_ * beat + 0.6, 0.55)))
        return round_again(hall(mix(96 * beat + 6, *parts), 5.0, 0.5, 2800), 6.0) + wind(96 * beat, 0.4, 400)

    def across(beat=0.7):
        # Then only the tune, and under it something that rises a little more each time.
        parts = [(0, lullaby(beat, 0.95, 0.7, held=0.8))]
        for bar in range(16):
            parts.append((bar * 3 * beat, bowed(scale(-7 + bar % 8), 3 * beat + 1.6, 0.35 + 0.05 * (bar % 8))))
        return round_again(hall(mix(48 * beat + 6, *parts), 4.0, 0.5), 6.0) + wind(48 * beat, 0.4, 700)

    def buried(beat=0.95):
        # The green tune, and only the first half of it, over and over: it has not been told that there is any more.
        half = [(at, step, long_) for at, step, long_ in TUNE if at < 24]
        parts = []
        for turn in range(2):
            for i, (at, step, long_) in enumerate(half):
                start = (turn * 24 + at) * beat
                parts.append((start, felt(scale(step + 2), long_ * beat + 3.0, 0.8)))
                if turn or i % 3 == 0:  # and something that hums it after, a little flat, from underneath
                    parts.append((start + 0.5 * beat, bowed(scale(step - 5) * 0.991, long_ * beat + 1.2, 0.34)))
        for bar in range(16):
            root = (2, 2, 5, 2, 2, 7, 4, 4)[bar % 8]
            parts += [(bar * 3 * beat, bowed(scale(root - 14), 6 * beat + 2, 0.7)), (bar * 3 * beat, felt(scale(root - 14), 4 * beat, 0.5))]
        # Whatever it is that sings in a hedge all August.
        rng = np.random.default_rng(29)
        for k in range(46):
            at, hz = float(rng.uniform(0, 48 * beat)), float(rng.uniform(3300, 4300))
            parts += [(at + i * 0.055, tone(hz, hz * 1.02, 0.03, 1.0, 1.0) * 0.022) for i in range(int(rng.integers(4, 11)))]
        return round_again(hall(mix(48 * beat + 7, *parts), 4.4, 0.55, 4200), 7.0) + wind(48 * beat, 0.16, 420)

    return dict(buried=buried, torn=torn, gorge=gorge, strung=strung, holds=holds, across=across, lesson=lesson, company=company, seen=lambda: company(0.27, True), forgotten=forgotten, house=house, road=road, wood=wood, wick=wick, warm=warm, wind=windy, north=north, caves=caves, works=works, peak=peak, under=under, green=green, lake=lake, yard=yard, tied=tied, whiteout=whiteout, covers=covers, seams=lambda: covers(0.225, 1.6), shift=shift, ashes=ashes)


def airs():
    """What is to be heard in a place besides its song. Each meets itself."""
    def now_and_then(long_, sounds):
        return round_again(hall(mix(long_ + 4, *sounds), 2.6, 0.5, 3200), 4.0)

    def drips():
        rng = np.random.default_rng(41)
        falls = [(at, tone(900 * k, 1500 * k, 0.05, 1.4, 1.0) * loud) for at, k, loud in ((float(rng.uniform(0, 25)), float(rng.uniform(0.7, 1.5)), float(rng.uniform(0.15, 0.6))) for _ in range(17))]
        return now_and_then(26, falls) + circle_noise(26 * RATE, 60, 200) * 0.10

    def iron():
        # Settling: it has been getting cold for years.
        ticks = [(at, struck(hz, 0.5, loud)) for at, hz, loud in ((1.3, 1900, 0.12), (1.9, 1700, 0.08), (6.2, 410, 0.2), (9.5, 2100, 0.1), (13.1, 300, 0.24), (13.7, 1500, 0.07), (18.8, 1800, 0.12), (21.0, 520, 0.15))]
        t = np.arange(24 * RATE) / RATE
        hum = sum(np.sin(2 * np.pi * hz * t) * k for hz, k in ((55, 0.10), (82.5, 0.05), (110.25, 0.03)))
        return now_and_then(24, ticks) + hum * (0.8 + 0.2 * np.sin(2 * np.pi * t / 12)) + circle_noise(24 * RATE, 70, 260) * 0.12

    def house():
        # The wind, from inside; and the boards.
        t = lambda hz, long_: tone(hz, hz * 1.25, long_, 0.9, 4.0, 1.4) * noise(long_, 9, 40, 0.5, 0.1)[: int(long_ * RATE)]  # noqa: E731
        return now_and_then(28, [(3.4, t(120, 0.6) * 0.3), (12.0, t(96, 0.9) * 0.35), (12.8, noise(0.1, 200, 1200, 2.4) * 0.12), (22.5, t(140, 0.5) * 0.22)]) + wind(28.0, 1.0, 420) * 0.8

    def wood():
        # Boughs, and now and then a load of snow off one.
        t = lambda hz, long_: tone(hz, hz * 0.8, long_, 0.8, 3.0, 1.2) * noise(long_, 8, 30, 0.5, 0.1)[: int(long_ * RATE)]  # noqa: E731
        return now_and_then(30, [(4.0, t(88, 1.2) * 0.35), (11.6, noise(0.9, 500, 3000, 1.4, 0.2) * 0.16), (12.3, noise(0.3, 90, 600, 2.0, 0.02) * 0.3), (19.3, t(74, 1.5) * 0.35), (25.0, t(102, 0.8) * 0.2)]) + wind(30.0, 0.8, 700)

    def meadow():
        rng = np.random.default_rng(43)
        t = np.arange(24 * RATE) / RATE
        crickets = np.sin(2 * np.pi * 4200 * t) * np.clip(np.sin(2 * np.pi * 19 * t), 0, 1) ** 2 * np.clip(np.sin(2 * np.pi * t / 1.5), 0, 1) ** 3 * 0.035
        songs = []
        for at in (6.5, 17.2):
            for k in range(int(rng.integers(2, 6))):
                hz = float(rng.uniform(2300, 3700))
                songs.append((at + k * 0.13, tone(hz, hz * float(rng.uniform(0.8, 1.25)), 0.08, 1.2, 1.0) * 0.16))
        return now_and_then(24, songs) + crickets + wind(24.0, 0.7, 500)

    return dict(wind=lambda: wind(30.0, 1.0, 1000), drips=drips, iron=iron, house=house, wood=wood, meadow=meadow)


def effects():
    out = {}
    for i, step in enumerate((0, 2, 3, 4, 7, 9)):
        out[f"bell-{i}"] = lambda step=step: hall(struck(scale(step), 2.6), 1.8, 0.35, 5000)

    def great():
        dry = mix(8.0, (0, struck(73.4, 8.0, 1.0, 0.8)), (0, struck(146.8, 6.0, 0.5)), (0, noise(0.12, 300, 2600, 3) * 0.3))
        return hall(dry, 6.0, 0.5, 2200)

    def answer():
        # The same note, more or less, from something that is not a bell.
        t = span(8.0)
        bend = 36.7 * (1 + 0.05 * np.sin(2 * np.pi * 0.21 * t) - 0.12 * np.clip((t - 4.5) / 3.5, 0, 1))
        phase = 2 * np.pi * np.cumsum(bend) / RATE
        body = sum(np.sin(phase * k + k) / k**0.85 for k in range(1, 12))
        flutter = 0.72 + 0.28 * np.sin(2 * np.pi * (6.5 + 1.5 * np.sin(t)) * t)
        breath = hiss(8.0, 60, 340) * 1.6
        shape = np.minimum(1, t / 1.5) ** 1.6 * np.clip((8.0 - t) / 3.6, 0, 1) ** 1.2
        return hall((body * flutter * 0.5 + breath) * shape * 0.3, 6.0, 0.55, 1200)

    def eyes():
        t = span(5.0)
        shape = np.sin(np.pi * np.clip(t / 5.0, 0, 1)) ** 1.5
        high = sum(np.sin(2 * np.pi * hz * t + hz) for hz in (587.3, 622.3, 1174.7, 1244.5)) * 0.12
        return hall((high + np.sin(2 * np.pi * 55 * t) * 0.8) * shape, 4.0, 0.5)

    def gives():
        # What was holding, and then was not.
        cracks = [(at, noise(0.09, 500, 5200, 2.6) * loud) for at, loud in ((0, 0.5), (0.16, 0.3), (0.31, 0.7), (0.38, 0.5), (0.52, 1.0))]
        return hall(mix(4.6, *cracks, (0.5, noise(3.2, 45, 420, 1.3, 0.05) * 1.5), (0.55, noise(1.6, 500, 3000, 1.7, 0.03) * 0.5), *[(0.7 + i * 0.27 + 0.1 * (i % 3), noise(0.2, 160, 1800, 2.4) * (0.5 - i * 0.04)) for i in range(9)]), 3.0, 0.35, 2600)

    def rush():
        # A long way down.
        t = span(6.0)
        shape = np.clip(t / 2.2, 0, 1) ** 1.3 * np.clip((6.0 - t) / 0.9, 0, 1)
        return (hiss(6.0, 240, 1500) * (0.8 + 0.2 * np.sin(t * 7.3 + np.sin(t * 2.1) * 2)) + hiss(6.0, 1500, 6000) * 0.25 * np.clip(t / 4, 0, 1)) * shape

    out["great-bell"], out["answer"], out["eyes"] = great, answer, eyes
    def sleeps():
        # In, and a while, and out. It is the size of a mountain and it is not worried about anything.
        t = span(6.0)
        drawn = np.clip(np.sin(np.pi * np.clip(t / 2.3, 0, 1)), 0, 1) ** 1.6 * 0.4
        let_go = np.where(t > 2.7, np.minimum(1, (t - 2.7) / 0.5) * np.clip((6.0 - t) / 2.8, 0, 1) ** 1.6, 0)
        return hall(hiss(6.0, 110, 700) * drawn + hiss(6.0, 60, 380) * let_go * 1.5 + np.sin(2 * np.pi * np.cumsum(46 - 5 * t / 6) / RATE) * let_go * 0.22, 3.0, 0.3, 1500)

    out["gives"], out["rush"], out["sleeps"] = gives, rush, sleeps

    def shh():
        t = span(1.5)
        shape = np.minimum(1, t / 0.12) ** 1.4 * np.clip((1.45 - t) / 0.7, 0, 1) ** 1.3
        return hall((hiss(1.5, 2200, 6800) + hiss(1.5, 1100, 2600) * 0.35) * shape, 1.2, 0.2, 6000)

    def blown():
        # A great many of them, not quite together; and then it is out.
        out_ = np.zeros(int(2.8 * RATE))
        rng = np.random.default_rng(77)
        for _ in range(9):
            at, long_ = float(rng.uniform(0, 0.22)), float(rng.uniform(0.6, 0.9))
            puff = noise(long_, 300 * float(rng.uniform(0.8, 1.4)), 2600, 1.1, 0.12)
            i = int(at * RATE)
            out_[i : i + len(puff)] += puff * 0.3
        return hall(out_ + mix(2.8, (0.6, noise(0.5, 60, 300, 1.8, 0.02) * 1.4), (0.7, noise(1.6, 1800, 5200, 2.2, 0.05) * 0.18)), 2.0, 0.3, 3000)

    def hollow():
        # Breath, the wrong way round, and a wet finger on a glass.
        t = span(0.95)
        swell = (t / 0.95) ** 2.2 * np.clip((0.95 - t) / 0.05, 0, 1)
        return hall((hiss(0.95, 500, 2600) * 0.9 + np.sin(2 * np.pi * (740 + 60 * t) * t) * 0.22 + np.sin(2 * np.pi * 783 * t) * 0.18) * swell, 1.2, 0.3, 4000)

    def indrawn():
        t = span(2.4)
        swell = (t / 2.4) ** 1.5 * np.clip((2.4 - t) / 0.08, 0, 1)
        return hall((hiss(2.4, 120, 900) * 1.5 + hiss(2.4, 900, 3600) * 0.4 * (t / 2.4) + np.sin(2 * np.pi * np.cumsum(48 + 22 * t / 2.4) / RATE) * 0.4) * swell, 1.6, 0.3, 2600)

    # Snow, stepped on by something heavy that is taking care.
    for i, (low, at) in enumerate(((420, 0.09), (360, 0.11))):
        out[f"crunch-{i}"] = lambda low=low, at=at: mix(0.42, (0, noise(0.2, low, low * 6, 1.4, 0.02)), (at, noise(0.24, low * 0.7, low * 5, 1.8, 0.03) * 0.8), (0, tone(80, 52, 0.16, 1.6) * 0.35))

    out["shh"], out["blown"], out["hollow"], out["indrawn"] = shh, blown, hollow, indrawn
    # Oh: it was you.
    out["known"] = lambda: hall(mix(3.0, (0, felt(scale(4), 2.4, 0.8)), (0.19, felt(scale(7), 2.6, 0.9)), (0.19, struck(scale(14), 2.2, 0.16))), 2.6, 0.5)
    # A burnt twig on bark: three strokes, and one back.
    out["draw"] = lambda: mix(0.9, *[(at, noise(long_, 900, 5200, 2.2, 0.03) * loud) for at, long_, loud in ((0, 0.16, 0.30), (0.19, 0.12, 0.22), (0.36, 0.22, 0.34), (0.62, 0.10, 0.16))])
    out["lamp"] = lambda: mix(1.4, (0, noise(0.3, 500, 3400, 1.8, 0.02) * 0.5), (0.03, struck(scale(7), 1.3, 0.8)), (0.12, struck(scale(11), 1.2, 0.5)))
    # What it had all but forgotten, by itself: the first of the lullaby.
    out["let-go"] = lambda: hall(mix(7.4, *[(at * 0.52, felt(scale(step + 7), long_ * 0.52 + 2.4, 0.85)) for at, step, long_ in TUNE[:7]]), 3.0, 0.55)
    # A wick that takes, behind glass. It is heard so often that it is hardly there.
    out["wick"] = lambda: mix(0.7, (0, noise(0.22, 260, 1300, 1.6, 0.05) * 0.5), (0.05, felt(scale(0), 0.6, 0.34)))
    out["keepsake"] = lambda: hall(mix(3.2, *[(i * 0.24, felt(scale(s), 2.4, 0.9)) for i, s in enumerate((4, 2, 3, 0))]), 2.4, 0.5)
    out["thaw"] = lambda: mix(2.6, (0, noise(2.4, 500, 5200, 1.2, 0.3) * 0.5), *[(i * 0.17 + 0.05 * (i % 3), struck(scale(7 + (i * 5) % 9), 0.9, 0.5)) for i in range(12)], (0.3, noise(1.6, 80, 300, 1.4, 0.2) * 0.8))
    return out


def level_off(wave_, peak):
    return np.clip(wave_ / np.abs(wave_).max() * peak, -1, 1)


def save(path, wave_, rate=RATE):
    with wave.open(str(path), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(rate)
        file.writeframes((wave_ * 32767).astype("<i2").tobytes())


# Real recordings by now, that are not to be written over: `docs/music.md`.
RECORDED = ("story-house", "story-road", "story-warm", "story-holds", "story-wood", "story-wick", "story-torn")


def main():
    wanted = sys.argv[1:]
    for name, make in effects().items():
        if not wanted or name in wanted:
            save(OUT / f"{name}.wav", level_off(make(), 0.85))
    for name, make in {**{f"story-{k}": v for k, v in music().items()}, **{f"air-{k}": v for k, v in airs().items()}}.items():
        if name in RECORDED or (wanted and name not in wanted):
            continue
        with tempfile.NamedTemporaryFile(suffix=".wav") as raw:
            save(raw.name, level_off(make(), 0.5 if name == "story-wind" or name.startswith("air-") else 0.8))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw.name, "-map_metadata", "-1", "-fflags", "+bitexact", "-c:a", "libvorbis", "-q:a", "2", str(OUT / f"{name}.ogg")], check=True)


__all__ = ["fade", "note"]

if __name__ == "__main__":
    main()
