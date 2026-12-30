"""Draws every picture in the game.

Nothing here is painted by hand and nothing is downloaded: run
`python3 tools/build.py` and the same pixels come out again.
"""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import dog
import foes
import gates
import quilt
import stoker
from pixels import (TILE, blank, depth_in, ellipse, folded, line, outline, paste, picture, put, ramp, rect, rgb, save,
                    smooth_noise, stones, strip)

NIGHT = rgb("141329")
EMBER = {"w": rgb("fff3c4"), "y": rgb("ffce5c"), "o": rgb("ff8a3d"), "r": rgb("d9432f"), "d": rgb("7c2434")}
ICE = {"w": rgb("f4fdff"), "l": rgb("c4ecf7"), "m": rgb("86c9e6"), "b": rgb("4f8fc4"), "d": rgb("335f9a")}

# What a ledge is made of, by where it is: the wood, its light side, its dark, and what lies on it.
LEDGES = {
    "frostwood": ("6d4a4a", "9a6c5a", "3f2a3c", "f2f8ff"), "caves": ("3f7d8c", "6fb6b8", "1f4458", "dff6f6"),
    "works": ("a8623f", "e09a58", "5a3034", "e8d3c4"), "peak": ("6a5fae", "9d94dc", "3b3272", "fbf6ff"),
    "meadow": ("4e4038", "75614c", "2a2428", "5a6f38"),
    "buried": ("5a4a34", "86714a", "2a2620", "7fb04a"),
    "white": ("7c89a6", "c4cee0", "4a5674", "f4f8ff"),
    "harbour": ("56657e", "a9bccf", "1d2740", "f2f7ff"),
    "core": ("4e2620", "8a4428", "1f1118", "e79a4a"),
}
# On the map: rock, its edge, and the air.
TONES = {
    "frostwood": ("5a6796", "cfdcf5", "232a52"), "caves": ("2f6b78", "9adbe0", "10283a"), "works": ("7d5350", "d8b08c", "2f1f33"), "peak": ("6d61ab", "f2ecff", "2a2354"),
    "house": ("4c5a92", "d6e0f8", "20264c"), "gorge": ("4c5a92", "d6e0f8", "20264c"), "snowfield": ("4c5a92", "d6e0f8", "20264c"), "bellwood": ("3f6f80", "bfe0e0", "16303e"), "village": ("5b569c", "dcd4f6", "26214a"),
    "watch": ("5c5ca4", "e2defa", "24224e"), "white": ("7c89a6", "e8eef8", "3a4560"), "harbour": ("6a5a50", "c8b8a4", "241f2c"), "core": ("8a4428", "f0b060", "2a0f14"), "undercroft": ("554a78", "a99cc4", "1c1830"), "meadow": ("4a5e44", "a3b06a", "17251f"), "lake": ("2c5f86", "a5e4f4", "0f2440"), "buried": ("3d6b52", "b2df7a", "10281f"),
}


# --- The ground -----------------------------------------------------------


def spikes(image, normal, level):
    """Icicles, as bright as the ground is dark: they should never surprise."""
    for r, row in enumerate(level.rows):
        for c, ch in enumerate(row):
            if ch not in "^v<>":
                continue
            tile = blank(TILE, TILE)
            for k, (at, tall) in enumerate([(3, 8), (8, 11), (13, 7)] if (c + r) % 2 else [(2, 7), (7, 9), (12, 11)]):
                for y in range(tall):
                    half = (tall - y) / tall * 2.6
                    for x in range(math.floor(at - half), math.ceil(at + half)):
                        side = x + 0.5 - at
                        colour = ICE["w"] if side < -half * 0.2 else (ICE["l"] if side < half * 0.45 else ICE["b"])
                        put(tile, x, 15 - y, colour)
            outline(tile, rgb("28427a"))
            if ch == "v":
                tile = tile[::-1]
            if ch == ">":
                tile = np.rot90(tile, -1)
            if ch == "<":
                tile = np.rot90(tile, 1)
            paste(image, tile, c * TILE, r * TILE)
            del normal, k
            normal = np.zeros((1, 1, 3))


# --- Behind the ground ----------------------------------------------------

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def pine(tall, colours, rng):
    """A pine under snow: colours dark, mid, snow."""
    wide = int(tall * 0.52) | 1
    image = blank(wide + 2, tall)
    middle = wide // 2 + 1
    rect(image, middle - 1, tall - tall // 7, 2 if tall > 30 else 1, tall // 7, rgb(colours[0]))
    tiers = max(3, tall // 13)
    top = 0
    for tier in range(tiers):
        deep = int((tall * 0.92 - top) / (tiers - tier) * 1.0) + 2
        half = (tier + 1) / tiers * wide / 2
        for y in range(deep):
            across = half * (0.25 + 0.75 * y / deep) if tier else half * y / deep
            for x in range(-math.ceil(across), math.ceil(across) + 1):
                if abs(x) > across + 0.3:
                    continue
                colour = colours[1] if x < across * 0.25 else colours[0]
                if len(colours) > 2 and y < deep * 0.45 + rng.random() * 2 and abs(x) > across * 0.15 - (tier == 0) and x < across * 0.6:
                    colour = colours[2]
                put(image, middle + x, top + y, rgb(colour))
        top += deep - 3
    return image


def stars(image, rng, count):
    for _ in range(count):
        x, y = int(rng.integers(image.shape[1])), int(rng.random() ** 1.5 * image.shape[0] * 0.7)
        put(image, x, y, rgb("dfe6ff" if rng.random() > 0.7 else "7f8bc4"))


def aurora(image, rng):
    h, w = image.shape[:2]
    for band, (colour, base) in enumerate([("3de0b0", 128), ("4fb6e8", 160), ("a06be0", 196)]):
        wave = smooth_noise(rng, w, 46) * 34 + smooth_noise(rng, w, 13) * 7
        bright = smooth_noise(rng, w, 7) * 0.6 + smooth_noise(rng, w, 31) * 0.6
        for x in range(w):
            foot = int(base + wave[x])
            tall = 44 + int(bright[x] * 34)
            for k in range(tall):
                y = foot - k
                strong = (1 - k / tall) * bright[x] * (0.75 if k > 2 else 0.4)
                if 0 <= y < h and strong > BAYER[y % 4, x % 4] * 0.9:
                    image[y, x, :3] = (image[y, x, :3] * 0.62 + np.array(rgb(colour)) * 0.38).astype(np.uint8)
        del band


def cavern(rng, W, H, dark, light, high, tall):
    image = blank(W, H)
    for up in (True, False):
        edge = smooth_noise(rng, W, 48, True) * 26 + smooth_noise(rng, W, 11, True) * 9
        x = 0
        while x < W:
            wide, long_ = int(rng.integers(7, 20)), tall * (0.4 + rng.random() * 0.8)
            for i in range(-wide, wide + 1):
                edge[(x + i) % W] = max(edge[(x + i) % W], long_ * (1 - abs(i) / wide) ** 1.6 + 6)
            x += int(rng.integers(26, 70))
        for x in range(W):
            deep = int(high + edge[x])
            if up:
                image[: deep, x] = (*rgb(dark), 255)
            else:
                image[H - deep :, x] = (*rgb(dark), 255)
            y = deep - 1 if up else H - deep
            if edge[x] > edge[x - 1]:
                image[y - (2 if up else 0) : y + (0 if up else 3), x] = (*rgb(light), 255)
    # Crystals standing in the floor, which catch what light there is.
    for _ in range(9):
        x, y = int(rng.integers(12, W - 12)), H - high - int(rng.integers(8, 24))
        for lean in (-0.5, 0.0, 0.55):
            long_ = int(rng.integers(12, 26))
            for k in range(long_):
                half = 2.2 * min(1, (long_ - k) / 6)
                for i in range(-2, 3):
                    if abs(i) <= half:
                        put(image, x + lean * k + i, y - k + 12, rgb(light if i < 0 else dark) if i else rgb(light))
    return image


def machines(rng, W, H, dark, light, high):
    image = blank(W, H)
    rect(image, 0, H - high, W, high, rgb(dark))
    x = 4
    while x < W - 40:
        kind = int(rng.integers(4))
        if kind == 0:  # a stack
            tall = int(high * 0.5 + rng.integers(40, 100))
            wide = int(rng.integers(12, 20))
            rect(image, x, H - high - tall, wide, tall, rgb(dark))
            rect(image, x - 2, H - high - tall, wide + 4, 5, rgb(dark))
            rect(image, x + 1, H - high - tall + 6, 1, tall, rgb(light))
            for k in range(14, tall, 22):
                rect(image, x, H - high - tall + k, wide, 1, rgb(light))
            x += wide
        elif kind == 1:  # a wheel
            r = int(rng.integers(18, 34))
            cx, cy = x + r, H - high - r // 2
            for y in range(cy - r - 4, cy + r + 4):
                for px in range(cx - r - 4, cx + r + 4):
                    far = math.hypot(px + 0.5 - cx, y + 0.5 - cy)
                    turn = math.atan2(y + 0.5 - cy, px + 0.5 - cx)
                    tooth = r + (3 if math.cos(turn * 12) > 0 else 0)
                    if r * 0.72 < far < tooth or far < r * 0.2 or (far < r and abs(math.sin(turn * 2.5)) < 0.13):
                        put(image, px, y, rgb(light if r * 0.72 < far < r * 0.76 else dark))
            x += 2 * r
        elif kind == 2:  # a shed
            wide, tall = int(rng.integers(40, 70)), int(rng.integers(24, 50))
            for i in range(wide):
                rise = tall + (i % 20) // 2
                rect(image, x + i, H - high - rise, 1, rise, rgb(dark))
            for i in range(6, wide - 8, 12):
                rect(image, x + i, H - high - tall + 12, 5, 7, rgb(light))
            x += wide
        else:  # pipes
            for k in range(3):
                y = H - high - 10 - k * 9
                rect(image, x, y, 46, 4, rgb(dark))
                rect(image, x, y, 46, 1, rgb(light))
                rect(image, x + 6 + k * 14, y - 1, 3, 6 + k * 9, rgb(dark))
            x += 46
        x += int(rng.integers(4, 26))
    for k in range(3):  # and pipes overhead
        rect(image, 0, 26 + k * 17 + high // 6, W, 4 + k, rgb(dark))
        rect(image, 0, 26 + k * 17 + high // 6, W, 1, rgb(light))
    return image


# --- The hare -------------------------------------------------------------

FUR = {"light": rgb("fffaf0"), "fur": rgb("ecdcd0"), "shade": rgb("b99a9f"), "far": rgb("94788a"), "line": rgb("2b1b33"), "eye": rgb("35203a"), "nose": rgb("d9736a")}
SPARK = {True: (rgb("fff0a8"), rgb("ffb03a"), rgb("f0592b")), False: (rgb("a9b8d8"), rgb("6d7ba8"), rgb("4d5688")),
         "blue": (rgb("f2ffff"), rgb("58d8ff"), rgb("2a72ff"))}
HARE = 32


def hare(lit, body=(13.0, 17.5), head=(17.5, 12.0), stretch=(5.6, 4.4), ears=((-1, -8), (-4, -7)), legs=(), arms=(), tail=(-6, 0), eye="open", look=1):
    """One picture of the hare, from where its parts are. The ember is in its feet, its ear tips and its tail."""
    hot, warm, deep = SPARK[lit]
    image = blank(HARE, HARE)
    bx, by = body[0] + 2, body[1] + 4
    hx, hy = head[0] + 2, head[1] + 4

    def limb(x0, y0, x1, y1, near):
        line(image, x0, y0, x1, y1, FUR["fur" if near else "far"], 2)
        rect(image, round(x1) - 1, round(y1), 4 if near else 3, 2, warm if near else deep)
        put(image, round(x1) + (2 if near else 1), round(y1), hot if near else warm)

    def ear(dx, dy, near):
        x0, y0 = hx - 1.5 + (1 if near else -1), hy - 3
        line(image, x0, y0, x0 + dx, y0 + dy, FUR["fur" if near else "far"], 2)
        tip = 0.72
        line(image, x0 + dx * tip, y0 + dy * tip, x0 + dx, y0 + dy, warm if near else deep, 2)
        put(image, round(x0 + dx), round(y0 + dy), hot if near else warm)

    ear(*ears[1], False)
    for (x0, y0, x1, y1) in legs[1:] + arms[1:]:
        limb(bx + x0, by + y0, bx + x1, by + y1, False)
    tx, ty = bx + tail[0], by + tail[1]
    ellipse(image, tx, ty, 2.6, 2.4, deep)
    ellipse(image, tx, ty, 1.8, 1.7, warm)
    put(image, tx - 0.5, ty - 0.5, hot)
    ellipse(image, bx, by, stretch[0], stretch[1], FUR["shade"])
    ellipse(image, bx + 0.2, by - 0.9, stretch[0] - 0.4, stretch[1] - 0.8, FUR["fur"])
    ellipse(image, hx, hy, 4.4, 3.9, FUR["fur"])
    ellipse(image, hx + 0.3, hy - 0.8, 3.5, 2.6, FUR["light"])
    ellipse(image, hx + 2.6, hy + 1.1, 2.0, 1.6, FUR["light"])
    put(image, hx + 4, hy, FUR["nose"])
    if eye == "open":
        rect(image, int(hx + 0.8), int(hy - 1.4), 1, 3, FUR["eye"])
        rect(image, int(hx + 1.8), int(hy - 1.4), 1, 3, FUR["eye"])
        put(image, hx + 1.8, hy - 1.4, (255, 255, 255))
    elif eye == "shut":
        rect(image, int(hx + 0.6), int(hy), 3, 1, FUR["eye"])
    else:  # determined
        rect(image, int(hx + 0.8), int(hy - 0.4), 2, 2, FUR["eye"])
        put(image, hx, hy - 1.4, FUR["eye"])
        put(image, hx + 1.8, hy - 0.4, (255, 255, 255))
    ear(*ears[0], True)
    for (x0, y0, x1, y1) in legs[:1] + arms[:1]:
        limb(bx + x0, by + y0, bx + x1, by + y1, True)
    outline(image, FUR["line"])
    return image if look > 0 else image[:, ::-1]


def hare_poses(lit):
    """Name and picture, in the order of the sheet. Feet stand on the picture's bottom row but one."""
    stand = dict(legs=((1.5, 3, 1.5, 7), (-2.5, 3, -3, 7)), arms=((3.5, 1.5, 4.5, 4.0),))
    out = [
        ("idle-0", hare(lit, **stand)),
        ("idle-1", hare(lit, body=(13, 18), head=(17.5, 12.7), ears=((-1, -7), (-5, -6)), legs=((1.5, 3, 1.5, 6.5), (-2.5, 3, -3, 6.5)), arms=((3.5, 1.5, 4.5, 4.0),))),
        ("idle-2", hare(lit, eye="shut", ears=((0, -8), (-3, -8)), **stand)),
        ("idle-3", hare(lit, ears=((3, -6), (-4, -7)), **stand)),
    ]
    for i in range(8):  # a bounding run: hind legs and fore legs swing against each other
        t = i / 8 * 2 * math.pi
        s, c = math.sin(t), math.cos(t)
        lift = abs(math.sin(t)) * 1.6
        out.append((f"run-{i}", hare(
            lit, body=(13, 17.6 - lift), head=(18.2 + c * 0.4, 12.6 - lift + c * 0.5), stretch=(6.0 + c * 0.5, 4.1 - c * 0.3),
            ears=((-6 - c, -4 + s), (-7 - c, -2 + s * 1.4)),
            legs=((-2.0, 2, -2.0 + s * 5.0, 7 - max(0, c) * 2.6 + lift * 0.4), (-2.8, 2, -2.8 - s * 5.0, 7 - max(0, -c) * 2.6 + lift * 0.4)),
            arms=((3.2, 2, 4.0 - s * 4.4, 6.6 - max(0, -c) * 2.4), (3.6, 2, 4.2 + s * 4.4, 6.6 - max(0, c) * 2.4)),
            tail=(-6.4, -1 + s), eye="set")))
    air = dict(eye="set")
    out += [
        ("jump", hare(lit, body=(13, 17), head=(17.2, 10.8), stretch=(5.0, 5.0), ears=((-3, -8), (-5, -7)), legs=((0, 3, -2, 8), (-2.5, 3, -5.5, 7)), arms=((3, 0, 6, -2.5), (3, 1, 6, 0)), **air)),
        ("hang", hare(lit, body=(13, 16.5), head=(17.3, 11.2), stretch=(5.4, 4.6), ears=((-6, -6), (-8, -3)), legs=((0.5, 3, 3, 6), (-2.5, 3, -4, 6)), arms=((3.4, 0.5, 6, 1.5),))),
        ("fall", hare(lit, body=(13, 16.2), head=(17.0, 12.0), stretch=(5.2, 4.8), ears=((-3, -9), (0, -10)), legs=((1.5, 3, 3.5, 7), (-2.5, 3, -3.5, 7.5)), arms=((3, -0.5, 6.5, -3), (-3, -1, -6, -3)))),
        ("land", hare(lit, body=(13, 20), head=(17.5, 15.6), stretch=(6.6, 3.6), ears=((-5, -4), (-7, -2)), legs=((2.5, 2, 3.5, 4.5), (-3, 2, -4.5, 4.5)), arms=((4, 1, 6, 4),), eye="shut")),
        ("dash", hare(lit, body=(12.5, 15.5), head=(18.8, 14.2), stretch=(7.2, 3.5), ears=((-8, -1), (-9, 1)), legs=((-5, 1, -9, 3), (-5, 2, -8, 5)), arms=((4, 1.5, 9, 2.5),), tail=(-8, -1.5), **air)),
        ("cling", hare(lit, body=(14, 16.5), head=(16.8, 11), stretch=(4.6, 5.4), ears=((-4, -7), (-6, -5)), legs=((2, 3, 5.4, 6), (0, 4, 4.6, 8)), arms=((2.5, -1.5, 6.4, -4), (2, 0, 6, -1)), tail=(-5, 3))),
        ("proud", hare(lit, body=(13, 17), head=(17, 11), ears=((0, -8), (-3, -8)), legs=((1.5, 3, 1.5, 7.5), (-2.5, 3, -3, 7.5)), arms=((3.2, -0.5, 6.5, -5), (-3, -1, -6, -5)), eye="shut")),
        ("puff", puff()),
        # Down, with its ears along its back and its chin on its feet.
        *((f"doze-{i}", hare(lit, body=(13, 21.6 - i * 0.6), head=(18.6, 20.4 - i * 0.3), stretch=(6.8, 3.9 + i * 0.6), ears=((-9, 1 - i), (-10, 3 - i)), legs=((2.5, 2, 5, 3.4), (-3, 2, -4, 3.4)), tail=(-7, 0.6), eye="shut")) for i in range(2)),
        # Ears thrown forward, and the fire goes where they point.
        ("flare", hare(lit, body=(12.6, 17.2), head=(18.2, 12.6), stretch=(5.9, 4.2), ears=((8, -5), (7, -2)), legs=((1.5, 3, 2.5, 7), (-3, 3, -5, 7)), arms=((3.5, 1, 7.5, 0.5),), tail=(-6.6, 1), **air)),
    ]
    return out


def cold_hare():
    """The hare without its fire: the same poses, in frost, and nobody looking out of it."""
    kept = {**FUR}, {**SPARK}
    FUR.update({"light": rgb("e8f4ff"), "fur": rgb("b4cbe8"), "shade": rgb("7f97c4"), "far": rgb("65799f"), "line": rgb("1a2145"), "eye": rgb("f4fbff"), "nose": rgb("8fa8d0")})
    SPARK[False] = (rgb("dff2ff"), rgb("93b6e0"), rgb("5f7db8"))
    poses = hare_poses(False)
    FUR.update(kept[0])
    SPARK.update(kept[1])
    rng = np.random.default_rng(41)
    out = []
    for name, image in poses:
        # Rime on whatever is uppermost, and an icicle or two under it.
        for x in range(HARE):
            column = np.flatnonzero(image[:, x, 3] > 0)
            if len(column) < 4:
                continue
            if rng.random() < 0.55:
                put(image, x, int(column[0]) + 1, (255, 255, 255))
            foot = int(column[-1])
            if rng.random() < 0.14 and foot < HARE - 5:
                rect(image, x, foot, 1, 2, rgb("cfe8ff"))
        out.append((name, image))
    return out


def blue_flame():
    """The hare while it is only flame: going right, with two tongues of it behind like ears laid back."""
    frames = []
    for i in range(3):
        image = blank(48, 28)
        for part, colour in enumerate(("1b3fd0", "2f86ff", "6fe0ff", "f4ffff")):
            k = 1 - part * 0.23
            for side, long_ in ((-1, 26 + i % 2 * 5), (1, 31 - i % 2 * 5), (0, 20)):
                for t in np.linspace(0, 1, 70):
                    r = 5.6 * k * (1 - t) ** 0.8
                    if r > 0.5:
                        wave = math.sin(i * 2.1 + t * 5 + side) * t * 1.8
                        ellipse(image, 33 - t * long_ * (0.6 + 0.4 * k), 14 + side * (1.4 + t * 5.2) + wave, r, r * 0.8, rgb(colour))
            ellipse(image, 35 + part * 0.7, 14, 8.6 * k, 7.0 * k, rgb(colour))
        frames.append(image)
    return strip(frames)


def spirit():
    """What got away: a flame that still has two ears."""
    frames = []
    for i in range(4):
        beat = i * math.pi / 2
        image = blank(24, 28)
        for part, ch in enumerate("royw"):
            k = 1 - part * 0.22
            for side, tall in ((-1, 13), (1, 15)):  # the ears, bent back by where it is going
                for t in np.linspace(0, 1, 40):
                    lean = math.sin(beat + t * 3 + side) * t * 1.3
                    r = 2.7 * k * (1 - t) ** 0.7
                    if r > 0.45:
                        ellipse(image, 12 + side * (2.6 + t * 1.6) + lean - t * 1.5, 15 - t * tall * k, r, r, EMBER[ch])
            ellipse(image, 12, 18.6 + part * 0.5 + math.sin(beat) * 0.3, 6.8 * k, 6.6 * k, EMBER[ch])
        for x in (12, 15):
            rect(image, x, 17, 1, 3, rgb("6e1f1a"))
        frames.append(image)
    return strip(frames)


def print_of_it():
    """Where a warm foot was."""
    image = blank(8, 8)
    ellipse(image, 4, 5, 2.2, 1.8, EMBER["o"])
    ellipse(image, 4, 5, 1.2, 1.0, EMBER["y"])
    for x, y in ((1, 2), (3, 1), (5, 1), (6, 3)):
        rect(image, x, y, 1, 2 if x in (3, 5) else 1, EMBER["o"])
    return image


def puff():
    image = blank(HARE, HARE)
    for x, y, r in [(11, 21, 4), (17, 18, 5), (21, 23, 4), (15, 25, 4)]:
        ellipse(image, x, y, r, r, rgb("8d93b5"))
        ellipse(image, x - 1, y - 1, r * 0.6, r * 0.6, rgb("c8cde6"))
    return outline(image, FUR["line"])


# --- Things ---------------------------------------------------------------


def flame(image, cx, foot, tall, wide, beat, colours="drow"):
    """A flame in four colours, outside in, leaning as it burns."""
    for part, ch in enumerate({"drow": "royw"}.get(colours, colours)):
        k = 1 - part * 0.24
        for y in range(int(tall * k)):
            t = y / (tall * k)
            half = wide * k * math.sin(min(1.0, t * 1.5 + 0.35) * math.pi) ** 0.8 if t < 0.43 else wide * k * (1 - t) * 1.5
            sway = math.sin(beat + t * 4.0) * t * wide * 0.55
            for x in range(math.floor(cx - half + sway), math.ceil(cx + half + sway)):
                if abs(x + 0.5 - cx - sway) <= half:
                    put(image, x, foot - y, EMBER[ch])


BLOWS = ["small", "big", "last", "cold", "dull"]


def flare():
    """A burst of fire going to the right, over in four pictures: wide, wider, torn, and sparks."""
    frames = []
    for i, (near, far, open_, torn) in enumerate([(2, 20, 0.62, 0.0), (5, 33, 0.78, 0.12), (15, 36, 0.72, 0.4), (25, 37, 0.7, 0.62)]):
        image = blank(40, 40)
        for y in range(40):
            for x in range(40):
                dx, dy = x + 0.5, y + 0.5 - 20
                r, a = math.hypot(dx, dy), math.atan2(dy, dx)
                # Tongues, longer in the middle, that bend as they go.
                tongue = 0.5 + 0.5 * math.sin(a * 11 + i * 1.9 + r * 0.16)
                reach = near + (far - near) * (1 - (abs(a) / open_) ** 2 * 0.55) * (0.72 + 0.28 * tongue) if abs(a) < open_ else 0
                if not near < r < reach or tongue < torn:
                    continue
                t = (r - near) / (reach - near)
                heat = 1 - abs(a) / open_ * 0.75 - abs(t - 0.45) * 0.9 - i * 0.13
                image[y, x] = (*EMBER["w" if heat > 0.62 else "y" if heat > 0.4 else "o" if heat > 0.1 else "r"], 255)
        frames.append(image)
    return strip(frames)


def blow(kind):
    """What is to be seen where something was hit, over in five pictures: all white, torn open, a ring, and bits."""
    tones = {"cold": ("ffffff", "cdeeff", "6fb8f0", "2f5fae"), "dull": ("c9c6d8", "8f8ba6", "5f5a78", "443f5a")}.get(kind, ("ffffff", "fff1b0", "ffb03a", "e2502a"))
    tones = [(*rgb(t)[:3], 255) for t in tones]
    size = {"small": 0.62, "dull": 0.4, "big": 1.0, "cold": 0.82, "last": 1.25}[kind]
    rng = np.random.default_rng(len(kind) * 7 + 3)
    spikes = [(a + rng.uniform(-0.16, 0.16), rng.uniform(0.62, 1)) for a in np.arange(0, math.tau, math.tau / 11)]
    frames = []
    for i in range(5):
        image = blank(80, 80)
        for y in range(80):
            for x in range(80):
                dx, dy = (x + 0.5 - 40) / size, (y + 0.5 - 40) / size
                r, a = math.hypot(dx, dy), math.atan2(dy, dx) % math.tau
                # Longest across the way it went, as when anything is hit flat.
                across = 0.72 + 0.28 * abs(math.sin(a))
                off, long_ = min(((abs((a - b + math.pi) % math.tau - math.pi), k) for b, k in spikes))
                tip = max(0.0, 1 - off / 0.2)
                if i == 0:
                    if r < 11 + 11 * tip * long_ * across:
                        image[y, x] = tones[0]
                elif i == 1:
                    reach = (9 + 22 * tip * long_) * across
                    if r < reach:
                        image[y, x] = tones[0 if r < reach * 0.66 else 1]
                elif i == 2:
                    reach = (8 + 23 * tip * long_) * across
                    if 9 < r < reach + 1 and tip > 0.12:
                        image[y, x] = tones[1 if r < reach * 0.7 else 2]
                    elif abs(r - 17 * across) < 1.5:
                        image[y, x] = tones[1]
                else:
                    out = (24, 28)[i - 3] * across * long_
                    if tip > (0.45, 0.62)[i - 3] and abs(r - out) < (5, 2.5)[i - 3]:
                        image[y, x] = tones[2 if i == 3 else 3]
                    elif i == 3 and abs(r - 23 * across) < 0.9 and math.sin(a * 5) > -0.2:
                        image[y, x] = tones[3]
        frames.append(image)
    return frames


def brazier():
    frames = []
    for i in range(5):
        image = blank(24, 40)
        iron, light = rgb("4a4258"), rgb("756a86")
        rect(image, 11, 30, 2, 8, iron)
        line(image, 11, 32, 6, 39, iron, 2)
        line(image, 12, 32, 17, 39, iron, 2)
        for y in range(7):
            half = 8 - y * 0.6 if y < 5 else 4
            rect(image, round(12 - half), 23 + y, round(half * 2), 1, light if y == 0 else iron)
        rect(image, 6, 22, 12, 1, rgb("2a2338"))
        if i:
            flame(image, 12, 23, 17, 6, i * math.pi / 2)
        else:
            for x in (7, 10, 13, 15):
                rect(image, x, 21, 2, 1, ICE["l"])
        frames.append(outline(image, NIGHT))
    return strip(frames)


def hearth():
    """A stone hearth as tall as three hares, cold and then lit."""
    frames = []
    rng = np.random.default_rng(77)
    tones = rng.random(80)
    for i in range(5):
        image = blank(64, 64)
        stone = ramp("3b3452", "4c4466", "61587d", "7f769b")
        for y in range(4, 64):
            half = 28 if y > 22 else (30 if 16 < y <= 22 else 14)
            for x in range(32 - half, 32 + half):
                inside = y > 32 and abs(x + 0.5 - 32) < 15 - max(0, 40 - y) * 0.9
                if inside:
                    put(image, x, y, rgb("1a1226") if not i else rgb("4a1c2a"))
                    continue
                row = y // 7
                brick = (x + row % 2 * 6) // 12
                seam = y % 7 == 6 or (x + row % 2 * 6) % 12 == 11
                shade = 0 if seam else 1 + (tones[(row * 7 + brick) % 80] > 0.45) + (y % 7 == 0)
                put(image, x, y, tuple(int(v) for v in stone[shade]))
        rect(image, 0, 15, 64, 2, rgb("dfeaff"))
        rect(image, 2, 17, 60, 1, rgb("9fb2dc"))
        rect(image, 17, 3, 30, 2, rgb("dfeaff"))
        for x0 in (22, 27, 33):
            line(image, x0, 61, x0 + 9, 58, rgb("5b3a2e"), 3)
        if i:
            for k, (x, tall) in enumerate([(26, 17), (32, 25), (38, 16)]):
                flame(image, x, 59, tall, 6 + (k == 1) * 2, i * math.pi / 2 + k * 1.7)
        frames.append(outline(image, NIGHT))
    return strip(frames)


def page():
    """What is read is read off this: dark, going out to either side, with a line over it and one under."""
    wide, tall = 416, 72
    image = blank(wide, tall)
    far = np.abs(np.arange(wide) - (wide - 1) / 2) / (wide / 2)
    dark = np.clip((1 - far) / 0.34, 0, 1)
    steps = np.floor(dark * 6 + 0.5) / 6
    image[2 : tall - 2, :, :3] = rgb("0a0a1e")[:3]
    image[2 : tall - 2, :, 3] = (steps * 236).astype(np.uint8)
    line = np.clip((0.8 - far) / 0.45, 0, 1)
    for y in (3, tall - 4):
        image[y, :, :3] = rgb("d9a45c")[:3]
        image[y, :, 3] = np.maximum(image[y, :, 3], (line * 235).astype(np.uint8))
    middle = wide // 2
    for y in (3, tall - 4):  # and a spark in the middle of each
        for k in range(-3, 4):
            for d in range(-(3 - abs(k)), 4 - abs(k)):
                put(image, middle + k, y + d, rgb("ffe2a6") if abs(k) + abs(d) < 2 else rgb("d9a45c"))
    return image


def look():
    """A spark in something worth a look; which way to look; and that there is more."""
    frames = []
    bright, warm = rgb("fff6d8"), rgb("ffb95a")
    for size in (3, 5):
        image = blank(11, 11)
        for k in range(-size, size + 1):
            put(image, 5 + k, 5, warm if abs(k) > size // 2 else bright)
            put(image, 5, 5 + k, warm if abs(k) > size // 2 else bright)
        frames.append(image)
    for up, down in ((0, False), (1, False), (0, True)):
        image = blank(11, 11)
        for k in range(4):
            for side in (-1, 1):
                y = 3 + k - up + 1
                for t in range(2):
                    put(image, 5 + side * k, (10 - y - t) if down else y + t, bright if t == 0 else warm)
        frames.append(outline(image, rgb("1a1430")))
    return np.concatenate(frames, axis=1)


def cinder():
    frames = []
    for i in range(6):
        image = blank(12, 14)
        flame(image, 6, 10, 9 + (i % 2), 3.6, i * math.pi / 3)
        frames.append(outline(image, rgb("5a1f2c")))
    return strip(frames)


HEART = ["..rr..rr..", ".royrrooor.", "roywyooooor", "royyoooooor", "roooooooood", "rooooooood.", ".rooooood..", "..roooord..", "...rord....", "....rd....."]


def heart(empty=False):
    colours = dict(EMBER)
    if empty:
        colours = {"r": rgb("8f93c4"), "o": rgb("34335c"), "y": rgb("34335c"), "w": rgb("34335c"), "d": rgb("6f73a6")}
    image = blank(16, 16)
    paste(image, picture(HEART, colours), 2, 3)
    return outline(image, NIGHT if empty else rgb("5a1f2c"))


def thrown():
    """An ember on its way: a hot head, going to the right, and what it leaves behind."""
    frames = []
    for i in range(3):
        image = blank(20, 12)
        for x in range(13):
            half = 0.4 + x * 0.2
            sway = math.sin(x * 0.9 + i * 2.1) * (13 - x) * 0.13
            for y in range(12):
                if abs(y - 5.5 - sway) <= half and (x > 4 or (x + i) % 3):
                    put(image, x, y, rgb("f0592b") if x < 7 else rgb("ffb03a"))
        ellipse(image, 14.5, 6, 4.2, 4.2, rgb("f0592b"))
        ellipse(image, 14.7, 6, 3.2, 3.2, rgb("ffb03a"))
        ellipse(image, 15, 6, 1.9, 1.9, rgb("fff6c8"))
        frames.append(image)
    return strip(frames)


def signal():
    """A fire bowl on a post, cold and then lit: what a line is tied over."""
    frames = []
    iron, light, dark = rgb("4a4258"), rgb("756a86"), rgb("2a2338")
    for i in range(5):
        image = blank(24, 40)
        rect(image, 11, 20, 3, 18, iron)
        rect(image, 11, 20, 1, 18, light)
        rect(image, 7, 37, 11, 2, iron)
        for y in range(6):
            half = 8 - y * 0.9
            rect(image, round(12.5 - half), 14 + y, round(half * 2), 1, light if y == 0 else iron)
        # Slats, to let it breathe.
        for x in (7, 11, 15):
            rect(image, x, 15, 1, 3, dark)
        if i:
            flame(image, 12, 14, 13, 6, i * math.pi / 2)
        else:
            rect(image, 6, 13, 13, 1, ICE["l"])
            rect(image, 8, 12, 8, 1, ICE["l"])
        frames.append(outline(image, NIGHT))
    return strip(frames)


def of_the_line():
    """The post a line ends at, the hook it starts from, the basket and the rope."""
    wood, lit, dark = rgb("6b4a3c"), rgb("936a50"), rgb("44303a")
    post = blank(16, 48)
    rect(post, 6, 8, 4, 39, wood)
    rect(post, 6, 8, 1, 39, lit)
    rect(post, 3, 10, 10, 3, wood)
    rect(post, 3, 10, 10, 1, lit)
    line(post, 4, 13, 7, 18, dark, 1)
    rect(post, 5, 6, 6, 2, (236, 242, 255))
    hook = blank(12, 12)
    ellipse(hook, 6, 6, 4.2, 4.2, rgb("4a4258"))
    ellipse(hook, 6, 6, 2.4, 2.4, rgb("756a86"))
    ellipse(hook, 6, 6, 1.0, 1.0, rgb("2a2338"))
    basket = blank(24, 28)
    line(basket, 11, 2, 4, 15, dark, 1)
    line(basket, 12, 2, 19, 15, dark, 1)
    for y in range(10):
        half = 9 - (y > 6) - 2 * (y > 8)
        for x in range(12 - half, 12 + half):
            put(basket, x, 15 + y, (lit if (x // 2 + y // 2) % 2 else wood) if y else lit)
    # The lid is on for the way over, and lies back once it is there.
    lidded = [row[:] for row in basket] if isinstance(basket, list) else basket.copy()
    rect(lidded, 3, 13, 18, 3, lit)
    rect(lidded, 3, 13, 18, 1, rgb("c08d69"))
    rect(lidded, 11, 12, 2, 1, dark)
    rect(lidded, 11, 15, 2, 3, rgb("ffce5c"))
    for x in (6, 9, 14, 17):
        rect(lidded, x, 18, 1, 1, rgb("ffb03a"))
        rect(lidded, x, 21, 1, 1, rgb("d9432f"))
    cord = blank(20, 4)
    for x in range(20):
        for y in range(4):
            put(cord, x, y, dark if y in (0, 3) else rgb("d3ab7c") if (x + y) % 4 < 2 else rgb("96694f"))
    wire = blank(8, 2)
    rect(wire, 0, 0, 8, 1, rgb("8d88a8"))
    rect(wire, 0, 1, 8, 1, rgb("3b3654"))
    alone = {"line-post": outline(post, NIGHT), "line-hook": outline(hook, NIGHT), "line-cord": cord, "line-wire": wire}
    return alone, [outline(lidded, NIGHT), outline(basket, NIGHT)]


def desktop_icon(hare):
    """The game among a desktop's others: the hare, in the snow, in front of the moon."""
    image = blank(32, 32)
    rect(image, 1, 0, 30, 32, rgb("1b1b52"))
    rect(image, 0, 1, 32, 30, rgb("1b1b52"))
    for y in range(32):
        for x in range(32):
            if (x - 16) ** 2 + (y - 13) ** 2 < 118:
                put(image, x, y, rgb("6f69bd") if (x - 13) ** 2 + (y - 10) ** 2 < 96 else rgb("554fa0"))
    rect(image, 0, 27, 32, 4, rgb("a9bdf0"))
    rect(image, 1, 31, 30, 1, rgb("7d90d6"))
    rect(image, 0, 27, 32, 1, rgb("eaf1ff"))
    feet = int(np.nonzero(hare[..., 3].any(axis=1))[0][-1])
    paste(image, np.roll(hare, 28 - feet, axis=0), 1, 0)
    return image.repeat(8, axis=0).repeat(8, axis=1)


def hud_lantern():
    """What the hare's fire is carried in, on the screen."""
    iron, lit, hot, back = rgb("6d7ba8"), rgb("ff9225"), rgb("ffe777"), rgb("34335c")
    image = blank(12, 16)
    rect(image, 4, 1, 4, 1, iron)
    rect(image, 3, 2, 1, 2, iron)
    rect(image, 8, 2, 1, 2, iron)
    rect(image, 2, 4, 8, 2, iron)
    rect(image, 2, 6, 8, 7, back)
    rect(image, 4, 8, 4, 5, lit)
    rect(image, 5, 7, 2, 1, lit)
    rect(image, 5, 10, 2, 3, hot)
    rect(image, 2, 6, 1, 7, iron)
    rect(image, 9, 6, 1, 7, iron)
    rect(image, 1, 13, 10, 2, iron)
    return outline(image, NIGHT)


def toadstool():
    image = blank(24, 16)
    rect(image, 9, 8, 6, 8, rgb("e8dccb"))
    rect(image, 13, 8, 2, 8, rgb("b7a2a8"))
    for y in range(9):
        half = math.sqrt(max(0.0, 1 - ((8 - y) / 8.5) ** 2)) * 11
        for x in range(math.floor(12 - half), math.ceil(12 + half)):
            put(image, x, y + 1, rgb("e2574c") if y < 6 else rgb("a93550"))
    for x, y, w in [(6, 4, 3), (12, 2, 3), (16, 5, 3), (10, 6, 2)]:
        rect(image, x, y, w, 2, rgb("fff3e0"))
    return outline(image, NIGHT)


def coal():
    frames = []
    for i in range(4):
        image = blank(20, 20)
        flame(image, 10, 16, 16, 8, i * math.pi / 2, "roy")
        ellipse(image, 10, 12, 5, 4.5, rgb("3a1e2c"))
        for x, y in [(7, 11), (10, 13), (12, 10), (9, 9)]:
            rect(image, x, y, 2, 1, EMBER["y" if (x + i) % 2 else "o"])
        frames.append(outline(image, rgb("5a1f2c")))
    return strip(frames)


def frostling():
    """A snowball with legs and a temper."""
    frames = []
    for i in range(4):
        image = blank(22, 20)
        bob = i % 2
        step = [2, 0, -2, 0][i]
        rect(image, 7 + step, 15, 3, 4, ICE["d"])
        rect(image, 12 - step, 15, 3, 4, ICE["d"])
        ellipse(image, 11, 10 + bob, 7.5, 6.5, ICE["m"])
        ellipse(image, 10.5, 9 + bob, 6.5, 5.2, ICE["l"])
        ellipse(image, 9.5, 7.5 + bob, 3.8, 2.6, ICE["w"])
        for x, tall in [(6, 3), (10, 5), (14, 4)]:  # an icy crown
            for k in range(tall):
                rect(image, x + k // 2, 4 + bob - k, max(1, 3 - k), 1, ICE["b" if k < 2 else "m"])
        rect(image, 12, 8 + bob, 2, 3, rgb("1d2450"))
        rect(image, 16, 8 + bob, 1, 3, rgb("1d2450"))
        line(image, 11, 6 + bob, 13, 7 + bob, rgb("1d2450"))
        rect(image, 13, 13 + bob, 3, 1, rgb("1d2450"))
        frames.append(outline(image, rgb("1d2450")))
    return strip(frames)


def wisp():
    frames = []
    for i in range(4):
        image = blank(22, 24)
        for y in range(18):
            half = 6.5 * math.sin(min(1, (y + 2) / 9) * math.pi / 2) * (1 if y < 10 else 1 - (y - 10) / 9)
            sway = math.sin(i * math.pi / 2 + y * 0.6) * max(0, y - 8) * 0.28
            for x in range(math.floor(11 - half + sway), math.ceil(11 + half + sway)):
                put(image, x, y + 3, ICE["w"] if y < 5 and x < 11 else (ICE["l"] if x < 13 + sway else ICE["m"]))
        rect(image, 8, 9, 2, 3, rgb("2b2f70"))
        rect(image, 13, 9, 2, 3, rgb("2b2f70"))
        ellipse(image, 11.5, 14.5, 1.6, 1.4, rgb("2b2f70"))
        frames.append(outline(image, rgb("33479a")))
    return strip(frames)


def frost_run():
    """A ridge of ice with its teeth to the right."""
    image = blank(28, 20)
    for x, tall, wide in ((4, 6, 4), (9, 10, 4), (15, 15, 5), (21, 18, 5)):
        for y in range(tall):
            half = wide * (1 - y / tall) * 0.7
            lean = y * 0.28
            for k in range(math.floor(x + lean - half), math.ceil(x + lean + half)):
                put(image, k, 18 - y, ICE["w"] if k > x + lean + half * 0.2 else ICE["l"] if k > x + lean - half * 0.4 else ICE["m"])
    return outline(image, ICE["d"])


def ice_block():
    """A panel cut in nine, for any size of block."""
    image = blank(32, 32)
    for y in range(32):
        for x in range(32):
            edge = min(x, y, 31 - x, 31 - y)
            colour = ICE["m"]
            if edge < 2:
                colour = ICE["w"] if (x < 2 or y < 2) and x + y < 58 else ICE["b"]
            elif (x + y) % 23 in (5, 6, 7, 8) or (x + y) % 23 == 11:
                colour = ICE["l"]
            put(image, x, y, colour, 255 if edge < 1 else 235)
    for x, y in [(0, 0), (31, 0), (0, 31), (31, 31)]:
        image[y, x] = 0
    return image


def old_ice():
    """The same way, but blue all through, and what is in it to be seen a little."""
    image = blank(48, 48)
    tones = [rgb(c) for c in ("101f5c", "18307c", "21459c", "2f63bd", "6fa8e6", "cfeaff")]
    rng = np.random.default_rng(77)
    cloud = smooth_noise(rng, 48, 7, True)
    for y in range(48):
        for x in range(48):
            edge = min(x, y, 47 - x, 47 - y)
            lean = (x * 2 + y + int(cloud[x] * 9)) % 41
            tone = 1 if lean < 24 else 2
            if lean in (30, 31):
                tone = 0
            if edge < 5:
                tone = 2 if edge > 2 else 3
            if edge < 2:
                tone = 5 if (x < 2 or y < 2) and x + y < 70 else 3
            put(image, x, y, tones[tone], 255 if edge < 2 else 226 if edge < 5 else 196)
    for x, y in [(0, 0), (47, 0), (0, 47), (47, 47)]:
        image[y, x] = 0
    return image


def wick(lit):
    """A tin lantern small enough to be carried by somebody small, stood on the floor."""
    image = blank(16, 22)
    tin = ramp("2a2436", "4a4258", "716a80", "a39cab")
    for x in (4, 11):
        rect(image, x, 1, 1, 4, tin[2])
    rect(image, 5, 0, 6, 1, tin[2])
    rect(image, 3, 5, 10, 2, tin[2])
    rect(image, 5, 3, 6, 2, tin[1])
    rect(image, 3, 7, 10, 11, EMBER["y"] if lit else rgb("1b2440"))
    if lit:
        rect(image, 4, 8, 8, 9, EMBER["o"])
        rect(image, 6, 10, 4, 7, EMBER["y"])
        rect(image, 7, 12, 2, 5, EMBER["w"])
    else:
        rect(image, 5, 8, 1, 6, rgb("3b4a75"))
        rect(image, 7, 14, 2, 4, tin[1])
    for x in (3, 12):
        rect(image, x, 7, 1, 11, tin[3 if x == 3 else 1])
    rect(image, 2, 18, 12, 3, tin[1])
    rect(image, 2, 18, 12, 1, tin[3])
    return outline(image, NIGHT)


def oil():
    """A tin flask of lamp oil, with a rag round its neck."""
    image = blank(16, 20)
    tin = ramp("4a2a24", "7d4a2c", "b9793a", "e8b560", "fff0b8")
    ellipse(image, 7.5, 13, 6, 6, tin[1])
    ellipse(image, 7, 12.5, 4.6, 4.8, tin[2])
    rect(image, 4, 9, 2, 6, tin[3])
    rect(image, 4, 10, 1, 3, tin[4])
    rect(image, 5, 4, 6, 4, tin[1])
    rect(image, 5, 4, 2, 4, tin[3])
    rect(image, 4, 6, 8, 2, EMBER["r"])
    rect(image, 11, 7, 2, 4, EMBER["r"])
    rect(image, 6, 2, 4, 2, tin[0])
    return outline(image, NIGHT)


def ledge(region):
    """Three tiles: a left end, a middle and a right end."""
    image = blank(48, 12)
    wood_, light, dark, lying = LEDGES[region]
    rect(image, 0, 1, 48, 5, rgb(wood_))
    rect(image, 0, 2, 48, 1, rgb(light))
    rect(image, 0, 5, 48, 1, rgb(dark))
    for x in range(7, 48, 8):
        rect(image, x, 1, 1, 5, rgb(dark))
    for x in (2, 42):
        rect(image, x, 6, 4, 2, rgb(dark))
        rect(image, x + 1, 8, 2, 2, rgb(dark))
    rng = np.random.default_rng(5)
    drift = smooth_noise(rng, 48, 6, True)
    for x in range(48):
        rect(image, x, 0, 1, 1 + int(drift[x] * 2.6), rgb(lying))
    return outline(image, NIGHT)


def thin_ice():
    image = blank(48, 12)
    for x in range(48):
        deep = 5 + (3 if x % 7 in (2, 3) else 0) - (2 if x in (0, 47) else 0)
        for y in range(deep):
            put(image, x, y, ICE["w"] if y == 0 else (ICE["l"] if y < 3 else ICE["m"]), 240)
    for x0 in (9, 25, 40):
        line(image, x0, 1, x0 + 2, 3, ICE["b"])
        line(image, x0 + 2, 3, x0 + 1, 5, ICE["b"])
    return image


def slab():
    image = blank(48, 14)
    rect(image, 0, 1, 48, 9, rgb("5b4a63"))
    rect(image, 0, 1, 48, 2, rgb("e0a05a"))
    rect(image, 0, 9, 48, 1, rgb("33273f"))
    for x in (3, 19, 27, 43):
        rect(image, x, 5, 2, 2, rgb("e0a05a"))
    for x in (15, 31):
        rect(image, x, 3, 1, 6, rgb("33273f"))
    rect(image, 0, 0, 48, 1, rgb("f2f8ff"))
    return outline(image, NIGHT)


def small_things():
    """Grass, crystals, lamps and stumps to stand about, one 32-pixel cell each."""
    rng = np.random.default_rng(9)
    cells = []
    for k in range(3):  # frozen grass
        image = blank(32, 32)
        for _ in range(7 + k * 2):
            x = 8 + rng.random() * 16
            line(image, x, 31, x + (rng.random() - 0.5) * 8, 31 - 4 - rng.random() * 7, rgb("5f7fb8" if rng.random() > 0.4 else "a9c4ea"))
        cells.append(image)
    image = blank(32, 32)  # a snowy bush
    ellipse(image, 16, 26, 10, 7, rgb("2b3a6a"))
    ellipse(image, 13, 23, 7, 4, rgb("dbe8fb"))
    ellipse(image, 21, 24, 4, 3, rgb("aebfe6"))
    for x in (10, 18, 23):
        rect(image, x, 27, 2, 2, rgb("d9432f"))
    cells.append(outline(image, NIGHT))
    for k in range(2):  # crystals
        image = blank(32, 32)
        for lean, long_, at in [(-0.5, 12 + k * 4, 12), (0.05, 19 - k * 5, 16), (0.5, 11 + k * 3, 20)]:
            for t in range(long_):
                half = 3 * min(1, (long_ - t) / 5)
                for i in range(-3, 4):
                    if abs(i) <= half:
                        put(image, at + lean * t + i, 31 - t, rgb("3f8f98" if i == -1 else ("2b6a7c" if i < 1 else "1c4a60")))
        cells.append(outline(image, rgb("0d1f33")))
    image = blank(32, 32)  # a valve
    rect(image, 14, 14, 4, 18, rgb("7d5350"))
    rect(image, 15, 14, 1, 18, rgb("c98a5c"))
    ellipse(image, 16, 13, 8, 8, rgb("c9603c"))
    ellipse(image, 16, 13, 5.5, 5.5, NIGHT)
    rect(image, 9, 12, 14, 2, rgb("c9603c"))
    rect(image, 15, 6, 2, 14, rgb("c9603c"))
    image[6:20][:, 8:25][(image[6:20][:, 8:25, :3] == NIGHT).all(-1)] = 0
    cells.append(outline(image, NIGHT))
    image = blank(32, 32)  # a boulder, snowed on
    ellipse(image, 15, 28, 11, 7, rgb("443a76"))
    ellipse(image, 13, 26, 8, 5, rgb("61559a"))
    ellipse(image, 13, 23, 7, 2.6, rgb("fbf6ff"))
    ellipse(image, 22, 25, 3, 1.6, rgb("cfcdf5"))
    rect(image, 0, 32, 32, 1, NIGHT)
    cells.append(outline(image, NIGHT))
    for k, bloom in enumerate(("f0d060", "e58aa6", None)):  # what grows where it is warm
        image = blank(32, 32)
        for i in range(9 + k * 4):
            x, tall = 7 + rng.random() * 18, 5 + rng.random() * (8 if bloom else 6)
            lean = (rng.random() - 0.5) * 7
            line(image, x, 31, x + lean, 31 - tall, rgb("4f8a4e" if i % 3 else "8cc06a"))
            if bloom and i % 3 == 0:
                rect(image, int(x + lean) - 1, int(30 - tall), 3, 2, rgb(bloom))
                put(image, int(x + lean), int(30 - tall), rgb("fff3c4"))
        cells.append(image)
    return strip(cells)


def speck(kind):
    image = blank(8, 8)
    if kind == "spark":
        ellipse(image, 4, 4, 2, 2, (255, 255, 255))
    elif kind == "flake":
        for i in range(1, 7):
            put(image, i, 3, (255, 255, 255))
            put(image, 3, i, (255, 255, 255))
    elif kind == "shard":
        for y in range(7):
            rect(image, 4 - (y + 1) // 2, y, max(1, (y + 1) // 2 + 1), 1, (255, 255, 255))
    else:
        ellipse(image, 4, 4, 3.6, 3.6, (255, 255, 255))
    return image


def seep():
    """Another place's light coming in by a way out, as fine as everything else is."""
    ys, xs = np.mgrid[0:512, 0:512]
    glow = np.clip(1 - np.hypot(xs - 255.5, ys - 255.5) / 256, 0, 1) ** 1.6
    image = np.full((512, 512, 4), 255, dtype=np.uint8)
    image[..., 3] = np.clip(np.floor(glow * 14 + (BAYER[ys % 4, xs % 4])) / 14 * 255, 0, 255)
    return image


def halo():
    """A glow, going out in rings of fewer and fewer specks."""
    image = blank(112, 112)
    ys, xs = np.mgrid[0:112, 0:112]
    far = np.hypot(xs - 55.5, ys - 55.5) / 56
    glow = np.clip(1 - far, 0, 1) ** 2.2
    image[..., :3] = 255
    image[..., 3] = (np.floor(glow * 10 + BAYER[ys % 4, xs % 4]) / 10 * 235).clip(0, 255).astype(np.uint8)
    return image


def panel():
    """The frame round every menu: nine-sliced."""
    image = blank(24, 24)
    rect(image, 1, 1, 22, 22, rgb("1b1a38"), 240)
    for i in range(1, 23):
        for x, y in [(i, 0), (i, 23), (0, i), (23, i)]:
            put(image, x, y, rgb("e8945a") if y == 0 else rgb("7a4660"))
    rect(image, 2, 2, 20, 1, rgb("35315f"))
    return image


def plate():
    """A button, in greys for a script to tint: nine-sliced."""
    image = blank(16, 16)
    rect(image, 1, 0, 14, 16, (150, 150, 150))
    rect(image, 0, 1, 16, 14, (150, 150, 150))
    rect(image, 1, 1, 14, 12, (215, 215, 215))
    rect(image, 1, 1, 14, 1, (255, 255, 255))
    return image


def disc(size, solid):
    """A thumb control: a ring round a paler middle."""
    image = blank(size, size)
    middle = size / 2
    for y in range(size):
        for x in range(size):
            far = math.hypot(x + 0.5 - middle, y + 0.5 - middle)
            if far <= middle:
                image[y, x] = (255, 255, 255, 230 if far > middle - 2 else solid)
    return image


def icon(kind):
    image = blank(24, 24)
    w = (255, 255, 255)
    if kind == "jump":
        for y in range(9):
            rect(image, 12 - y - 1, 4 + y, 2 * y + 2, 1, w)
        rect(image, 9, 13, 6, 7, w)
    elif kind == "dash":
        for k, x in enumerate((4, 11)):
            for y in range(13):
                reach = 6 - abs(6 - y)
                rect(image, x + reach, 5 + y, 4, 1, w)
            del k
    elif kind == "flare":
        rows = ["....#.....", "....##....", "...###....", "...####...", "..#####.#.", ".######.##", ".#########", "##########", "####..####", "###....###", "###....###", ".###..###.", "..######.."]
        paste(image, picture(rows, {"#": w}), 7, 5)
    elif kind == "lantern":
        rows = ["....##....", "...#..#...", "..######..", ".########.", ".#......#.", ".#..#...#.", ".#..##..#.", ".#.####.#.", ".#.####.#.", ".#..##..#.", ".########.", "..######.."]
        paste(image, picture(rows, {"#": w}), 7, 6)
    elif kind == "hook":
        rows = ["..#####..", ".#######.", "###...###", "##.....##", "##.....##"] + [".......##"] * 9
        paste(image, picture(rows, {"#": w}), 7, 5)
    elif kind == "pause":
        rect(image, 7, 5, 3, 14, w)
        rect(image, 14, 5, 3, 14, w)
    elif kind == "map":
        rect(image, 4, 6, 5, 12, w)
        rect(image, 10, 7, 5, 12, w)
        rect(image, 16, 6, 5, 12, w)
    return image


ALONE = ("blue", "throw", "great", "hook")  # came after the sheet was drawn, and have a picture each
GIFT_PICTURES = {
    "hook": ["....oooo........", "...oy..yo.......", "..oy....yo......", "..oy....oy......", "..o.....oy......", ".......oyo......", "......oyo.......", ".....ddd........", ".....dld........", "......dld.......", "......dld.......", ".......dld......", ".......dld......", "........dld.....", "........dld.....", ".........ddd...."],
    "great": ["y......oo......y", ".o....oyyo....o.", "..o..oywwyo..o..", "...ooywwwwyoo...", "...oywwwwwwyo...", "..oywwyyyywwyo..", ".oywwyo..oywwyo.", "oywwyo....oywwyo", "oywwyo....oywwyo", ".oywwyo..oywwyo.", "..oywwyyyywwyo..", "...oywwwwwwyo...", "...ooywwwwyoo...", "..o..oywwyo..o..", ".o....oyyo....o.", "y......oo......y"],
    "throw": ["..........rr....", ".........royr...", "........royyor..", ".......royywyor.", ".......royywwyr.", "......rroyywyor.", "....rr.rroyyor..", "...r..r.rrrrr...", "..ddddd.........", ".d.....d........", "dddddddd........", ".d.ry.d.........", ".droyrd.........", ".doyyod.........", "dddddddd........"],
    "blue": [".......1........", "......11....1...", "..1...121...1...", "..11.1221..11...", "..121122211121..", "..122222222221..", ".1222233222221..", ".12223333322221.", ".12233343332221.", ".12233444332221.", ".12233444433221.", "..122344443221..", "..112334433211..", "...1122332211...", ".....111111....."],
    "dash": ["......rr........", "...rrroor.......", "..rooooyor......", "rrooyyyyyorr....", "..rroyywwwyorr..", "....rryywwwwyor.", "..rroyywwwyorr..", "rrooyyyyyorr....", "..rooooyor......", "...rrroor.......", "......rr........"],
    "claws": ["..w.....w.....w.", ".ww....ww....ww.", ".wl...wwl...wwl.", ".wl...wl....wl..", "wwl..wwl...wwl..", "wl...wl....wl...", "wl...wl....wl...", "oo...oo....oo...", "oro..oro...oro..", ".oooooooooooo...", "..orroorroor....", "...oooooooo....."],
    "spark": [".......y........", ".......y........", "......yyy.......", "......ywy.......", "..yyyyywyyyyy...", "...yywwwwwyy....", "....yywwwyy.....", "....yywwwyy.....", "...yyyyyyyyy....", "...yy..o..yy....", "..y...ooo...y...", ".....orrro......", "....orr.rro....."],
    "coat": ["......oooo......", "....ooyyyyoo....", "...oyyrrrryyo...", "..ooyrddddryoo..", ".oroorrrrrrooro.", "orroorrrrrroorro", "orr.orryyrro.rro", "oo..orrrrrro..oo", "....orryyrro....", "....orrrrrro....", "....orryyrro....", "...orrrrrrrro...", "...wwwwwwwwww..."],
}


def gift(kind):
    image = blank(24, 24)
    drawn = picture(GIFT_PICTURES[kind], {**EMBER, "l": ICE["l"], "1": rgb("1b3fd0"), "2": rgb("2f86ff"), "3": rgb("6fe0ff"), "4": rgb("f4ffff")})
    paste(image, drawn, (24 - drawn.shape[1]) // 2, (24 - drawn.shape[0]) // 2)
    return outline(image, NIGHT)


def cup():
    """What a gift is held over."""
    image = blank(24, 16)
    stone = ramp("3b3452", "4c4466", "61587d", "7f769b")
    for y, half, shade in [(5, 9, 3), (6, 9, 2), (7, 8, 2), (8, 7, 1), (9, 4, 1), (10, 3, 0), (11, 3, 1), (12, 3, 1), (13, 5, 2), (14, 7, 1), (15, 8, 0)]:
        rect(image, 12 - half, y, half * 2, 1, tuple(int(v) for v in stone[shade]))
    return outline(image, NIGHT)


def map_hearth():
    image = blank(16, 16)
    rect(image, 2, 6, 12, 9, rgb("7f769b"))
    rect(image, 1, 4, 14, 2, rgb("dfeaff"))
    rect(image, 5, 9, 6, 6, rgb("d9432f"))
    rect(image, 6, 11, 4, 4, rgb("ffce5c"))
    return outline(image, NIGHT)


def tiles_of(chamber):
    """The tiles a room has, as left, bottom, right and top, the last two not in it."""
    x, y, w, h = chamber["box"]
    return math.floor(x + 0.5), math.floor(y + 0.5), math.floor(x + w + 0.5), math.floor(y + h + 0.5)


def on_the_map(area, rows):
    """A pixel a tile."""
    rock, edge, air = (rgb(c) for c in TONES[area.region])
    whole = blank(area.width, area.height)
    solid_at = lambda c, r: rows[min(max(r, 0), area.height - 1)][min(max(c, 0), area.width - 1)] in "#%|:"  # noqa: E731
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            near = any(not solid_at(c + dx, r + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            colour = (edge if near else rock) if ch in "#%|:" else ICE["m"] if ch == "=" else edge if ch in "-~" else rgb("3a6fc0") if ch == "w" else air
            put(whole, c, r, colour)
    return whole


def map_of(areas, cell):
    """The whole world at a pixel a tile, cut into squares, sixteen to a row. A square with nothing in it is left out,
    and a room is only more rock: `map_rooms` has what goes over that."""
    squares, names = [], []
    wide, tall = cell
    for area in areas:
        rows = [list(row) for row in area.rows]
        for chamber in area.chambers:
            x0, y0, x1, y1 = tiles_of(chamber)
            for y in range(y0, y1):
                rows[area.height - 1 - y][x0:x1] = "#" * (x1 - x0)
        whole = blank(-(-area.width // wide) * wide, -(-area.height // tall) * tall)
        whole[whole.shape[0] - area.height :, : area.width] = on_the_map(area, rows)
        for c, r in map_cells(area, cell):
            top = whole.shape[0] - (r + 1) * tall
            squares.append(whole[top : top + tall, c * wide : (c + 1) * wide])
            names.append(f"{area.slug}-{c}-{r}")
    while len(squares) % 16:
        squares.append(blank(wide, tall))
        names.append(f"none-{len(names)}")
    return np.concatenate([np.concatenate(squares[i : i + 16], axis=1) for i in range(0, len(squares), 16)]), names


def map_rooms(areas):
    """Each room by itself, with a tile of the wall round it."""
    out = {}
    for area in areas:
        if area.chambers:
            whole = on_the_map(area, area.rows)
            for i, chamber in enumerate(area.chambers):
                x0, y0, x1, y1 = tiles_of(chamber)
                out[f"map-room-{area.number}-{i}"] = whole[area.height - y1 - 1 : area.height - y0 + 1, x0 - 1 : x1 + 1]
    return out


def map_cells(area, cell):
    """The squares of an area's map that hold anything: (column, row), rows from the bottom."""
    wide, tall = cell
    out = []
    for r in range(-(-area.height // tall)):
        lines = area.rows[max(0, area.height - (r + 1) * tall) : area.height - r * tall]
        out += [(c, r) for c in range(-(-area.width // wide)) if any(line[c * wide : (c + 1) * wide].strip() for line in lines)]
    return out


def logo(font):
    """The name, warm at the foot and snowed on at the head."""
    text = "TINDERFOOT"
    face = ImageFont.truetype(str(font), 50)
    face.set_variation_by_axes([700])
    left, top, right, bottom = face.getbbox(text)
    width, height = right - left + 16, bottom - top + 18
    stencil = Image.new("L", (width, height), 0)
    ImageDraw.Draw(stencil).text((8 - left, 9 - top), text, font=face, fill=255)
    mask = np.array(stencil) > 127
    image = blank(width, height)
    bands = [rgb(c) for c in ("fff0b8", "ffd968", "ffb545", "ff8a3d", "ef5f33", "c93a3a")]
    ys = np.arange(height)[:, None] + (BAYER[np.arange(height) % 4][:, np.arange(width) % 4] - 0.5) * 6
    index = np.clip((ys - 9) / (height - 18) * 6, 0, 5).astype(int)
    image[..., :3] = np.array(bands)[index]
    image[..., 3] = np.where(mask, 255, 0)
    drift = smooth_noise(np.random.default_rng(4), width, 5)
    for x in range(width):
        for y in range(1, height):
            if mask[y, x] and not mask[y - 1, x] and y < height * 0.4:
                rect(image, x, y - 2, 1, 4 + int(drift[x] * 4), rgb("f4f9ff"))
                put(image, x, y + 1 + int(drift[x] * 4), rgb("b9cdf0"))
    outline(image, rgb("5a1f2c"))
    shadow = blank(width, height)
    for d in (1, 2, 3):
        moved = np.roll(image[..., 3] > 0, d, axis=0)
        shadow[moved] = (*NIGHT, 255)
    seen = image[..., 3] > 0
    shadow[seen] = image[seen]
    return outline(shadow, NIGHT)


def everything(levels, fonts):
    """Every texture by name, and the grid of the ones that are sheets."""
    out, sheets = {}, {}

    def sheet(name, image, names):
        out[name] = image
        sheets[name] = names

    for region in LEDGES:
        out[f"ledge-{region}"] = ledge(region)
    poses = [hare_poses(True), hare_poses(False), hare_poses("blue")]
    out["hare"] = np.concatenate([strip([p[1] for p in row]) for row in poses])
    sheets["hare"] = [p[0] for p in poses[0]] + [f"spent-{p[0]}" for p in poses[1]] + [f"blue-{p[0]}" for p in poses[2]]
    sheet("blue-flame", blue_flame(), [f"burn-{i}" for i in range(3)])
    cold = cold_hare()
    sheet("cold-hare", strip([p[1] for p in cold]), [p[0] for p in cold])
    sheet("spirit", spirit(), [f"burn-{i}" for i in range(4)])
    out["print"] = print_of_it()
    flames = ["cold", "lit-0", "lit-1", "lit-2", "lit-3"]
    sheet("brazier", brazier(), flames)
    sheet("signal", signal(), flames)
    sheet("thrown", thrown(), [f"burn-{i}" for i in range(3)])
    line_pictures = of_the_line()
    out.update(line_pictures[0])
    sheet("line-basket", strip(line_pictures[1]), ["shut", "open"])
    sheet("hearth", hearth(), flames)
    sheet("blow", strip([f for kind in BLOWS for f in blow(kind)]), [f"{kind}-{i}" for kind in BLOWS for i in range(5)])
    sheet("flare", flare(), [f"burn-{i}" for i in range(4)])
    out["frost-run"] = frost_run()
    sheet("dog", dog.sheet(), dog.NAMES)
    out.update({"chain-link": dog.link(), "dog-post": dog.post(), "dog-post-top": dog.post_top(), "dog-eyes": dog.eyes()})
    sheet("quilt", folded(quilt.sheet(), 3), quilt.NAMES)
    sheet("moth", quilt.moth(), [f"{stage}-{i}" for stage in ("cold", "warm") for i in range(3)])
    sheet("moth-lamp", quilt.lamp(), ["dead", "lit"])
    sheet("stoker", folded(stoker.sheet(), 3), stoker.NAMES)
    sheet("dead-coal", stoker.dead_coal(), ["dead", "lit"])
    out["grating"], out["lever"], out["lever-foot"], out["shovel-hung"], out["tip"] = stoker.grating(), stoker.lever(), stoker.lever_foot(), stoker.shovel_hung(), stoker.tip()
    sheet("coal-pile", stoker.coal_pile(), ["dead", "lit-0", "lit-1"])
    sheet("belt", stoker.belt(), [f"go-{i}" for i in range(4)])
    sheet("embers", stoker.embers(), ["cold"] + [f"{kind}-{i}" for kind in ("lit", "blue") for i in range(3)])
    for level in levels:
        if level.stoker:
            for tall in {int(up - 0.9 - level.stoker["at"][1]) for _, up in level.hall["tip"]} | {int(tall) for *_, tall, _ in level.hall["ashfall"]}:
                sheet(f"ash-{tall}", stoker.ash(tall), [f"fall-{i}" for i in range(4)])
    out.update(gates.pictures())
    out.update({f"bars-{b['kind']}-{b['box'][2]}x{b['box'][3]}": gates.barred(b["kind"], *b["box"][2:]) for level in levels for b in level.bars})
    out.update({f"crack-{c['kind']}-{c['box'][2]}x{c['box'][3]}": gates.cracked(c["kind"], *c["box"][2:]) for level in levels for c in level.cracks})
    sheet("wick", strip([wick(False), wick(True)]), ["dead", "lit"])
    sheet("patch", quilt.patches(), [f"{stage}-{i}" for stage in ("cold", "warm") for i in range(8)])
    out["needle-big"], out["needle-dent"], out["stitch"], out["seam"], out["quilt-lump"] = quilt.big_needle(), quilt.dent(), quilt.stitch(), quilt.seam(), quilt.lump()
    out["needle"], out["quilt-shadow"] = quilt.needle(), quilt.shadow()
    sheet("cinder", cinder(), [f"burn-{i}" for i in range(6)])
    sheet("coal", coal(), [f"burn-{i}" for i in range(4)])
    sheet("frostling", frostling(), [f"walk-{i}" for i in range(4)])
    for kind, (image, named) in foes.pictures().items():
        sheet(kind, image, named)
    out["owl-bough"] = foes.bough()
    out["page"] = page()
    sheet("look", look(), ["glint-0", "glint-1", "up-0", "up-1", "more"])
    sheet("wisp", wisp(), [f"drift-{i}" for i in range(4)])
    sheet("small", small_things(), ["grass-0", "grass-1", "grass-2", "bush", "crystal-0", "crystal-1", "valve", "boulder", "flower-0", "flower-1", "turf"])
    out.update({"heart": heart(), "heart-empty": heart(empty=True), "hud-lantern": hud_lantern(), "toadstool": toadstool(), "ice": ice_block(), "old-ice": old_ice(), "oil": oil(),
                "thin-ice": thin_ice(), "slab": slab(), "halo": halo(), "seep": seep(), "panel": panel(),
                "logo": logo(fonts / "PixelifySans.ttf")})
    rng = np.random.default_rng(12)
    out["pine"] = pine(76, ["1c2550", "2c3a70", "d3e2f8"], rng)
    out["white"] = np.full((4, 4, 4), 255, dtype=np.uint8)
    for kind in ("spark", "flake", "shard", "puff"):
        out[f"speck-{kind}"] = speck(kind)
    out["plate"] = plate()
    out["disc"], out["knob"] = disc(48, 110), disc(20, 190)
    sheet("gifts", strip([gift(kind) for kind in GIFT_PICTURES if kind not in ALONE]), [kind for kind in GIFT_PICTURES if kind not in ALONE])
    for kind in GIFT_PICTURES:
        out[f"gift-{kind}"] = gift(kind)
    out["cup"], out["map-hearth"] = cup(), map_hearth()
    out["map"], sheets["map"] = map_of(levels, (16, 12))
    out.update(map_rooms(levels))
    ember = out["cinder"][:, :12].copy()
    grey = ember[..., :3].mean(axis=-1, keepdims=True) * 0.3
    ember[..., :3] = np.round(grey + np.array([22, 24, 52])).astype(np.uint8)
    out["ember-out"] = ember
    for kind in ("jump", "dash", "flare", "lantern", "hook", "pause", "map"):
        out[f"icon-{kind}"] = icon(kind)
    return out, sheets


__all__ = ["everything", "save", "HARE"]
