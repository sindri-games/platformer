"""The trough that brought the stream to the mill: the back board of it, what it stands on, and the boards that go."""

import numpy as np

from pixels import blank, line, rect, rgb

INK, LOW, WOOD, LIT, PALE = (rgb(c) for c in ("171932", "3b2c3f", "59404a", "815566", "bc8875"))
ICE, SNOW, IRON, RIM = (rgb(c) for c in ("8fc4e4", "eef8ff", "41456a", "8397b6"))


def side(k):
    """Two tiles of it. The third has had a board out, and the fourth has come down altogether."""
    image = blank(32, 24)
    rng = np.random.default_rng(20 + k)
    tops = {0: (5, 5, 5, 5), 1: (5, 5, 6, 5), 2: (5, 13, 14, 5), 3: (15, 17, 13, 16)}[k]
    for i, top in enumerate(tops):
        x = i * 8
        rect(image, x, top, 8, 24 - top, WOOD)
        rect(image, x, top, 1, 24 - top, LOW)
        rect(image, x + 7, top, 1, 24 - top, LIT)
        for _ in range(3):
            line(image, x + 2 + rng.integers(0, 4), top + 3 + rng.integers(0, 6), x + 2 + rng.integers(0, 4), min(23, top + 9 + rng.integers(0, 8)), LOW)
        if top > 8:  # where it broke
            for j in range(8):
                rect(image, x + j, top - int(rng.integers(0, 4)), 1, 4, PALE if j % 3 else WOOD)
        else:
            rect(image, x, top - 1, 8, 2, SNOW)
            rect(image, x, top + 1, 8, 1, ICE)
    # How high the water stood, the last night that there was any.
    for x in range(32):
        rect(image, x, 14 + (x * 7 // 5) % 2, 1, 2, ICE, 130)
    if k < 3:
        rect(image, 13, 2, 5, 22, INK)
        rect(image, 14, 2, 3, 22, LIT)
        rect(image, 13, 1, 5, 2, SNOW)
        rect(image, 13, 10, 5, 2, IRON)
    return image


def trestle():
    """Three tiles by four of what it stands on. They go one upon the other."""
    image = blank(48, 64)
    for x in (5, 37):
        rect(image, x - 1, 0, 8, 64, INK)
        rect(image, x, 0, 6, 64, LOW)
        rect(image, x, 0, 2, 64, WOOD)
    for a, b in (((8, 4), (40, 58)), ((40, 4), (8, 58))):
        line(image, *a, *b, INK, 6)
        line(image, *a, *b, LOW, 4)
        line(image, a[0], a[1] - 1, b[0], b[1] - 1, WOOD, 1)
    rect(image, 0, 58, 48, 6, INK)
    rect(image, 1, 59, 46, 4, LOW)
    rect(image, 1, 59, 46, 1, RIM)
    return image


def goes(image, level):
    """Where it only holds a hare. What is painted there comes off, as `flume-piece-0` and on, two tiles each of sound timber from further back."""
    left, right, weak, strong = level.flume
    top = next(r for r, row in enumerate(level.rows) if row[weak] == "%") * 16
    back = weak - 38
    pieces = {f"flume-piece-{k}": image[top : top + 32, (back + 2 * k) * 16 : (back + 2 * k + 2) * 16].copy() for k in range((strong - weak) // 2)}
    image[top : top + 16, weak * 16 : strong * 16] = 0
    return pieces


def pole(long=176):
    """What is left there: one of the long ones that it all lay on."""
    image = blank(long, 9)
    rect(image, 0, 1, long, 7, INK)
    rect(image, 1, 2, long - 2, 5, WOOD)
    rect(image, 1, 2, long - 2, 1, LIT)
    rect(image, 1, 5, long - 2, 2, LOW)
    rng = np.random.default_rng(7)
    for x in range(4, long - 12, 13):
        rect(image, x + int(rng.integers(0, 5)), 3, int(rng.integers(4, 9)), 1, LOW)
    # Snow lies where there was none of it over it.
    for x in range(0, long, 22):
        wide = int(rng.integers(6, 15))
        rect(image, x, 0, wide, 2, SNOW)
        rect(image, x + 1, 2, wide - 2, 1, ICE)
    return image


def pictures():
    return {"flume-trestle": trestle(), "flume-pole": pole()}, {"flume": (np.concatenate([side(k) for k in range(4)], axis=1), [f"side-{k}" for k in range(4)])}
