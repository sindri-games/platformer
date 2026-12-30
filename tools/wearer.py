"""Draws what had got into the snowman: one of those nobody remembers, and what it still has on of the snowman.

`forgotten.py` has the others of its kind, and `snowman.py` what it wears. There is
less and less of that: all of it, the middle and the pail, and then the pail alone.
It faces right, with its feet on the bottom row.
"""

import math

import numpy as np

from forgotten import DARK, EDGE, PLATE, PLATE_LOW, arm, shape
from pixels import blank, outline, paste, put
from snowman import LINE, POSES, SNOW, TIN, TIN_LIT, TIN_LOW, WOOL, WOOL_LOW, ball, coal, snowman

WIDE, TALL = 192, 176  # twelve tiles, and eleven
MIDDLE = WIDE / 2

# Where it is, from the middle of its foot, up: its limbs, its face, its neck and its chest.
HOLDS = {
    "stand-0": ([(0, 0, -2, 70, 21, 15), (-2, 70, -2, 88, 19, 9), (-2, 92, -3, 99, 5, 5), (-3, 107, -3, 112, 10, 8.5), (-18, 82, -37, 50, 5, 3.4), (-37, 50, -31, 9, 3.4, 2), (14, 82, 35, 50, 5, 3.4), (35, 50, 31, 11, 3.4, 2)], (-3, 109, 7.2, 9.8), (-2, 93), (-2, 62)),
    "stand-1": ([(0, 0, 2, 69, 21, 15), (2, 69, 2, 87, 19, 9), (2, 91, 3, 98, 5, 5), (3, 106, 4, 111, 10, 8.5), (-14, 81, -35, 49, 5, 3.4), (-35, 49, -32, 9, 3.4, 2), (18, 81, 37, 49, 5, 3.4), (37, 49, 30, 11, 3.4, 2)], (4, 108, 7.2, 9.8), (2, 92), (2, 61)),
    # Coming, and it does not want to be seen: both its arms are over its face.
    "walk-0": ([(-4, 0, 6, 66, 20, 15), (6, 66, 10, 82, 18, 9), (10, 86, 13, 92, 5, 5), (14, 98, 15, 103, 10, 8.5)], None, (10, 87), (5, 59)),
    "walk-1": ([(2, 0, 8, 64, 22, 15), (8, 64, 12, 80, 18, 9), (12, 84, 15, 90, 5, 5), (16, 96, 17, 101, 10, 8.5)], None, (12, 85), (7, 57)),
    "draw-0": ([(0, 0, -8, 68, 21, 15), (-8, 68, -12, 86, 19, 9), (-12, 90, -13, 96, 5, 5), (-13, 104, -12, 109, 10, 8.5), (-26, 82, -50, 108, 5, 3.4), (-50, 108, -34, 146, 3.4, 2), (6, 82, 26, 112, 5, 3.4), (26, 112, 14, 150, 3.4, 2)], (-10, 106, 7.2, 9.8), (-12, 91), (-6, 60)),
    "strike-0": ([(-6, 0, 10, 52, 21, 16), (10, 52, 30, 62, 18, 10), (32, 63, 38, 62, 5, 5), (46, 60, 50, 57, 10, 8.5), (22, 66, 56, 48, 5, 3.4), (56, 48, 86, 9, 3.4, 2), (30, 58, 48, 34, 5, 3.4), (48, 34, 74, 5, 3.4, 2)], (50, 58, 7.2, 9.4), (33, 62), (12, 48)),
    "spent-0": ([(-8, 0, 4, 44, 21, 17), (4, 44, 22, 50, 18, 10), (24, 48, 28, 44, 5, 5), (35, 38, 38, 34, 10, 8.5), (12, 52, 36, 36, 5, 3.4), (36, 36, 60, 4, 3.4, 2), (20, 46, 30, 24, 5, 3.4), (30, 24, 44, 3, 3.4, 2)], (39, 36, 7.4, 9.6), (25, 47), (5, 42)),
    "hurt-0": ([(4, 0, -10, 66, 21, 15), (-10, 66, -18, 82, 19, 9), (-19, 86, -22, 92, 5, 5), (-26, 99, -28, 104, 10, 8.5), (-32, 78, -62, 92, 5, 3.4), (-62, 92, -80, 70, 3.4, 2), (-4, 80, 24, 98, 5, 3.4), (24, 98, 44, 80, 3.4, 2)], (-24, 103, 7.2, 9.8), (-19, 87), (-8, 58)),
    # Down over somebody small, to be let in.
    "bend-0": ([(-20, 0, -18, 52, 22, 19), (-18, 52, 2, 62, 20, 12), (4, 62, 20, 50, 9, 5), (29, 42, 33, 36, 10, 9), (-8, 62, 12, 34, 5, 3.4), (12, 34, 28, 6, 3.4, 2), (6, 58, 46, 52, 5, 3.4), (46, 52, 62, 10, 3.4, 2)], (34, 38, 7.8, 9.4), (12, 56), (-14, 46)),
    "bend-1": ([(-20, 0, -16, 48, 22, 19), (-16, 48, 6, 56, 20, 12), (8, 56, 26, 42, 9, 5), (35, 33, 39, 28, 10, 9), (-6, 56, 14, 30, 5, 3.4), (14, 30, 32, 5, 3.4, 2), (8, 54, 50, 46, 5, 3.4), (50, 46, 62, 8, 3.4, 2)], (40, 30, 9.4, 10.4), (16, 50), (-12, 42)),
}
OVER_ITS_FACE = {"walk-0": [(-6, 78, 12, 72, 5, 3.6), (12, 72, 26, 108, 3.6, 2.2), (18, 76, 34, 80, 5, 3.6), (34, 80, 10, 104, 3.6, 2.2)], "walk-1": [(-4, 76, 14, 70, 5, 3.6), (14, 70, 28, 106, 3.6, 2.2), (20, 74, 36, 78, 5, 3.6), (36, 78, 12, 102, 3.6, 2.2)]}


def pail(image, x, y, tilt=0.12):
    """On its head, and too small for it."""
    c, s = math.cos(tilt), math.sin(tilt)
    for j in range(13):
        t = j / 12
        half = 8.0 + 2.2 * (1 - t) if j else 12.0
        for i in range(math.floor(-half), math.ceil(half)):
            put(image, x + i * c + j * s, y + i * s - j * c, TIN_LOW if i > half * 0.35 or j == 0 else TIN_LIT if i < -half * 0.45 else TIN)


def scarf(image, x, y):
    for i in range(-11, 12):
        for j in range(5):
            put(image, x + i, y + j - round((i / 11) ** 2 * 2), WOOL if (i + j) % 4 else WOOL_LOW)
    for j in range(22):
        for i in range(5):
            put(image, x - 9 + i - j * 0.25, y + 3 + j, WOOL if j % 5 > 1 else WOOL_LOW)


def split(image, x, y, rx, ry, seed):
    """A ball of the snowman, burst from inside: it hangs on it in two halves."""
    piece = blank(WIDE, TALL)
    ball(piece, x, y, rx, ry, seed, 0.06)
    rng = np.random.default_rng(seed)
    at = 0.0
    for v in range(math.floor(y - ry) - 2, math.ceil(y + ry) + 3):
        at = float(np.clip(at + rng.integers(-1, 2), -3, 3))
        open_ = 2.5 + 4.5 * abs((v - y) / ry) ** 1.5
        for u in range(math.floor(x + at - open_), math.ceil(x + at + open_)):
            if 0 <= u < WIDE and 0 <= v < TALL:
                piece[v, u] = 0
    paste(image, outline(piece, LINE), 0, 0)
    for k in range(3):
        coal(image, x + 7 + (k % 2), y - ry * 0.45 + k * ry * 0.42, 1.5)


def dressed(name, much):
    """`much` is how much it has on: 2, 1 or 0."""
    limbs, face, neck, chest = HOLDS[name]
    image = shape(WIDE, TALL, limbs, None, 18, 11 + len(name))
    if much > 1:
        split(image, MIDDLE + limbs[0][0] * 0.7, TALL - 20, 28, 20, 1)
    if much > 0:
        split(image, MIDDLE + chest[0], TALL - chest[1], 21, 18, 2)
    top = [limb for limb in limbs if limb[4:] in ((10, 8.5), (10, 9))][0]
    if much > 1:  # and half of the head, for a hood
        hood = blank(WIDE, TALL)
        ball(hood, MIDDLE + (top[0] + top[2]) / 2 - 2, TALL - (top[1] + top[3]) / 2, 13.5, 13.5, 3)
        paste(image, outline(hood, LINE), 0, 0)
    if face:
        x, y, rx, ry = face
        for v in range(TALL):
            for u in range(WIDE):
                px, py = u + 0.5 - MIDDLE - x, TALL - v - 0.5 - y
                if (px / (rx + 1.6)) ** 2 + (py / (ry + 1.6)) ** 2 <= 1:
                    image[v, u] = (*DARK, 255)
                if (px / rx) ** 2 + (py / ry) ** 2 <= 1:
                    image[v, u] = (*(PLATE if (px + rx * 0.14) ** 2 / (rx * 0.86) ** 2 + (py - ry * 0.12) ** 2 / (ry * 0.86) ** 2 <= 1 else PLATE_LOW), 255)
    scarf(image, MIDDLE + neck[0], TALL - neck[1] - 3)
    lean = (top[2] - top[0]) * 0.02
    pail(image, MIDDLE + top[2] - 1, TALL - top[3] - top[5] + 2, 0.12 + lean)
    if name in OVER_ITS_FACE:
        paste(image, shape(WIDE, TALL, OVER_ITS_FACE[name], None, 0, 5), 0, 0)
    return image


def still_in_it(step):
    """The snowman, whole, on the same sheet: without its coals; with a face; and with arms that are not its own."""
    image = blank(WIDE, TALL)
    one = snowman(1.0, **{**POSES["stand-0"]})
    if step:
        plain = snowman(1.0, **{**POSES["stand-0"], "headless": True})
        one = plain
    left = WIDE // 2 - one.shape[1] // 2
    if step > 1:
        paste(image, shape(WIDE, TALL, [(-10, 38, -44, 62, 4, 3), (-44, 62, -58, 6, 3, 1.8), (10, 38, 42, 66, 4, 3), (42, 66, 60, 8, 3, 1.8)], None, 0, 7), 0, 0)
    paste(image, one, left, TALL - one.shape[0])
    if step:
        hood = blank(WIDE, TALL)
        ball(hood, MIDDLE, TALL - 57, 11, 10.4, 3)
        paste(image, outline(hood, LINE), 0, 0)
        for v in range(TALL):
            for u in range(WIDE):
                px, py = u + 0.5 - MIDDLE - 1, TALL - v - 0.5 - 56
                if (px / 7.6) ** 2 + (py / 8.6) ** 2 <= 1:
                    image[v, u] = (*DARK, 255)
                if (px / 5.6) ** 2 + (py / 7) ** 2 <= 1:
                    image[v, u] = (*(PLATE if px < 3 else PLATE_LOW), 255)
        pail(image, MIDDLE - 1, TALL - 65, -0.05)
    if step > 1:  # down the middle
        rng = np.random.default_rng(3)
        x = MIDDLE
        for y in range(TALL - 46, TALL - 3):
            x += rng.integers(-1, 2)
            for i in range(-2, 3):
                put(image, x + i, y, EDGE if abs(i) == 2 else DARK)
    return image


def fingers():
    """Somebody's, for a moment, from inside the scarf: crooked, and one longer than the others."""
    image = blank(WIDE, TALL)
    for x, long_, out in ((-4, 7, -0.5), (0, 10, -0.15), (4, 11, 0.1), (8, 7, 0.4)):
        for j in range(long_):
            # Out from the knuckle, and in again at the end.
            at = MIDDLE + x + out * min(j, long_ - j) * 1.2
            put(image, at, TALL - 47 + j, DARK)
            if j < long_ * 0.6:
                put(image, at + 1, TALL - 47 + j, DARK)
    return image


def lump():
    image = blank(32, 32)
    ball(image, 16, 16, 9.5, 9, 6)
    coal(image, 19, 13, 1.4)
    return outline(image, LINE)


STILLS = list(HOLDS)
NAMES = [f"{how}-{name}" for how in ("all", "some", "none") for name in STILLS] + ["all-in-0", "all-in-1", "all-in-2", "all-fingers-0", "spare-0", "spare-1"]
ACROSS = 9


def pictures():
    images = [dressed(name, much) for much in (2, 1, 0) for name in STILLS] + [still_in_it(0), still_in_it(1), still_in_it(2), fingers()] + [blank(WIDE, TALL)] * 2
    sheet = blank(WIDE * ACROSS, TALL * (len(images) // ACROSS))
    for i, image in enumerate(images):
        paste(sheet, image, i % ACROSS * WIDE, i // ACROSS * TALL)
    return {"snow-lump": lump(), "grasp": arm(4, 18)[::-1][:80]}, {"wearer": (sheet, NAMES)}
