"""What a sound can be made out of when there is no recording: tones, and noise.

The music and the air of each place are made with it in `story_sounds.py`, and those nobody remembers
in `black_sounds.py`. Everything else is recorded: `recorded_sounds.py`.
"""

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


def note(steps):
    return 440 * 2 ** (steps / 12)


def tone(start, end, seconds, power=1.6, edge=2.0, curve=0.6):
    p = glide(start, end, seconds, curve)
    return soft_square(p, edge) * fade(len(p), 0.004, power)


def noise(seconds, low, high, power=2.0, attack=0.002):
    n = hiss(seconds, low, high)
    return n * fade(len(n), attack, power)
