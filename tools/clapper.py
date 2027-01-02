"""Draws who has been ringing the school bell: it hangs in there by its feet, and what looked like the clapper is its head.

It is put together as it goes, by `clapper.decay`: a head, a neck that is mostly knuckles, and two arms of two lengths that
reach all the way to the floor. Its hands are those of whatever was in the dog. The arms lie along, from the left."""

import math

import numpy as np

from husk import CRACK, GUM, INK, MAW, TOOTH, TOOTH_LOW, black
from forgotten import DEEP, PLATE, PLATE_LOW, SHINE
from ink import drawn
from pixels import rgb

HEAD = (48, 48)
FRAMES = {"ball": 1, "turn": 2, "shut": 1, "open": 3, "scream": 3}
IRON = [rgb(c)[:3] for c in ("171a33", "2b3157", "465081", "6f7fae")]


def head(doing, k):
    """Round, as a clapper is. From behind it is only that. It hangs upside down, and so does its face."""
    wide, tall = HEAD
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall / 2 - v - 0.5
    # It goes in at the top, where the neck is; and that hangs over, in strings.
    limbs = [(0, 24, 0, 24, 13.4, 13.4), (0, 36, 0, 46, 5.4, 3.4)]
    if doing != "ball":
        for at, long_, out in ((-12, 13, -3), (-9, 18, -4), (11, 16, 4), (13, 10, 3), (8, 9, 6)):
            swing = math.sin(k * 2.1 + at) * 1.5
            limbs += [(at, 27, at + out, 24 - long_ * 0.5, 2.6, 1.2), (at + out, 24 - long_ * 0.5, at + out * 0.5 + swing, 24 - long_, 1.2, 0.5)]
    image = black(drawn(limbs, HEAD), 11 + k)
    r = np.hypot(x, y)
    if doing == "ball":
        for size, off, tone in ((12.4, 0, 0), (11, 0.8, 1), (7.6, 2.6, 2), (3.0, 4.6, 3)):
            image[np.hypot(x + off, y - off) < size] = (*IRON[tone], 255)
        image[(r > 11.6) & (r < 13.4)] = (*INK, 255)
        return image
    # As much of the face as has come round yet.
    round_ = {"turn": (0.35, 0.72)[min(k, 1)]}.get(doing, 1.0)
    off = (1 - round_) * 12
    fx = (x - off) / max(round_, 0.01)
    plate = (np.hypot(fx, y) < 11.6) & (r < 12)
    image[plate] = (*PLATE_LOW, 255)
    image[plate & (np.hypot(fx + 1.6, y - 1.8) < 9.4)] = (*PLATE, 255)
    image[plate & (np.hypot(fx + 3.4, y - 3.8) < 4.6)] = (244, 250, 255, 255)
    # Two hollows, low down, where they are when one hangs by the feet.
    for side in (-1, 1):
        for size, tone in ((2.7, PLATE_LOW), (1.7, CRACK)):
            image[plate & (np.hypot((fx - side * 4.6) / size, (y + 5.4) / (size * 1.2)) < 1)] = (*tone, 255)
    wide_ = {"open": (3.4, 5.6, 7.6)[k % 3], "scream": (9.4, 10.4, 9.8)[k % 3]}.get(doing, 0)
    if not wide_:  # a seam, all round, where it opens
        seam = np.abs(np.hypot(fx, y - 2.6) - 4.4) < 0.5
        image[plate & seam & ((u + v) % 3 > 0)] = (*CRACK, 255)
        return image
    # Round, as a bell is from under it; and teeth all the way round that.
    my = y - (2.6 if doing == "open" else 0.6)
    mouth, way = np.hypot(x, my), np.arctan2(my, x)
    image[(mouth < wide_ + 1.2) & (r < 13)] = (*GUM, 255)
    image[mouth < wide_] = (*MAW, 255)
    image[mouth < wide_ * 0.66] = (*INK, 255)
    many = 11
    at = (way / (2 * math.pi) * many + k * 0.13) % 1
    nth = np.floor(way / (2 * math.pi) * many + k * 0.13).astype(int)
    long_ = wide_ * np.where(nth % 3 == 0, 0.62, 0.44)
    deep = wide_ + 0.6 - mouth
    tooth = (deep > 0) & (deep < long_) & (np.abs(at - 0.5) < 0.42 * (1 - deep / np.maximum(long_, 0.1)) + 0.05)
    image[tooth] = np.where((nth % 2 == 0)[tooth][:, None], (*TOOTH, 255), (*TOOTH_LOW, 255))
    return image


KNUCKLE = (18, 16)


def knuckle():
    """One of those its neck is made of."""
    image = black(drawn([(-3, 8, 3, 8, 5.2, 5.2), (-7, 11, -3, 8, 1, 2), (7, 11, 3, 8, 1, 2), (0, 2, 0, 14, 3, 3)], KNUCKLE), 6)
    image[10:12, 5:13][image[10:12, 5:13, 3] > 0] = (*DEEP, 255)
    image[4, 6:9] = (*SHINE, 255)
    return image


UPPER, LOWER = (100, 16), (110, 14)


def length(which):
    """Much too long, and with one joint too many in it."""
    wide, tall = UPPER if which == "upper" else LOWER
    m, end = tall / 2, wide / 2 - 4
    if which == "upper":
        limbs = [(-end, m, -end + 30, m + 0.6, 3.8, 2.2), (-end + 30, m + 0.6, 12, m - 0.6, 2.2, 2.6), (12, m - 0.6, 15, m - 0.6, 3.6, 3.6), (15, m - 0.6, end, m, 2.3, 3.9)]
        limbs += [(end - 2, m + 1, end - 10, m + 6.4, 2, 0.5), (14, m - 1, 7, m - 6, 1.7, 0.5), (-20, m - 1, -25, m - 5, 1.4, 0.5)]
    else:
        limbs = [(-end, m, -end + 16, m, 3.9, 2.2), (-end + 16, m, 2, m + 0.4, 2.2, 2.7), (2, m + 0.4, end, m, 2.5, 1.6)]
        limbs += [(-end + 1, m + 1, -end - 2, m + 5.5, 2, 0.5), (3, m - 1, -4, m - 5.4, 1.6, 0.5), (26, m - 1, 20, m - 4.4, 1.2, 0.5)]
    return black(drawn(limbs, (wide, tall)), 15 if which == "upper" else 16)


NAMES = [f"{doing}-{k}" for doing, many in FRAMES.items() for k in range(many)]


def pictures():
    faces = np.concatenate([head(doing, k) for doing, many in FRAMES.items() for k in range(many)], axis=1)
    return {"clapper-knuckle": knuckle(), "clapper-upper": length("upper"), "clapper-lower": length("lower")}, {"clapper": (faces, NAMES)}
