"""Draws what stands about in the areas, and who used to.

Every picture stands on its bottom edge, middle on its place, sixteen pixels
to a tile. People are drawn in greys: `shaders/shade.wgsl` makes them light.
"""

import functools
import math

import numpy as np
from PIL import Image, ImageDraw

import dog
import hand
import school
from art import BAYER, EMBER, HARE, flame, hare, pine
from pixels import blank, outline, paste, put, rgb, smooth_noise, strip
from land import LINE, SNOW, bare_tree, green_tree

WOOD_ = {"d": rgb("2d2028"), "m": rgb("553d3b"), "l": rgb("8a6650"), "h": rgb("b48c68")}
IRON = {"d": rgb("1c1c30"), "m": rgb("3a3c56"), "l": rgb("666a88"), "h": rgb("9a9fbc")}
BRASS = {"d": rgb("4a3228"), "m": rgb("8d5f34"), "l": rgb("c8934a"), "h": rgb("f0cd84")}
STONE_ = {"d": rgb("2b2740"), "m": rgb("4a4564"), "l": rgb("6d6888"), "h": rgb("938eac")}
CLOTH = [rgb("7a3b46"), rgb("3f5a78"), rgb("6b6a4a"), rgb("8c7a68")]
WHITE = tuple(int(v) for v in SNOW[4])
BLUE = tuple(int(v) for v in SNOW[2])


class Pen:
    """Draws on a picture `w` by `h`, y from the bottom up."""

    bare = False  # drawn where it does not snow

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.image = Image.new("RGBA", (w, h))
        self.d = ImageDraw.Draw(self.image)

    def rect(self, x, y, w, h, c):
        self.d.rectangle([x, self.h - y - h, x + w - 1, self.h - y - 1], fill=(*c[:3], 255))

    def poly(self, points, c):
        self.d.polygon([(x, self.h - 1 - y) for x, y in points], fill=(*c[:3], 255))

    def line(self, x0, y0, x1, y1, c, w=1):
        self.d.line([x0, self.h - 1 - y0, x1, self.h - 1 - y1], fill=(*c[:3], 255), width=w)

    def oval(self, x, y, rx, ry, c):
        self.d.ellipse([x - rx, self.h - 1 - y - ry, x + rx, self.h - 1 - y + ry], fill=(*c[:3], 255))

    def arc(self, x, y, rx, ry, a, b, c, w=1):
        self.d.arc([x - rx, self.h - 1 - y - ry, x + rx, self.h - 1 - y + ry], a, b, fill=(*c[:3], 255), width=w)

    def beam(self, x, y, w, h, k=WOOD_):
        self.rect(x, y, w, h, k["m"])
        self.rect(x, y + h - 1, w, 1, k["h"])
        self.rect(x, y, w, 1, k["d"])
        self.rect(x + w - 1, y, 1, h, k["d"])

    def snow(self, x, y, w, deep=2):
        """Lying on something `w` wide at height `y`."""
        if Pen.bare:
            return
        for i in range(w):
            up = deep if 0 < i < w - 1 else max(1, deep - 1)
            up += (i * 7) % 11 < 4 and w > 8
            self.rect(x + i, y, 1, up, WHITE)
            self.rect(x + i, y - 1, 1, 1, BLUE)

    def done(self, line=LINE):
        out = np.array(self.image)
        return outline(out, line) if line else out


# --- The keeper's house ---------------------------------------------------


def hearth_old():
    """The fireplace the hare wakes in: cold, and swept."""
    p = Pen(84, 104)
    k = STONE_
    for y in range(0, 100):
        half = 38 if y < 52 else 22
        row = y // 8
        for x in range(42 - half, 42 + half):
            seam = y % 8 == 0 or (x + row % 2 * 8) % 16 == 0
            tone = k["d"] if seam else k["l"] if ((x + row % 2 * 8) // 16 * 7 + row * 3) % 5 == 0 else k["m"]
            p.rect(x, y, 1, 1, tone)
    p.poly([(16, 0), (16, 26), (26, 38), (58, 38), (68, 26), (68, 0)], rgb("0c0a16"))
    p.beam(0, 50, 84, 6)
    for x, c in ((8, CLOTH[1]), (17, CLOTH[3])):
        p.rect(x, 56, 5, 8, c)
    p.rect(66, 56, 9, 12, WOOD_["d"])
    p.rect(67, 57, 7, 10, rgb("8f97b5"))
    for x0 in (26, 40, 52):  # logs burnt to the shape of logs
        p.line(x0, 2, x0 + 14, 5, rgb("29242f"), 4)
    p.rect(22, 0, 42, 2, rgb("4d4b5e"))
    return p.done()


def table():
    p = Pen(56, 26)
    p.beam(0, 20, 56, 4)
    p.rect(5, 0, 4, 20, WOOD_["m"])
    p.rect(47, 0, 4, 20, WOOD_["m"])
    p.rect(9, 12, 38, 3, WOOD_["d"])
    return p.done()


def stool():
    p = Pen(16, 14)
    p.beam(1, 10, 14, 3)
    p.line(4, 0, 5, 10, WOOD_["m"], 2)
    p.line(12, 0, 11, 10, WOOD_["m"], 2)
    return p.done()


def dresser():
    p = Pen(44, 70)
    p.rect(1, 0, 42, 70, WOOD_["m"])
    p.rect(3, 30, 38, 37, WOOD_["d"])
    for y in (30, 42, 54):
        p.beam(2, y, 40, 2)
        for i, x in enumerate(range(6, 38, 8)):
            if (y + i * 5) % 7 != 2:
                p.oval(x + 2, y + 6, 3, 4, rgb("8f97b5"))
                p.oval(x + 2, y + 6, 1, 2, rgb("6b7396"))
    for x in (3, 22):
        p.rect(x, 3, 18, 24, WOOD_["l"])
        p.rect(x + 2, 5, 14, 20, WOOD_["m"])
        p.rect(x + (14 if x == 3 else 2), 15, 2, 2, BRASS["l"])
    p.beam(0, 67, 44, 3)
    return p.done()


def pots():
    p = Pen(56, 38)
    p.rect(0, 34, 56, 2, IRON["l"])
    for x, r, drop in ((8, 6, 10), (24, 4, 7), (38, 7, 12), (51, 3, 6)):
        p.line(x, 34, x, 34 - drop, IRON["l"])
        p.oval(x, 34 - drop - r, r, r, BRASS["m"])
        p.oval(x - 1, 34 - drop - r + 1, max(1, r - 3), max(1, r - 3), BRASS["l"])
    return p.done()


def bed(small=False):
    w = 34 if small else 62
    p = Pen(w, 34)
    p.beam(0, 0, 4, 34)
    p.beam(w - 4, 0, 4, 22)
    p.rect(4, 6, w - 8, 5, WOOD_["m"])
    p.rect(4, 11, w - 8, 7, rgb("7f86a6"))
    p.rect(4, 17, w - 8, 1, rgb("a5abc8"))
    p.rect(6, 17, 11 if not small else 8, 5, rgb("b9bfd8"))
    return p.done()


def clock():
    p = Pen(22, 78)
    p.rect(3, 0, 16, 72, WOOD_["m"])
    p.beam(1, 0, 20, 8)
    p.beam(1, 52, 20, 22)
    p.poly([(1, 74), (11, 78), (20, 74)], WOOD_["l"])
    p.oval(11, 63, 7, 7, rgb("c5cbe0"))
    p.line(11, 63, 11, 68, LINE)
    p.line(11, 63, 8, 60, LINE)
    p.rect(7, 12, 8, 36, WOOD_["d"])
    p.line(11, 46, 11, 22, BRASS["m"])
    p.oval(11, 21, 3, 3, BRASS["l"])
    return p.done()


def washing():
    p = Pen(84, 30)
    p.line(0, 28, 42, 24, IRON["l"])
    p.line(42, 24, 83, 28, IRON["l"])
    for x, w, h, c in ((8, 9, 14, CLOTH[1]), (22, 7, 10, CLOTH[0]), (34, 12, 18, CLOTH[3]), (54, 7, 9, CLOTH[2]), (66, 8, 13, CLOTH[1])):
        p.rect(x, 25 - h, w, h, c)
        p.rect(x, 25 - h, 2, h, tuple(int(v * 0.7) for v in c))
    return p.done()


def workbench():
    p = Pen(70, 44)
    p.beam(0, 20, 70, 5)
    p.rect(4, 0, 5, 20, WOOD_["m"])
    p.rect(61, 0, 5, 20, WOOD_["m"])
    p.beam(4, 7, 62, 3)
    p.rect(8, 25, 9, 9, IRON["m"])
    p.rect(10, 27, 5, 5, rgb("7f8cb0"))
    p.line(24, 26, 38, 29, IRON["l"], 2)
    p.rect(44, 25, 3, 10, BRASS["m"])
    p.rect(50, 25, 12, 3, CLOTH[3])
    return p.done()


def coal_heap():
    """There was plenty."""
    p = Pen(76, 30)
    rng = np.random.default_rng(31)
    for i in range(120):
        x = 38 + (rng.random() - 0.5) * 66
        top = 25 * (1 - abs(x - 38) / 38) ** 0.8
        y, r = rng.random() * top, 2.5 + rng.random() * 3
        dark, plain, light = (rgb(c) for c in (("0d0e1c", "1b1d32", "3b4060") if i % 3 else ("121426", "252840", "4c5276")))
        p.oval(x, max(y, r - 1), r, r * 0.85, dark)
        p.oval(x - 0.5, max(y, r - 1) + 0.8, r * 0.7, r * 0.5, plain)
        p.rect(int(x - r * 0.4), int(max(y, r - 1) + r * 0.4), 2, 1, light)
    return p.done()


def gauges():
    """Pipes up a wall, and what they say, which is nothing."""
    p = Pen(60, 88)
    for x, w in ((8, 7), (26, 5), (46, 8)):
        p.rect(x, 0, w, 88, IRON["m"])
        p.rect(x + 1, 0, 2, 88, IRON["l"])
        p.rect(x + w - 1, 0, 1, 88, IRON["d"])
        for y in (14, 62):
            p.rect(x - 2, y, w + 4, 4, IRON["l"])
            p.rect(x - 2, y, w + 4, 1, IRON["d"])
    p.rect(8, 36, 46, 5, IRON["m"])
    p.rect(8, 39, 46, 1, IRON["l"])
    for x, y, r in ((18, 40, 9), (40, 48, 7)):
        p.oval(x, y, r, r, BRASS["d"])
        p.oval(x, y, r - 1, r - 1, BRASS["l"])
        p.oval(x, y, r - 3, r - 3, rgb("c9cfe4"))
        p.line(x, y, x - r + 5, y - 2, rgb("7a2f3a"))
    p.oval(49, 74, 7, 7, rgb("7a3b46"))  # a wheel to turn
    p.oval(49, 74, 4, 4, IRON["d"])
    p.line(43, 74, 55, 74, rgb("7a3b46"), 2)
    p.line(49, 68, 49, 80, rgb("7a3b46"), 2)
    return p.done()


def pipes(which):
    """Fifteen tiles of them, along a wall under a roof. One such run goes on into the next."""
    p = Pen(240, 72)
    frost, rust = rgb("b9d3ea"), rgb("5c3a3c")
    for y, w in ((6, 13), (25, 7), (38, 10)):
        p.rect(0, y, 240, w, IRON["m"])
        p.rect(0, y + 1, 240, max(2, w // 4), IRON["l"])
        p.rect(0, y + w - 2, 240, 2, IRON["d"])
    # Where one length is let into the next, and what holds it up.
    for x, y, w in ((30, 6, 13), (150, 6, 13), (84, 25, 7), (204, 25, 7), (58, 38, 10), (178, 38, 10)):
        x = (x + which * 47) % 226
        p.rect(x, y - 2, 7, w + 4, IRON["m"])
        p.rect(x, y - 2, 2, w + 4, IRON["l"])
        p.rect(x + 6, y - 2, 1, w + 4, IRON["d"])
        p.rect(x + 2, 0, 2, y - 2, IRON["d"])
    if which:  # one of them goes down, by way of a wheel
        p.rect(118, 38, 10, 34, IRON["m"])
        p.rect(119, 40, 2, 32, IRON["l"])
        p.rect(127, 40, 1, 32, IRON["d"])
        p.oval(123, 57, 8, 8, rust)
        p.oval(123, 57, 5, 5, IRON["d"])
        p.line(116, 57, 130, 57, rust, 2)
        p.line(123, 50, 123, 64, rust, 2)
    else:  # and one has let go of its joint
        p.rect(100, 24, 3, 9, IRON["d"])
        p.line(103, 33, 107, 40, rust)
    # They sweated, and then it was winter.
    for i in range(34):
        x = (i * 37 + which * 13) % 238
        y, w = ((6, 13), (25, 7), (38, 10))[i % 3]
        long_ = 2 + (i * 7) % 5
        p.rect(x, y + w, 1, long_, frost)
        if i % 4 == 0:
            p.rect(x - 1, y + w, 3, 2, frost)
    for i in range(16):
        x = (i * 53 + which * 29) % 230
        p.rect(x, (6, 25, 38)[i % 3], 6 + i % 5, 1, frost)
    return p.done()[::-1]  # drawn from the top


def boiler():
    """The end of one, let into the wall, with everything on it shut."""
    p = Pen(180, 190)
    for y in range(0, 24, 8):
        for x in range(-8 if y % 16 else 0, 180, 16):
            p.rect(x, y, 15, 7, STONE_["m"] if (x + y) % 5 else STONE_["l"])
            p.rect(x, y, 15, 1, STONE_["d"])
    p.rect(0, 22, 180, 3, STONE_["l"])
    for r, tone in ((84, "d"), (82, "l"), (78, "d"), (76, "m")):
        p.oval(90, 104, r, r, IRON[tone])
    p.arc(90, 104, 72, 72, 190, 285, IRON["l"], 3)
    for k in range(40):
        a = k * math.tau / 40
        p.rect(round(90 + 80 * math.cos(a)) - 1, round(104 + 80 * math.sin(a)) - 1, 3, 3, IRON["h"])
    p.rect(14, 102, 152, 4, IRON["d"])
    p.rect(14, 106, 152, 1, IRON["l"])
    for x in (50, 130):
        p.oval(x, 66, 24, 24, IRON["d"])
        p.oval(x, 66, 22, 22, IRON["l"])
        p.oval(x, 66, 19, 19, IRON["m"])
        for j in (-8, 0, 8):
            p.rect(x - 11, 66 + j, 22, 3, rgb("0d0d1a"))
        p.rect(x + 17, 63, 9, 6, IRON["h"])
    p.oval(90, 142, 14, 14, BRASS["d"])
    p.oval(90, 142, 12, 12, BRASS["l"])
    p.oval(90, 142, 9, 9, rgb("c9cfe4"))
    p.line(90, 142, 83, 137, rgb("7a2f3a"), 2)
    for x in (30, 144):
        p.rect(x, 170, 8, 20, IRON["m"])
        p.rect(x + 1, 170, 2, 20, IRON["l"])
    for x in range(20, 166, 9):
        drop = 3 + x * 7 % 9
        p.rect(x, 102 - drop, 2, drop, WHITE)
    return p.done()


def boiler_alight():
    """What is seen of the fire in it, to be laid over it."""
    p = Pen(180, 190)
    for x in (50, 130):
        for j, tone in ((-8, "ffce5c"), (0, "ff9a3c"), (8, "d9482a")):
            p.rect(x - 11, 66 + j, 22, 3, rgb(tone))
            p.rect(x - 8, 67 + j, 16, 1, rgb("fff0b0"))
    p.oval(90, 142, 9, 9, rgb("f4e3b4"))
    p.line(90, 142, 97, 148, rgb("a8343c"), 2)
    return p.done(None)


def ladle():
    """What iron was poured from, tipped and left."""
    p = Pen(72, 120)
    for y in range(58, 120, 8):
        p.arc(36, y + 4, 3, 5, 0, 360, IRON["l"], 2)
    p.line(10, 36, 36, 60, IRON["l"], 3)
    p.line(62, 36, 36, 60, IRON["l"], 3)
    p.poly([(8, 40), (64, 40), (56, 6), (16, 6)], IRON["m"])
    p.poly([(12, 38), (28, 38), (28, 8), (19, 8)], IRON["l"])
    p.rect(6, 37, 60, 5, IRON["l"])
    p.rect(6, 37, 60, 1, IRON["d"])
    p.rect(13, 20, 46, 2, IRON["d"])
    for x in range(16, 58, 7):
        p.rect(x, 23, 2, 2, IRON["h"])
    p.poly([(26, 37), (34, 37), (32, 14), (29, 12)], rgb("8a4a3c"))  # what is left of the last of it
    p.snow(8, 42, 56, 2)
    return p.done()


def bell_ropes(seed):
    """What the ringer rings by. Each has its wool where the hands go, but one, which has been cut."""
    p = Pen(76, 150)
    rng = np.random.default_rng(seed)
    hemp, dark = rgb("a08a6c"), rgb("57483f")
    for i, x in enumerate(range(5, 74, 13)):
        cut = i == (4 if seed else 1)
        foot = 62 if cut else int(rng.integers(4, 40))
        for y in range(foot, 150):
            p.rect(x, y, 2, 1, hemp if (y + x) % 4 < 2 else dark)
        if cut:
            p.line(x, foot, x - 2, foot - 3, hemp)
            p.line(x + 1, foot, x + 3, foot - 4, hemp)
            continue
        wool, pale = CLOTH[(i + seed) % 3], rgb("b9ab98")
        for y in range(foot + 12, foot + 34):
            swell = 1 if y in (foot + 12, foot + 33) else 2
            p.rect(x - swell, y, 2 + swell * 2, 1, wool if (y - foot) // 4 % 2 else pale)
        p.rect(x - 1, foot, 4, 3, hemp)  # a knot, for those who are not tall
    return p.done()


def fallen_bell():
    """The great one's fellow, on its side, as far into the ground as it went."""
    was = np.asarray(Image.open(hand.ART / "pictures" / "bell-great.png").convert("RGBA"))
    h, w = was.shape[:2]
    out = blank(124, 84)
    turn = math.radians(62)
    for y in range(84):
        for x in range(124):
            a, b = x - 60, y - 52
            sx, sy = int(a * math.cos(turn) + b * math.sin(turn) + w / 2), int(-a * math.sin(turn) + b * math.cos(turn) + h * 0.45)
            if 0 <= sx < w and 0 <= sy < h and was[sy, sx, 3] > 0:
                out[y, x] = was[sy, sx]
    # The snow has been lying on it.
    for x in range(124):
        there = np.flatnonzero(out[:, x, 3])
        if len(there) and there[0] < 60:
            deep = 3 + int(2 * math.sin(x * 0.4) + math.sin(x * 1.3))
            out[there[0] : there[0] + max(2, deep), x] = (*rgb("cbdcf4"), 255)
            out[there[0], x] = (*rgb("f1f7ff"), 255)
    return out


def own_ember():
    """What it slept round: a coal as big as a hare, still going where it has cracked."""
    out, rng = blank(44, 44), np.random.default_rng(8)
    ys, xs = np.mgrid[0:44, 0:44]
    a, b = (xs - 21.5) / 17, (ys - 22.5) / 16
    edge = 1 + 0.05 * np.sin(np.arctan2(b, a) * 5 + 1) + 0.04 * np.sin(np.arctan2(b, a) * 9)
    far = np.hypot(a, b) / edge
    at = rng.random((13, 2)) * 34 + 5
    off = np.sort(np.hypot(xs[..., None] - at[:, 0], ys[..., None] - at[:, 1]), axis=-1)
    crack = off[..., 1] - off[..., 0]
    crust = [rgb(c) for c in ("2a1218", "471d1c", "6e2f22", "9a4526")]
    for y, x in zip(*np.nonzero(far < 1)):
        lit = 1.7 - a[y, x] * 1.2 - b[y, x] * 1.5 + BAYER[y % 4, x % 4] * 0.7
        colour = crust[max(0, min(3, int(lit)))]
        if crack[y, x] < 2.6:
            heat = (2.6 - crack[y, x]) / 2.6 + (1 - far[y, x]) * 0.7
            colour = rgb("fff3c4") if heat > 1.25 else rgb("ffce5c") if heat > 0.85 else rgb("ff8a3d") if heat > 0.45 else rgb("d9432f")
        out[y, x] = (*colour, 255)
    return outline(out, rgb("ff8a3d"))


def cards():
    """A card for everybody, on a rack by the clock. They are all on the one side."""
    p = Pen(54, 46)
    p.rect(0, 0, 54, 46, WOOD_["m"])
    p.rect(2, 2, 50, 42, WOOD_["d"])
    p.beam(0, 43, 54, 3)
    for row in range(4):
        for k in range(4):
            p.rect(4 + k * 6, 5 + row * 9, 4, 7, (rgb("c9bfa8"), rgb("b3a894"))[(row + k) % 2])
            p.rect(30 + k * 6, 5 + row * 9, 4, 2, rgb("43353c"))
    p.rect(26, 2, 2, 41, WOOD_["l"])
    return p.done()


def lamps_hung(lit=False):
    p = Pen(92, 34)
    p.beam(0, 31, 92, 3)
    glass = EMBER["y"] if lit else rgb("4a5678")
    for i, x in enumerate(range(8, 90, 15)):
        drop = 6 + (i * 5) % 8
        p.line(x, 31, x, 31 - drop, IRON["l"])
        p.rect(x - 4, 31 - drop - 11, 9, 11, IRON["m"])
        p.rect(x - 2, 31 - drop - 9, 5, 7, glass)
        if lit:
            p.rect(x - 1, 31 - drop - 8, 3, 4, EMBER["w"])
        p.rect(x - 3, 31 - drop, 7, 2, IRON["l"])
    return p.done()


def trunk():
    p = Pen(36, 22)
    p.rect(1, 0, 34, 20, WOOD_["m"])
    p.rect(1, 13, 34, 1, WOOD_["d"])
    p.poly([(1, 16), (4, 21), (31, 21), (34, 16)], WOOD_["l"])
    for x in (5, 28):
        p.rect(x, 0, 3, 21, IRON["m"])
    p.rect(16, 10, 5, 6, BRASS["l"])
    return p.done()


def cradle():
    p = Pen(34, 24)
    p.arc(17, 12, 15, 11, 30, 150, WOOD_["h"], 2)
    p.poly([(3, 18), (6, 6), (28, 6), (31, 18)], WOOD_["m"])
    p.rect(3, 16, 29, 2, WOOD_["l"])
    p.rect(3, 16, 4, 7, WOOD_["l"])
    return p.done()


# --- Out of doors ---------------------------------------------------------


def left_out(make):
    """A thing of a house that has been out in it since: with snow on whatever it can lie on, and over its feet."""
    image = make()
    if Pen.bare:
        return image
    solid = image[..., 3] > 0
    for x in range(solid.shape[1]):
        ys = np.nonzero(solid[:, x])[0]
        if not len(ys):
            continue
        top = ys[0]
        deep = 2 + (x * 7 % 11 < 4)
        image[top : top + deep, x] = (*WHITE, 255)
        if top + deep < solid.shape[0] and solid[top + deep, x]:
            image[top + deep, x] = (*BLUE, 255)
        up = 1 + (x * 5 % 9 < 4)
        image[-up:, x] = (*WHITE, 255)
    return image


def rocker():
    """A chair to rock in, facing the way they went."""
    p = Pen(34, 42)
    p.arc(16, 14, 15, 13, 35, 145, WOOD_["h"], 2)
    for x in (9, 23):
        p.line(x, 2, x, 15, WOOD_["m"], 2)
    p.beam(6, 15, 21, 3)
    p.line(8, 17, 3, 39, WOOD_["l"], 3)
    p.line(12, 18, 7, 39, WOOD_["d"], 1)
    p.line(3, 39, 9, 40, WOOD_["h"], 2)
    p.line(24, 17, 24, 25, WOOD_["m"], 2)
    p.line(8, 25, 26, 25, WOOD_["h"], 2)
    p.poly([(8, 18), (24, 18), (23, 20), (9, 20)], CLOTH[0])
    return p.done()


def bundle_out():
    """What could be tied up in a cloth, come open."""
    p = Pen(38, 20)
    p.poly([(2, 0), (5, 9), (12, 13), (20, 12), (25, 5), (27, 0)], CLOTH[1])
    p.poly([(5, 9), (12, 13), (17, 13), (10, 7)], rgb("5a7898"))
    p.line(12, 13, 9, 18, CLOTH[1], 2)
    p.line(13, 13, 18, 17, rgb("5a7898"), 2)
    p.line(25, 1, 34, 2, IRON["h"], 1)  # a spoon
    p.oval(35, 2, 1, 1, IRON["h"])
    p.oval(29, 4, 3, 3, BRASS["l"])  # and a cup
    p.rect(28, 3, 2, 2, BRASS["d"])
    return p.done()


def mitten():
    """One, and a small one."""
    p = Pen(14, 9)
    p.poly([(4, 1), (4, 5), (7, 7), (10, 6), (11, 3), (9, 1)], rgb("d8434e"))
    p.line(5, 5, 3, 7, rgb("d8434e"), 2)
    p.rect(2, 1, 3, 3, rgb("f0e6dc"))
    p.line(7, 2, 10, 3, rgb("a02c40"), 1)
    return p.done()


def fence():
    p = Pen(88, 24)
    for x in range(3, 88, 14):
        tall = 18 - (x * 5) % 7
        p.rect(x, 0, 4, tall, WOOD_["m"])
        p.rect(x, 0, 1, tall, WOOD_["l"])
        p.snow(x - 1, tall, 6)
    p.line(3, 11, 60, 13, WOOD_["m"], 2)
    p.line(3, 5, 45, 6, WOOD_["m"], 2)
    p.line(45, 6, 58, 1, WOOD_["m"], 2)
    return p.done()


def pine_dead():
    tree = bare_tree(np.random.default_rng(18), 124, "2c2f55", 0.08)
    pale = bare_tree(np.random.default_rng(18), 124, "7181b4", 0.08)
    out = pale.copy()  # snow along the top of every bough
    lower = np.zeros_like(tree)
    lower[1:] = tree[:-1]
    out[lower[..., 3] > 0] = lower[lower[..., 3] > 0]
    return out


def stump():
    p = Pen(26, 16)
    p.poly([(2, 0), (6, 6), (6, 12), (20, 12), (20, 6), (24, 0)], WOOD_["m"])
    p.snow(5, 12, 16, 3)
    return p.done()


def grave():
    """Three little ones and a big one, and the snow swept off none."""
    p = Pen(60, 30)
    for x, tall in ((6, 24), (24, 15), (38, 15), (51, 12)):
        p.rect(x, 0, 3, tall, WOOD_["m"])
        p.rect(x - 4, tall - 7, 11, 3, WOOD_["l"])
        p.snow(x - 4, tall - 4, 11, 1)
        p.snow(x, tall, 3, 1)
    return p.done()


def milestone():
    p = Pen(20, 24)
    p.rect(2, 0, 16, 18, STONE_["m"])
    p.oval(10, 17, 8, 5, STONE_["m"])
    p.rect(3, 0, 2, 17, STONE_["l"])
    for y in (8, 12):
        p.rect(7, y, 7, 1, STONE_["d"])
    p.snow(4, 21, 12, 2)
    return p.done()


def bridge_end():
    p = Pen(56, 46)
    p.beam(4, 0, 7, 40)
    p.beam(44, 0, 7, 40)
    p.line(8, 34, 47, 26, WOOD_["l"], 2)
    p.line(8, 20, 47, 14, WOOD_["m"], 2)
    p.snow(3, 40, 9)
    p.snow(43, 40, 9)
    return p.done()


def boat():
    p = Pen(66, 30)
    p.poly([(0, 20), (6, 4), (46, 0), (64, 12), (62, 14), (44, 8), (8, 12), (3, 24)], WOOD_["m"])
    p.line(4, 22, 9, 12, WOOD_["h"], 2)
    p.line(9, 12, 60, 11, WOOD_["l"], 2)
    p.snow(12, 11, 40, 3)
    return p.done()


def cart():
    p = Pen(74, 46)
    p.poly([(8, 16), (4, 36), (58, 36), (54, 16)], WOOD_["m"])
    for x in range(12, 56, 9):
        p.line(x, 17, x, 35, WOOD_["d"])
    p.line(54, 20, 73, 10, WOOD_["l"], 2)
    for x, c in ((14, CLOTH[3]), (26, CLOTH[0]), (40, CLOTH[1])):
        p.oval(x, 38, 8, 6, c)
    p.beam(20, 38, 9, 7)
    p.oval(20, 11, 11, 11, WOOD_["l"])
    p.oval(20, 11, 8, 8, LINE)
    for a in range(0, 180, 45):
        dx, dy = math.cos(math.radians(a)) * 9, math.sin(math.radians(a)) * 9
        p.line(20 - dx, 11 - dy, 20 + dx, 11 + dy, WOOD_["m"])
    p.snow(5, 43, 44, 3)
    return p.done()


def bench_out():
    p = Pen(44, 22)
    p.beam(0, 9, 44, 3)
    p.beam(2, 17, 40, 3)
    for x in (4, 36):
        p.rect(x, 0, 3, 18, WOOD_["m"])
    p.snow(1, 20, 18)
    p.snow(26, 12, 17)
    return p.done()


def signpost():
    p = Pen(48, 52)
    p.rect(22, 0, 4, 48, WOOD_["m"])
    p.rect(22, 0, 1, 48, WOOD_["h"])
    p.poly([(24, 38), (42, 38), (47, 34), (42, 30), (24, 30)], WOOD_["l"])
    p.poly([(24, 26), (8, 27), (3, 23), (8, 19), (24, 18)], WOOD_["m"])
    for x in range(28, 41, 3):
        p.rect(x, 33, 2, 2, WOOD_["d"])
    p.snow(24, 38, 19, 2)
    p.snow(21, 48, 6, 3)
    return p.done()


def lamp_post(lit):
    p = Pen(28, 76)
    k = IRON
    p.rect(10, 0, 8, 4, k["m"])
    p.rect(12, 4, 4, 48, k["m"])
    p.rect(12, 4, 1, 48, k["h"])
    p.rect(10, 26, 8, 2, k["l"])
    p.rect(5, 46, 18, 2, k["l"])
    p.poly([(9, 52), (6, 66), (21, 66), (18, 52)], k["l"])
    p.poly([(10, 53), (8, 65), (19, 65), (17, 53)], EMBER["y"] if lit else rgb("33406a"))
    if lit:
        p.poly([(12, 54), (11, 60), (13.5, 64), (16, 60), (15, 54)], EMBER["w"])
    else:
        p.line(10, 63, 13, 55, rgb("5c6c9c"))
    p.rect(13, 52, 1, 14, k["m"])
    p.poly([(4, 66), (13.5, 73), (23, 66)], k["m"])
    if not lit:
        p.snow(6, 68, 16, 3)
    return p.done()


# --- The wood -------------------------------------------------------------


@functools.cache
def trunk_great():
    """A trunk there is no seeing round, going up out of sight."""
    wide, tall = 112, 1184
    image = blank(wide, tall)
    rng = np.random.default_rng(6)
    from pixels import smooth_noise

    left, right = smooth_noise(rng, tall, 60) * 7, smooth_noise(rng, tall, 60) * 7
    bark = smooth_noise(rng, 256, 5)
    tones = [rgb(c) for c in ("131b28", "1b2736", "263646", "35495a")]
    for y in range(tall):
        up = tall - y
        flare = 26 * math.exp(-up / 26)
        a, b = 26 + left[y] - flare, 86 - right[y] + flare
        for x in range(max(0, int(a)), min(wide, int(b))):
            t = (x - a) / (b - a)
            ridge = bark[int(x * 2.1 + math.sin(y * 0.03 + x * 0.2) * 3) % 256]
            tone = 1.1 + ridge * 1.9 - abs(t - 0.36) * 2.6 + BAYER[y % 4, x % 4] * 0.6
            image[y, x] = (*tones[max(0, min(3, int(tone)))], 255)
    for y in range(60, tall - 60, 150):  # where boughs came away
        cx = 44 + (y * 13) % 26
        for dy in range(-9, 10):
            for dx in range(-6, 7):
                far = (dx / 6) ** 2 + (dy / 9) ** 2
                if far < 1:
                    image[y + dy, cx + dx] = (*tones[0 if far < 0.5 else 3], 255)
    return image


def bell(big=False):
    """A bell, its rope and its yoke. The bell hangs from the top middle."""
    w, h = (96, 104) if big else (26, 30)
    p = Pen(w, h)
    k, cx = BRASS, w // 2
    s = 3.6 if big else 1.0
    foot = 6 * s if big else 4
    for y in range(int(17 * s)):
        t = y / (17 * s)
        half = (9.5 - 4.6 * t**0.7 - (4 * max(0, t - 0.8) * 5 * 0.4)) * s * (1.12 if t < 0.1 else 1)
        yy = int(foot + y)
        p.rect(int(cx - half), yy, int(half * 2), 1, k["m"])
        p.rect(int(cx - half * 0.7), yy, max(1, int(half * 0.45)), 1, k["l"])
        p.rect(int(cx - half * 0.6), yy, max(1, int(half * 0.15)), 1, k["h"])
        p.rect(int(cx + half * 0.55), yy, max(1, int(half * 0.45)), 1, k["d"])
    for t in (0.1, 0.62):
        p.rect(int(cx - 9.5 * s * (1 - t * 0.45)), int(foot + 17 * s * t), int(19 * s * (1 - t * 0.45)), max(1, int(s)), k["d"])
    p.oval(cx, foot - s, 2 * s, 2 * s, IRON["l"])
    p.rect(int(cx - s), int(foot + 17 * s), max(2, int(2 * s)), h, WOOD_["m"] if not big else IRON["m"])
    return p.done()


def ladder(tall=176):
    p = Pen(16, tall)
    p.rect(1, 0, 3, tall, WOOD_["m"])
    p.rect(12, 0, 3, tall, WOOD_["m"])
    for y in range(6, tall - 2, 9):
        if y % 45 != 6 or y < 20:
            p.rect(3, y, 10, 2, WOOD_["l"])
    return p.done()


def plank_posts():
    """What holds the plank up in front of the mill's wheel, out of the pond."""
    p = Pen(48, 120)
    for x in (5, 38):
        p.beam(x, 0, 6, 120)
    p.line(9, 74, 38, 108, WOOD_["m"], 3)
    p.line(38, 74, 9, 108, WOOD_["m"], 3)
    p.rect(3, 68, 42, 5, WOOD_["m"])
    p.rect(3, 72, 42, 1, WOOD_["l"])
    return p.done()


def hut():
    """A watcher's shelter: three boards and a roof."""
    p = Pen(108, 84)
    for x in (6, 96):
        p.beam(x, 0, 6, 62)
    for y in range(0, 26, 7):
        p.beam(12, y, 84, 6)
    p.poly([(0, 58), (54, 82), (108, 58), (108, 63), (54, 83), (0, 63)], WOOD_["m"])
    p.line(1, 60, 54, 81, WHITE, 4)
    p.line(54, 81, 107, 60, BLUE, 4)
    p.line(30, 60, 30, 50, IRON["l"])
    p.rect(26, 40, 9, 11, IRON["m"])
    return p.done()


# --- The village ----------------------------------------------------------


def chimney():
    p = Pen(34, 44)
    for y in range(36):
        for x in range(5, 29):
            seam = y % 6 == 0 or (x + (y // 6) % 2 * 5) % 10 == 0
            p.rect(x, y, 1, 1, rgb("38243a") if seam else rgb("7a4a4c") if (x * 3 + y // 6 * 5) % 7 else rgb("925d56"))
    p.rect(3, 34, 28, 5, STONE_["m"])
    p.snow(3, 39, 28, 4)
    return p.done()


def roof_low():
    """The top of a roof that has gone under."""
    p = Pen(124, 40)
    for y in range(0, 34, 6):
        half = 60 - y * 1.6
        for x in range(int(62 - half), int(62 + half), 8):
            p.rect(x, y, 7, 6, rgb("4a3550") if (x // 8 + y) % 3 else rgb("5c4460"))
            p.rect(x, y, 7, 1, rgb("241a30"))
    p.poly([(4, 4), (56, 38), (68, 38), (119, 4), (112, 6), (66, 33), (58, 33), (12, 6)], WHITE)
    p.poly([(60, 35), (66, 35), (112, 5), (104, 6)], BLUE)
    return p.done()


def brick(p, x0, x1, y0, y1):
    for y in range(y0, y1):
        for x in range(x0, x1):
            seam = y % 6 == 0 or (x + (y // 6) % 2 * 6) % 12 == 0
            p.rect(x, y, 1, 1, rgb("33233a") if seam else rgb("74494c") if (x // 12 * 3 + y // 6 * 5) % 4 else rgb("8d5b56"))


def oven():
    p = Pen(76, 76)
    brick(p, 2, 74, 0, 52)
    brick(p, 28, 50, 52, 76)
    p.poly([(18, 6), (18, 26), (28, 36), (50, 36), (60, 26), (60, 6)], rgb("0d0a16"))
    p.beam(0, 52, 76, 5)
    p.rect(14, 2, 50, 4, STONE_["l"])
    return p.done()


def counter():
    p = Pen(76, 26)
    p.rect(2, 0, 72, 21, WOOD_["m"])
    for x in range(8, 72, 16):
        p.rect(x, 3, 12, 15, WOOD_["d"])
        p.rect(x + 1, 4, 10, 13, WOOD_["m"])
    p.beam(0, 21, 76, 4)
    return p.done()


def shelves(full=False):
    p = Pen(58, 60)
    for x in (0, 54):
        p.rect(x, 0, 4, 60, WOOD_["m"] if not full else rgb("8a6650"))
    for i, y in enumerate((8, 24, 40, 56)):
        p.beam(0, y, 58, 3)
        for x in range(6, 52, 11):
            if full:
                p.oval(x + 4, y + 6, 5, 3, EMBER["o"])
                p.oval(x + 3, y + 7, 3, 1, EMBER["y"])
            elif (x + i * 7) % 5 == 0:
                p.rect(x, y + 3, 6, 4, CLOTH[3])
    return p.done(None if full else LINE)


def glass_furnace():
    """Where they blew the lamps: a dome of brick, with a mouth in each side to put the pipe in at."""
    p = Pen(112, 92)
    brick(p, 4, 108, 0, 34)
    for y in range(34, 78):
        half = 52 * math.sqrt(max(0.0, 1 - ((y - 34) / 46) ** 2))
        brick(p, int(56 - half), int(56 + half), y, y + 1)
    p.rect(46, 74, 20, 18, rgb("3a2a3a"))
    p.rect(44, 88, 24, 4, rgb("5a4152"))
    for x in (28, 84):
        p.oval(x, 42, 11, 10, rgb("5a4152"))
        p.oval(x, 42, 8, 7, rgb("140f22"))
    p.rect(42, 0, 28, 22, rgb("5a4152"))
    p.rect(46, 0, 20, 18, rgb("140f22"))
    for x in range(0, 112, 8):
        p.rect(x, 33, 7, 3, rgb("6d5364"))
    return p.done()


def lamp_glasses(whole=(0, 1, 3)):
    """What came out of it, along a plank: a chimney for every lamp in the valley, and some of them whole."""
    p, glass = Pen(64, 34), rgb("9fc4e8")
    p.beam(0, 8, 64, 3)
    p.rect(4, 0, 3, 9, WOOD_["m"])
    p.rect(57, 0, 3, 9, WOOD_["m"])
    for i, x in enumerate(range(5, 60, 12)):
        tall = 18 if i in whole else 6
        p.oval(x + 4, 16, 4, 5, rgb("5b83b4"))
        p.rect(x + 2, 11, 5, tall, rgb("5b83b4"))
        p.rect(x + 2, 12, 1, tall - 2, glass)
        if i not in whole:
            p.rect(x + 5, 17, 1, 3, glass)
    return p.done()


def barrel():
    p = Pen(26, 32)
    p.oval(13, 16, 12, 16, WOOD_["d"])
    p.oval(12, 16, 9, 15, WOOD_["m"])
    p.rect(6, 4, 3, 24, WOOD_["l"])
    p.rect(1, 7, 24, 2, STONE_["d"])
    p.rect(1, 22, 24, 2, STONE_["d"])
    p.rect(4, 29, 18, 2, WOOD_["l"])
    return p.done()


def desk():
    p = Pen(34, 24)
    p.poly([(2, 16), (30, 19), (30, 22), (2, 19)], WOOD_["l"])
    p.rect(5, 0, 3, 17, WOOD_["m"])
    p.rect(26, 0, 3, 19, WOOD_["m"])
    p.beam(0, 7, 12, 3)
    return p.done()


def blackboard(chalked=False):
    p = Pen(62, 38)
    if not chalked:
        p.rect(0, 0, 62, 38, WOOD_["m"])
        p.rect(3, 3, 56, 32, rgb("1f2f36"))
        p.rect(3, 3, 56, 1, rgb("4d6068"))
        return p.done()
    white = rgb("f4f0e6")  # the last lesson: keep still, keep dark
    p.poly([(12, 8), (27, 28), (34, 18), (40, 26), (50, 8), (48, 8), (40, 22), (34, 14), (27, 24), (14, 8)], white)
    for x in (30, 36):
        p.oval(x, 13, 1, 1, white)
    p.rect(8, 5, 46, 1, white)
    return p.done(None)


def stove():
    p = Pen(38, 86)
    p.rect(15, 40, 7, 46, IRON["m"])
    p.rect(15, 40, 1, 46, IRON["l"])
    p.rect(4, 6, 30, 34, IRON["m"])
    p.rect(4, 6, 2, 34, IRON["l"])
    p.beam(2, 38, 34, 4, IRON)
    p.rect(9, 12, 20, 16, rgb("0d0a16"))
    p.rect(9, 20, 20, 1, IRON["d"])
    for x in (5, 29):
        p.rect(x, 0, 4, 6, IRON["m"])
    return p.done()


def coats():
    p = Pen(66, 34)
    p.beam(0, 30, 66, 3)
    for i, x in enumerate(range(4, 62, 10)):
        if i == 4:
            p.rect(x + 3, 27, 2, 3, BRASS["l"])
            continue
        c = CLOTH[i % 4]
        p.poly([(x, 8 + i % 3 * 2), (x + 2, 28), (x + 6, 28), (x + 8, 8 + i % 3 * 2)], c)
        p.line(x + 4, 10, x + 4, 26, tuple(int(v * 0.65) for v in c))
    return p.done()


def beacon():
    p = Pen(44, 40)
    p.poly([(4, 22), (10, 8), (34, 8), (40, 22)], IRON["m"])
    p.beam(2, 21, 40, 4, IRON)
    for x in (10, 20, 31):
        p.rect(x, 0, 3, 9, IRON["m"])
    for x in (8, 18, 27):
        p.line(x, 26, x + 9, 29, rgb("29242f"), 4)
    return p.done()


def well():
    p = Pen(50, 58)
    p.rect(4, 0, 42, 18, STONE_["m"])
    for x in range(4, 46, 9):
        p.rect(x, 0, 1, 18, STONE_["d"])
    p.rect(4, 9, 42, 1, STONE_["d"])
    p.beam(2, 17, 46, 4, STONE_)
    for x in (7, 40):
        p.rect(x, 20, 3, 26, WOOD_["m"])
    p.poly([(0, 42), (25, 56), (50, 42)], WOOD_["m"])
    if not Pen.bare:
        p.poly([(0, 44), (25, 58), (50, 44), (25, 52)], WHITE)
    return p.done()


def long_table():
    p = Pen(132, 26)
    p.beam(0, 19, 132, 5)
    for x in (10, 64, 118):
        p.rect(x, 0, 5, 19, WOOD_["m"])
    p.beam(4, 7, 124, 3)
    return p.done()


def banners():
    p = Pen(96, 76)
    p.beam(0, 73, 96, 3)
    for i, x in enumerate((6, 38, 70)):
        c = CLOTH[(i + 1) % 3]
        p.rect(x, 16, 20, 57, c)
        p.poly([(x, 16), (x, 6), (x + 10, 15), (x + 19, 6), (x + 19, 16)], c)
        p.rect(x, 8, 2, 65, tuple(int(v * 0.7) for v in c))
        p.poly([(x + 10, 34), (x + 15, 44), (x + 10, 56), (x + 5, 44)], BRASS["l"])
        p.oval(x + 10, 44, 2, 4, BRASS["h"])
    return p.done()


def tower_hut():
    p = Pen(150, 156)
    for y in range(0, 92, 8):
        p.beam(14, y, 122, 8)
    for x in (10, 134):
        p.beam(x, 0, 7, 96)
    p.rect(58, 0, 30, 46, rgb("14101e"))
    p.beam(54, 46, 38, 4)
    for x in (26, 104):
        p.rect(x, 40, 20, 24, rgb("14101e"))
        p.rect(x + 9, 40, 2, 24, WOOD_["m"])
        p.snow(x - 1, 38, 22, 4)
    p.poly([(0, 92), (75, 152), (150, 92), (150, 98), (75, 155), (0, 98)], WOOD_["m"])
    p.poly([(2, 94), (75, 151), (148, 94)], rgb("3b2a3c"))
    p.line(1, 96, 75, 153, WHITE, 7)
    p.line(75, 153, 149, 96, BLUE, 7)
    p.beam(38, 74, 5, 18)
    return p.done()


def spyglass():
    p = Pen(34, 34)
    p.line(16, 18, 8, 0, WOOD_["m"], 2)
    p.line(16, 18, 24, 0, WOOD_["m"], 2)
    p.line(16, 18, 16, 0, WOOD_["d"], 2)
    p.line(4, 17, 22, 25, BRASS["m"], 5)
    p.line(20, 24, 31, 29, BRASS["l"], 7)
    return p.done()


def spyglass_down():
    """Where it came down, and as it came down."""
    p = Pen(38, 24)
    p.line(24, 3, 36, 9, WOOD_["m"], 2)
    p.line(24, 3, 33, 1, WOOD_["d"], 2)
    p.line(20, 4, 9, 1, WOOD_["m"], 2)
    p.line(8, 5, 20, 13, BRASS["l"], 7)
    p.line(20, 13, 32, 20, BRASS["m"], 5)
    p.snow(4, 9, 8)
    p.snow(22, 17, 6)
    return p.done()


def wreck():
    """Some of what the watch was built on."""
    p = Pen(84, 30)
    stone = [rgb(c) for c in ("1f1d4a", "302e66", "444484")]
    for x, y, r in ((12, 4, 11), (30, 6, 14), (52, 4, 12), (70, 3, 9), (42, 12, 9)):
        p.oval(x, y, r, r * 0.8, stone[0])
        p.oval(x - 1, y + 1, r - 2, r * 0.66, stone[1])
        p.oval(x - 3, y + 3, r * 0.45, r * 0.3, stone[2])
    p.line(4, 2, 26, 22, WOOD_["m"], 3)
    p.line(40, 4, 72, 17, WOOD_["m"], 3)
    p.line(58, 2, 50, 27, WOOD_["d"], 3)
    p.snow(6, 11, 13)
    p.snow(24, 17, 15)
    p.snow(47, 13, 12)
    p.snow(65, 9, 11)
    return p.done()


# --- Where it has been ----------------------------------------------------

BARK, RAW = {"d": rgb("1b1d3a"), "m": rgb("2c3058"), "l": rgb("454c80")}, {"m": rgb("a8795a"), "l": rgb("dcb088"), "h": rgb("f6dcb4")}
NEEDLES = ["1c2550", "2c3a70", "d3e2f8"]


def turned(image, degrees, keep=1.0):
    """A picture, tipped over, and as much of it as is out of the snow."""
    out = np.array(Image.fromarray(image).rotate(degrees, 0, expand=True))
    rows, columns = np.where(out[..., 3].any(1))[0], np.where(out[..., 3].any(0))[0]
    out = out[rows[0] : rows[-1] + 1, columns[0] : columns[-1] + 1]
    return out[: max(1, int(out.shape[0] * keep))]


def pine_snapped(tall=58, seed=31):
    """What is left standing of one: the wood is still white where it went."""
    rng = np.random.default_rng(seed)
    p = Pen(46, tall + 24)
    for y in range(tall):
        half = 7.5 - y / tall * 2.6 + (3 - y if y < 3 else 0)
        for x in range(int(23 - half), int(23 + half) + 1):
            side = (x - 23) / half
            p.rect(x, y, 1, 1, BARK["l"] if side < -0.55 else BARK["d"] if side > 0.35 or (y * 5 + x * 3) % 13 == 0 else BARK["m"])
    for x in range(18, 28):  # splinters
        high = int(3 + rng.random() * 17 * (1 - abs(x - 21) / 9))
        p.rect(x, tall - 3, 1, high, RAW["l"] if x % 3 else RAW["m"])
        p.rect(x, tall - 3 + high, 1, 1, RAW["h"])
    for y in range(14, tall - 6, 11):
        way = 1 if rng.random() > 0.5 else -1
        long_ = 6 + int(rng.random() * 9)
        p.line(23 + way * 5, y, 23 + way * (6 + long_), y - 3, BARK["m"], 2)
        p.snow(23 + way * (6 + long_) - (0 if way < 0 else long_ - 2), y - 2, long_ - 2, 1)
    return p.done()


def pine_felled(tall=132, seed=33):
    """Laid flat, all of them away from the same place, and half of each driven in."""
    rng = np.random.default_rng(seed)
    tree = np.rot90(pine(tall, ["161d42", "2c3a70", "3a4a86"], rng), -1)[:, ::1]  # its tip to the right
    high = int(tree.shape[0] * 0.66)
    tree = np.array(Image.fromarray(tree).resize((tree.shape[1], high), 0))
    tree = tree[: int(high * 0.74)]
    there = tree[..., 3] > 0
    for x in range(tree.shape[1]):  # snow has not had time to lie on it: only what it had on
        rows = np.where(there[:, x])[0]
        if len(rows) and rng.random() < 0.8:
            tree[rows[0] : rows[0] + 2 + (x * 7 % 5 < 2), x, :3] = WHITE
    p = Pen(tree.shape[1] + 14, tree.shape[0] + 2)
    p.image.alpha_composite(Image.fromarray(tree), (14, 2))
    for y in range(3, 14):
        long_ = int(4 + rng.random() * 11)
        p.rect(17 - long_, y, long_ + 8, 1, RAW["l"] if y % 3 else RAW["m"])
        p.rect(17 - long_, y, 1, 1, RAW["h"])
    return p.done()


def pine_whole(tall=112):
    return pine(tall, NEEDLES, np.random.default_rng(35))


def heave(wide, tall, seed):
    """Frozen ground, pushed up on its edge by something put down beside it."""
    rng = np.random.default_rng(seed)
    out = Image.new("RGBA", (wide, tall))
    rock = [rgb(c) for c in ("162245", "21335c", "314a76", "456490", "5f82ab")]
    many = 2
    for k in range(many):  # slabs of it, as thick as they were deep, the snow still on what was their top
        long_, thick = int(tall * (0.92 - k * 0.2 + rng.random() * 0.12)), int(tall * (0.46 + rng.random() * 0.1))
        slab = Pen(long_, thick + 6)
        edge = smooth_noise(rng, long_, 9) * 5
        for x in range(long_):
            for y in range(int(edge[x]), thick):
                seam = (x + y * 0.4 + (y // 7) * 5) % 17 < 1.4 or (y + int(edge[x] * 0.6)) % 9 == 0
                slab.rect(x, y, 1, 1, rock[0] if seam else rock[min(3, 1 + int(y / thick * 2.6 + (x * 13 + y * 7) % 10 / 16))])
            slab.rect(x, thick - 1, 1, 2 + int(edge[x] / 3), WHITE)
            slab.rect(x, thick - 3, 1, 2, BLUE)
        leaning = np.array(Image.fromarray(slab.done()).rotate(30 + k * 20 + rng.random() * 8, 0, expand=True))
        out.alpha_composite(Image.fromarray(leaning), (int(min(wide - leaning.shape[1], max(0, wide * (0.02 + k * 0.5 / many)))), max(0, tall - leaning.shape[0] + 8)))
    p = Pen(wide, tall)
    p.image, p.d = out, ImageDraw.Draw(out)
    for _ in range(int(wide / 6)):  # and what broke small
        x, r = 6 + rng.random() * (wide - 12), 2 + rng.random() * 4
        p.oval(x, r * 0.5, r, r * 0.8, rock[2])
        p.oval(x, r * 0.5 + 1.5, r * 0.8, r * 0.5, WHITE)
    return p.done(None)


def kiln():
    """Wood, stacked, and earth over it, and a fire let in at the bottom to take all winter. It has been trodden on."""
    p = Pen(150, 84)
    rng = np.random.default_rng(37)
    for x in range(150):
        high = int(72 * max(0, 1 - abs((x - 75) / 72) ** 2.3) ** 0.62)
        for y in range(high):
            deep = (high - y) / 9 + rng.random() * 0.7
            p.rect(x, y, 1, 1, rgb(("5b4a5c", "463a50", "352c44", "281f37")[min(3, int(deep))]))
    for x in range(12, 139, 13):  # turfs
        high = int(72 * max(0, 1 - abs((x - 75) / 72) ** 2.3) ** 0.62)
        p.line(x, 2, 75 + (x - 75) * 0.7, high - 6, rgb("241c33"))
    for y in range(5, 34, 7):  # where one side of it has come down: the stack
        for x in range(56 + y // 5, 96 - y // 4, 8):
            p.oval(x, y, 3.6, 3.2, rgb("17101f"))
            p.oval(x, y, 2, 1.8, rgb("3a2430"))
    return p.done()


def kiln_glow():
    """What is alight in it: the ends of the logs, and every crack."""
    out = np.zeros((84, 150, 4), dtype=np.uint8)
    rng = np.random.default_rng(38)
    ys, xs = np.mgrid[0:84, 0:150]
    for y in range(5, 34, 7):
        for x in range(56 + y // 5, 96 - y // 4, 8):
            hot = rng.random()
            far = np.hypot(xs - x, (83 - ys) - y)
            for r, c in ((3.4, "d"), (2.5, "r"), (1.7, "o"), (0.9, "y")):
                out[far < r * (0.7 + hot * 0.4)] = (*EMBER[c], 255)
    for start, way in ((58, -1), (92, 1), (70, -0.4), (84, 0.5)):
        x, y = float(start), 34.0
        while 3 < y < 66:
            for k, c in ((-1, "d"), (1, "r"), (0, "o")):
                put(out, int(x) + k, int(83 - y), EMBER[c])
            x += way * rng.random() * 2.2 + (rng.random() - 0.5) * 2
            y += 1 if rng.random() > 0.25 else 0
            if abs(x - 75) > 60 or 83 - y < 14 + abs(x - 75) * 0.35:
                break
    return out


def logs():
    """Cut to a length, and split, and stacked to dry; for next time."""
    p = Pen(70, 40)
    rng = np.random.default_rng(39)
    for x in (2, 63):
        p.beam(x, 0, 5, 38)
    for row in range(5):
        for k in range(8 - (row == 4) * 3):
            x, y = 11 + k * 6.6 + (row % 2) * 2.4, 3.5 + row * 6.3
            if x > 61:
                continue
            p.oval(x, y, 3.4, 3.2, WOOD_["d"])
            p.oval(x, y, 2.6, 2.4, WOOD_["l"] if rng.random() > 0.3 else WOOD_["m"])
            p.oval(x, y, 1, 0.9, WOOD_["h"])
    return p.done()


def roots(tall=58, seed=40):
    """From under a wood that is not standing any more."""
    tree = bare_tree(np.random.default_rng(seed), tall, "3a3350", 0.1)
    pale = bare_tree(np.random.default_rng(seed), tall, "5a5078", 0.1)
    out = pale.copy()
    lower = np.zeros_like(tree)
    lower[:, 1:] = tree[:, :-1]
    out[lower[..., 3] > 0] = lower[lower[..., 3] > 0]
    return out[::-1]


def window_lamp():
    """The one pane in the north with no frost on it, and why."""
    p = Pen(48, 50)
    p.rect(3, 6, 42, 42, WOOD_["m"])
    p.rect(6, 9, 36, 36, rgb("16254a"))
    for x, y in ((12, 38), (34, 33), (28, 41), (9, 26), (38, 40)):
        p.rect(x, y, 1, 1, rgb("9db4de"))
    for x, y, r in ((6, 44, 6), (41, 44, 7), (41, 12, 5), (7, 11, 6)):
        p.oval(x, y, r, r - 1, BLUE)
    p.rect(0, 44, 3, 6, rgb("00000000"[:6]))
    p.rect(23, 9, 2, 36, WOOD_["m"])
    p.rect(6, 27, 36, 2, WOOD_["m"])
    for y0, y1, x0, x1 in ((48, 50, 0, 48), (0, 6, 0, 48)):
        p.rect(x0, y0, x1 - x0, y1 - y0, (0, 0, 0))
    out = np.array(p.image)
    out[:2, :, 3] = 0
    out[-6:, :, 3] = 0
    out[2:8, :3, 3] = 0
    q = Pen(48, 50)
    q.image = Image.fromarray(out)
    q.d = ImageDraw.Draw(q.image)
    q.beam(1, 4, 46, 4)
    q.rect(20, 8, 9, 2, BRASS["m"])
    q.rect(21, 10, 7, 9, EMBER["y"])
    q.rect(23, 11, 3, 6, EMBER["w"])
    q.rect(20, 19, 9, 2, BRASS["l"])
    q.arc(24, 21, 4, 5, 180, 360, BRASS["m"])
    return q.done()


# --- As it was ------------------------------------------------------------

LIT, PALE_, SOFT, DEEP = rgb("ffffff"), rgb("d8d8d8"), rgb("a4a4a4"), rgb("6c6c6c")


def supper():
    p = Pen(56, 24)
    for x in (6, 22, 38):
        p.oval(x + 4, 2, 5, 2, PALE_)
        p.oval(x + 4, 4, 3, 1, SOFT)
    p.rect(30, 0, 2, 12, LIT)
    p.oval(31, 15, 2, 4, LIT)
    p.rect(47, 0, 6, 8, SOFT)
    for x in (10, 26, 42):  # steam
        for k in range(4):
            p.rect(int(x + math.sin(k * 1.8) * 2), 8 + k * 3, 2, 2, DEEP)
    return p.done(None)


def quilt():
    p = Pen(50, 14)
    for x in range(0, 50, 7):
        for y in range(0, 12, 6):
            p.rect(x, y, 7, 6, (LIT, SOFT, PALE_, DEEP)[(x // 7 + y // 6 * 2) % 4])
    return p.done(None)


def bread():
    p = Pen(66, 18)
    for x in range(4, 60, 13):
        p.oval(x + 5, 5, 6, 5, PALE_)
        p.line(x + 3, 6, x + 5, 9, SOFT)
        p.line(x + 6, 5, x + 8, 8, SOFT)
    return p.done(None)


# --- Who was here ---------------------------------------------------------


def person(size=1.0, lean=0.0, hands=((7, 26), (-6, 24)), legs=((3, 0), (-3, 0)), coat=(8, 11), hood=False, hat=None, scarf=True, skirt=False, sit=0, look=0.0, extra=None, wide=56, tall=66):
    """Someone, from where their parts are: feet at the bottom middle, facing right. No face."""
    p = Pen(wide, tall)
    cx, s = wide / 2, size
    hip = ((19 - sit) * s) if not skirt else (12 - sit) * s
    top = hip + (22 if not skirt else 28) * s
    lx = lean * s
    px = lambda x: cx + x * s  # noqa: E731
    for i, (fx, fy) in enumerate(reversed(legs)):  # the far leg first
        tone = SOFT if i else DEEP
        knee = (px(fx * 0.7 + 1.5 + (sit * 0.5 if sit else 0)), hip * 0.55 + fy * s)
        p.line(px((-1.5, 1.5)[i]), hip, *knee, tone, max(2, int(4 * s)))
        p.line(*knee, px(fx), fy * s + 1, tone, max(2, int(4 * s)))
        p.rect(int(px(fx) - 2 * s), int(fy * s), max(3, int(6 * s)), max(2, int(2.4 * s)), DEEP)
    shoulder = (px(lx * 0.8), top - 3 * s)
    far, near = hands[1], hands[0]
    p.line(shoulder[0] - 2 * s, shoulder[1], px(far[0]), far[1] * s, DEEP, max(2, int(4 * s)))
    low = hip - (7 if not skirt else 11) * s
    p.poly([(px(-coat[1] * 0.62), low), (px(lx - coat[0] * 0.6), top - 1), (px(lx + coat[0] * 0.6), top - 1), (px(coat[1] * 0.62), low)], SOFT)
    p.poly([(px(coat[1] * 0.1), low), (px(lx + coat[0] * 0.1), top - 1), (px(lx + coat[0] * 0.6), top - 1), (px(coat[1] * 0.62), low)], PALE_)
    p.line(px(-coat[1] * 0.6), low, px(coat[1] * 0.6), low, DEEP)
    hx, hy = px(lx * 1.25 + look * 1.6), top + 5 * s + (look * 1.2)
    r = 4.7 * s
    if hood:
        p.oval(hx - 1 * s, hy, r + 1.6 * s, r + 1.8 * s, SOFT)
    p.oval(hx + 0.5 * s, hy, r, r + 0.5 * s, PALE_ if not hood else DEEP)
    if hood:
        p.oval(hx + 1.6 * s, hy - 0.3 * s, r * 0.72, r * 0.8, LIT)
    if hat == "cap":
        p.rect(int(hx - r), int(hy + r * 0.3), int(r * 2.4), max(2, int(3 * s)), SOFT)
        p.rect(int(hx - r * 0.8), int(hy + r * 0.6), int(r * 1.7), max(2, int(3 * s)), DEEP)
    elif hat == "brim":
        p.rect(int(hx - r * 1.7), int(hy + r * 0.45), int(r * 3.5), max(1, int(2 * s)), DEEP)
        p.rect(int(hx - r * 0.9), int(hy + r * 0.6), int(r * 1.9), max(2, int(6 * s)), SOFT)
    elif hat == "bun":
        p.oval(hx - r * 0.9, hy + r * 0.7, 2.4 * s, 2.4 * s, SOFT)
        p.arc(hx, hy, r, r, 180, 330, DEEP, 2)
    elif hat == "puff":
        p.oval(hx, hy + r * 0.8, r * 1.1, r * 0.6, SOFT)
        p.oval(hx, hy + r * 1.6, 1.8 * s, 1.8 * s, LIT)
    if scarf:
        p.rect(int(px(lx) - 4 * s), int(top - 1.5 * s), int(9 * s), max(2, int(3 * s)), LIT)
    if extra:
        extra(p, px, s, top)
    p.line(shoulder[0] + 1 * s, shoulder[1], px(near[0]), near[1] * s, PALE_, max(2, int(4 * s)))
    p.oval(px(near[0]), near[1] * s, 1.8 * s, 1.8 * s, LIT)
    return p.done(None)


def bucket(p, px, s, top):
    x, y = px(12), 20 * s
    p.poly([(x - 5 * s, y), (x - 6 * s, y + 9 * s), (x + 6 * s, y + 9 * s), (x + 5 * s, y)], SOFT)
    p.oval(x, y + 9 * s, 6 * s, 2 * s, LIT)
    p.arc(x, y + 10 * s, 6 * s, 7 * s, 180, 360, DEEP)


def bundle(p, px, s, top):
    p.oval(px(-7), top - 1, 8 * s, 7 * s, SOFT)
    p.line(px(-12), top + 3, px(2), top - 9, DEEP, 2)


def cane(p, px, s, top):
    p.line(px(11), 1, px(10), 25 * s, DEEP, 2)


def long_pole(p, px, s, top):
    p.line(px(9), 12 * s, px(17), 62 * s, DEEP, 2)
    p.oval(px(17), 62 * s, 2, 3, LIT)


def lamp_held(p, px, s, top):
    p.rect(int(px(9)), int(21 * s), 6, 8, SOFT)
    p.rect(int(px(9)) + 1, int(21 * s) + 1, 4, 5, LIT)


def rope(p, px, s, top):
    p.line(px(6), 18 * s, px(6), 65, SOFT, 1)


def small_ear(p, px, s, top):
    p.line(px(4), top + 1, px(9), top + 7, PALE_, 2)


def with_hare(p, px, s, top):
    small = Image.fromarray(hare(False, legs=((1.5, 3, 1.5, 6), (-2.5, 3, -3, 6)), eye="shut")).resize((HARE * 3 // 4, HARE * 3 // 4), 0)
    grey = np.array(small)
    grey[..., :3] = np.maximum(grey[..., :3].mean(-1, keepdims=True), 120).astype(np.uint8)
    p.image.alpha_composite(Image.fromarray(grey), (int(px(5)), p.h - 34))


def child(**more):
    base = dict(size=0.66, hat="puff", coat=(9, 13))
    return person(**{**base, **more})


def sleeping():
    p = Pen(56, 66)
    p.oval(10, 5, 4, 4, PALE_)
    p.oval(9, 7, 4, 2, SOFT)
    p.poly([(14, 0), (16, 8), (34, 9), (44, 4), (46, 0)], SOFT)
    p.line(17, 7, 34, 8, LIT)
    return p.done(None)


def couple():
    p = Pen(56, 66)
    a = person(hands=((4, 24), (-5, 22)), hat="brim", lean=1)
    b = person(size=0.94, hands=((5, 30), (-4, 26)), hat="bun", skirt=True, lean=-1)[:, ::-1]
    out = np.zeros_like(np.array(p.image))
    paste(out, a, -9, 0)
    paste(out, b, 9, 0)
    return out


def hand_in_hand():
    out = np.zeros((66, 56, 4), dtype=np.uint8)
    paste(out, child(hands=((-8, 27), (5, 18)), legs=((5, 0), (-5, 0))), 12, 0)
    paste(out, person(hands=((7, 22), (-6, 22)), legs=((6, 0), (-6, 0)), hat="bun", skirt=True, lean=2), -8, 0)
    return out


def shades():
    """Everyone, by what they are doing."""
    stride = dict(legs=((8, 0), (-7, 1)), lean=3)
    return {
        "keeper-kneel": person(sit=13, legs=((6, 0), (-9, 0)), hat="bun", hands=((15, 12), (13, 10)), lean=6, look=1, extra=with_hare),
        "keeper-stand": person(hat="bun", skirt=True, hands=((5, 23), (3, 22)), look=0.6),
        "keeper-work": person(hat="bun", skirt=True, hands=((13, 27), (10, 25)), lean=3, look=0.6),
        "keeper-window": person(hat="bun", skirt=True, hands=((13, 34), (-4, 22)), lean=1, extra=lamp_held),
        "child-sleep": sleeping(),
        "child-wave": child(hands=((9, 46), (-7, 22))),
        "child-stand": child(hands=((6, 22), (-6, 22))),
        "child-sit": child(sit=6, legs=((8, 1), (6, 0)), hands=((9, 24), (6, 22))),
        "child-shush": child(hands=((4, 38), (-6, 22))),
        "walk-bundle": person(hat="cap", hands=((-3, 40), (6, 22)), extra=bundle, **stride),
        "walk-stick": person(hood=True, hands=((10, 26), (-5, 22)), extra=cane, legs=((5, 0), (-5, 0)), lean=5),
        "walk-hand": hand_in_hand(),
        "lamplighter": person(hat="brim", hands=((10, 28), (9, 20)), extra=long_pole, look=0.5),
        "cart-push": person(hat="cap", hands=((15, 26), (14, 23)), legs=((3, 0), (-12, 0)), lean=9),
        "cart-pull": person(hood=True, hands=((-13, 24), (-12, 21)), legs=((10, 0), (-6, 0)), lean=7),
        "couple": couple(),
        "listen": person(hat="cap", hands=((6, 45), (-6, 23)), look=0.8, extra=small_ear),
        "tie-bell": person(hood=True, hands=((8, 52), (4, 50)), look=1.6),
        "ringer": person(hat="cap", hands=((6, 48), (6, 38)), lean=-2, look=1.4, extra=rope),
        "ringer-stand": person(hat="cap", hands=((6, 22), (-6, 22))),
        "shush": person(hood=True, hands=((4, 43), (-6, 23)), look=0.4),
        "look-up": person(hat="brim", hands=((7, 22), (-6, 22)), look=2.0),
        "baker": person(hat="puff", coat=(11, 15), hands=((9, 24), (8, 21)), extra=bucket),
        "bucket": person(hood=True, hands=((11, 29), (9, 27)), lean=3, extra=bucket),
        "teacher": person(hat="bun", skirt=True, hands=((11, 29), (9, 27)), lean=2, extra=bucket),
        "watcher": person(hat="brim", sit=8, legs=((9, 0), (7, 0)), hands=((9, 24), (4, 20)), look=0.8),
    }


# --- Left behind ----------------------------------------------------------


def tally():
    """Days, scored on a wall in fives, until whoever it was left off."""
    p = Pen(58, 34)
    chalk = (rgb("8c86a6"), rgb("6f6a8c"))
    for row in range(3):
        for five in range(4 if row else 5):
            if row == 0 and five > 1:
                continue
            x, y = 1 + five * 11, 2 + row * 11
            strokes = 2 if (row, five) == (0, 1) else 4
            for i in range(strokes):
                p.line(x + i * 2, y, x + i * 2 + (i + five) % 2, y + 7, chalk[(i + row) % 2])
            if strokes == 4:
                p.line(x - 1, y + 1, x + 8, y + 6, chalk[0])
    return p.done(None)


def apples():
    """Trays of them, each in its paper."""
    p = Pen(60, 44)
    for x in (0, 56):
        p.rect(x, 0, 4, 44, WOOD_["m"])
        p.rect(x, 0, 1, 44, WOOD_["l"])
    paper = (rgb("b9b3a6"), rgb("938d8a"), rgb("d8d1bd"))
    for i, y in enumerate((4, 17, 30)):
        p.beam(0, y, 60, 3)
        for k, x in enumerate(range(7, 54, 7)):
            if (k * 5 + i * 3) % 11 == 4:
                continue
            p.oval(x, y + 5, 3, 2, paper[(k + i) % 2])
            p.rect(x - 1, y + 7, 2, 1, paper[2])
            p.rect(x - 2, y + 5, 1, 1, paper[2])
    p.oval(28, 22, 3, 2, rgb("a8433c"))  # and the one that was opened
    p.rect(29, 23, 2, 2, rgb("e8dcb4"))
    return p.done()


def string_wall():
    """A cord along the wall, through a nail here and there, with a knot where a door is."""
    p = Pen(112, 14)
    cord = rgb("8f7f6a")
    for x in range(112):
        up = 9 - round(5 * (1 - ((x % 28 - 14) / 14) ** 2))
        p.rect(x, up, 1, 1, cord)
    for x in range(0, 112, 28):
        p.rect(x, 8, 2, 3, IRON["l"])
    p.rect(69, 3, 3, 3, rgb("b5a282"))
    p.rect(70, 0, 1, 3, cord)
    return p.done(None)


def bricked():
    """A doorway, once: bricked up, and the mortar has run out on the wrong side."""
    p = Pen(46, 60)
    p.beam(0, 0, 5, 58)
    p.beam(41, 0, 5, 58)
    p.beam(0, 54, 46, 6)
    brick(p, 5, 41, 0, 54)
    for x, y, w in ((9, 47, 5), (21, 41, 7), (30, 29, 5), (11, 23, 6), (24, 17, 4), (33, 47, 4)):
        p.rect(x, y, w, 1, rgb("a89a94"))
        p.rect(x + 1, y - 2, 2, 2, rgb("a89a94"))
    return p.done()


def loom():
    """With a cloth in it, all but the last row."""
    p = Pen(56, 56)
    for x in (2, 48):
        p.rect(x, 0, 5, 54, WOOD_["m"])
        p.rect(x, 0, 1, 54, WOOD_["l"])
    for y in (48, 34, 8):
        p.beam(0, y, 56, 4)
    for x in range(9, 47, 2):
        p.rect(x, 12, 1, 36, rgb("8d93b3"))
    for y in range(12, 28):
        for x in range(9, 47):
            p.rect(x, y, 1, 1, rgb("a8433c") if (y // 3 + x // 6) % 3 == 0 else rgb("d8d1bd") if y % 5 == 0 else rgb("56618f"))
    p.rect(9, 28, 23, 1, rgb("d8d1bd"))
    p.rect(30, 27, 7, 2, WOOD_["h"])
    p.beam(14, 0, 28, 3)
    p.rect(18, 3, 3, 5, WOOD_["d"])
    p.rect(36, 3, 3, 5, WOOD_["d"])
    return p.done()


def clocks():
    """Four on a wall, none of them alike, and all of them right about one thing."""
    p = Pen(66, 40)
    for x, y, r, case in ((10, 26, 8, 0), (30, 14, 6, 1), (44, 30, 7, 2), (58, 12, 7, 0)):
        k = (WOOD_["m"], WOOD_["d"], BRASS["m"])[case]
        if case == 0:
            p.rect(x - 7, y - 14, 14, 10, k)
            p.rect(x - 4, y - 12, 8, 7, rgb("0c0a16"))
            p.rect(x, y - 11, 1, 5, BRASS["l"])
        p.oval(x, y, r, r, k)
        p.oval(x, y, r - 2, r - 2, rgb("cfc8b4"))
        a = 5.35 / 12 * 6.283  # twenty past five
        p.line(x, y, round(x + math.sin(a) * (r - 4)), round(y + math.cos(a) * (r - 4)), rgb("2a2438"))
        b = 20 / 60 * 6.283
        p.line(x, y, round(x + math.sin(b) * (r - 3)), round(y + math.cos(b) * (r - 3)), rgb("2a2438"))
    return p.done()


def toys():
    """A box of them, and those that would not go in it."""
    p = Pen(64, 34)
    p.beam(4, 0, 30, 14)
    p.rect(4, 13, 30, 2, WOOD_["h"])
    p.oval(12, 18, 4, 4, rgb("8a5a48"))  # a bear, by its head
    p.rect(8, 21, 2, 2, rgb("8a5a48"))
    p.rect(14, 21, 2, 2, rgb("8a5a48"))
    p.rect(11, 18, 1, 1, rgb("141022"))
    p.rect(14, 18, 1, 1, rgb("141022"))
    p.line(24, 14, 30, 26, WOOD_["l"], 2)  # a sword
    p.line(23, 18, 28, 16, WOOD_["l"], 1)
    p.rect(40, 5, 14, 4, rgb("7f86a6"))  # and a hare on wheels
    p.rect(51, 8, 4, 5, rgb("7f86a6"))
    p.rect(52, 13, 1, 5, rgb("a5abc8"))
    p.rect(54, 13, 1, 5, rgb("a5abc8"))
    p.rect(53, 11, 1, 1, rgb("141022"))
    for x in (42, 52):
        p.oval(x, 2, 2, 2, rgb("a8433c"))
    p.line(56, 7, 63, 1, rgb("8f7f6a"))
    return p.done()


def den_drawing():
    """Three children and what they made, hand in hand, as high as a child gets on a wall."""
    p = Pen(52, 30)
    chalk, faint = rgb("a9a2c4"), rgb("6f6a8c")
    for x, tall in ((3, 11), (12, 14), (42, 9)):
        p.oval(x + 2, tall, 2, 2, chalk)
        p.line(x + 2, 4, x + 2, tall - 2, chalk)
        p.line(x + 2, 4, x, 0, chalk)
        p.line(x + 2, 4, x + 4, 0, chalk)
    for a, b, c, d in ((6, 7, 13, 8), (15, 8, 21, 9), (36, 9, 43, 6)):
        p.line(a, b, c, d, chalk)
    for y, r in ((7, 7), (18, 5)):
        for i in range(40):
            at = i / 40 * 6.283
            p.line(round(28 + math.cos(at) * r), round(y + math.sin(at) * r), round(28 + math.cos(at) * r), round(y + math.sin(at) * r), chalk)
    p.line(26, 19, 26, 19, chalk)
    p.line(30, 19, 30, 19, chalk)
    p.line(26, 16, 30, 16, chalk)
    for x in range(1, 50, 3):  # and snow, or it was meant for that
        p.line(x, 24 + x * 7 % 5, x, 24 + x * 7 % 5, faint)
    return p.done(None)


def den_cups():
    """Four, set out in a row. The last is not empty."""
    p = Pen(40, 12)
    for x in (1, 10, 19):
        p.rect(x, 0, 6, 6, BRASS["m"])
        p.rect(x, 5, 6, 1, BRASS["l"])
        p.rect(x + 1, 5, 4, 1, rgb("141022"))
        p.rect(x + 6, 2, 1, 3, BRASS["m"])
    p.rect(30, 0, 8, 8, BRASS["m"])
    p.rect(30, 7, 8, 1, BRASS["l"])
    p.rect(31, 7, 6, 3, rgb("9cc4e6"))
    p.rect(32, 9, 3, 1, rgb("e2f3ff"))
    return p.done()


def scratches():
    """Where hands went up a wall."""
    p = Pen(20, 60)
    pale = (rgb("8a82a8"), rgb("675f86"))
    for k, (x, y) in enumerate(((2, 2), (9, 17), (1, 31), (8, 45))):
        for i in range(4):
            p.line(x + i * 2, y + i % 2, x + i * 2 + 1, y + 9 + (i * 3) % 4, pale[(i + k) % 2])
    return p.done(None)


def ice_lamp():
    """One that went in with the rest, and only so far down: seen through the ice it is held in."""
    image = blank(24, 28)
    lamp = lantern_lit()
    h, w = lamp.shape[:2]
    image[28 - h :, (24 - w) // 2 : (24 - w) // 2 + w] = lamp
    out = image.astype(float)
    seen = out[..., 3] > 0
    out[seen, :3] = out[seen, :3] * 0.72 + np.array([70, 140, 190]) * 0.28
    for x, y, n in ((3, 4, 6), (17, 8, 5), (6, 19, 4), (15, 22, 6)):  # cracks, and what is caught in them
        for k in range(n):
            out[min(y + k // 2, 27), min(x + k, 23)] = (150, 205, 235, 255)
    return np.clip(out, 0, 255).astype(np.uint8)


def lantern_lit():
    """Set down on a lake bed, and still burning."""
    p = Pen(16, 24)
    p.arc(8, 18, 4, 4, 180, 360, IRON["h"], 1)
    p.rect(3, 13, 10, 2, IRON["l"])
    p.rect(3, 3, 10, 10, EMBER["o"])
    p.rect(5, 4, 6, 7, EMBER["y"])
    p.rect(7, 4, 2, 5, EMBER["w"])
    for x in (3, 12):
        p.rect(x, 3, 1, 10, IRON["m"])
    p.rect(2, 1, 12, 2, IRON["l"])
    return p.done()


def flowers():
    rng = np.random.default_rng(61)
    p = Pen(72, 26)
    for i in range(64):
        x, tall = 3 + rng.random() * 66, 5 + rng.random() * 12
        lean = (rng.random() - 0.5) * 8
        p.line(x, 0, x + lean, tall, rgb(("2f4a30", "45602f", "6f7440")[i % 3]))
        if i % 2 == 0:
            c = ("c9cfae", "8f86ad", "e9ecd2", "6f6a90")[i // 2 % 4]
            p.rect(int(x + lean) - 1, int(tall), 3, 2, rgb(c))
            p.rect(int(x + lean), int(tall) + 2, 1, 1, rgb(c))
    return p.done(None)


def ash():
    """What is left of a fire, tipped out; pale, and fine, and never quite the same grey."""
    p = Pen(60, 20)
    rng = np.random.default_rng(12)
    for i in range(150):
        x = 30 + (rng.random() - 0.5) * 54
        top = 15 * (1 - abs(x - 30) / 30) ** 0.7
        y, r = rng.random() * top, 1.5 + rng.random() * 2.5
        dark, plain, light = (rgb(c) for c in (("343852", "555a75", "7d839c"), ("2c3048", "4a4f6b", "9aa0b4"))[i % 2])
        p.oval(x, max(y, r - 1), r, r * 0.8, dark)
        p.oval(x - 0.4, max(y, r - 1) + 0.7, r * 0.7, r * 0.5, plain)
        p.rect(int(x - r * 0.3), int(max(y, r - 1) + r * 0.4), 2, 1, light)
    return p.done()


def buckets():
    """Put down where there was room, by whoever carried them."""
    p = Pen(64, 26)
    for x, y in ((2, 0), (18, 0), (36, 0), (50, 0), (10, 11), (43, 11)):
        p.poly([(x + 1, y), (x - 1, y + 10), (x + 13, y + 10), (x + 11, y)], IRON["m"])
        p.rect(x + 1, y + 1, 2, 8, IRON["l"])
        p.rect(x - 1, y + 9, 14, 2, IRON["h"])
        p.oval(x + 6, y + 11, 5, 2, rgb("6d7390"))
    return p.done()


def hare_box():
    """Boards, and wool, and a dent in the wool."""
    p = Pen(34, 20)
    p.oval(17, 11, 14, 5, rgb("d9d4cc"))
    p.oval(17, 12, 8, 3, rgb("a9a3ae"))
    p.rect(1, 0, 32, 10, WOOD_["m"])
    for y in (0, 5):
        p.rect(1, y + 4, 32, 1, WOOD_["d"])
        p.rect(1, y + 3, 32, 1, WOOD_["l"])
    for x in (1, 30):
        p.rect(x, 0, 3, 12, WOOD_["l"])
    p.oval(5, 11, 4, 3, rgb("eee9e0"))
    p.oval(29, 11, 4, 3, rgb("c9c3c4"))
    return p.done()


def keepsakes():
    out = {}

    def one(name, draw):
        p = Pen(24, 24)
        draw(p)
        out[name] = p.done()

    def mittens(p):
        for x, c in ((3, CLOTH[0]), (13, CLOTH[1])):
            p.rect(x, 3, 7, 5, WHITE)
            p.rect(x, 8, 7, 8, c)
            p.oval(x + 3, 16, 3, 3, c)
            p.rect(x + 6, 9, 3, 4, c)

    def pole(p):
        p.line(3, 2, 19, 20, WOOD_["l"], 3)
        p.oval(19, 20, 3, 3, BRASS["l"])

    def tongue(p):
        p.rect(10, 9, 3, 13, IRON["l"])
        p.oval(11, 6, 5, 5, IRON["m"])
        p.oval(10, 7, 2, 2, IRON["h"])

    def recipe(p):
        p.poly([(4, 2), (6, 21), (20, 20), (18, 1)], rgb("d9cdb4"))
        for y in range(6, 18, 3):
            p.line(7, y, 16 - y % 4, y, rgb("7a6656"))

    def drawing(p):
        p.poly([(2, 4), (3, 20), (21, 19), (20, 3)], rgb("d9d4cc"))
        p.poly([(5, 6), (11, 16), (18, 6)], rgb("5b6799"))
        p.rect(9, 9, 2, 2, LINE)
        p.rect(13, 9, 2, 2, LINE)

    def worn(p):
        p.arc(11, 12, 8, 7, 0, 360, rgb("a98d62"), 3)
        p.line(17, 7, 21, 2, rgb("a98d62"), 2)
        p.line(17, 7, 18, 1, rgb("cbb389"))

    def lantern(p):
        p.arc(12, 17, 5, 5, 180, 360, IRON["h"], 2)
        p.rect(7, 13, 11, 3, IRON["l"])
        p.rect(7, 4, 11, 9, rgb("222b45"))
        for x in (7, 12, 17):
            p.rect(x, 4, 1, 9, IRON["l"])
        p.rect(11, 5, 3, 2, rgb("4d4b5e"))
        p.rect(6, 2, 13, 2, IRON["l"])

    def candle(p):
        p.rect(9, 4, 6, 14, rgb("e6dcc2"))
        p.rect(13, 4, 2, 14, rgb("b8a98f"))
        p.rect(11, 18, 1, 3, rgb("efe7d4"))
        p.rect(5, 2, 14, 2, BRASS["m"])
        p.rect(5, 3, 14, 1, BRASS["l"])

    def boot(p):
        p.poly([(4, 2), (4, 15), (12, 15), (12, 8), (19, 7), (20, 2)], rgb("6b4a3c"))
        p.rect(3, 13, 10, 3, rgb("a07a5a"))
        p.line(8, 15, 8, 21, rgb("5f9f55"))
        p.line(8, 17, 5, 19, rgb("8cc268"))
        p.oval(8, 21, 2, 2, rgb("e58aa6"))
        p.rect(8, 21, 1, 1, rgb("fff3c4"))

    def glass(p):
        p.oval(12, 11, 8, 8, rgb("1d3a5c"))
        p.arc(12, 11, 8, 8, 0, 360, rgb("8fcbe4"), 1)
        p.oval(12, 9, 3, 3, EMBER["o"])
        p.oval(12, 9, 1, 2, EMBER["w"])
        p.rect(7, 15, 3, 1, rgb("f1f7ff"))

    def loaf(p):
        crust = [rgb(c) for c in ("6b3d24", "a3683a", "cf9a5c")]
        for i, c in enumerate(crust):
            p.oval(10 - i * 0.4, 8 + i * 0.6, 8 - i, 6 - i, c)
            p.oval(17 - i * 0.3, 12 + i * 0.6, 4 - i, 4 - i, c)
        for x in (14, 18):
            p.line(x, 15, x - 3, 21, crust[0], 3)
            p.line(x, 15, x - 3, 20, crust[2], 1)
        p.rect(18, 12, 1, 2, LINE)

    def names(p):
        p.poly([(5, 1), (4, 22), (19, 23), (20, 2)], rgb("d9cdb4"))
        for y in range(5, 21, 2):
            p.line(7, y, 10 + y * 3 % 4, y, rgb("6a5a52"))
            p.line(13, y, 16 + y * 5 % 3, y, rgb("6a5a52"))
        p.rect(7, 3, 9, 1, rgb("8a3d2c"))

    def matches(p):
        p.poly([(3, 6), (3, 14), (17, 17), (20, 13), (20, 6)], rgb("7c4b3c"))
        p.rect(3, 6, 14, 8, rgb("a8623f"))
        p.rect(5, 8, 10, 4, rgb("d9cdb4"))
        p.rect(8, 9, 4, 2, rgb("8a3d2c"))
        p.line(9, 15, 19, 21, rgb("e6dcc2"), 2)
        p.rect(18, 20, 3, 3, EMBER["r"])

    def knitting(p):
        wool, dark = CLOTH[0], rgb("5b3a4a")
        for y in range(2, 14):
            p.rect(4 + (y < 5), y, 13 - (y % 3 == 0), 1, wool if y % 2 else dark)
        for x in range(5, 17, 2):
            p.rect(x, 3, 1, 10, wool)
        p.oval(17, 4, 4, 4, wool)
        p.line(14, 2, 20, 6, dark, 1)
        p.line(2, 14, 21, 17, rgb("d9d4cc"), 1)

    def toy(p):
        p.oval(9, 8, 6, 5, WOOD_["l"])
        p.oval(16, 12, 4, 4, WOOD_["l"])
        p.line(15, 15, 11, 22, WOOD_["l"], 2)
        p.line(17, 15, 17, 20, WOOD_["l"], 2)
        p.rect(4, 2, 4, 4, WOOD_["l"])
        p.rect(12, 2, 3, 4, WOOD_["l"])
        p.rect(4, 5, 5, 6, rgb("5a3a2c"))
        p.rect(17, 12, 1, 2, LINE)

    def list_(p):
        p.poly([(5, 1), (6, 22), (18, 21), (17, 2)], rgb("d9cdb4"))
        for y, wide in ((18, 8), (14, 6), (10, 7), (6, 5)):
            p.rect(8, y, wide, 1, rgb("7a6656"))
            if y > 8:
                p.line(7, y - 1, 8 + wide, y + 1, rgb("a8553a"))
        p.rect(10, 21, 4, 2, IRON["l"])

    for name, draw in (("list", list_), ("matches", matches), ("knitting", knitting), ("toy", toy), ("loaf", loaf), ("names", names), ("boot", boot), ("glass", glass), ("lantern", lantern), ("candle", candle), ("mittens", mittens), ("pole", pole), ("tongue", tongue), ("recipe", recipe), ("drawing", drawing), ("rope", worn)):
        one(name, draw)
    return out


def house_fire():
    """What burns in a household's hearth once it is lit."""
    frames = []
    for i in range(4):
        image = blank(48, 40)
        for k, (x, tall) in enumerate([(13, 17), (24, 28), (35, 18)]):
            flame(image, x, 36, tall, 8, i * math.pi / 2 + k * 1.7)
        for x in range(8, 40, 3):
            put(image, x, 37, EMBER["o" if (x + i) % 2 else "y"])
        frames.append(image)
    return strip(frames)


SCENERY = {  # what it is drawn by, and the layer it stands on unless told otherwise
    "hearth-old": (hearth_old, -4), "table": (table, -3), "stool": (stool, -3), "dresser": (dresser, -4), "pots": (pots, -4),
    "bed": (bed, -3), "cot": (lambda: bed(True), -3), "clock": (clock, -4), "washing": (washing, -4), "bench": (workbench, -3),
    "lamps-hung": (lamps_hung, -4), "trunk": (trunk, -3), "cradle": (cradle, -3), "fence": (fence, -2), "pine-dead": (pine_dead, -5),
    "stump": (stump, -2), "grave": (grave, -2), "milestone": (milestone, -2), "bridge-end": (bridge_end, -2), "boat": (boat, -2),
    "cart": (cart, -2), "bench-out": (bench_out, -3), "signpost": (signpost, -2), "trunk-great": (trunk_great, -8), "ladder": (ladder, -4), "plank-posts": (plank_posts, -3),
    "hut": (hut, -5), "chimney": (chimney, -2), "roof-low": (roof_low, -2), "oven": (oven, -4), "counter": (counter, -3),
    "shelves": (shelves, -4), "desk": (desk, -3), "blackboard": (blackboard, -4), "stove": (stove, -4), "coats": (coats, -4),
    "great-bell": (lambda: bell(True), -3), "beacon": (beacon, -3), "well": (well, -2), "long-table": (long_table, -3),
    "banners": (banners, -4), "tower-hut": (tower_hut, -5), "spyglass": (spyglass, -2), "spyglass-down": (spyglass_down, -2), "wreck": (wreck, -1), "tally": (tally, -5), "scratches": (scratches, -4), "den-drawing": (den_drawing, -5), "den-cups": (den_cups, -3),
    "apples": (apples, -4), "bricked": (bricked, -5), "ladder-short": (lambda: ladder(78), -3), "string-wall": (string_wall, -5), "loom": (loom, -4), "clocks": (clocks, -5), "toys": (toys, -3),
    "coal-heap": (coal_heap, -2), "ash": (ash, -2), "buckets": (buckets, -3), "hare-box": (hare_box, -2), "gauges": (gauges, -4), "own-ember": (own_ember, 5), "ropes-0": (lambda: bell_ropes(0), -4), "ropes-1": (lambda: bell_ropes(1), -4), "fallen-bell": (fallen_bell, -3), "pipes-0": (lambda: pipes(0), -5), "pipes-1": (lambda: pipes(1), -5), "ladle": (ladle, -4), "boiler": (boiler, -6), "cards": (cards, -4),
    "pine-snapped": (pine_snapped, -2), "pine-snapped-tall": (lambda: pine_snapped(96, 32), -3), "pine-felled": (pine_felled, -1), "pine-lean": (lambda: turned(pine_whole(), -21, 0.94), -3), "pine-whole": (pine_whole, -4),
    "heave-0": (lambda: heave(76, 52, 41), -1), "heave-1": (lambda: heave(112, 78, 42), -1), "lookout-down": (lambda: turned(hut(), 31, 0.8), -2), "beacon-down": (lambda: turned(beacon(), -104), -1),
    "window-lamp": (window_lamp, -5), "logs": (logs, -3), "roots-0": (roots, -5), "roots-1": (lambda: roots(82, 43), -5),
    "glass-furnace": (glass_furnace, -5), "barrel": (barrel, -3), "lamp-glasses": (lamp_glasses, -3),
    "lantern": (lantern_lit, -1), "ice-lamp": (ice_lamp, 1), "flowers": (flowers, -1), "tree-green": (lambda: green_tree(np.random.default_rng(62), 104), -5),
}
SCENERY.update({"rocker": (lambda: left_out(rocker), -2), "clock-out": (lambda: left_out(clock), -2), "cradle-out": (lambda: left_out(cradle), -2),
                "trunk-out": (lambda: left_out(trunk), -2), "bundle": (lambda: left_out(bundle_out), -1), "toys-out": (lambda: left_out(toys), -2), "mitten": (mitten, -1)})
SCENERY["dog-bowl"] = (dog.bowl, -1)
SCENERY["dog-claws"] = (dog.clawed, -1)
SCENERY.update(school.SCENERY)
NEW = hand.kinds()  # and what is only drawn by hand
hand.check_kinds(SCENERY)
SCENERY.update(NEW)
MEMORIES = {"supper": supper, "quilt": quilt, "lamps-lit": lambda: lamps_hung(True), "bread": bread,
            "bread-shelf": lambda: shelves(True), "lesson": lambda: blackboard(True)}


def everything(bare=()):
    """Every picture; and of those in `bare`, another with no snow on it."""
    Pen.bare = True
    thawed = {f"prop-{name}-bare": SCENERY[name][0]() for name in sorted(set(bare) - set(NEW))}
    Pen.bare = False
    out = {**thawed, **{f"prop-{name}": draw() for name, (draw, _) in SCENERY.items()}}
    out.update({f"memory-{name}": draw() for name, draw in MEMORIES.items()})
    out.update({f"shade-{name}": image for name, image in shades().items()})
    out.update({f"keepsake-{name}": image for name, image in keepsakes().items()})
    out["boiler-alight"] = boiler_alight()
    out.update({"kiln": kiln(), "kiln-glow": kiln_glow()})
    out.update({"bell": bell(), "bell-great": bell(True)})
    return out, {"lamp": (strip([lamp_post(False), lamp_post(True)]), ["dead", "lit"]), "house-fire": (house_fire(), [f"lit-{i}" for i in range(4)])}
