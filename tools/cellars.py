"""Rooms that are one picture each: a `back`, which is the wall furthest off, and a `front`, which is the edge of everything
that is solid in it. What is far off is the lighter and has the least in it, and what is solid is dark, with a bright rim:
that is how it is seen from a glance where one can stand and where one cannot.

`art/rooms/AREA-NAME-back.png` and `-front.png` are used instead, where there are any, at the same size; `sizes` says what that is.
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import hand
import levels
from art import BAYER
from pixels import TILE, blank, ellipse, line, put, ramp, rect, rgb, smooth_noise
from doors import ROUND, extent, solid, ways
from scenes import PX, WARM, clips, light, script, sprite, thing

FAR_IN = 40  # and that one by hand goes on into a corner
DEEP = 44  # pixels from the edge that a wall is seen at all


def mask(level, area):
    x, y, w, h = area
    cells = np.array([[solid(level, x + i, y + h - 1 - j) for i in range(w)] for j in range(h)])
    return cells.repeat(TILE, axis=0).repeat(TILE, axis=1)


# --- What each of them was -------------------------------------------------


def tones(image, value, colours):
    """Paints by a number for each pixel, dithered between the colours."""
    ys, xs = np.mgrid[0 : image.shape[0], 0 : image.shape[1]]
    image[..., :3] = ramp(*colours)[np.clip(np.floor(value + BAYER[ys % 4, xs % 4] - 0.5), 0, len(colours) - 1).astype(int)]
    image[..., 3] = 255


def courses(rng, w, h, long, high):
    """Bricks: a tone for each, and where the joints are."""
    ys, xs = np.mgrid[0:h, 0:w]
    row = ys // high
    along = xs + (row % 2) * (long // 2)
    tone = rng.random((h // high + 2, w // long + 3))[row, along // long]
    return tone, (ys % high == 0) | (along % long == 0)


def bricks(rng, w, h, colours, long=14, high=7, worn=1.0):
    image = blank(w, h)
    tone, joint = courses(rng, w, h, long, high)
    damp = smooth_noise(rng, w, 60)[None, :] + smooth_noise(rng, h, 40)[:, None]
    tones(image, 1.7 + (tone - 0.5) * 1.1 * worn + (damp - 1) * 1.1 - joint * 0.8, colours)
    return image


def arch(image, x, w, top, foot, colours, keep=6):
    """A blind arch: what is in it lies further back, and stones go round it."""
    ys, xs = np.mgrid[0 : image.shape[0], 0 : image.shape[1]]
    r = w / 2
    cx, cy = x + r, top + r
    far = np.where(ys < cy, np.hypot(xs - cx, ys - cy), np.abs(xs - cx))
    there = (ys >= top - keep) & (ys < foot)
    inside = there & (far < r)
    image[inside, :3] = (image[inside, :3] * np.array([0.66, 0.68, 0.74])).astype(np.uint8)
    ring = there & (far >= r) & (far < r + keep)
    turn = np.where(ys < cy, np.arctan2(ys - cy, xs - cx) * r / 9, ys / 9)
    image[ring, :3] = ramp(*colours)[np.where((turn % 1) < 0.14, 0, np.where(far < r + 1.6, 2, 1))][ring]
    return inside


def small_lamp(image, x, y, lit=False):
    dark, edge = rgb("232338"), rgb("8b8aa6")
    rect(image, x + 2, y, 3, 1, edge)
    rect(image, x + 1, y + 2, 5, 1, edge)
    rect(image, x + 1, y + 3, 5, 6, rgb("ffcf6b") if lit else rgb("3b4263"))
    rect(image, x + 1, y + 3, 1, 6, dark)
    rect(image, x + 5, y + 3, 1, 6, dark)
    if not lit:
        put(image, x + 2, y + 4, rgb("7f8bb5"))
    rect(image, x, y + 9, 7, 1, edge)


def store(rng, w, h):
    """Every lamp there was, on racks, under a vault."""
    image = bricks(rng, w, h, ("40405c", "504f6d", "615f7d", "72708c"))
    for i, x in enumerate(range(36, w - 90, 116)):
        inside = arch(image, x, 88, 44, h - 32, ("55536f", "8583a0", "a5a3ba"))
        for y in range(84, h - 44, 21):
            row = [a for a in range(x + 6, x + 78, 11) if inside[y, a]]
            rect(image, x + 1, y + 11, 86, 2, rgb("6a4f4c"))
            rect(image, x + 1, y + 13, 86, 1, rgb("2c2434"))
            for a in row:
                if rng.random() < 0.86:
                    small_lamp(image, a, y + 1, rng.random() < 0.025)
    return image


def low(rng, w, h):
    """Under the boards of it: earth, and what holds up the floor."""
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    lumps = smooth_noise(rng, w, 22)[None, :] + smooth_noise(rng, h, 9)[:, None] + smooth_noise(rng, w, 6)[None, :] * 0.5
    layer = np.sin(ys * 0.33 + np.sin(xs * 0.025) * 3)
    tones(image, lumps * 1.1 + layer * 0.45, ("453b45", "554850", "66575a", "776664"))
    for x in range(26, w, 72):
        rect(image, x, 0, 9, h, rgb("7d6257"))
        rect(image, x, 0, 2, h, rgb("a18272"))
        rect(image, x + 8, 0, 1, h, rgb("38303c"))
        for k in range(16):
            rect(image, x - 14 + k, 34 + 16 - k, 3, 2, rgb("7d6257"))
            rect(image, x + 6 + k, 34 + k + 1, 3, 2, rgb("7d6257"))
    for x in range(0, w, 23):  # the ends of the boards
        rect(image, x, 28, 21, 7, rgb("8e7163"))
        rect(image, x, 28, 21, 1, rgb("b39380"))
    return image


def well(rng, w, h):
    """Round, and light from the top; and what brought the barrels down."""
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    tone, joint = courses(rng, w, h, 20, 10)
    side = np.abs(xs - w / 2) / (w / 2)
    tones(image, 3.0 + (tone - 0.5) * 0.9 - side**2 * 2.3 - joint * 0.8, ("343c5c", "424c70", "535f85", "66749b", "7b8bb0"))
    for y in range(58, h, 96):
        rect(image, 0, y, w, 4, rgb("8492b4"))
        rect(image, 0, y + 4, w, 2, rgb("2e3552"))
    # The wheel, and its chains.
    cx, cy, r = w // 2 + 26, 104, 38
    for a, colour, thick in ((r, "2b2a3c", 5), (r - 1, "8a7a86", 3)):
        for t in np.linspace(0, math.tau, 520):
            rect(image, int(cx + math.cos(t) * a), int(cy + math.sin(t) * a), thick, thick, rgb(colour))
    for k in range(6):
        line(image, cx, cy, cx + math.cos(k * math.pi / 3 + 0.3) * r, cy + math.sin(k * math.pi / 3 + 0.3) * r, rgb("6d606f"), 3)
    ellipse(image, cx + 1, cy + 1, 7, 7, rgb("a3929a"))
    for x, foot in ((cx - r + 2, h - 78), (cx + r + 1, h - 128)):
        for y in range(cy, foot, 6):
            rect(image, x, y, 2, 4, rgb("a9b0c8"))
            rect(image, x + 2, y + 1, 1, 4, rgb("3b415e"))
    x = cx - r - 12
    rect(image, x, h - 78, 30, 26, rgb("6b5350"))
    rect(image, x, h - 78, 30, 2, rgb("a98a7c"))
    rect(image, x, h - 66, 30, 2, rgb("3a303c"))
    # Moonlight, down from the hatch.
    for y in range(h):
        a, b = 48 + y * 0.10, 112 + y * 0.42
        for x in range(int(a), min(w, int(b))):
            t = min(x - a, b - x) / 14
            if min(1, t) * (1 - y / h * 0.6) * 0.8 > BAYER[y % 4, x % 4]:
                image[y, x, :3] = np.minimum(255, image[y, x, :3].astype(int) + (34, 38, 40))
    return image


def cask(image, cx, cy, r, tap=True):
    ellipse(image, cx, cy, r + 2, r + 2, rgb("2b2028"))
    ellipse(image, cx, cy, r, r, rgb("b08a5c"))
    ellipse(image, cx, cy, r - 3, r - 3, rgb("7c5640"))
    for x in range(int(cx - r + 4), int(cx + r - 3), 9):
        high = math.sqrt(max(0, (r - 4) ** 2 - (x - cx) ** 2))
        rect(image, x, int(cy - high), 1, int(high * 2), rgb("553a33"))
    rect(image, int(cx - r * 0.72), int(cy - r * 0.55), int(r * 1.44), 4, rgb("9a714e"))
    if tap:
        rect(image, int(cx) - 2, int(cy + r * 0.55), 5, 6, rgb("d8b05e"))


def oil(rng, w, h):
    """As big as houses, and one of them still with something in it."""
    image = bricks(rng, w, h, ("4b3b3d", "5d4a47", "705a51", "846c5d"), 16, 8)
    arch(image, 30, w - 60, 34, h - 32, ("5b4a49", "9c8169", "c0a385"), 9)
    for cx, r in ((94, 44), (196, 52), (306, 46), (392, 34)):
        cask(image, cx, h - 40 - r, r)
        for dx in (-r * 0.6, r * 0.6):
            rect(image, int(cx + dx) - 6, h - 46, 12, 14, rgb("4d3a3a"))
    ys, xs = np.mgrid[0:h, 0:w]
    glow = np.clip(1 - np.hypot(xs - 196, (ys - h + 60) * 1.4) / 70, 0, 1)
    warm = glow > BAYER[ys % 4, xs % 4] * 1.3
    image[warm, :3] = np.minimum(255, image[warm, :3].astype(int) + (46, 26, 2))
    return image


def filling(rng, w, h):
    """Tiles, that could be washed down, and copper."""
    image = bricks(rng, w, h, ("3a5459", "47656a", "56777a", "688c8c"), 12, 12, 0.7)
    copper, shine, dark = rgb("a5694a"), rgb("e0a071"), rgb("4a2f33")
    for y in (58, 76):
        rect(image, 0, y, w, 7, copper)
        rect(image, 0, y + 1, w, 1, shine)
        rect(image, 0, y + 6, w, 1, dark)
    for i, x in enumerate(range(58, w - 30, 54)):
        rect(image, x, 58, 6, 46, copper)
        rect(image, x + 1, 58, 1, 46, shine)
        rect(image, x - 4, 74, 14, 11, dark)
        rect(image, x - 3, 75, 12, 9, copper)
        for k in range(9):
            rect(image, x - 6 + k // 2, 104 + k, 18 - k, 1, shine if k == 0 else copper)
        if i % 3 != 1:
            small_lamp(image, x, 122, i % 3 == 2)
            rect(image, x - 6, 132, 20, 3, rgb("6e8d8d"))
    return image


def wicks(rng, w, h):
    """Hung up to dry, by the hundred."""
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    tones(image, 1.0 + (smooth_noise(rng, w, 50)[None, :] + smooth_noise(rng, h, 30)[:, None]) * 1.2, ("544c5c", "655c69", "776d76", "8a8084"))
    for deep, (y, colour, shade) in enumerate(((44, "8c8791", "6d6877"), (54, "c9c2bb", "948d92"))):
        rect(image, 0, y, w, 4, rgb("5a4346"))
        rect(image, 0, y, w, 1, rgb("93706a"))
        for x in range(6 + deep * 3, w - 4, 7):
            if rng.random() < 0.12:
                continue
            long = int(46 + 26 * math.sin(x * 0.045 + deep * 2) + rng.integers(-7, 8))
            for k in range(long):
                sway = int(round(math.sin(k * 0.05 + x) * 1.2))
                put(image, x + sway, y + 4 + k, rgb(colour))
                put(image, x + 1 + sway, y + 4 + k, rgb(shade))
            rect(image, x - 1 + sway, y + 3 + long, 4, 4, rgb(shade))
    return image


def bunks(rng, w, h):
    """Boards, and beds one over the other, and a night outside."""
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    board = xs // 13
    tone = rng.random(w // 13 + 1)[board]
    grain = np.sin(ys * 0.13 + tone * 40) * 0.3
    tones(image, 1.6 + (tone - 0.5) * 1.1 + grain - (xs % 13 == 0) * 1.3, ("543b40", "694a4a", "805d56", "967164"))
    for x in range(60, w - 110, 148):
        rect(image, x, 60, 52, 34, rgb("3a2a35"))
        rect(image, x + 3, 63, 46, 28, rgb("41588f"))
        for i in range(46):
            rect(image, x + 3 + i, 91 - 7 - int(4 * math.sin(i * 0.13 + x)), 1, 7 + int(4 * math.sin(i * 0.13 + x)), rgb("dbe6fa"))
        rect(image, x + 25, 63, 2, 28, rgb("3a2a35"))
        a = x + 70  # a bed, and one over it
        for y in (74, h - 56):
            rect(image, a, y, 60, 5, rgb("59403f"))
            rect(image, a, y, 60, 1, rgb("b58a74"))
            rect(image, a + 2, y - 7, 56, 7, rgb("7f86a5"))
            rect(image, a + 2, y - 7, 56, 2, rgb("b4bad0"))
            rect(image, a + 3, y - 11, 14, 5, rgb("d8d6dc"))
        rect(image, a - 3, 54, 4, h - 86, rgb("6b4c49"))
        rect(image, a + 59, 54, 4, h - 86, rgb("6b4c49"))
    rect(image, 0, h - 52, w, 2, rgb("b08672"))
    return image


def stairs(rng, w, h):
    """Slits, and the moon in at them, all the way up."""
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    tone, joint = courses(rng, w, h, 24, 12)
    tones(image, 1.9 + (tone - 0.5) * 1.0 - joint * 0.8, ("38415f", "475273", "576488", "69789c"))
    for n, y in enumerate(range(70, h - 90, 78)):
        x = w // 2 + (34 if n % 2 else -30)
        rect(image, x, y, 10, 30, rgb("28304c"))
        rect(image, x + 2, y + 2, 6, 26, rgb("dfe9fb"))
        for k in range(64):  # what falls in
            for a in range(10 + k // 3):
                if (1 - k / 64) * 0.7 > BAYER[(y + 8 + k) % 4, (x - k + a) % 4]:
                    b, c = min(h - 1, y + 14 + k), x - k + a
                    if c >= 0:
                        image[b, c, :3] = np.minimum(255, image[b, c, :3].astype(int) + (40, 44, 46))
    return image


def foot(rng, w, h):
    """Where the stairs start: what they took off, and did not put on again."""
    image = blank(w, h)
    tone, joint = courses(rng, w, h, 24, 12)
    tones(image, 1.7 + (tone - 0.5) * 1.0 - joint * 0.8, ("38415f", "475273", "576488", "69789c"))
    arch(image, w - 13 * TILE, 118, 52, h - 48, ("4a5678", "8292b5", "a9b7d4"), 8)
    y = h - 48 - 62
    rect(image, 120, y, 78, 4, rgb("6b4c49"))
    rect(image, 120, y, 78, 1, rgb("b58a74"))
    for k, x in enumerate(range(126, 194, 14)):  # a coat for each of them
        tone_ = ("6a4a52", "4f5f7c", "5d5a4a", "70564a", "46506a")[k % 5]
        for r in range(34):
            wide = 6 + r // 5
            rect(image, x + 4 - wide // 2, y + 5 + r, wide, 1, rgb(tone_))
        rect(image, x + 1, y + 6, 1, 30, rgb("a9a0ac"))
    return image


def posts(image, every, first, colours, wide=8, brace=0):
    """Timber: posts, from the roof to the floor, and what braces them."""
    h, w = image.shape[:2]
    side, face, light_ = (rgb(c) for c in colours)
    for x in range(first, w, every):
        rect(image, x, 0, wide, h, face)
        rect(image, x, 0, 2, h, light_)
        rect(image, x + wide - 1, 0, 1, h, side)
        for k in range(brace):
            rect(image, x - brace + k, 44 + brace - k, 4, 3, face)
            rect(image, x + wide - 3 + k, 44 + k, 4, 3, face)


def boards(rng, w, h, colours, wide=12, lying=False):
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    if lying:
        xs, ys = ys, xs
    tone = rng.random(max(w, h) // wide + 1)[xs // wide]
    tones(image, 1.5 + (tone - 0.5) * 1.1 + np.sin(ys * 0.12 + tone * 40) * 0.3 - (xs % wide == 0) * 1.2, colours)
    return image


def plaster(rng, w, h, colours):
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    blot = smooth_noise(rng, w, 46)[None, :] + smooth_noise(rng, h, 30)[:, None] + smooth_noise(rng, w, 15)[None, :] * 0.4
    tones(image, 0.5 + blot * 1.25, colours)
    return image


def flour(rng, w, h):
    """Sacks, as high as they would go, and white over everything."""
    image = plaster(rng, w, h, ("554a4c", "6c5d5a", "85746a", "9b8a7b"))
    posts(image, 92, 70, ("3c3034", "7a5f50", "a98a72"), brace=14)
    for row in range(3):
        for x in range(52 + row * 13, w - 60 - row * 13, 27):
            y = h - 58 - row * 17
            ellipse(image, x + 13, y, 14, 11, rgb("6e6058"))
            ellipse(image, x + 13, y - 1, 13, 10, rgb(("b9a78e", "ac9a83", "c4b399")[(x // 27 + row) % 3]))
            rect(image, x + 9, y - 12, 8, 3, rgb("8d7c69"))
    return image


def apples(rng, w, h):
    """Shelf over shelf of them, each in its paper."""
    image = bricks(rng, w, h, ("3f463f", "4d564a", "5d6855", "6e7a62"), 22, 12)
    for x in range(62, w - 90, 104):
        for y in range(70, h - 60, 30):
            rect(image, x, y + 10, 84, 3, rgb("7c624c"))
            rect(image, x, y + 13, 84, 2, rgb("2d2a2b"))
            for a in range(x + 5, x + 80, 9):
                if rng.random() < 0.85:
                    ellipse(image, a, y + 6, 4, 4, rgb("a14b41" if rng.random() < 0.12 else ("b7ad93", "a59c86")[a % 2]))
        for a in (x - 4, x + 84):
            rect(image, a, 60, 4, h - 100, rgb("6b5341"))
    return image


def passage(rng, w, h):
    """Nobody made this for looking at."""
    image = low(rng, w, h)
    image[..., :3] = (image[..., :3] * np.array([0.86, 0.92, 1.06])).clip(0, 255).astype(np.uint8)
    for _ in range(46):
        x, y, r = int(rng.integers(0, w)), int(rng.integers(40, h - 44)), int(rng.integers(3, 8))
        ellipse(image, x, y, r + 1, r, rgb("3d3843"))
        ellipse(image, x, y - 1, r, r - 1, rgb("7f7a83"))
    return image


def lane(rng, w, h):
    """The street that was, with the snow for a roof: two fronts, and their windows."""
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    lumps = smooth_noise(rng, w, 40)[None, :] + smooth_noise(rng, h, 24)[:, None]
    tones(image, 0.7 + lumps * 1.4 + (1 - ys / h) * 0.9, ("3a4a78", "4d619a", "6880b8", "8ca6d4", "b2c9ea"))
    for x, wide, roof in ((66, 128, 92), (246, 120, 112)):
        rect(image, x, roof, wide, h - roof, rgb("5d5468"))
        for k in range(28):
            rect(image, x - 12 + k * 2, roof - k, wide + 24 - k * 4, 1, rgb("d2e2f7" if k > 20 else "4a3f55"))
        for a in range(x, x + wide, 31):
            rect(image, a, roof, 5, h - roof, rgb("41384d"))
        rect(image, x, roof + 44, wide, 5, rgb("41384d"))
        for a in (x + 12, x + wide - 34):
            rect(image, a, roof + 12, 22, 24, rgb("332c40"))
            rect(image, a + 2, roof + 14, 18, 20, rgb("6f86b8"))
            rect(image, a + 10, roof + 14, 2, 20, rgb("332c40"))
        rect(image, x + wide // 2 - 14, h - 48 - 46, 28, 46, rgb("7a4b48"))
        rect(image, x + wide // 2 + 7, h - 48 - 24, 3, 3, rgb("d8b05e"))
    x = 218
    rect(image, x, h - 48 - 92, 4, 92, rgb("2f3048"))
    rect(image, x - 5, h - 48 - 108, 14, 18, rgb("2f3048"))
    rect(image, x - 3, h - 48 - 105, 10, 12, rgb("8093bf"))
    return image


def cobbler(rng, w, h):
    """Forty pairs, and what he made them on."""
    image = boards(rng, w, h, ("3c423a", "4b5344", "5d6750", "707b5e"))
    for y in (76, 98):
        rect(image, 62, y, w - 130, 3, rgb("8a6a4c"))
        rect(image, 62, y + 3, w - 130, 2, rgb("2d2a2b"))
        for x in range(68, w - 78, 15):
            if rng.random() < 0.8:
                c = rgb(("6a4433", "3d3436", "7d5a3c")[int(rng.integers(0, 3))])
                rect(image, x, y - 11, 5, 11, c)
                rect(image, x, y - 4, 10, 4, c)
    x, y = 300, 60  # the sign that was over his door
    rect(image, x, y, 22, 44, rgb("b98a4a"))
    rect(image, x, y + 30, 44, 16, rgb("b98a4a"))
    rect(image, x, y + 46, 46, 4, rgb("6b4a33"))
    return image


def weaver(rng, w, h):
    """All of the wall is the one loom."""
    image = plaster(rng, w, h, ("4a3646", "5c4354", "725264", "876376"))
    a, b, top, foot = 96, w - 96, 62, h - 58
    for x in range(a, b, 3):
        rect(image, x, top, 1, foot - top, rgb("b9a6a8"))
    colours = ("a34a4c", "c98d56", "5b6f97", "d0bfa6", "7c4a6b")
    for k, y in enumerate(range(top + 34, foot, 5)):
        rect(image, a, y, b - a, 5, rgb(colours[(k * k // 3 + k) % 5]))
        for x in range(a + (k % 2) * 3, b, 6):
            rect(image, x, y + 2, 2, 1, rgb("3f2c3b"))
    for x in (a - 10, b):
        rect(image, x, top - 14, 10, foot - top + 26, rgb("7a5745"))
        rect(image, x, top - 14, 2, foot - top + 26, rgb("ab8064"))
    for y in (top - 8, foot):
        rect(image, a - 14, y, b - a + 28, 9, rgb("7a5745"))
        rect(image, a - 14, y, b - a + 28, 2, rgb("ab8064"))
    return image


def wheel(image, cx, cy, r, teeth, colour, dark):
    for k in range(teeth):
        t = k * math.tau / teeth
        ellipse(image, cx + math.cos(t) * r, cy + math.sin(t) * r, 4, 4, rgb(colour))
    ellipse(image, cx, cy, r, r, rgb(colour))
    ellipse(image, cx, cy, r - 7, r - 7, rgb(dark))
    for k in range(5):
        t = k * math.tau / 5 + r
        line(image, cx, cy, cx + math.cos(t) * (r - 5), cy + math.sin(t) * (r - 5), rgb(colour), 4)
    ellipse(image, cx, cy, 7, 7, rgb(colour))


def clocks(rng, w, h):
    """He had the big one behind the wall, and lived in with the works of it."""
    image = boards(rng, w, h, ("263a42", "304a51", "3e5c61", "4e7072"), 16)
    for cx, cy, r, n in ((104, 196, 40, 22), (170, 232, 30, 16), (112, 276, 34, 18), (200, 330, 24, 14)):
        wheel(image, cx, cy, r, n, "8f7350", "2b3f45")
    cx, cy = w // 2, 98  # the face, from behind, so it goes round the other way
    ellipse(image, cx, cy, 47, 47, rgb("6f5a45"))
    ellipse(image, cx, cy, 42, 42, rgb("b9c9c4"))
    for k in range(12):
        t = k * math.tau / 12
        rect(image, int(cx + math.cos(t) * 35) - 1, int(cy + math.sin(t) * 35) - 1, 4, 4, rgb("4b5d60"))
    for t, long in ((-math.pi / 2 - 2.76, 22), (-math.pi / 2 - 2.09, 33)):
        line(image, cx, cy, cx + math.cos(t) * long, cy + math.sin(t) * long, rgb("33434a"), 3)
    rect(image, cx + 58, 120, 3, 200, rgb("a78a5c"))
    ellipse(image, cx + 59, 322, 15, 15, rgb("c5a468"))
    return image


def toys(rng, w, h):
    """Blankets, hung up for a tent, and stars cut out of paper."""
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    hang = np.sin(xs * math.pi / 88) ** 2 * 16
    stripe = ((ys + hang) // 11).astype(int) % 6
    image[..., :3] = ramp("7c4544", "a9684f", "7c4544", "8b7a5d", "5b5670", "8b7a5d")[stripe]
    image[..., 3] = 255
    fold = (np.sin(xs * 0.16) > 0.7) | (np.abs(xs % 88) < 2)
    image[fold, :3] = (image[fold, :3] * 0.8).astype(np.uint8)
    for k, x in enumerate(range(70, w - 50, 38)):
        y = 66 + k % 3 * 9
        rect(image, x, 40, 1, y - 40, rgb("4b3a42"))
        rect(image, x - 5, y + 2, 11, 3, rgb("f0dfae"))
        rect(image, x - 1, y - 2, 3, 11, rgb("f0dfae"))
    return image


def attic(rng, w, h):
    """The roof, from under it."""
    image = boards(rng, w, h, ("3a3142", "4a3e50", "5c4d5f", "70606f"), 9, lying=True)
    for x in range(-20, w, 44):
        for k in range(h):
            rect(image, x + abs(k - 0) // 3, k, 8, 1, rgb("7d6560"))
            rect(image, x + k // 3, k, 1, 1, rgb("a88b7e"))
    cx = w // 2 - 20
    ellipse(image, cx, h // 2 - 4, 13, 13, rgb("4b3a42"))
    ellipse(image, cx, h // 2 - 4, 10, 10, rgb("8da6d6"))
    rect(image, cx - 10, h // 2 - 5, 20, 2, rgb("4b3a42"))
    rect(image, cx - 1, h // 2 - 14, 2, 20, rgb("4b3a42"))
    return image


def pay(rng, w, h):
    """A window with bars, and a hole in the wall for each of them, all empty."""
    image = boards(rng, w, h, ("26332f", "314239", "3f5447", "506858"), 13)
    for row in range(5):
        for i in range(8):
            x, y = 62 + i * 13, 58 + row * 11
            rect(image, x, y, 12, 10, rgb("1c2524"))
            rect(image, x, y + 9, 12, 1, rgb("5d745f"))
    x = 176
    rect(image, x - 5, 54, 54, 62, rgb("6b5541"))
    rect(image, x, 60, 44, 50, rgb("171f21"))
    for k in range(4, 44, 8):
        rect(image, x + k, 60, 2, 50, rgb("a08c5a"))
    rect(image, x - 9, 110, 62, 5, rgb("7d654d"))
    return image


def sleepers(rng, w, h):
    """One stove, as high as the house, and all of the beds round it."""
    image = boards(rng, w, h, ("23263f", "2c3150", "383f62", "474f75"), 18)
    for y in range(90, h - 60, 64):
        rect(image, 0, y, w, 4, rgb("5a4a52"))
        rect(image, 0, y + 4, w, 1, rgb("1c1e33"))
        for x in range(60, w - 60, 21):  # their names
            for k in range(int(rng.integers(5, 13))):
                if rng.random() < 0.7:
                    put(image, x + k, y - 7 - int(rng.integers(0, 3)), rgb("8b93b4"))
    cx = w // 2 - 6
    for y in range(0, h - 180, 1):
        rect(image, cx - 13, y, 26, 1, rgb("4e4249"))
        rect(image, cx - 13, y, 4, 1, rgb("7e6765"))
        rect(image, cx + 10, y, 3, 1, rgb("322c38"))
    for y in range(20, h - 180, 46):
        rect(image, cx - 16, y, 32, 5, rgb("8a6f64"))
    foot = h - 48
    ellipse(image, cx, foot - 118, 44, 26, rgb("65535a"))
    rect(image, cx - 48, foot - 118, 96, 104, rgb("54454d"))
    rect(image, cx - 48, foot - 118, 5, 104, rgb("8a6f64"))
    for y in (foot - 120, foot - 70, foot - 18):
        rect(image, cx - 52, y, 104, 5, rgb("7e6765"))
    rect(image, cx - 26, foot - 58, 52, 34, rgb("241e2b"))
    for k in range(-22, 26, 9):
        rect(image, cx + k, foot - 56, 3, 30, rgb("6d5a5c"))
    ellipse(image, cx, foot - 93, 13, 13, rgb("8a6f64"))
    ellipse(image, cx, foot - 93, 10, 10, rgb("241e2b"))
    for side in (-44, 34):
        rect(image, cx + side, foot - 14, 10, 14, rgb("65535a"))
    return image


def wash(rng, w, h):
    """Three coppers, as large as rooms, and pipes from the one to the next."""
    image = bricks(rng, w, h, ("254446", "2f5655", "3d6a66", "4f817a"), 11, 11, 0.6)
    foot = h - 48
    for cx, r in ((104, 34), (206, 46), (322, 36)):
        top = foot - 40 - r * 2
        rect(image, cx - 4, 0, 8, top + 10, rgb("8c5c46"))
        rect(image, cx - 4, 0, 2, top + 10, rgb("bd8463"))
        ellipse(image, cx, top + r, r + 2, r + 2, rgb("55383a"))
        ellipse(image, cx, top + r, r, r, rgb("925c45"))
        ellipse(image, cx - r // 4, top + r - r // 4, int(r * 0.62), int(r * 0.62), rgb("a86d50"))
        ellipse(image, cx - r // 3, top + r - r // 3, r // 4, r // 4, rgb("c98d69"))
        rect(image, cx - r - 4, top + r - 3, r * 2 + 8, 6, rgb("6f4840"))
        for x in range(cx - r, cx + r, 9):
            rect(image, x, top + r - 1, 2, 2, rgb("c98d69"))
        rect(image, cx - r + 6, foot - 36, r * 2 - 12, 36, rgb("34484c"))
        rect(image, cx - 10, foot - 26, 20, 16, rgb("172429"))
    for x, long, y in ((138, 24, 188), (250, 38, 196)):
        rect(image, x, foot - 76, long, 7, rgb("8c5c46"))
        rect(image, x, foot - 76, long, 2, rgb("bd8463"))
    return image


def boots(rng, w, h):
    """The hot pipe, over and over across the wall, and a boot on every hook but one."""
    image = plaster(rng, w, h, ("4a3127", "5c3d2e", "704c37", "855d43"))
    left, right, last = 118, w - 62, None
    for k, y in enumerate(range(58, h - 62, 26)):
        rect(image, left, y, right - left, 9, rgb("93593f"))
        rect(image, left, y, right - left, 2, rgb("c98a5f"))
        rect(image, left, y + 8, right - left, 1, rgb("4a2f2a"))
        if last is not None:
            x = right - 5 if k % 2 else left - 4
            rect(image, x, last, 9, y - last + 9, rgb("93593f"))
            rect(image, x, last, 2, y - last + 9, rgb("c98a5f"))
        last = y
        for i, x in enumerate(range(left + 12, right - 14, 21)):
            if (k, i) == (1, 6):
                continue
            c = rgb(("38292c", "453230", "2f2a33")[(i + k) % 3])
            rect(image, x, y + 9, 1, 3, rgb("c98a5f"))
            rect(image, x - 2, y + 11, 5, 9, c)
            rect(image, x - 2, y + 17, 9, 4, c)
    return image


def pipes(rng, w, h):
    """All that the works breathe through goes by here, and it is lagged with old blankets."""
    image = bricks(rng, w, h, ("2a2231", "352a3c", "433548", "534256"), 24, 12)
    for y, r, c in ((72, 17, ("5f3b40", "87534b", "b47a5f")), (112, 9, ("43404f", "5f5b6c", "8a8496")), (140, 23, ("553840", "774b4a", "a56e5b")), (182, 7, ("43404f", "5f5b6c", "8a8496"))):
        for k in range(-r, r):
            t = (k + r) / (2 * r)
            rect(image, 0, y + k, w, 1, rgb(c[2] if 0.12 < t < 0.26 else c[1] if t < 0.62 else c[0]))
        for x in range(30 + y % 50, w, 150 if r > 12 else 98):
            rect(image, x, y - r - 3, 9, r * 2 + 6, rgb(c[0]))
            rect(image, x, y - r - 3, 2, r * 2 + 6, rgb(c[2]))
        if r > 12:
            for x in range(90 + y % 70, w, 310):
                for i in range(0, 64, 8):
                    rect(image, x + i, y - r - 1, 8, r * 2 + 2, rgb(("6b6273", "7a5d5f", "5c6677")[(i // 8 + y) % 3]))
                    rect(image, x + i, y - r - 1, 1, r * 2 + 2, rgb("3b3444"))
    for x in range(180, w, 230):
        rect(image, x, 40, 6, h - 88, rgb("43404f"))
        rect(image, x, 40, 1, h - 88, rgb("8a8496"))
    return image


def damper(rng, w, h):
    """An iron lid on a chimney, and it is shut."""
    image = boards(rng, w, h, ("26303c", "303c49", "3d4b59", "4c5c6b"), 26)
    cx, cy, r = w // 2 - 2, h // 2 - 12, 88
    ellipse(image, cx, cy, r + 8, r + 8, rgb("1d2530"))
    ellipse(image, cx, cy, r + 5, r + 5, rgb("66788a"))
    ellipse(image, cx, cy, r, r, rgb("303b48"))
    for k in range(-r, r, 29):
        half = int(math.sqrt(max(0, r * r - k * k)))
        rect(image, cx - half, cy + k, half * 2, 24, rgb("48586a" if (k + r) // 29 % 2 else "42515f"))
        rect(image, cx - half, cy + k, half * 2, 3, rgb("7b8fa1"))
        rect(image, cx - half, cy + k + 24, half * 2, 4, rgb("171d27"))
    for k in range(16):
        t = k * math.tau / 16
        ellipse(image, cx + math.cos(t) * (r + 2), cy + math.sin(t) * (r + 2), 3, 3, rgb("9db0be"))
    rect(image, cx - 5, cy - r, 10, r * 2, rgb("5a6c7e"))
    rect(image, cx - 5, cy - r, 2, r * 2, rgb("9db0be"))
    wheel(image, cx, cy, 25, 8, "a4524a", "2b3441")
    return image


def mess(rng, w, h):
    """Forty hooks, and forty mugs."""
    image = bricks(rng, w, h, ("4c4433", "5e543d", "73684a", "887c5a"), 9, 9, 0.6)
    rect(image, 0, h - 88, w, 40, rgb("55483a"))
    rect(image, 0, h - 90, w, 3, rgb("93805a"))
    for row in range(2):
        y = 82 + row * 26
        rect(image, 88, y, w - 176, 3, rgb("6d5844"))
        for i in range(20):
            x, c = 94 + i * (w - 190) // 20, rgb(("b7b3a3", "8fa3a6", "a98d78", "b7b3a3")[(i * 3 + row) % 4])
            rect(image, x + 2, y + 3, 1, 3, rgb("2f2a28"))
            rect(image, x, y + 6, 8, 9, c)
            rect(image, x + 8, y + 8, 3, 5, c)
            rect(image, x + 8, y + 9, 2, 3, rgb("5e543d"))
            rect(image, x, y + 13, 8, 2, rgb("77705f"))
    return image


def kept(rng, w, h):
    """What they drew for it on the wall, all forty of them, and it in the middle."""
    image = bricks(rng, w, h, ("241f2c", "2d2735", "393242", "463d4f"), 16, 8)
    chalk, warm = rgb("b9b3bd"), rgb("cf8f63")
    foot, cx = h - 54, w // 2 + 4
    for i in range(20):
        x = cx + (i - 10) * 11 + (30 if i >= 10 else -30)
        if not 44 < x < w - 46:
            continue
        tall = 12 + (i * 7) % 6
        ellipse(image, x, foot - tall - 3, 2, 2, chalk)
        line(image, x, foot - tall, x, foot - 5, chalk, 1)
        line(image, x, foot - 5, x - 2, foot, chalk, 1)
        line(image, x, foot - 5, x + 2, foot, chalk, 1)
        line(image, x - 4, foot - tall + 5, x + 4, foot - tall + 3, chalk, 1)
    for x0, y0, x1, y1 in ((-18, 0, -18, 38), (18, 0, 18, 38), (-18, 38, 18, 38), (-18, 0, 18, 0), (-7, 38, -7, 50), (7, 38, 7, 50), (-7, 50, 7, 50), (-18, 26, -28, 16), (18, 26, 28, 16)):
        line(image, cx + x0, foot - y0, cx + x1, foot - y1, chalk, 2)
    for side in (-7, 7):
        ellipse(image, cx + side, foot - 29, 2, 2, chalk)
    ellipse(image, cx, foot - 12, 10, 8, warm)
    ellipse(image, cx, foot - 11, 6, 5, rgb("f0c27a"))
    return image


def grain(rng, w, h, colours, wide=9):
    """The inside of a tree: it runs upwards, and goes round what was a branch."""
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    for _ in range(w * h // 16000):
        kx, ky, r = rng.random() * w, rng.random() * h, 10 + rng.random() * 14
        near = np.exp(-(((xs - kx) / r) ** 2 + ((ys - ky) / (r * 1.8)) ** 2))
        xs = xs + near * (xs - kx) * 0.9
    sway = xs + np.sin(ys * 0.021 + xs * 0.01) * 7 + np.sin(ys * 0.07) * 1.6
    line_ = np.abs(((sway / wide) % 1) - 0.5) * 2
    tones(image, 0.7 + line_ * 1.5 + smooth_noise(rng, w, 34)[None, :] * 0.9, colours)
    return image


def small_bell(image, cx, top, r, colour, dark, bright):
    """One, by the top of it."""
    for k in range(int(r * 1.7)):
        t = k / (r * 1.7)
        half = int(r * (0.42 + 0.32 * min(1, t * 2.2) + 0.34 * t**5))
        rect(image, cx - half, top + k, half * 2 + 1, 1, rgb(colour))
        rect(image, cx - half, top + k, max(1, half // 3), 1, rgb(bright))
        rect(image, cx + half // 2, top + k, half - half // 2 + 1, 1, rgb(dark))
    ellipse(image, cx, top + int(r * 1.7) + 1, max(1, r // 5), max(1, r // 5), rgb(dark))


def ropes(rng, w, h):
    """One wheel, and a rope to it from every bough there is."""
    image = grain(rng, w, h, ("3b2625", "4c312b", "614034", "78523f"))
    cx, cy = w // 2 + 4, 176
    for k in range(26):
        t = math.pi * (1.04 + k * 0.92 / 25)
        x, y = cx + math.cos(t) * 330, cy + math.sin(t) * 330
        line(image, cx + math.cos(t) * 40, cy + math.sin(t) * 40, x, y, rgb("a58c62" if k % 3 else "8a7352"), 1)
        far = 74 + (k * 37) % 46
        a, b = int(cx + math.cos(t) * far), int(cy + math.sin(t) * far)
        rect(image, a - 2, b, 5, 9, rgb(("8f4b45", "55708a", "8d8a57", "b08d6d")[k % 4]))
    wheel(image, cx, cy, 43, 30, "8b6a48", "4a302b")
    ellipse(image, cx, cy, 11, 11, rgb("b18a5c"))
    ellipse(image, cx, cy, 5, 5, rgb("3b2625"))
    for x in (-9, 0, 9):
        rect(image, cx + x, cy + 40, 2, h - cy - 104, rgb("a58c62"))
        rect(image, cx + x - 1, h - 74 - abs(x), 4, 13, rgb("8f4b45"))
    return image


def ringer(rng, w, h):
    """There was a branch here. He put glass in where it had been."""
    image = grain(rng, w, h, ("42262c", "553137", "6d4043", "875450"))
    cx, cy = w // 2 + 14, 122
    ellipse(image, cx, cy, 64, 58, rgb("3a2229"))
    ellipse(image, cx, cy, 60, 54, rgb("8a5a4e"))
    ellipse(image, cx, cy, 54, 48, rgb("3a2229"))
    glass = blank(w, h)
    ellipse(glass, cx, cy, 51, 45, rgb("8fc0b4"))
    pane = glass[..., 3] > 0
    ys, xs = np.mgrid[0:h, 0:w]
    image[pane, :3] = ramp("5f9390", "76aaa1", "93c2b5")[np.clip(((cy + 40 - ys) / 32).astype(int), 0, 2)][pane]
    moon = pane & (np.hypot(xs - cx - 20, ys - cy + 16) < 12)
    image[moon, :3] = rgb("dcebdb")[:3]
    for x, wide in ((-38, 9), (-12, 6), (8, 11), (34, 5)):
        trunk = pane & (np.abs(xs - cx - x - np.sin(ys * 0.05) * 2) < wide)
        image[trunk, :3] = rgb("3f6e6f" if wide > 7 else "538583")[:3]
    for x, y, a, b in ((cx - 1, cy - 45, 3, 90), (cx - 51, cy - 1, 102, 3)):
        rect(image, x, y, a, b, rgb("5b3a3a"))
    y = h - 118  # his hooks, and his book
    rect(image, 196, y, 76, 3, rgb("9a6c58"))
    for i, c in enumerate(("6f3f42", "4b6272", "8c7a4e", "6f3f42", "8d8f86", "4b6272", "8c7a4e")):
        rect(image, 200 + i * 9, y - 15 - i % 3 * 2, 7, 15 + i % 3 * 2, rgb(c))
    return image


def cracked(rng, w, h):
    """The ones that cracked. Each has a blanket."""
    image = plaster(rng, w, h, ("22302f", "2a3c39", "344b45", "415c53"))
    for row, (y, r, n) in enumerate(((66, 13, 9), (112, 17, 7))):
        rect(image, 54, y + int(r * 1.7) + 4, w - 108, 4, rgb("6a5440"))
        rect(image, 54, y + int(r * 1.7) + 8, w - 108, 2, rgb("1c2527"))
        for i in range(n):
            x = 74 + i * (w - 148) // (n - 1)
            small_bell(image, x, y, r, "8d6f3f", "5c4730", "b9965a")
            for k in range(r):  # where it went
                put(image, x + (k * 7 % 5) - 2, y + int(r * 1.6) - k, rgb("22261f"))
            blanket = ("7c4744", "4d6478", "7a7450", "6a5470")[(i + row * 2) % 4]
            for k in range(int(r * 0.9)):
                half = int(r * (0.46 + 0.36 * min(1, k / r * 1.6)))
                rect(image, x - half - 1, y + k - 1, half * 2 + 3, 1, rgb(blanket))
            for k in range(-r + 3, r - 2, 5):
                rect(image, x + k, y + int(r * 0.9) - 1, 2, 3, rgb(blanket))
    return image


def den(rng, w, h):
    """Who is allowed in."""
    image = plaster(rng, w, h, ("3a2a26", "4a362f", "5f463a", "765a48"))
    for x in range(24, w, 46):
        for k in range(h):
            rect(image, int(x + math.sin(k * 0.06 + x) * 7), k, 5 if x % 3 else 3, 1, rgb("33241f"))
    chalk = rgb("d6cbb4")
    cx, cy = w // 2 - 24, h - 74
    for x0, y0, x1, y1 in ((-16, 8, -10, -6), (-10, -6, 4, -8), (4, -8, 10, -16), (10, -16, 8, -34), (8, -34, 13, -34), (13, -34, 15, -17), (15, -17, 19, -34), (19, -34, 23, -31), (23, -31, 20, -14), (20, -14, 26, -8), (26, -8, 18, -2), (18, -2, 14, 14), (14, 14, 4, 14), (4, 14, 2, 8), (2, 8, -6, 15), (-6, 15, -16, 8)):
        line(image, cx + x0, cy + y0, cx + x1, cy + y1, chalk, 1)
    rect(image, cx + 17, cy - 11, 2, 2, chalk)
    for i, x in enumerate(range(62, w - 60, 19)):
        y = 54 + int(math.sin(i * 1.1) * 5) + i % 2 * 5
        rect(image, x, 40, 1, y - 40, rgb("8a7560"))
        ellipse(image, x, y + 3, 3, 3, rgb(("8fa7b8", "c0a45c", "b06a55", "a9b0a0")[i % 4]))
    return image


def hoist(rng, w, h):
    """Every ladder there was in forty houses, one tied to the end of the next. None of them reach."""
    image = plaster(rng, w, h, ("232238", "2d2c47", "393856", "484668"))
    for i, (x, top, low, lean) in enumerate(((112, 330, h - 60, 14), (176, 470, h - 60, -10), (258, 210, h - 60, 12), (318, 400, h - 60, -16), (366, 560, h - 60, 8))):
        wood = rgb(("6b5564", "7a5f5c", "5b5a78", "80684f", "655a70")[i])
        for y in range(top, low):
            t = (y - top) / (low - top)
            at = int(x + lean * (1 - t) * 2 + math.sin((y // 104) * 2.3 + i) * 5)
            rect(image, at, y, 3, 1, wood)
            rect(image, at + 20, y, 3, 1, wood)
            if y % 13 == 0:
                rect(image, at, y, 22, 3, wood)
            if y % 104 < 7:
                rect(image, at - 2, y, 7, 1, rgb("b39b7d"))
                rect(image, at + 18, y, 7, 1, rgb("b39b7d"))
    for y in range(70, 190):  # the light they left by
        half = int(60 + (y - 70) * 0.7)
        if (y // 2) % 2:
            for x in range(150 - half // 4, 150 + half, 3):
                put(image, x, y, rgb("55537c"))
    return image


def numbers(rng, w, h):
    """The number off every door, so that everybody could find theirs."""
    image = plaster(rng, w, h, ("2f2a22", "3d362a", "4d4434", "62573f"))
    glyph = ("111101101101111", "010110010010111", "111001111100111", "111001011001111", "101101111001001", "111100111001111", "111100111101111", "111001010010010", "111101111101111", "111101111001111")
    for i in range(40):
        x, y = 56 + (i % 10) * 28, 82 + (i // 10) * 22
        rect(image, x, y, 22, 17, rgb(("4a6178", "7b4c45", "6e7047", "8a7d63")[(i * 7 + i // 10) % 4]))
        rect(image, x, y, 22, 1, rgb("b3a683"))
        for k, digit in enumerate(str(i + 1)):
            for j, on in enumerate(glyph[int(digit)]):
                if on == "1":
                    rect(image, x + (4 if i > 8 else 8) + k * 8 + j % 3 * 2, y + 4 + j // 3 * 2, 2, 2, rgb("d9cfae"))
    return image


def washing(rng, w, h):
    """They went on washing the sheets."""
    image = plaster(rng, w, h, ("1f3440", "28434f", "345561", "456b75"))
    for x in range(20, w, 184):  # vaults
        for t in range(200):
            a = math.pi * t / 199
            ellipse(image, int(x + 92 - math.cos(a) * 86), int(132 - math.sin(a) * 74), 3, 3, rgb("20313d"))
        rect(image, x - 6, 130, 12, h - 190, rgb("20313d"))
        rect(image, x - 6, 130, 2, h - 190, rgb("587c84"))
    for k, (x0, x1, y) in enumerate(((60, 440, 76), (420, 900, 92))):
        for x in range(x0, x1):
            t = (x - x0) / (x1 - x0)
            put(image, x, int(y + math.sin(math.pi * t) * 16), rgb("a99f8a"))
        for i in range((x1 - x0) // 62):
            x = x0 + 14 + i * 62
            t = (x + 24 - x0) / (x1 - x0)
            top = int(y + math.sin(math.pi * t) * 16)
            for c in range(48):
                deep = 74 + (i * 29 + k * 11) % 40 + int(math.sin(c * 0.4) * 3)
                shade = rgb(("7f9aa0", "6d888f", "90a8aa")[(c // 6 + i) % 3])
                rect(image, x + c, top, 1, deep, shade)
            rect(image, x, top + 60, 48, 3, rgb(("8e5a5a", "5d6d96", "8b8455", "7b5f84")[(i + k) % 4]))
    return image


def handprints(rng, w, h):
    """Whoever could climb put a hand to the wall first."""
    image = plaster(rng, w, h, ("38231f", "4a2e27", "5f3b30", "7a4d3b"))
    for i in range(34):
        x, y = 62 + (i % 9) * 23 + (i // 9) * 7 + int(rng.random() * 6), 66 + (i // 9) * 27 + int(rng.random() * 7)
        ash = rgb(("1c1518", "c8b59b", "271b1d")[i % 3])
        size = 1 if i % 5 else 0
        ellipse(image, x, y, 4 + size, 4 + size, ash)
        for k in range(4):
            rect(image, x - 5 + k * 3, y - 10 - size - (k in (1, 2)) * 2, 2, 8, ash)
        line(image, x + 4, y + 1, x + 9, y - 3, ash, 2)
    return image


def dormitory(rng, w, h):
    """Where it hung, before they needed it: the pegs, and what is paler."""
    image = plaster(rng, w, h, ("2c2142", "392b53", "493968", "5e4b80"))
    for x in range(48, w - 40, 128):  # ribs
        for y in range(52, h - 48):
            rect(image, x, y, 11, 1, rgb("251c39"))
            put(image, x, y, rgb("6b588c"))
    x0, y0, a, b = 288, 84, 416, 140
    for i in range(a // 26):
        for j in range(b // 28):
            x, y = x0 + i * 26, y0 + j * 28 + int(math.sin(i * 0.9) * 3)
            c = ("5d4c7d", "66517f", "574d86", "6b5578", "524a78")[(i * 3 + j * 5 + i * j) % 5]
            rect(image, x + 1, y + 1, 24, 26, rgb(c))
            for k in range(2, 24, 5):
                put(image, x + k, y + 1, rgb("9683ab"))
                put(image, x + 1, y + k, rgb("9683ab"))
            if (i + j * 2) % 4 == 0:
                for k in range(8):
                    rect(image, x + 13 - k, y + 6 + k, 2 * k + 1, 1, rgb("75608f"))
    rect(image, x0 - 14, y0 - 9, a + 28, 4, rgb("8b6f62"))
    for i in range(20):
        rect(image, x0 + i * 21, y0 - 6, 3, 8, rgb("c0a283"))
    return image


def supper(rng, w, h):
    """There are no windows down here, so somebody painted some."""
    image = plaster(rng, w, h, ("2c3324", "39432e", "4a5739", "61704a"))
    for i, x in enumerate(range(92, w - 120, 112)):
        rect(image, x - 5, 62, 84, 96, rgb("8a6a48"))
        rect(image, x, 67, 74, 86, rgb("9fc0b8" if i % 2 else "a9c3a0"))
        rect(image, x, 124, 74, 29, rgb("7e9a55"))
        if i % 3 == 0:
            ellipse(image, x + 52, 84, 10, 10, rgb("e3c56c"))
            for k in range(8):
                a = k * math.pi / 4
                line(image, x + 52 + math.cos(a) * 13, 84 + math.sin(a) * 13, x + 52 + math.cos(a) * 18, 84 + math.sin(a) * 18, rgb("e3c56c"), 1)
        elif i % 3 == 1:
            rect(image, x + 14, 108, 26, 20, rgb("b06a4e"))
            for k in range(14):
                rect(image, x + 13 + k, 108 - k, 28 - 2 * k, 1, rgb("7a4540"))
        else:
            rect(image, x + 34, 104, 5, 26, rgb("6d4f38"))
            ellipse(image, x + 36, 96, 17, 14, rgb("5f8a4e"))
        for k in range(6):
            rect(image, x + 6 + k * 12, 132 + k % 2 * 6, 3, 3, rgb(("d98a70", "e2d288", "c7a0c0")[k % 3]))
        rect(image, x + 36, 67, 3, 86, rgb("8a6a48"))
        rect(image, x, 108, 74, 3, rgb("8a6a48"))
    return image


def footings(rng, w, h):
    """What the village stands on, from under it. Each let a lamp down."""
    image = plaster(rng, w, h, ("202b45", "2a3856", "36476a", "475b82"))
    for i, x in enumerate(range(70, w - 60, 118)):
        deep = 250 + (i * 53) % 90 if x > 500 else 120 + (i * 41) % 80
        brick = ("6b4a55", "57566f", "7a6257")[i % 3]
        rect(image, x, 0, 74, deep, rgb(brick))
        for y in range(4, deep, 9):
            rect(image, x, y, 74, 1, rgb("2a2c42"))
            for k in range((y // 9) % 2 * 9, 74, 18):
                rect(image, x + k, y, 1, 9, rgb("2a2c42"))
        rect(image, x - 5, deep, 84, 8, rgb("7f6a5d"))
        rect(image, x + 36, deep + 8, 1, 44 + i % 3 * 16, rgb("a9977c"))
        y = deep + 52 + i % 3 * 16
        rect(image, x + 31, y, 11, 14, rgb("2a2c42"))
        rect(image, x + 33, y + 3, 7, 8, rgb("667ba3"))
    return image


def cistern(rng, w, h):
    """They told the children that it was a lake."""
    image = plaster(rng, w, h, ("143a42", "1b4a52", "245d63", "327478"))
    for y, c in ((128, "5f9d98"), (134, "2b696d"), (206, "4a8784")):
        for x in range(w):
            rect(image, x, y + int(math.sin(x * 0.06) * 2), 1, 2, rgb(c))
    for i in range(11):  # and painted who lived in it
        x, y, r = 90 + i * 78 + (i * 31) % 22, 166 + (i * 47) % 100, 13 + (i * 5) % 12
        c = rgb(("b98f5f", "a8685a", "8fb3a0", "c0b27a")[i % 4])
        ellipse(image, x, y, r, r // 2 + 1, c)
        for k in range(r // 2 + 3):
            rect(image, x + r - 2 + k, y - k, 1, 2 * k + 1, c)
        rect(image, x - r // 2, y - 2, 3, 3, rgb("143a42"))
    return image


def ashes(rng, w, h):
    """Forty fires, carried down. It says whose."""
    image = plaster(rng, w, h, ("29282d", "363439", "464348", "5a565a"))
    for i, x in enumerate(range(64, w - 60, 34)):
        top = h - 132 + (i * 23) % 26
        for y in range(top, h - 48):
            half = int(3 + (y - top) * 0.21)
            for k in range(-half, half + 1):
                if (k * 7 + y * 3) % 5:
                    put(image, x + k + int(math.sin(y * 0.09 + i) * 3), y, rgb("1e1c21"))
        rect(image, x - 6, top - 22, 13, 13, rgb("5a565a"))
        rect(image, x - 4, top - 14, 9, 1, rgb("c3bdb2"))
        rect(image, x - 4, top - 18, 5, 1, rgb("c3bdb2"))
    return image


def buckets(rng, w, h):
    """The hooks they hung on, and one went round and round."""
    image = plaster(rng, w, h, ("2f2620", "3e322a", "504135", "685545"))
    cx, cy = w // 2, 148
    line(image, cx, 0, cx, cy, rgb("9a866b"), 2)
    wheel(image, cx, cy, 58, 46, "7a5e48", "31261f")
    for i in range(9):
        a = i * 2 * math.pi / 9
        x, y = int(cx + math.cos(a) * 74), int(cy + math.sin(a) * 74)
        rect(image, x - 8, y, 17, 3, rgb("a0a4a8"))
        for k in range(14):
            half = 8 - k // 4
            rect(image, x - half, y + 3 + k, half * 2 + 1, 1, rgb("6c7078"))
        line(image, x - 7, y, x, y - 9, rgb("a0a4a8"), 1)
        line(image, x + 7, y, x, y - 9, rgb("a0a4a8"), 1)
    return image


def ember(rng, w, h):
    """One of them is still warm."""
    image = plaster(rng, w, h, ("3a1d22", "512729", "6e3530", "93503c"))
    cx, cy = w // 2, h - 74
    ys, xs = np.mgrid[0:h, 0:w]
    far = np.hypot(xs - cx, (ys - cy) * 1.15)
    for r, c in ((118, "7b3b33"), (86, "95503c"), (56, "b56c46"), (30, "d89655")):
        ring = (far < r) & ((far < r - 8) | ((xs + ys) % 2 == 0))
        image[ring, :3] = rgb(c)[:3]
    for i in range(14):  # they stood close
        a = math.pi * (1.02 + i * 0.96 / 13)
        x, y = int(cx + math.cos(a) * 96), int(cy + math.sin(a) * 84)
        ellipse(image, x, y - 6, 4, 4, rgb("3a1d22"))
        for k in range(16):
            rect(image, x - 3 - k // 5, y - 2 + k, 7 + k // 5 * 2, 1, rgb("3a1d22"))
    return image


def stones(rng, w, h):
    """What turned them, and stopped in the middle of a sack."""
    image = plaster(rng, w, h, ("2a2f3f", "363d50", "474f66", "5c667f"))
    wheel(image, w // 2 + 14, 104, 47, 36, "8a6d50", "2b2a36")
    ellipse(image, w // 2 + 14, 104, 9, 9, rgb("b39065"))
    wheel(image, 78, 148, 25, 17, "75604c", "2b2a36")
    for k in range(5):
        rect(image, w - 92 - k * 2, h - 56 - k * 9, 44 + k * 4 - 8 * (k > 3), 8, rgb("8d8f99" if k % 2 else "7b7e8b"))
    return image


def sack(image, x, y, r, cloth, dark, mark):
    """One, tied at the top, with a chimney chalked on it."""
    for k in range(int(r * 2.1)):
        t = k / (r * 2.1)
        half = int(r * (0.34 if t < 0.12 else 0.5 + 0.5 * math.sin(min(1, (t - 0.12) * 1.5) * math.pi / 2)))
        rect(image, x - half, y + k, half * 2 + 1, 1, rgb(cloth))
        rect(image, x + half - half // 3, y + k, half // 3 + 1, 1, rgb(dark))
    rect(image, x - r // 3, y + int(r * 0.28), r * 2 // 3, 2, rgb(dark))
    for dx, dy, a, b in ((-4, 14, 9, 1), (-4, 8, 1, 7), (4, 8, 1, 7), (-3, 6, 3, 1), (0, 3, 1, 4), (2, 2, 3, 5)):
        rect(image, x + dx, y + r // 2 + dy, a, b, rgb(mark))


def sacks(rng, w, h):
    """The good flour. It says who it is for."""
    image = plaster(rng, w, h, ("3a3128", "4a3f32", "60513f", "7a6850"))
    for row, y in enumerate((52, 84)):
        for i in range(11 - row):
            sack(image, 66 + row * 13 + i * 26, y, 15, ("a8977a", "9d8c70", "b0a084")[(i + row) % 3], "7a6b55", "e4dcc8")
    return image


def chimneys(rng, w, h):
    """The last night is not a number."""
    image = plaster(rng, w, h, ("28223e", "332c4e", "433a64", "574c7c"))
    chalk = rgb("b9b2cf")
    ground = h - 84
    for i, x in enumerate(range(58, w - 62, 25)):
        up = ground - 14 - (i * 13) % 22
        a = 19
        for x0, y0, x1, y1 in ((x, ground, x, up), (x + a, ground, x + a, up), (x - 2, up, x + a // 2, up - 13), (x + a // 2, up - 13, x + a + 2, up), (x + 13, up - 5, x + 13, up - 19), (x + 13, up - 19, x + 17, up - 19), (x + 17, up - 19, x + 17, up - 1)):
            line(image, x0, y0, x1, y1, chalk, 1)
        rect(image, x + 6, ground - 9, 6, 7, rgb("28223e"))
    line(image, 52, ground, w - 58, ground, chalk, 1)
    for i in range(18):
        x = 60 + i * 13
        for k in range(4):
            rect(image, x + k * 2, ground + 7, 1, 8, rgb("8179a0"))
        line(image, x - 1, ground + 14, x + 8, ground + 8, rgb("8179a0"), 1)
    return image


def winter(rng, w, h):
    """Enough for four, for a winter. It was counted, and counted again."""
    image = plaster(rng, w, h, ("1f2a44", "293656", "36466c", "475a86"))
    for x0 in range(80, w - 120, 250):
        for row in range(3):
            y = 64 + row * 27
            rect(image, x0, y + 17, 156, 3, rgb("5b5166"))
            for i in range(14):
                x = x0 + 4 + i * 11
                left = (i + row * 3 + x0 // 50) % 5  # some of it was eaten
                if x0 > 600 and left < 3:
                    continue
                rect(image, x, y + 4, 8, 13, rgb(("8a6a5a", "7a7f5c", "8c7f58", "6b6488")[(i + row) % 4]))
                rect(image, x + 1, y + 1, 6, 3, rgb("a6a8b8"))
                rect(image, x + 1, y + 5, 1, 10, rgb("b2a693"))
        for k in range(7):
            rect(image, x0 + 176 + k * 7, 78, 1, 11, rgb("8d98ba"))
            rect(image, x0 + 176 + k * 7, 98, 1, 11, rgb("8d98ba"))
    return image


def turns(rng, w, h):
    """They slept in turns, by the moon."""
    image = plaster(rng, w, h, ("2e2523", "3b302c", "4e4039", "65544a"))
    for i in range(9):
        x, y = 62 + i * 29, 104 - int(math.sin(math.pi * i / 8) * 34)
        ellipse(image, x, y, 11, 11, rgb("b8ac97"))
        off = (i - 4) * 6
        if off:
            shade = blank(w, h)
            ellipse(shade, x + off, y, 11, 11, rgb("211a19"))
            seen = blank(w, h)
            ellipse(seen, x, y, 11, 11, rgb("211a19"))
            dark = (seen[..., 3] > 0) & ((shade[..., 3] == 0) if off > 0 else (shade[..., 3] == 0))
            image[dark, :3] = rgb("211a19")[:3]
        for k in range(3):
            rect(image, x - 4 + k * 4, y + 18, 2, 7, rgb("211a19"))
    return image


def underfoot(rng, w, h):
    """It put its foot down over them, and nothing fell in."""
    image = plaster(rng, w, h, ("232a3c", "2e374d", "3d4964", "505f7e"))
    for x, y, r in ((104, 58, 30), (145, 62, 25), (181, 64, 21), (212, 64, 18), (238, 62, 15)):  # five of them, from under
        for k, c in enumerate(("5d6d8e", "161a28", "1f2536")):
            ellipse(image, x, y, r - k * 3 - (k > 1) * 4, r + 14 - k * 3 - (k > 1) * 5, rgb(c))
        for k in range(5):
            a = math.pi * (0.14 + 0.18 * k)
            line(image, x + math.cos(a) * (r + 4), y + math.sin(a) * (r + 18), x + math.cos(a) * (r + 11), y + math.sin(a) * (r + 27), rgb("6f81a4"), 1)
    return image


def soup(rng, w, h):
    """For whoever comes."""
    image = plaster(rng, w, h, ("3a2a24", "4b362c", "63483a", "7f5e4a"))
    cx, cy = w // 2 - 8, 128
    ellipse(image, cx, cy + 14, 62, 42, rgb("2a2427"))
    rect(image, cx - 62, cy - 4, 125, 18, rgb("2a2427"))
    ellipse(image, cx, cy - 4, 66, 9, rgb("5a4a4a"))
    ellipse(image, cx, cy - 4, 58, 6, rgb("b8793f"))
    for s in (-1, 1):
        ellipse(image, cx + s * 68, cy + 8, 6, 8, rgb("5a4a4a"))
        ellipse(image, cx + s * 68, cy + 8, 3, 5, rgb("4b362c"))
    line(image, cx + 18, cy - 6, cx + 46, cy - 62, rgb("a08a6c"), 3)
    for i in range(3):  # drawn, by somebody who was hungry
        for k in range(38):
            put(image, cx - 34 + i * 24 + int(math.sin(k * 0.24 + i) * 5), cy - 16 - k, rgb("d8c4a4"))
    return image


def drips(rng, w, h):
    """Nine thousand, and then from one."""
    image = plaster(rng, w, h, ("16333b", "1d4049", "28525b", "356871"))
    for y in range(50, h - 58, 11):
        for i in range((w - 90) // 13):
            x = 48 + i * 13 + (y // 11) % 2 * 3
            if (i * 7 + y) % 23 == 0:
                continue
            c = rgb(("7fb0ad", "6b9b9b", "93bdb4")[(i + y) % 3])
            for k in range(4):
                rect(image, x + k * 2, y + (i + k) % 2, 1, 7, c)
            line(image, x - 1, y + 6, x + 8, y + 1, c, 1)
    return image


def blocks(rng, w, h):
    """Cut and stacked, and what had been in the lake is in them."""
    image = plaster(rng, w, h, ("1b3a48", "234a5a", "305f70", "407889"))
    for row in range(3):
        y = h - 90 - row * 38
        for i in range(6 - row % 2):
            x = 60 + row % 2 * 24 + i * 42
            rect(image, x, y, 39, 35, rgb("6fa6b4"))
            rect(image, x + 2, y + 2, 35, 31, rgb(("5b93a4", "629bab", "548a9c")[(i + row) % 3]))
            rect(image, x + 2, y + 2, 35, 2, rgb("a9d3d6"))
            line(image, x + 6, y + 14, x + 15, y + 5, rgb("a9d3d6"), 1)
            what = (i * 2 + row * 3) % 5
            if what == 0:  # a fish
                ellipse(image, x + 18, y + 20, 8, 4, rgb("2d5c70"))
                rect(image, x + 26, y + 17, 3, 7, rgb("2d5c70"))
            elif what == 1:  # a leaf
                ellipse(image, x + 20, y + 19, 5, 7, rgb("7e6d4e"))
                line(image, x + 20, y + 12, x + 20, y + 28, rgb("4d5445"), 1)
            elif what == 2 and row == 1:  # a hare, scratched
                for a, b, c, d in ((14, 27, 24, 27), (24, 27, 26, 19), (26, 19, 22, 17), (22, 17, 23, 8), (21, 17, 19, 8), (19, 18, 14, 27)):
                    line(image, x + a, y + b, x + c, y + d, rgb("cfe9e6"), 1)
    return image


def glass(rng, w, h):
    """Every lamp in the valley was blown here."""
    image = plaster(rng, w, h, ("2b2536", "383047", "4a4060", "60547c"))
    for i in range(26):
        x = 58 + i * 13 + (i * 5) % 4
        low = 74 + (i * 37) % 62
        rect(image, x, 0, 1, low - 6, rgb("6f6585"))
        r = 6 + (i * 5) % 6
        c = ("c98a4e", "6fa8a4", "b8655a", "8c86c0", "a8b070")[i % 5]
        ellipse(image, x, low, r, r + 2, rgb(c))
        ellipse(image, x, low, r - 2, r, rgb(("8a5f42", "4d7b80", "7f474a", "625d92", "758055")[i % 5]))
        rect(image, x - r // 2, low - r // 2, 2, 3, rgb("f0e6d8"))
        rect(image, x - 2, low - r - 3, 5, 3, rgb("6f6585"))
    return image


def thirty(rng, w, h):
    """Thirty slept here, round one lamp."""
    image = plaster(rng, w, h, ("1d2c38", "273a47", "354e5b", "476775"))
    cx, cy = w // 2 - 10, h - 62
    ys, xs = np.mgrid[0:h, 0:w]
    far = np.hypot(xs - cx, (ys - cy) * 1.25)
    for r, c in ((150, "3f5a62"), (112, "5a6b62"), (76, "7d7a5c"), (42, "a68f5c")):
        ring = (far < r) & ((far < r - 10) | ((xs + ys) % 2 == 0))
        image[ring, :3] = rgb(c)[:3]
    for i in range(30):  # what the lamp threw on the wall
        a = math.pi * (1.03 + (i % 15) * 0.94 / 14)
        r = 122 if i < 15 else 158
        x, y = int(cx + math.cos(a) * r), int(cy + math.sin(a) * r * 0.72)
        ellipse(image, x, y, 5, 5, rgb("1d2c38"))
        for k in range(15):
            rect(image, x - 4 - k // 3, y + 4 + k, 9 + k // 3 * 2, 1, rgb("1d2c38"))
    return image


def marks(rng, w, h):
    """Eleven, and then a circle with lines coming out of it."""
    image = plaster(rng, w, h, ("232b30", "2f3a3f", "414f53", "57686b"))
    for i in range(11):
        x = 92 + i * 27
        line(image, x, 92 + (i * 7) % 9, x + 4 - i % 3 * 3, 152 + (i * 5) % 11, rgb("bfc9c2"), 3)
    cx, cy = w - 166, 122
    for r in (28, 27, 26):
        for t in range(260):
            a = t * math.pi / 130
            put(image, int(cx + math.cos(a) * r), int(cy + math.sin(a) * r), rgb("e2c27a"))
    for k in range(12):
        a = k * math.pi / 6
        line(image, cx + math.cos(a) * 35, cy + math.sin(a) * 35, cx + math.cos(a) * 50, cy + math.sin(a) * 50, rgb("e2c27a"), 2)
    return image


def knots(rng, w, h):
    """Every sheet they had, knotted, all the way down."""
    image = plaster(rng, w, h, ("1f2836", "2a3546", "394860", "4c5f7c"))
    for y in range(h):
        x = w // 2 + int(math.sin(y * 0.021) * 10)
        n = y // 46
        t = (y % 46) / 46
        half = 3 + int(math.sin(math.pi * t) * 7)
        c = ("8d9cab", "9a7f7c", "7f9486", "a59a7c", "867f9c")[n % 5]
        rect(image, x - half, y, half * 2 + 1, 1, rgb(c))
        if half > 6:
            put(image, x - half // 2, y, rgb("c3ccd2"))
        if t < 0.1:
            rect(image, x - 7, y, 15, 1, rgb("c3ccd2"))
    return image


def nobody(rng, w, h):
    """The roots have made a room: a window, a chair, a door. Nobody has come."""
    image = plaster(rng, w, h, ("2c2a1e", "393626", "4b4731", "625c3f"))
    root = rgb("7a6248")
    dark = rgb("463828")
    def grown(points, thick):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            line(image, x0 + 1, y0 + 2, x1 + 1, y1 + 2, dark, thick)
            line(image, x0, y0, x1, y1, root, thick)
    for x in range(56, w - 60, 47):
        grown([(x, 40), (x + 5, 56), (x - 2, 66)], 2)
    x = 128
    grown([(x, 66), (x + 25, 62), (x + 50, 67), (x + 53, 92), (x + 48, 116), (x + 22, 119), (x - 2, 115), (x - 4, 90), (x, 66)], 4)
    grown([(x + 24, 64), (x + 26, 90), (x + 23, 117)], 2)
    grown([(x - 2, 90), (x + 26, 92), (x + 52, 90)], 2)
    x = 222
    grown([(x, h - 50), (x + 2, h - 68), (x - 4, h - 92), (x + 4, h - 98), (x + 8, h - 70), (x + 34, h - 71), (x + 36, h - 50)], 4)
    grown([(x + 30, h - 71), (x + 33, h - 83), (x + 40, h - 84)], 3)
    x = 300
    grown([(x, h - 50), (x + 2, h - 84), (x + 13, h - 98), (x + 28, h - 95), (x + 34, h - 80), (x + 33, h - 50)], 4)
    ellipse(image, x + 26, h - 70, 2, 2, rgb("b09a6e"))
    return image


def plan(rng, w, h):
    """She was going to dig to the sea."""
    image = plaster(rng, w, h, ("33291f", "42352a", "57463a", "70594a"))
    chalk = rgb("cfc2a8")
    y0 = 88
    line(image, 60, y0, 150, y0, chalk, 1)
    for k in range(5):
        line(image, 76 + k * 5, y0, 78 + k * 5, y0 - 6, rgb("8fa36c"), 1)
    for a, b, c, d in ((108, 88, 108, 74), (108, 74, 118, 66), (118, 66, 128, 74), (128, 74, 128, 88)):
        line(image, a, b, c, d, chalk, 1)
    x, y = 138.0, 88.0
    for k in range(230):
        nx, ny = 138 + k * 0.94, 88 + min(k, 46) * 0.8 + math.sin(k * 0.06) * 5 - max(0, k - 190) * 0.7
        if k % 9 < 6:
            line(image, x, y, nx, ny, rgb("c98f5c"), 2)
        x, y = nx, ny
    for k in range(3):
        for i in range(66):
            put(image, w - 116 + i, 92 + k * 8 + int(math.sin(i * 0.4 + k) * 2), rgb("7fb0c4"))
    bx = w - 92
    for a, b, c, d in ((bx, 84, bx + 26, 84), (bx, 84, bx + 5, 90), (bx + 26, 84, bx + 21, 90), (bx + 12, 84, bx + 12, 64), (bx + 12, 64, bx + 23, 78), (bx + 23, 78, bx + 12, 78)):
        line(image, a, b, c, d, chalk, 1)
    line(image, 214, 118, 222, 106, chalk, 2)  # and with what
    rect(image, 210, 117, 6, 7, rgb("b4574c"))
    return image


def afloat(rng, w, h):
    """The smallest lamps came down with the last of the water."""
    image = plaster(rng, w, h, ("122b44", "193954", "234c69", "306382"))
    for row in range(4):
        y = 66 + row * 18
        for x in range(w):
            put(image, x, y + 8 + int(math.sin(x * 0.09 + row) * 2), rgb("4f86a0"))
        for i in range(12):
            x = 40 + row * 9 + i * 27 + (i * row * 5) % 7
            at = y + int(math.sin(x * 0.09 + row) * 2)
            for k in range(5):
                rect(image, x - 7 + k, at + 2 + k, 15 - 2 * k, 1, rgb("a59f8f"))
            ellipse(image, x, at - 4, 4, 5, rgb("7a6f58"))
            rect(image, x - 1, at - 6, 3, 6, rgb("e8bd6a"))
    return image


def held(rng, w, h):
    """How it dreams of them: in its hand, and with a light on."""
    image = plaster(rng, w, h, ("1d1838", "28214a", "392f63", "4e4182"))
    cx, cy = w // 2 - 6, h - 86
    skin, dark, rim = rgb("6b5f98"), rgb("332a59"), rgb("9185bf")
    for x, y, r, s in ((cx - 92, cy - 34, 15, 34), (cx - 62, cy - 14, 17, 30), (cx + 60, cy - 24, 16, 34), (cx + 88, cy - 40, 14, 32), (cx + 114, cy - 28, 12, 26)):
        ellipse(image, x, y, r + 2, s + 2, dark)
        ellipse(image, x, y, r, s, skin)
        ellipse(image, x - 2, y - s + 9, r - 7, 6, rim)
    ellipse(image, cx, cy + 30, 128, 38, dark)
    ellipse(image, cx, cy + 32, 125, 36, skin)
    for k in range(3):
        line(image, cx - 70 + k * 14, cy + 34 + k * 5, cx + 62 - k * 9, cy + 30 + k * 6, dark, 1)
    x, y = cx - 22, cy - 34
    ellipse(image, cx, cy - 14, 44, 36, rgb("5d4d86"))
    rect(image, x, y, 45, 32, rgb("8a5f56"))
    for k in range(19):
        rect(image, x - 5 + k, y - k, 55 - 2 * k, 1, rgb("4a3a5c" if k % 4 else "d8d6ea"))
    rect(image, x + 32, y - 22, 6, 14, rgb("6e4c4c"))
    for a in (7, 28):
        rect(image, x + a, y + 9, 10, 10, rgb("ffcf74"))
        rect(image, x + a + 4, y + 9, 1, 10, rgb("8a5f56"))
    rect(image, x + 19, y + 14, 8, 18, rgb("4a3a5c"))
    return image


def unlit(rng, w, h):
    """Nobody ever lit it. They still go round it."""
    image = plaster(rng, w, h, ("33303a", "403c48", "544e5d", "6b6476"))
    cx, floor = w // 2 + 66, h - 54
    for i in range(22):  # everybody, hand in hand
        a = math.pi * (0.02 + i * 0.96 / 21)
        x, y = int(cx - math.cos(a) * 208), int(floor - 34 - math.sin(a) * 74)
        r = 5 + i % 3
        c = rgb(("2a2731", "302c39", "25222b")[i % 3])
        ellipse(image, x, y, r, r, c)
        for k in range(20 + r):
            rect(image, x - 4 - k // 4, y + r + k, 9 + k // 4 * 2, 1, c)
        b = math.pi * (0.02 + (i + 1) * 0.96 / 21)
        if i < 21:
            line(image, x + 4, y + r + 9, int(cx - math.cos(b) * 208) - 4, int(floor - 34 - math.sin(b) * 74) + r + 9, c, 2)
    for i in range(15):  # what they built, as high as they could
        lean = (i - 7) / 7
        line(image, cx + lean * 78, floor, cx + lean * 9, floor - 92 + abs(lean) * 20, rgb("2a2430"), 8)
        line(image, cx + lean * 78 - 1, floor, cx + lean * 9 - 1, floor - 92 + abs(lean) * 20, rgb(("8b7a78", "7b6c70", "968480")[i % 3]), 5)
    for k in range(3):
        line(image, cx - 60 + k * 14, floor - 18 - k * 22, cx + 60 - k * 14, floor - 21 - k * 22, rgb("5c5058"), 4)
    return image


def four(rng, w, h):
    """Dug out by three small ones. They cut out the snow for it as well."""
    image = plaster(rng, w, h, ("2a3560", "354274", "45548d", "5a6ba8"))
    for i in range(9):
        x, low, r = 62 + i * 24, 58 + (i * 5) % 9, 4 + i % 3
        if i in (5, 6):  # and one of them drew on the wall there
            continue
        rect(image, x, 46, 1, low - 46 - r, rgb("8a93c0"))
        for k in range(6):
            a = k * math.pi / 3 + i * 0.2
            line(image, x, low, x + math.cos(a) * r, low + math.sin(a) * r, rgb("ccd4f0"), 1)
    return image


def seam(rng, w, h):
    """Rock in beds, and between two of them the coal that they came for."""
    image = plaster(rng, w, h, ("231f2a", "2e2934", "3b3541", "4a424d"))
    dip = np.arange(w) * 0.05 + smooth_noise(rng, w, 60) * 9
    for at, thick, colours in ((96, 30, ("0f0e17", "191722", "2a2737")), (168, 11, ("14121c", "1e1b28", "2f2b3c")), (236, 24, ("0f0e17", "191722", "2a2737")), (420, 30, ("0f0e17", "191722", "2a2737")), (600, 20, ("14121c", "1e1b28", "2f2b3c"))):
        for x in range(0, w, 2):
            top = int(at + dip[x])
            rect(image, x, top, 2, thick, rgb(colours[1]))
            rect(image, x, top, 2, 2, rgb("57495a"))
            rect(image, x, top + thick - 3, 2, 3, rgb(colours[0]))
        for _ in range(w // 9):  # it breaks along flat faces, and those catch the light
            x, y = int(rng.integers(0, w - 8)), int(rng.integers(5, max(6, thick - 5)))
            rect(image, x, int(at + dip[x]) + y, int(rng.integers(2, 7)), 1, rgb(colours[2] if rng.random() < 0.8 else "56618a"))
    return image


def prop(image, x, top, foot, lean=0):
    """A pit prop, with a wedge over it."""
    for k in range(9):
        line(image, x + k + lean, top, x + k, foot, rgb("8a6748" if k == 1 else "6b4d3a" if k < 6 else "47332c"), 1)
    rect(image, x - 9 + lean, top - 6, 27, 7, rgb("5b4234"))
    rect(image, x - 9 + lean, top - 6, 27, 1, rgb("9a7752"))


def heel(rng, w, h):
    """Somebody put a heel through the roof, and the props went like matches."""
    image = seam(rng, w, h)
    foot = h - 64
    cx = 12 * 16 + 32
    for k, c in enumerate(("56678c", "3c4a6a", "2a354f", "1c2438")):  # what came down with it, and the cold that came in
        ellipse(image, cx, 26, 104 - k * 15, 92 - k * 17, rgb(c))
    for k in range(9):
        a = math.pi * (0.08 + 0.105 * k)
        x0, y0 = cx + math.cos(a) * 98, 26 + math.sin(a) * 88
        line(image, x0, y0, x0 + math.cos(a + 0.2) * 34, y0 + math.sin(a + 0.2) * 26, rgb("7f93bd"), 1)
        line(image, x0 + math.cos(a + 0.2) * 34, y0 + math.sin(a + 0.2) * 26, x0 + math.cos(a - 0.1) * 52, y0 + math.sin(a - 0.1) * 44, rgb("56678c"), 1)
    prop(image, 66, 74, foot)
    for x0, y0, x1, y1 in ((132, foot, 158, foot - 62), (196, foot - 4, 246, foot - 40), (262, foot, 250, foot - 70)):
        for k in range(8):
            line(image, x0 + k, y0, x1 + k, y1, rgb("8a6748" if k == 1 else "6b4d3a" if k < 5 else "47332c"), 1)
        for k in range(0, 9, 2):
            line(image, x1 + k, y1, x1 + k + 2, y1 - 6 - (k * 5) % 7, rgb("c49a6a"), 1)
    return image


def props(rng, w, h):
    """One every two steps, and each of them was somebody's to look after."""
    image = seam(rng, w, h)
    foot = h - 56
    for i, x in enumerate(range(54, w - 40, 74)):
        prop(image, x, 46 + (i * 7) % 11, foot, (i * 5) % 7 - 3)
        if i % 3 == 1:  # his mark, so that he would know it again
            for k in range(1 + i % 4):
                rect(image, x + 2, foot - 56 + k * 4, 5, 1, rgb("c9b79a"))
    for i, x in enumerate(range(91, w - 60, 222)):
        small_lamp(image, x, 74 + i * 3)
    return image


def chain(image, x, top, foot, colour="7d8498", dark="3c4254"):
    for y in range(top, foot, 8):
        rect(image, x - 2, y, 5, 5, rgb(dark))
        rect(image, x - 1, y, 3, 5, rgb(colour))
        rect(image, x, y + 1, 1, 3, rgb(dark))
        rect(image, x, y + 5, 1, 3, rgb(colour))


def cages(rng, w, h):
    """A wheel at the top, and one chain over it, with a cage at each end."""
    image = seam(rng, w, h)
    for x in (52, w // 2 + 3, w - 64):  # what they ran between
        rect(image, x, 40, 10, h - 80, rgb("53403a"))
        rect(image, x, 40, 2, h - 80, rgb("8a6a54"))
        rect(image, x + 8, 40, 2, h - 80, rgb("352a2c"))
    for y in range(96, h - 60, 88):
        rect(image, 52, y, w - 106, 7, rgb("47363a"))
        rect(image, 52, y, w - 106, 1, rgb("7a5d50"))
    cx, r = w // 2 + 8, 64
    for at in (cx - r, cx + r):
        chain(image, at, 104, h - 60)
    wheel(image, cx, 104, r, 10, "77809a", "2c3244")
    for y in range(190, h - 80, 128):  # how far up, in chalk
        n = (h - y) // 128
        for k in range(n):
            rect(image, w - 88 + k * 4, y, 2, 9, rgb("a9a4b4"))
    return image


def weigh(rng, w, h):
    """Windows down to the yard of it, so that whoever weighed could see who was coming. And the clock of the scales."""
    image = boards(rng, w, h, ("3a2c2b", "4b3934", "5f4940", "77604f"), 15, lying=True)
    for x0 in (70, 176):
        a, b, top, tall = x0, 90, 52, 84
        rect(image, a - 6, top - 6, b + 12, tall + 12, rgb("2b2022"))
        rect(image, a - 6, top - 6, b + 12, 2, rgb("94765e"))
        rect(image, a, top, b, tall, rgb("27355c"))
        for k, c in enumerate(("31426e", "3d5080", "4b6092")):
            rect(image, a, top + 42 + k * 9, b, tall - 42 - k * 9, rgb(c))
        for i, (at, up, wide) in enumerate(((8, 54, 11), (32, 66, 9), (58, 46, 13), (78, 60, 8))):  # every chimney of it, and nothing coming out
            rect(image, a + at, top + tall - up, wide, up, rgb("171d36"))
            rect(image, a + at - 1, top + tall - up, wide + 2, 4, rgb("222a49"))
            rect(image, a + at - 1, top + tall - up - 2, wide + 2, 2, rgb("c4d2ee"))
        for i in range(3):  # roofs like saws
            for k in range(14):
                rect(image, a + i * 30 + k * 2, top + tall - 12 - k // 2, 2, 12 + k // 2, rgb("11162b"))
                rect(image, a + i * 30 + k * 2, top + tall - 13 - k // 2, 2, 1, rgb("8fa3cc"))
        rect(image, a + (49 if x0 < 100 else 20), top + tall - 7, 3, 4, rgb("e07a3c"))  # but one
        rect(image, a, top + tall // 2, b, 3, rgb("2b2022"))
        rect(image, a + b // 2 - 1, top, 3, tall, rgb("2b2022"))
        for k in range(5):
            rect(image, a + k * 2, top + tall - 2 - k, b - k * 9, 1, rgb("dfe8f8"))
    cx, cy = 296, 92
    ellipse(image, cx, cy, 25, 25, rgb("2b2022"))
    ellipse(image, cx, cy, 23, 23, rgb("b0905c"))
    ellipse(image, cx, cy, 20, 20, rgb("ded2b4"))
    for k in range(12):
        t = k * math.tau / 12
        line(image, cx + math.cos(t) * 15, cy + math.sin(t) * 15, cx + math.cos(t) * 18, cy + math.sin(t) * 18, rgb("5a4636"), 1)
    line(image, cx, cy, cx - 11, cy + 9, rgb("a13f38"), 2)
    rect(image, cx - 3, cy + 25, 6, h - 50 - cy - 25, rgb("7e6543"))
    rect(image, cx - 3, cy + 25, 1, h - 50 - cy - 25, rgb("c3a56c"))
    return image


def sags(image, points, colour, dark, slack=7):
    """A rope from one to the next, and how it hangs between them."""
    out = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(2, int(abs(x1 - x0)))
        for k in range(n + 1):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + slack * 4 * t * (1 - t)
            rect(image, int(x), int(y), 2, 2, rgb(colour if int(x) // 3 % 2 else dark))
            put(image, int(x), int(y) + 2, rgb("1b1720"))
            out.append((x, y))
    return out


def rooted(rng, w, h, many):
    """Earth, and the roots of the big tree in it: they go the same way as the hare does, and get thinner."""
    image = plaster(rng, w, h, ("241d24", "2f262b", "3d3134", "4d3e3c"))
    for i, (x, y, way, thick) in enumerate(many):
        for k in range(330):
            at = way + math.sin(k * 0.021 + i * 1.7) * 0.5
            x, y = x + math.cos(at) * 1.6, y + math.sin(at) * 1.1
            r = thick * (1 - k / 360)
            rect(image, int(x), int(y - r / 2), 3, max(1, int(r)), rgb("5b4438" if k % 23 else "47342e"))
            rect(image, int(x), int(y - r / 2), 3, 1, rgb("8b6a51"))
            rect(image, int(x), int(y + r / 2), 3, 2, rgb("1d171d"))
            if k % 61 == 40:
                for j in range(26):  # and what comes off them, and hangs
                    put(image, int(x + math.sin(j * 0.3 + i) * 3), int(y + r / 2) + j, rgb("6a5041"))
    return image


def roots(rng, w, h):
    """In under the foot of it, and a rope that does the same."""
    image = rooted(rng, w, h, ((0, 56, 0.1, 13), (40, 96, -0.12, 9), (170, 50, 0.24, 8)))
    sags(image, [((x - 151 + ROUND) * TILE, h - (y + ROUND) * TILE) for x, y in ((147, 10), (153, 10.3), (160, 10.5), (173, 10.6))], "b08d5f", "7d6144")
    return image


def line_of_bells(rng, w, h):
    """The rope goes on, away from the wood, and a bell at every turn of it."""
    image = rooted(rng, w, h, ((0, 70, 0.34, 17), (30, 190, -0.1, 11), (150, 30, 0.5, 13), (330, 40, 0.62, 12), (440, 60, 0.2, 10), (190, 230, 0.05, 9)))
    spot = lambda x, y: ((x - 168 + ROUND) * TILE, h - (y - 1 + ROUND) * TILE)  # noqa: E731
    sags(image, [spot(*at) for at in ((164, 10.5), (169, 10.6), (176, 12.2), (181.5, 13), (187, 13.8), (194, 15.2), (208, 15.6))], "b08d5f", "7d6144")
    for x, top, foot in ((176, 12.2, 8.6), (181.5, 13, 9.6), (187, 13.8, 10.6)):
        sx, sy = spot(x, top)
        rect(image, int(sx), int(sy), 1, int((top - foot) * TILE), rgb("94754f"))
    return image


def lumps(rng, w, h):
    """Where the coal for the stove was kept: and a hook for each bucket, as low as whoever carried it."""
    image = bricks(rng, w, h, ("23212c", "2c2a36", "383541", "47434f"), 24, 11)
    ys, xs = np.mgrid[0:h, 0:w]
    soot = smooth_noise(rng, w, 50)[None, :] * 60 + 90 > h - ys  # black, as high as it once lay
    image[soot & (BAYER[ys % 4, xs % 4] < 0.7), :3] = rgb("15141c")[:3]
    spot = lambda x, y: (int((x + 1 + ROUND) * TILE), int(h - (y - 1 + ROUND) * TILE))  # noqa: E731
    x0, y0 = spot(26, 9.6)
    rect(image, x0, y0, 20 * TILE, 4, rgb("6d5444"))
    rect(image, x0, y0, 20 * TILE, 1, rgb("a98468"))
    for i, c in enumerate(("7c4744", "4d6478", "7a7450", "6a5470", "4e7063", "8a5d3c")):  # the six of them, by colour
        x = x0 + 22 + i * 52
        rect(image, x, y0 + 4, 2, 6, rgb("8b8aa6"))
        for k in range(15):
            rect(image, x - 7 + k // 5, y0 + 13 + k, 16 - k // 5 * 2, 1, rgb(c))
        rect(image, x - 7, y0 + 12, 16, 2, rgb("c9c2d2"))
        for k in range(-6, 8):
            put(image, x + k, y0 + 12 - round(math.sqrt(max(0, 49 - k * k)) * 0.8), rgb("8b8aa6"))
    for i in range(5):  # how many mornings
        for k in range(4):
            x, y = spot(51.5 + i * 1.1, 14.4)
            rect(image, x + k * 3, y, 1, 9, rgb("a9a4b4"))
        line(image, x - 2, y + 7, x + 11, y + 2, rgb("a9a4b4"), 1)
    for k in range(60):  # down here it came
        x, y = spot(53.5, 16)
        half = 6 + k // 3
        if k % 2:
            rect(image, x - half, y + k, half * 2, 1, rgb("4c5670"))
    return image


def loops(rng, w, h):
    """Dug through the snow, and a rope along it, with as many loops as there were hands, and one more."""
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    pack = smooth_noise(rng, w, 40)[None, :] + smooth_noise(rng, h, 20)[:, None] + np.sin(ys * 0.21 + np.sin(xs * 0.012) * 4) * 0.22
    tones(image, 0.2 + pack * 1.5 + (1 - ys / h) * 0.5, ("27345c", "33446f", "425887", "5870a3", "7089bd"))
    for _ in range(w // 5):  # the marks of the spades
        x, y = int(rng.integers(0, w - 12)), int(rng.integers(0, h))
        line(image, x, y, x + int(rng.integers(5, 12)), y - int(rng.integers(2, 6)), rgb("2b3a66" if rng.random() < 0.6 else "8ba4d3"), 1)
    spot = lambda x, y: (int((x - 60 + ROUND) * TILE), int(h - (y + ROUND) * TILE))  # noqa: E731
    held = [91.8, *(94 + i * 2.4 + 0.5 for i in range(6))]
    way = [spot(*at) for at in ((58, 14), (66, 13.6), (71.5, 13.4), (75, 10.2), (81, 10.6), (84, 12.4), (87, 12), (90, 8.4), *((x, 5.15) for x in held), (109, 5), (113, 2.6), (116.3, 2.35), (124, 2.9), (130, 3))]
    sags(image, way, "c2574f", "8d3b41", 4)
    for x in held:
        px, py = spot(x, 5.15)
        for k in range(20):
            a = k / 20 * math.tau
            rect(image, int(px + math.cos(a) * 4), int(py + 6 + math.sin(a) * 5), 2, 2, rgb("c2574f"))
    for x, y in ((69, 14.4), (79, 12), (97, 8.4), (105, 7.6), (118, 3.3)):  # where a candle stood
        px, py = spot(x, y)
        ellipse(image, px, py, 9, 10, rgb("202a4d"))
        rect(image, px - 2, py + 2, 4, 7, rgb("c9c2ae"))
        put(image, px, py + 1, rgb("3a3038"))
    for i in range(7):  # and the walls of the houses it goes by
        x = int(w * (0.08 + i * 0.14))
        rect(image, x, h - 46, 30, 46, rgb("4a4560"))
        rect(image, x, h - 46, 30, 2, rgb("a9bfe4"))
    return image


def steps(rng, w, h):
    """Where it comes up: and it smells of apples already."""
    image = bricks(rng, w, h, ("2f3a43", "3a4750", "48575d", "5a6b6c"), 24, 12)
    floor = h - 176
    for x in range(w):  # snow, as far in as it got
        k = int(34 - x * 0.22 + math.sin(x * 0.11) * 4)
        if x < 128 and k > 1:
            rect(image, x, floor - k, 1, k, rgb("8ea6d2"))
            rect(image, x, floor - k, 1, 2, rgb("c4d6ef"))
    for i in range(7):  # hooks, at the height of six of them and one: the mittens are still wet
        x, y = 139 + i * 15, h - 122 - (i * 5) % 7
        rect(image, x, y, 3, 5, rgb("a98468"))
        if i < 6:
            mitten = rgb(("7c4744", "4d6478", "7a7450", "6a5470", "4e7063", "8a5d3c")[i])
            rect(image, x - 2, y + 5, 7, 9, mitten)
            rect(image, x + 5, y + 8, 2, 4, mitten)
            rect(image, x - 2, y + 5, 7, 2, rgb("c9c2d2"))
    return image


ROOMS = {  # how it is painted, and its rim: shade, stone, light; and what the floor is laid with
    "store": (store, ("4a4862", "8e8ca8", "d3d2e2"), 26),
    "low": (low, ("4a3b3d", "8a6f62", "c4a48c"), 17),
    "well": (well, ("3e4866", "7f8db0", "cfdaf0"), 22),
    "oil": (oil, ("55403c", "9c7d62", "e2c39a"), 28),
    "filling": (filling, ("3b5557", "7ba0a0", "d3e8e2"), 12),
    "wicks": (wicks, ("50464f", "96888a", "e0d3c8"), 24),
    "bunks": (bunks, ("4f3639", "a07663", "e4bd9c"), 34),
    "foot": (foot, ("424d6c", "8292b5", "d6e1f5"), 24),
    "stairs": (stairs, ("424d6c", "8292b5", "d6e1f5"), 24),
    "flour": (flour, ("55453f", "a48c76", "ecdcc0"), 26),
    "apples": (apples, ("454a40", "8a9076", "d3d8b4"), 22),
    "passage": (passage, ("423d47", "7f7a86", "bdbac6"), 15),
    "lane": (lane, ("46598c", "a9c1e6", "f1f8ff"), 30),
    "cobbler": (cobbler, ("424636", "8f8f69", "d9d8a6"), 28),
    "weaver": (weaver, ("513848", "a3768a", "ecc4cf"), 24),
    "clocks": (clocks, ("2f454b", "6f9594", "c6e4da"), 26),
    "toys": (toys, ("5a3a3c", "b17a5e", "f3cb96"), 20),
    "attic": (attic, ("43384a", "8d768a", "d8c0cd"), 32),
    "pay": (pay, ("2b3a34", "6f8a74", "c5dcb4"), 20),
    "sleepers": (sleepers, ("2b2f4e", "6c759f", "c0c9ea"), 27),
    "wash": (wash, ("27474a", "6ba09a", "c6ece2"), 18),
    "boots": (boots, ("4b3028", "a06f4f", "efc090"), 23),
    "pipes": (pipes, ("3a2b3b", "8b6473", "dcb0b0"), 31),
    "damper": (damper, ("2b3846", "73899c", "d2e2ee"), 26),
    "mess": (mess, ("463c2d", "a08f63", "f0dfa6"), 22),
    "kept": (kept, ("2a2433", "71647c", "c4b6c8"), 17),
    "ropes": (ropes, ("4a2f2a", "a57752", "eec48d"), 19),
    "ringer": (ringer, ("4e2d32", "a86c62", "f0bfa8"), 21),
    "cracked": (cracked, ("2b3a38", "6f8c7d", "cbe3cc"), 25),
    "den": (den, ("45312a", "9c7657", "edc894"), 14),
    "hoist": (hoist, ("2b2a42", "706d9a", "c5c2e6"), 23),
    "numbers": (numbers, ("3a3328", "8d7c58", "e6d5a4"), 18),
    "washing": (washing, ("223a45", "5f8f9a", "c2e2e2"), 27),
    "hands": (handprints, ("432b25", "a26a50", "efbd9a"), 17),
    "dormitory": (dormitory, ("32264a", "8168a8", "d6c2f0"), 24),
    "supper": (supper, ("323b28", "7f915c", "dde8b0"), 20),
    "footings": (footings, ("26334f", "6079a6", "bdd0f0"), 26),
    "cistern": (cistern, ("17404a", "45918f", "b0e8dc"), 22),
    "ashes": (ashes, ("302e33", "7d777c", "d3cdd0"), 16),
    "buckets": (buckets, ("382c25", "8a6f59", "e0c5a4"), 20),
    "ember": (ember, ("47242a", "b0603f", "ffc887"), 15),
    "stones": (stones, ("2f3547", "77839e", "cfdbee"), 18),
    "sacks": (sacks, ("41372d", "a08a68", "eedcb8"), 19),
    "chimneys": (chimneys, ("2e2747", "7c6fae", "d2c8f2"), 16),
    "winter": (winter, ("253152", "6b80b4", "c8d6f6"), 24),
    "turns": (turns, ("352b28", "8f7867", "e2cfba"), 16),
    "underfoot": (underfoot, ("2a3247", "7185a8", "d0def2"), 21),
    "soup": (soup, ("442f28", "a87a5c", "f2ceaa"), 17),
    "drips": (drips, ("1a3a42", "4f8e96", "b8e6e4"), 15),
    "blocks": (blocks, ("204352", "5d9fb0", "c6eef2"), 20),
    "glass": (glass, ("322b40", "8a7cae", "dfd2f4"), 18),
    "thirty": (thirty, ("223440", "5e8292", "c2e0e8"), 20),
    "marks": (marks, ("293338", "72868a", "d2e0de"), 22),
    "knots": (knots, ("263143", "667d9f", "c6d6ec"), 18),
    "nobody": (nobody, ("343121", "80794f", "dcd49c"), 17),
    "plan": (plan, ("3b2f25", "94765e", "e8cca8"), 19),
    "afloat": (afloat, ("173550", "4783a4", "b4dcf0"), 20),
    "held": (held, ("241d44", "6757a4", "cabef6"), 23),
    "unlit": (unlit, ("3b3744", "857c94", "dcd4e8"), 21),
    "heel": (heel, ("2b3348", "6f7f9f", "d2def2"), 19),
    "props": (props, ("33292c", "7a6561", "cbb3a2"), 21),
    "cages": (cages, ("2c2a38", "6d6a82", "c2bfd6"), 25),
    "weigh": (weigh, ("43302a", "96735a", "ebcba4"), 18),
    "roots": (roots, ("3a2a26", "84664f", "d9b68c"), 19),
    "line": (line_of_bells, ("3a2a26", "84664f", "d9b68c"), 23),
    "lumps": (lumps, ("2f2c36", "746f7e", "c4bccb"), 20),
    "loops": (loops, ("46598c", "a9c1e6", "f1f8ff"), 28),
    "steps": (steps, ("41505a", "8ea3a6", "dfeee4"), 24),
    "four": (four, ("303c6c", "7384c4", "d2dcfa"), 15),
}


HOUSE = (None, ("5b3a40", "9c6a5a", "e6c3a0"), 16)


def back(level, chamber):
    paint = ROOMS[chamber["kind"]][0]
    x, y, w, h = extent(chamber)
    image = paint(np.random.default_rng(abs(x * 7 + y)), w * TILE, h * TILE)
    ys, xs = np.mgrid[0 : h * TILE, 0 : w * TILE]
    # A little darker right by what is solid, so that it stands clear of it.
    near = reach(mask(level, (x, y, w, h)), 9)
    dim = (near < 9) & ((9 - near) / 9 * 0.75 > BAYER[ys % 4, xs % 4])
    image[dim, :3] = (image[dim, :3] * 0.72).astype(np.uint8)
    return image


def blocks(hard):
    """What stands about in the room and is no more than four tiles wide, and not the wall of it."""
    out = np.zeros_like(hard)
    H, W = hard.shape
    for r in range(0, H, TILE):
        cells = hard[r, ::TILE]
        c = 0
        while c < len(cells):
            n = c
            while n < len(cells) and cells[n]:
                n += 1
            if 0 < n - c <= 4 and c > 0 and n < len(cells):
                out[r : r + TILE, c * TILE : n * TILE] = True
            c = max(n, c + 1)
    return out


def reach(there, far):
    """How many pixels it is to the nearest of what is `there`, as far as that."""
    out = np.full(there.shape, far, dtype=np.int32)
    now = there.copy()
    for k in range(far):
        out[now & (out == far)] = k
        wide = np.pad(now, 1)
        now = wide[1:-1, 1:-1] | wide[:-2, 1:-1] | wide[2:, 1:-1] | wide[1:-1, :-2] | wide[1:-1, 2:]
    return out


def front(level, chamber):
    """The edge of the ground: its rim where it can be stood on, stones up its sides, and then nothing but dark."""
    x, y, w, h = extent(chamber, "front")
    hard = mask(level, (x, y, w, h))
    _, colours, long = ROOMS.get(chamber["kind"], HOUSE)
    shade, stone, bright = (np.array(rgb(c)) for c in colours)
    H, W = hard.shape
    ys, xs = np.mgrid[0:H, 0:W]
    rng = np.random.default_rng(abs(x * 3 + y))
    deep = reach(~hard, DEEP)
    image = blank(W, H)
    dark = np.array((9, 10, 20))
    image[hard] = (*dark, 255)
    tone, joint = courses(rng, W, H, long, 9)
    fades = np.clip(1 - (deep - 5) / (DEEP - 5), 0, 1) ** 1.6
    seen = hard & (deep < DEEP) & (fades * 0.9 > BAYER[ys % 4, xs % 4])
    image[seen, :3] = (shade * (0.62 + tone[..., None] * 0.3) * np.where(joint, 0.6, 1)[..., None]).astype(np.uint8)[seen]
    whole = blocks(hard)
    image[whole, :3] = (stone * (0.5 + tone[..., None] * 0.12) * np.where(joint, 0.72, 1)[..., None]).astype(np.uint8)[whole]
    # How far it is under an open top, and beside or over one that is open.
    under = np.full((H, W), 99)
    over = np.full((H, W), 99)
    for r in range(1, H):
        under[r] = np.where(hard[r], np.where(hard[r - 1], np.minimum(under[r - 1] + 1, 99), 0), 99)
    for r in range(H - 2, -1, -1):
        over[r] = np.where(hard[r], np.where(hard[r + 1], np.minimum(over[r + 1] + 1, 99), 0), 99)
    side = hard & (deep < 6) & (under > 6) & (over > 5)
    block = ys // 11 % 2
    image[side, :3] = np.where((ys % 11 == 0)[..., None], shade, stone * np.where(block, 0.86, 1)[..., None])[side]
    image[side & (deep == 0), :3] = (bright * 0.86).astype(np.uint8)
    lintel = hard & (over < 5)
    image[lintel, :3] = np.where((xs % long == 0)[..., None], shade, stone * 0.72)[lintel]
    image[lintel & (over == 0), :3] = shade
    slab = hard & (under < 8)
    image[slab, :3] = np.where((xs % long == 0)[..., None], shade, stone)[slab]
    image[slab & (under < 2), :3] = bright
    image[slab & (under == 7), :3] = shade
    return image


def carried_on(image, hard):
    """A front by hand, where the floors and the ceilings in it go on to the side, fading, into what was left dark:
    under what stands on the floor, in behind a step, and in the wall."""
    dark = hard & (image[..., :3].max(axis=2) < 34)
    lost = dark & (reach(reach(~dark, 4) == 4, 5) < 5)  # and not a joint between two stones
    # What lies flat: so far under an open top, or over an open bottom.
    flat = np.zeros_like(hard)
    for way in (1, -1):
        far = np.full(hard.shape[1], 99)
        for r in range(hard.shape[0])[::way]:
            far = np.where(hard[r], far + 1, 0)
            flat[r] |= hard[r] & (far <= 20)
    # But not what stands upright at the end of it, which would be seen twice.
    for way in (1, -1):
        far = np.full(hard.shape[0], 99)
        for c in range(hard.shape[1])[::way]:
            far = np.where(hard[:, c], far + 1, 0)
            flat[:, c] &= far > 15
    best = image[..., :3].astype(float)
    for flip in (1, -1):
        gone, there, level_, from_ = lost[:, ::flip], best[:, ::flip], flat[:, ::flip], image[:, ::flip, :3]
        since = np.zeros(gone.shape[0], dtype=int)
        for c in range(1, gone.shape[1]):
            since = np.where(gone[:, c], since + 1, 0)
            back = np.clip(c - 2 * since + 1, 0, c)  # as in a mirror, from where it was last painted
            rows = np.nonzero((since > 0) & (since < FAR_IN) & (c - 2 * since + 1 >= 0) & level_[np.arange(len(back)), back])[0]
            fade = np.floor((1 - since[rows] / FAR_IN) ** 1.2 * 10) / 10
            there[rows, c] = np.maximum(there[rows, c], from_[rows, back[rows]] * fade[:, None])
    out = image.copy()
    out[lost, :3] = best[lost].clip(0, 255).astype(np.uint8)
    return out


def put_up_since(image, hard):
    """A wall that is not in the picture yet, or is not there any more, out of what is: for each tile of it, and each that it changes the edge of,
    the nearest in the picture that has room on the same sides."""
    now = hard[::TILE, ::TILE]
    was = (image[..., 3] > 0).reshape(now.shape[0], TILE, now.shape[1], TILE).any(axis=(1, 3))
    if (now == was).all():
        return image
    round_it = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    sides = lambda there: np.stack([np.pad(there, 1, mode="edge")[1 + a : 1 + a + there.shape[0], 1 + b : 1 + b + there.shape[1]] for a, b in round_it])  # noqa: E731
    before, after = sides(was), sides(now)
    out = image.copy()
    for r, c in zip(*np.nonzero(was & ~now)):  # and one that has been taken down, if it was there from edge to edge
        if (image[r * TILE : (r + 1) * TILE, c * TILE : (c + 1) * TILE, 3] > 0).mean() > 0.6:
            out[r * TILE : (r + 1) * TILE, c * TILE : (c + 1) * TILE] = 0
    rows, cols = np.nonzero(was)
    whole = (rows % (was.shape[0] - 1) > 0) & (cols % (was.shape[1] - 1) > 0)  # of the others it is not seen what is beside them
    rows, cols = rows[whole], cols[whole]
    for r, c in zip(*np.nonzero(now & (~was | (before != after).any(axis=0)))):
        # That it is open right beside or over it matters most, and then the corners.
        off = [sum((4 if a == 0 or b == 0 else 1) for k, (a, b) in enumerate(round_it) if before[k, i, j] != after[k, r, c]) * 1000 + abs(i - r) + abs(j - c) for i, j in zip(rows, cols)]
        i, j = rows[int(np.argmin(off))], cols[int(np.argmin(off))]
        out[r * TILE : (r + 1) * TILE, c * TILE : (c + 1) * TILE] = image[i * TILE : (i + 1) * TILE, j * TILE : (j + 1) * TILE]
    return out


def fits(name, mine, level, room, part):
    """One by hand, if it is as large as it has to be, and solid where the room is."""
    x, y, w, h = extent(room, part)
    assert mine.shape == (h * TILE, w * TILE, 4), f"art/rooms/{name}.png is to be {w * TILE} by {h * TILE}"
    if part == "back":
        return mine
    hard = mask(level, (x, y, w, h))
    mine = put_up_since(mine, hard)
    assert not (mine[..., 3] > 0)[~hard].mean() > 0.01, f"art/rooms/{name}.png has something where one can be"
    assert (mine[..., 3] > 0)[hard & (reach(~hard, 8) < 8)].mean() > 0.97, f"art/rooms/{name}.png has holes along its edges"
    return carried_on(mine, hard)


def in_the_tree(level, chamber, image):
    """A tree with room in it is seen from the wood as well: nothing of the room is to show outside of its bark."""
    x, y, w, h = chamber["box"]
    if not any(a <= x and x + w <= a + c and b <= y < b + d for a, b, c, d in level.boles):
        return image
    left, low, _, high = extent(chamber)
    x0, x1 = round((x - 1 - left) * TILE), round((x + w + 1 - left) * TILE)
    y0, y1 = round((low + high - y - h) * TILE), round((low + high - y + 1) * TILE)
    out = np.zeros_like(image)
    out[y0:y1, x0:x1] = image[y0:y1, x0:x1]
    return out


def wider(there):
    """And whatever is right beside it."""
    wide = np.pad(there, 1)
    return wide[:-2, 1:-1] | wide[2:, 1:-1] | wide[1:-1, :-2] | wide[1:-1, 2:]


def shut(level, chamber, image):
    """What is only to be got at from another room is rock from this one, and not seen into."""
    x, y, w, h = extent(chamber, "front")
    free = ~mask(level, (x, y, w, h))[::TILE, ::TILE]
    ups, along = np.mgrid[y + h - 0.5 : y - 0.5 : -1, x + 0.5 : x + w + 0.5]
    inside = lambda box: (box[0] <= along) & (along <= box[0] + box[2]) & (box[1] <= ups) & (ups <= box[1] + box[3])  # noqa: E731
    others = np.any([inside(c["box"]) for c in level.chambers if c is not chamber] or [np.zeros_like(free)], axis=0)
    mine = free & inside(chamber["box"])
    indoors = mine | others
    more = mine
    while more.any():
        # Out of doors and in again somewhere else does not count: between two rooms there are two tiles at most.
        near = mine & indoors
        for _ in range(2):
            near = near | (wider(near) & mine & ~indoors)
        more = free & ~mine & np.where(others, wider(near), wider(mine))
        mine = mine | more
    image[np.kron(free & ~mine, np.ones((TILE, TILE), dtype=bool))] = (9, 10, 20, 255)
    return image


def pictures(all_levels):
    out = {}
    by_hand = hand.rooms()
    for level in all_levels:
        for chamber in level.chambers:
            if chamber["kind"]:
                name = f"{level.slug}-{chamber['kind']}"
                for part, paint in (("back", back), ("front", front)):
                    image = paint(level, chamber)
                    mine = by_hand.pop(f"{name}-{part}", None)
                    if mine is not None:
                        image = fits(f"{name}-{part}", mine, level, chamber, part)
                    if part == "front":
                        image = shut(level, chamber, image)
                    out[f"room-{name}-{part}"] = in_the_tree(level, chamber, image)
        for room in level.insides:
            for part in ("back", "front"):
                name = f"{level.slug}-{room['kind']}-{part}"
                if name in by_hand:
                    out[f"room-{name}"] = fits(name, by_hand.pop(name), level, room, part)
    assert not by_hand, f"no such room: {sorted(by_hand)}"
    out["door-light"] = spill(48, 48)
    out["door-lamp"] = bracket()
    out["door-post"] = post()
    out["door-light-up"] = shaft(48, 48)
    out["door-head"] = np.rot90(post(), -1).copy()
    return out, {}


# --- Ways from one to the next ---------------------------------------------


def spill(w, h):
    """Light that comes in at a door from the right, where it is lost again in the thick of the wall."""
    ys, xs = np.mgrid[0:h, 0:w]
    at = xs / w
    much = np.where(at < 0.55, (at / 0.55) ** 1.7, np.clip((1 - at) / 0.45, 0, 1) ** 1.4)
    much = much * np.clip((np.minimum(ys, h - 1 - ys) + 5) / 9, 0, 1)
    much = np.floor(much * 8 + BAYER[ys % 4, xs % 4]) / 8
    image = np.full((h, w, 4), 255, dtype=np.uint8)
    image[..., 3] = (much * 235).astype(np.uint8)
    return image


def shaft(w, h):
    """The same from over a hatch, and spread a little as it comes down."""
    ys, xs = np.mgrid[0:h, 0:w]
    down = ys / h
    side = (np.abs(xs - (w - 1) / 2) / (w / 2)) / (0.72 + down * 0.28)
    much = np.where(down > 0.3, np.clip((1 - down) / 0.7, 0, 1) ** 1.3, np.sin(down / 0.3 * math.pi / 2)) * np.clip((1 - side) * 3.2, 0, 1)
    image = np.full((h, w, 4), 255, dtype=np.uint8)
    image[..., 3] = (np.floor(much * 8 + BAYER[ys % 4, xs % 4]) / 8 * 235).clip(0, 255).astype(np.uint8)
    return image


def post():
    """What a door is set in: a post, stretched to the height of it."""
    image = blank(7, 16)
    image[:] = (*rgb("6f5552"), 255)
    image[:, :2, :3] = rgb("c39a80")
    image[:, 6, :3] = rgb("2b202b")
    image[:, 5, :3] = rgb("4b383d")
    return image


def bracket():
    """A small lamp on an arm, over a door."""
    image = blank(13, 17)
    rect(image, 0, 0, 13, 2, rgb("2b202b"))
    rect(image, 0, 0, 13, 1, rgb("8f7f8d"))
    rect(image, 7, 2, 1, 3, rgb("8f7f8d"))
    rect(image, 4, 5, 7, 2, rgb("8f7f8d"))
    rect(image, 4, 7, 7, 7, rgb("ffd77a"))
    rect(image, 6, 8, 3, 5, rgb("fff6cf"))
    rect(image, 4, 7, 1, 7, rgb("41344a"))
    rect(image, 10, 7, 1, 7, rgb("41344a"))
    rect(image, 3, 14, 9, 2, rgb("8f7f8d"))
    return image


def mouth(level, x, y, way, high):
    """Where a way along widens out into a room, from the line at X: as far off as that, or 0 if it does not."""
    for k in range(1, 7):
        at = x + (k if way > 0 else -k - 1)
        if solid(level, at, y):
            return 0
        if not solid(level, at, y + high):
            return k
    return 0


def doors(level):
    out = []
    ice = lambda x, y: any(level.rows[level.height - 1 - y][a] == "=" for a in (x - 1, x) if 0 <= a < level.width)  # noqa: E731
    for n, (i, j, along, x, y, long) in enumerate(ways(level)):
        cold = bool(along) and ice(x, y)
        tint = [0.62, 0.86, 1, 1] if cold else [1, 0.64, 0.27, 1]
        shone = lambda room: script("rooms", "DoorLight", room=room, much=(0.42 if along else 0.34 if long < 6 else 0.16) * (0.9 if cold else 1))  # noqa: E731
        dim = dict(unlit=True, tint=tint[:3] + [0])
        if along:
            out.append(thing(f"door-{n}-a", {**sprite("door-light.png", 3, long, 45, **dim), **shone(i)}, x - (0.9 if i < 0 else 0.3), y + long / 2))
            out.append(thing(f"door-{n}-b", {**sprite("door-light.png", 3, long, 45, **dim), **shone(j)}, x + (0.9 if j < 0 else 0.3), y + long / 2, sx=-1))
            if long > 6:
                continue
            for way, room in ((-1, i), (1, j)):
                if room < 0 and level.region != "snowfield":
                    continue
                far = mouth(level, x, y, way, long)
                if not far:
                    continue
                at = x + way * far
                if room < 0 and any(solid(level, math.floor(at + way * k), y) for k in (0.5, 1.5, 2.5)):
                    continue  # it is the foot of a shaft
                out.append(thing(f"door-{n}-post{way}", sprite("door-post.png", 7 * PX, long, -1, unlit=False), at + way * 0.2, y + long / 2, sx=way))
                out.append(thing(f"door-{n}-head{way}", sprite("door-head.png", 1.5, 7 * PX, 2), at + way * 0.45, y + long + 0.1))
                out.append(thing(f"door-{n}-lamp{way}", {**sprite("door-lamp.png", 13 * PX, 17 * PX, 1, unlit=True, tint=[0.7, 0.85, 1, 1] if cold else [1, 1, 1, 1]), **light((0.6, 0.8, 1) if cold else WARM, 0.8, 4)}, at + way * 0.7, y + long - 0.5, sx=way))
        else:
            out.append(thing(f"door-{n}-a", {**sprite("door-light-up.png", long, 2.6, 45, **dim), **shone(i)}, x + long / 2, y - 0.2))
            out.append(thing(f"door-{n}-b", {**sprite("door-light-up.png", long, 2.6, 45, **dim), **shone(j)}, x + long / 2, y + 0.2, sy=-1))
    return out


def painted(level):
    """The pictures of those rooms that are painted, where they go."""
    out = []
    by_hand = hand.rooms()
    for i, c in enumerate(level.insides):
        for part, layer in (("back", -9), ("front", 1)):
            if f"{level.slug}-{c['kind']}-{part}" in by_hand:
                x, y, w, h = extent(c, part)
                out.append(thing(f"inside-{i}-{part}", sprite(f"room-{level.slug}-{c['kind']}-{part}.png", w, h, layer), x + w / 2, y + h / 2))
    for i, c in enumerate(level.chambers):
        if c["kind"]:
            x, y, w, h = extent(c)
            for part, layer in (("back", -9), ("front", 1)):
                out.append(thing(f"room-{i}-{part}", {**sprite(f"room-{level.slug}-{c['kind']}-{part}.png", w, h, layer, tint=[1, 1, 1, 0]), **script("rooms", "Painted", room=i)}, x + w / 2, y + h / 2))
    return out


def outlines(level, folder):
    """What there is of every room to paint over: a back and a front, as large as they are to be. Of the houses, only where
    they are solid."""
    for room in level.chambers + level.insides:
        if room["kind"]:
            there = room["kind"] in ROOMS
            Image.fromarray((back if there else empty)(level, room)).save(folder / f"{level.slug}-{room['kind']}-back.png")
            Image.fromarray(front(level, room)).save(folder / f"{level.slug}-{room['kind']}-front.png")


def empty(level, room):
    _, _, w, h = extent(room, "back")
    image = blank(w * TILE, h * TILE)
    image[:] = (96, 88, 104, 255)
    return image


if __name__ == "__main__":
    # python3 tools/cellars.py AREA FOLDER
    outlines(levels.load(Path(f"levels/{sys.argv[1]}.txt")), Path(sys.argv[2]))
