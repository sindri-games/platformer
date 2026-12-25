#!/usr/bin/env python3
"""Makes the story's sounds, and its music, from nothing but arithmetic.

    python3 tools/story_sounds.py            # all of it; needs ffmpeg for the music
    python3 tools/story_sounds.py bell-0     # just these

The music is one lullaby. The house has it whole, slowly, on a felted piano;
the road has pieces of it; the wood has only its notes, on bells; the village
has the tune with the bass gone; and the hall, once it is lit, has all of it
back. The last of them is the wind.
"""

import subprocess
import sys
import tempfile
import wave

import numpy as np

from sounds import OUT, RATE, fade, hiss, mix, noise, note, span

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

    return dict(house=house, road=road, wood=wood, wick=wick, warm=warm, wind=windy)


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

    out["great-bell"], out["answer"], out["eyes"] = great, answer, eyes
    out["lamp"] = lambda: mix(1.4, (0, noise(0.3, 500, 3400, 1.8, 0.02) * 0.5), (0.03, struck(scale(7), 1.3, 0.8)), (0.12, struck(scale(11), 1.2, 0.5)))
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


def main():
    wanted = sys.argv[1:]
    for name, make in effects().items():
        if not wanted or name in wanted:
            save(OUT / f"{name}.wav", level_off(make(), 0.85))
    for name, make in music().items():
        if wanted and f"story-{name}" not in wanted:
            continue
        with tempfile.NamedTemporaryFile(suffix=".wav") as raw:
            save(raw.name, level_off(make(), 0.8 if name != "wind" else 0.5))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw.name, "-map_metadata", "-1", "-fflags", "+bitexact", "-c:a", "libvorbis", "-q:a", "2", str(OUT / f"story-{name}.ogg")], check=True)


__all__ = ["fade", "note"]

if __name__ == "__main__":
    main()
