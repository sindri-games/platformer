"""What stands in the way until something is lit, and why it does.

Iron is worked by steam, and has a gauge beside it: nothing moves it until the
fire of that place is lit. Wood is barred, and somebody has to be home to lift
the bar. And one stone, that came off the mountain. None of it is ice, for a
dash goes through all the ice there is.
"""

import math

import numpy as np

from pixels import blank, ellipse, line, outline, put, ramp, rect, rgb
from stoker import IRON

HATCH, GRATE, DOOR, STONE, LID = range(5)
BY = ["fires", "hearth", "seven", "stove"]
TIMBER = ramp("2a1720", "43242a", "5f3632", "7c4b3c", "9a6549")
RUST = ramp("3a1f26", "5e3230", "8a4c38")
PLATE = ramp("17132a", "262138", "343049", "443f5a", "5d5872", "8a8294")
DARK = rgb("070611")
BARK = ramp("120d18", "2c1f2a", "4d3638")
ROCK = ramp("1b2140", "272f58", "38426f", "4d5a88", "6d7ca6")

# What is said to whoever comes up to one: from the left or above, and from the right.
SAID = {
    HATCH: ("THE NEEDLE IS AT NOTHING.", "THE FURNACE MUST BE OUT."),
    GRATE: ("THE NEEDLE IS AT NOTHING.", "THE STOVE MUST BE OUT."),
    "lid": ("NAILED DOWN, AND STONES ON IT.", "SO THAT NOBODY WOULD FALL IN.", "", ""),
    "yard": ("SHUT WELL, SO THAT IT STAYS IN.", "", "", ""),
    "gallery": ("BOARDED UP, WHEN THE LAST OF THEM CAME OUT.", "", "", ""),
    "damper": ("SHUT, FOR THE NIGHT.", "THE LAMP BY IT HAS GONE OUT."),
    "light": ("ICE, FROM THE SEA SIDE.", "", "", ""),
    "places": ("FOUR HAVE TO COME HOME FIRST.", "", "", ""),
    "bowls": ("THREE BOWLS, AND ALL OF THEM HUNGRY.", "", "", ""),
    "bolt": ("BOLTED, ON THE OTHER SIDE.", "", "THE BOLT IS TOO HIGH FOR A HARE.", "SOMEBODY HAS TO BE HOME."),
    "wick": ("SHUT, FROM THE INSIDE.", "NO WAY IN FOR A HARE.", "SHUT, FROM THE INSIDE.", "NO WAY IN FOR A HARE."),
    "keyhole": ("BOLTED, ON THE INSIDE.", "NOTHING GETS IN BUT THE LIGHT.", "BOLTED, ON THE INSIDE.", "NOTHING GETS IN BUT THE LIGHT."),
    "frozen": ("FROZEN SHUT, FROM THE INSIDE.", "NOBODY HAS A FIRE IN THERE.", "FROZEN SHUT.", "THERE IS NO FIRE IN HERE."),
    "bar": ("THE BAR IS TOO HEAVY FOR A HARE.", "SOMEBODY HAS TO BE HOME."),
}


def hatch():
    """Half of an iron hatch, the edge that meets the other half to the right."""
    image, tones = blank(32, 32), PLATE
    rect(image, 0, 0, 32, 32, tones[2])
    rect(image, 0, 0, 32, 2, tones[4])
    rect(image, 0, 2, 32, 1, tones[3])
    rect(image, 0, 29, 32, 3, tones[1])
    rect(image, 7, 6, 17, 1, tones[1])
    rect(image, 7, 7, 17, 18, tones[3])
    rect(image, 7, 25, 17, 1, tones[4])
    rect(image, 26, 0, 6, 32, RUST[1])
    rect(image, 26, 0, 1, 32, RUST[0])
    rect(image, 30, 0, 1, 32, RUST[2])
    rect(image, 31, 0, 1, 32, tones[0])
    for x, y in ((2, 4), (2, 26), (22, 4), (22, 26)):
        rect(image, x, y, 2, 2, tones[5])
        put(image, x + 1, y + 1, tones[1])
    return image


def grate():
    """Half of an iron grating over deep water, or where there was some; hung by its left end."""
    image, tones = blank(80, 14), IRON["half"]
    for x in range(6, 78, 6):
        rect(image, x, 2, 3, 10, tones[2])
        rect(image, x, 2, 1, 10, tones[4])
    rect(image, 0, 0, 80, 3, tones[4])
    rect(image, 0, 2, 80, 1, tones[2])
    rect(image, 0, 10, 80, 3, tones[3])
    rect(image, 0, 12, 80, 1, tones[1])
    rect(image, 0, 0, 5, 14, RUST[1])
    rect(image, 0, 0, 1, 14, RUST[0])
    ellipse(image, 2, 6, 1.5, 1.5, tones[5])
    rect(image, 77, 0, 3, 13, tones[2])
    return outline(image, tones[0])


def door():
    """Planks and two straps. The middle of it stretches to any height."""
    image, iron = blank(32, 48), IRON["cold"]
    for k in range(4):
        x = k * 8
        rect(image, x, 0, 8, 48, TIMBER[2])
        rect(image, x, 0, 1, 48, TIMBER[3])
        rect(image, x + 7, 0, 1, 48, TIMBER[0])
        rect(image, x + 3 + k % 2, 0, 1, 48, TIMBER[1])
    for y in (5, 38):
        rect(image, 0, y, 32, 4, iron[2])
        rect(image, 0, y, 32, 1, iron[4])
        for x in range(3, 32, 8):
            put(image, x, y + 2, iron[5])
    rect(image, 0, 0, 32, 2, TIMBER[1])
    rect(image, 0, 46, 32, 2, TIMBER[0])
    rect(image, 0, 0, 2, 48, TIMBER[0])
    rect(image, 30, 0, 2, 48, TIMBER[0])
    return image


def bar():
    """A beam across a door, longer than the door is wide, in its two hooks."""
    image, iron = blank(44, 12), IRON["cold"]
    rect(image, 1, 3, 42, 6, TIMBER[3])
    rect(image, 1, 3, 42, 1, TIMBER[4])
    rect(image, 1, 8, 42, 1, TIMBER[1])
    for x in (8, 32):
        rect(image, x, 1, 4, 10, iron[3])
        rect(image, x, 1, 4, 1, iron[5])
    return outline(image, TIMBER[0])


def lid():
    """Over a chimney: planks the long way, two across them, and what was put on top to hold it."""
    image, iron = blank(64, 24), IRON["cold"]
    for k in range(3):
        rect(image, 0, 8 + k * 5, 64, 5, TIMBER[3 - k])
        rect(image, 0, 12 + k * 5, 64, 1, TIMBER[0])
    for x in (7, 50):
        rect(image, x, 8, 7, 16, TIMBER[2])
        rect(image, x, 8, 1, 16, TIMBER[4])
        for y in (11, 19):
            put(image, x + 3, y, iron[5])
    for x, y, a, b, tone in ((20, 5, 6, 4, 2), (31, 4, 7, 5, 1), (42, 6, 5, 3, 2)):
        ellipse(image, x, y, a, b, ROCK[tone])
        ellipse(image, x - 1, y - 1, a - 2, b - 2, ROCK[tone + 1])
        rect(image, x - a + 2, y - b, 2 * a - 3, 2, rgb("dbe7f8"))
    return outline(image, TIMBER[0])


def gauge():
    image, tones = blank(18, 18), IRON["half"]
    ellipse(image, 8.5, 8.5, 7.5, 7.5, RUST[1])
    ellipse(image, 8.5, 8.5, 6, 6, tones[0])
    ellipse(image, 8.5, 8.5, 5.2, 5.2, rgb("d8d3c0"))
    for x, y, c in ((5, 11, "3c3a52"), (4, 8, "3c3a52"), (6, 5, "3c3a52"), (9, 4, "3c3a52"), (12, 6, "d9432f"), (13, 9, "d9432f"), (12, 11, "d9432f")):
        put(image, x, y, rgb(c))
    return outline(image, tones[0])


def stone():
    """A splinter of the mountain, fallen on its thick end and leaning a little."""
    wide, tall = 64, 136
    image, rng = blank(wide, tall), np.random.default_rng(5)
    # Its two edges, as few long slopes; and the ridge between, where it turns from the moon.
    down = [0, 14, 34, 58, 84, 110, 135]
    left = np.interp(range(tall), down, [27, 15, 17, 10, 12, 4, 1])
    right = np.interp(range(tall), down, [36, 47, 52, 50, 57, 56, 62])
    ridge = np.interp(range(tall), down, [31, 27, 35, 24, 33, 22, 30])
    second = np.interp(range(tall), down, [36, 41, 44, 46, 45, 50, 47])
    for y in range(tall):
        for x in range(int(left[y]), int(right[y])):
            tone = 3 if x < ridge[y] else 1 if x < second[y] else 0
            if x < left[y] + 1.5:
                tone = 4
            elif abs(x - ridge[y]) < 1:
                tone = 2
            elif rng.random() < 0.05:
                tone = max(tone - 1, 0)
            put(image, x, y, ROCK[tone])
    for y, x0, x1, fall in ((22, 18, 33, 9), (47, 14, 27, -8), (70, 27, 50, 12), (92, 10, 26, 7), (118, 24, 58, -10)):  # where it cracked
        line(image, x0, y, (x0 + x1) / 2, y + fall * 0.7, ROCK[0])
        line(image, (x0 + x1) / 2, y + fall * 0.7, x1, y + fall, ROCK[0])
    solid = image[..., 3] > 0
    for x in range(wide):  # snow, on whatever faces up
        run = 0
        for y in range(tall):
            if solid[y, x] and (y == 0 or not solid[y - 1, x]):
                run = 4 + (x * 7 % 5) // 2
            if run and solid[y, x]:
                put(image, x, y, rgb("e8f1ff") if run > 1 else rgb("a9bfe6"))
                run -= 1
        if solid[tall - 1, x]:
            for y in range(tall - 3 - (x * 5 % 7) // 2, tall):
                put(image, x, y, rgb("d3e2f8"))
    image[~solid] = 0
    return outline(image, rgb("10152e"))


def bars(kind):
    """One tile of iron with room between; `barred` lays them side by side."""
    iron = IRON["half"]
    if kind == "window":  # upright, let into a stone sill and a lintel
        image = blank(16, 32)
        for x in (2, 10):
            rect(image, x, 0, 4, 32, iron[1])
            rect(image, x, 0, 3, 32, iron[3])
            rect(image, x + 1, 0, 1, 32, iron[5])
        for y in (0, 28):
            rect(image, 0, y, 16, 4, RUST[1])
            rect(image, 0, y, 16, 1, RUST[2])
        return image
    if kind == "stove":  # a furnace door: plate all round, and slits in it
        image = blank(16, 32)
        rect(image, 0, 0, 16, 32, iron[0])
        for y in range(2, 32, 6):
            rect(image, 1, y, 14, 3, iron[2])
            rect(image, 1, y, 14, 1, iron[4])
        for x in (0, 13):
            rect(image, x, 0, 3, 32, RUST[1])
            rect(image, x, 0, 1, 32, RUST[2])
        return image
    image = blank(16, 16)  # a lattice, riveted where it crosses
    for x in (1, 9):
        rect(image, x, 0, 4, 16, iron[1])
        rect(image, x, 0, 3, 16, iron[3])
        rect(image, x, 0, 1, 16, iron[4])
    for y in (1, 9):
        rect(image, 0, y, 16, 4, iron[1])
        rect(image, 0, y, 16, 3, iron[3])
        rect(image, 0, y, 16, 1, iron[5])
    for x in (2, 10):
        for y in (2, 10):
            put(image, x, y, RUST[2])
    return image


def barred(kind, wide, tall):
    """So many tiles of it, with a frame let into the stone all round."""
    one = bars(kind)
    image = np.tile(one, (-(-tall * 16 // one.shape[0]) + 1, wide, 1))[: tall * 16].copy()
    if kind == "window":
        image[4 : tall * 16 - 4] = np.tile(one[8:9], (tall * 16 - 8, wide, 1))
        image[-4:] = np.tile(one[28:32], (1, wide, 1))
    if kind == "stove":  # one door, however wide
        image[:, 3:-3] = np.tile(one[:, 8:9], (-(-tall * 16 // one.shape[0]) + 1, wide * 16 - 6, 1))[: tall * 16]
    edge = RUST if kind != "stove" else PLATE[1:]
    if tall >= wide:
        for y in (0, tall * 16 - 2):
            rect(image, 0, y, wide * 16, 2, edge[1])
            rect(image, 0, y, wide * 16, 1, edge[2])
    else:
        for x in (0, wide * 16 - 2):
            rect(image, x, 0, 2, tall * 16, edge[1])
    return image


def cracked(kind, wide, tall):
    """A way through the ground too narrow for a hare: the dark of it, and its edges. The rest is the ground's own."""
    w, h = wide * 16, tall * 16
    image, rng = blank(w, h), np.random.default_rng(wide * 10 + tall)
    if kind == "flue":  # bricks, three courses to a tile or so, and soot
        rect(image, w // 2 - 11, 0, 22, h, TIMBER[0])
        for row in range(-(-h // 5)):
            for side in (-1, 1):
                for k in range(2):
                    long = 5 if (row + k) % 2 else 3
                    x = w // 2 + side * (6 if k == 0 else 6 + (3 if row % 2 else 5)) - (long if side < 0 else 0)
                    x = min(max(x, w // 2 - 11), w // 2 + 11 - long)
                    rect(image, x, row * 5, long, 4, RUST[int(rng.integers(0, 2))])
                    rect(image, x, row * 5, long, 1, RUST[1 + int(rng.integers(0, 2))])
        rect(image, w // 2 - 6, 0, 12, h, DARK)
        for y in range(h):
            if rng.random() < 0.5:
                put(image, w // 2 - 6 if y % 2 else w // 2 + 5, y, TIMBER[0])
        return image
    middle = w / 2 + np.cumsum(rng.choice([-1, 0, 0, 1], -(-h // 3))).clip(-w / 2 + 8, w / 2 - 8).repeat(3)[:h]
    half = 3.0 + np.abs(np.sin(np.arange(h) * 0.23 + 1)) * 2.2 + np.linspace(1.6, 0, h)
    for y in range(h):
        left, right = int(middle[y] - half[y]), int(middle[y] + half[y])
        rect(image, left - 1, y, 1, 1, ROCK[0])
        rect(image, left, y, right - left + 1, 1, DARK)
        rect(image, right + 1, y, 1, 1, ROCK[3 if y % 7 else 2])
    if kind == "roots":
        for x0, x1, bend, thick in ((1, 0.62, 5, 3), (w - 4, 0.3, -6, 2), (w * 0.3, 0.9, 7, 1), (w * 0.7, 0.55, -4, 1)):
            for y in range(h):
                u = y / h
                x = x0 + (x1 * w - x0) * u * u + math.sin(u * 7 + x0) * bend * u * (1 - u) * 2
                wide_ = max(1, round(thick * (1.15 - u)))
                rect(image, int(x), y, wide_, 1, BARK[1])
                put(image, int(x), y, BARK[2 if y % 9 else 1])
                if thick > 1:
                    put(image, int(x) + wide_, y, BARK[0])
    return image


def pictures():
    return {"gate-hatch": hatch(), "gate-grate": grate(), "gate-door": door(), "gate-bar": bar(), "gauge": gauge(), "gate-stone": stone(), "gate-lid": lid()}
