"""Draws the school on the hill: six coats with nobody in them, the bell they
wait for, and what else was left up there.

A coat is drawn from where its parts are, facing right, with its hem on the
bottom row, or at the height of a bench when it sits. There is never anything
in the hood.
"""

import math

import numpy as np

from pixels import blank, ellipse, line, outline, put, ramp, rect, rgb, strip

WIDE, TALL = 48, 44
INK, NOTHING = rgb("140f22"), rgb("06050e")
BRASS, BRASS_LOW = rgb("f0cf83"), rgb("8c6234")
CLOTHS = [ramp(*c.split()) for c in ("2c3a66 415691 5f7bbd", "5b2540 8a3a56 b95d70", "24474a 38696a 5a9489", "6e4a26 a0703a cb9c58", "3d2f62 614c90 8a73bb", "3a4f34 587650 85a272")]
SEAT = 10  # how high over the floor a desk's bench is


def sleeve(image, x0, y0, x1, y1, cloth, near=True):
    """An arm of it, and the dark at the end, where a hand was."""
    line(image, x0, y0, x1, y1, INK, 6)
    line(image, x0, y0, x1, y1, cloth[1 if near else 0], 4)
    far = max(math.hypot(x1 - x0, y1 - y0), 0.1)
    ux, uy = (x1 - x0) / far, (y1 - y0) / far
    ellipse(image, x1 + ux * 1.5, y1 + uy * 1.5, 2.6, 2.6, cloth[2])
    ellipse(image, x1 + ux * 2.6, y1 + uy * 2.6, 1.7, 1.7, NOTHING)


def hood(image, x, y, cloth, looks=1.0, tilt=0.0):
    """`looks` is which way: 1 ahead, -1 behind it, 0 at whoever is watching."""
    ellipse(image, x, y, 7.2, 7.4, cloth[1])
    ellipse(image, x - 2, y - 2.5, 4.2, 3.6, cloth[2])
    ellipse(image, x - 0.3, y - 0.6, 5.8, 6.0, cloth[1])
    ox = x + looks * 2.2
    ellipse(image, ox, y + 0.8 + tilt, 4.8 - abs(looks) * 0.5, 5.4, cloth[2])
    ellipse(image, ox + looks * 0.4, y + 1.1 + tilt, 3.7 - abs(looks) * 0.4, 4.4, NOTHING)


def coat(cloth, lift=0, lean=0.0, flare=0.0, looks=1.0, tilt=0.0, near=(9, 6), far=None, tall=17, high=0, buttons=True):
    """`lift` is how far its hem is off the ground; `lean` how far over its top is; `near` and `far` where its cuffs are, from the shoulders."""
    image = blank(WIDE, TALL)
    x, hem = WIDE / 2 - 3, TALL - 1 - lift
    top = hem - tall
    sx = x + lean * tall
    if far:
        sleeve(image, sx - 2, top + 3, sx + far[0], top + 3 + far[1], cloth, near=False)
    for j in range(tall + 1):
        t = j / tall
        cx = sx + (x - sx) * t
        half = 5.0 + 3.2 * t + flare * t * t * 5
        wave = math.sin(j * 0.9) * flare * 1.4 * t
        for i in range(math.floor(-half), math.ceil(half) + 1):
            tone = 2 if i < -half * 0.45 else 0 if i > half * 0.6 or j >= tall - 1 else 1
            put(image, cx + i + wave, top + j, cloth[tone])
    if buttons:
        for j in range(4, tall - 1, 4):
            t = j / tall
            bx = sx + (x - sx) * t + 2.4
            put(image, bx, top + j, BRASS)
            put(image, bx, top + j + 1, BRASS_LOW)
    hood(image, sx + lean * 5 + 0.5, top - 4 - high, cloth, looks, tilt)
    outline(image, INK)
    sleeve(image, sx + 2.5, top + 4, sx + near[0], top + 4 + near[1], cloth)
    return image


POSES = {
    "sit": dict(lift=SEAT, near=(12, 5), tall=14),
    "turn": dict(lift=SEAT, near=(11, 6), tall=14, looks=-1.0),
    "out": dict(lift=SEAT, near=(11, 6), tall=14, looks=0.0),
    "asks": dict(lift=SEAT, near=(8, -17), tall=14, tilt=-1),
    "up": dict(lift=SEAT, near=(5, 9), tall=19, high=1, looks=0.4),
    "reach": dict(lift=SEAT, near=(9, 11), far=(-6, 12), tall=14, looks=0.0, tilt=2),
    "stand": dict(near=(5, 10), tall=19, looks=0.6),
    "fly-0": dict(lift=9, near=(12, -9), far=(-13, -8), tall=15, flare=1.0, lean=0.1),
    "fly-1": dict(lift=9, near=(13, 1), far=(-14, 2), tall=16, flare=0.5, lean=0.1),
    "run-0": dict(lift=2, near=(13, 1), far=(-7, 7), tall=16, lean=0.38, flare=0.5),
    "run-1": dict(lift=3, near=(10, 7), far=(1, 6), tall=16, lean=0.42, flare=0.8),
    "run-2": dict(lift=2, near=(5, 9), far=(10, 1), tall=16, lean=0.38, flare=0.5),
    "limp": dict(lift=5, near=(4, 12), far=(-5, 12), tall=17, looks=0.2, tilt=3),
    "wave": dict(near=(9, -15), tall=19, looks=0.0),
}
NAMES = [f"{i}-{pose}" for i in range(6) for pose in POSES]
HOOKED = [f"{i}-hung" for i in range(6)]
ARM = (24, 84)


def arm(cloth):
    """A sleeve, straight up out of the floor, and as long as it likes."""
    w, h = ARM
    image = blank(w, h)
    for y in range(12, h):
        wave = round(math.sin(y * 0.16) * 0.8)
        fold = (y + 3) % 13 < 2
        for x in range(6, 18):
            put(image, x + wave, y, cloth[0 if x > 14 or fold else 2 if x < 9 else 1])
    for y in range(4, 13):  # the cuff, and it is open at the top
        for x in range(3, 21):
            put(image, x, y, cloth[2 if y < 6 or x < 7 else 1])
    ellipse(image, 12, 4.5, 8.6, 3.4, cloth[2])
    ellipse(image, 12, 4.8, 6.8, 2.2, NOTHING)
    return outline(image, INK)


def stretch(cloth):
    """One, sideways, to be pulled out as far as it has to go: from its left end."""
    image = blank(64, 12)
    for x in range(1, 58):
        for y in range(2, 10):
            put(image, x, y, cloth[2 if y < 4 else 0 if y > 7 or x % 9 == 0 else 1])
    ellipse(image, 58, 6, 4.4, 5, cloth[2])
    ellipse(image, 59.5, 6, 2.8, 3.4, NOTHING)
    return outline(image, INK)


def hung(cloth):
    """On its peg, as it should be: warm, and only a coat."""
    image = blank(20, 30)
    for y in range(4, 27):
        half = 3 + (y - 4) * 0.2
        for x in range(math.floor(-half), math.ceil(half) + 1):
            put(image, 10 + x, y, cloth[2 if x < -half * 0.4 else 0 if x > half * 0.6 or y > 25 else 1])
    ellipse(image, 10, 6, 4.6, 3.6, cloth[2])
    line(image, 5, 10, 3, 20, cloth[0], 3)
    line(image, 14, 10, 16, 20, cloth[0], 3)
    for y in (12, 16, 20):
        put(image, 11, y, BRASS)
    return outline(image, INK)


COLD_BELL = ramp("171a33", "2b3157", "465081", "6f7fae", "a9bcdc")
WARM_BELL = ramp("3a1f26", "7a4428", "b87833", "e6ad54", "ffe2a0")


def bell(tones, scarf=False, frost=True, tongue=True):
    """As big as two of them: it had to be heard from the last house."""
    w, h = 56, 64
    image = blank(w, h)
    cx = w / 2 - 0.5
    rect(image, 24, 0, 8, 3, tones[1])  # what it hangs by
    rect(image, 22, 3, 12, 4, tones[2])
    rect(image, 22, 3, 12, 1, tones[3])
    if tongue:
        ellipse(image, cx, 58, 4.6, 4.6, tones[1])
        ellipse(image, cx - 1, 57, 2, 2, tones[3])
    for y in range(7, 54):
        t = (y - 7) / 46
        half = 9 + 7 * min(1, t * 3.2) ** 0.7 + 2.5 * t + 8.5 * max(0, t - 0.68) ** 1.4 / 0.32**1.4
        for x in range(math.ceil(cx - half), math.floor(cx + half) + 1):
            u = (x - cx) / half
            tone = 4 if -0.62 < u < -0.42 else 3 if -0.82 < u < -0.18 else 2 if u < 0.3 else 1 if u < 0.78 else 0
            if y in (13, 14, 39, 40, 48):
                tone = max(0, tone - 1)
            if y in (12, 38, 52):
                tone = min(4, tone + 1)
            put(image, x, y, tones[tone])
    if frost:
        rng = np.random.default_rng(3)
        for x in range(4, w - 4):
            for k in range(int(rng.integers(0, 5))):
                if image[53 - k, x, 3]:
                    put(image, x, 53 - k, rgb("e4f1ff") if k < 2 else rgb("a6c4ec"))
        for x in range(18, 38):
            put(image, x, 8, rgb("e4f1ff"))
    # A child cut a mountain in it, low down, where a child could reach.
    for x0, y0, x1, y1 in ((21, 34, 26, 27), (26, 27, 29, 31), (29, 31, 32, 26), (32, 26, 37, 34)):
        line(image, x0, y0, x1, y1, tones[0])
    outline(image, tones[0] if frost else rgb("2a1520"))
    if scarf:
        wool, low = rgb("b5404a"), rgb("6f2a42")
        for x in range(17, 40):
            for k in range(5):
                put(image, x, 54 + k + round(math.sin(x * 0.5)), wool if (x + k) % 5 else low)
        for k in range(9):
            rect(image, 33 - k // 3, 55 + k, 4, 1, wool if k % 4 else low)
    return image


def bolt(lit):
    """A cord made fast to a peg: the other end of it holds the bolt of the front door."""
    image = blank(16, 22)
    wood, rope = ramp("2a1720", "5f3632", "9a6549"), ramp("6b5238", "a98a5b", "d9bd88")
    rect(image, 5, 5, 6, 17, wood[1])
    rect(image, 5, 5, 2, 17, wood[2])
    rect(image, 3, 4, 10, 2, wood[2])
    if lit:  # burnt through, and an end of it still glowing
        for y, x in ((8, 3), (9, 3), (10, 4)):
            rect(image, x, y, 9 - y % 2, 1, rope[0])
        rect(image, 10, 6, 3, 3, rgb("ff9a3c"))
        rect(image, 11, 5, 2, 2, rgb("ffe08a"))
    else:
        for y in range(8, 15, 2):
            rect(image, 3, y, 10, 2, rope[1])
            rect(image, 3, y, 10, 1, rope[2])
        line(image, 12, 8, 15, 0, rope[1], 2)
    return outline(image, INK)


def keyhole():
    image = blank(8, 14)
    rect(image, 0, 0, 8, 14, rgb("5d5872"))
    rect(image, 0, 0, 8, 1, rgb("8a8294"))
    ellipse(image, 4, 5, 2, 2, NOTHING)
    rect(image, 3, 6, 2, 5, NOTHING)
    return image


def pull():
    """The end of the rope, with a knot in it, worn where they all took hold."""
    image = blank(8, 64)
    rope = ramp("4a3a30", "8a7050", "c4a878")
    for y in range(64):
        rect(image, 3, y, 2, 1, rope[1 + (y // 2) % 2])
    for y in range(46, 56):  # red and white, once
        rect(image, 2, y, 4, 1, rgb("b5404a") if y // 2 % 2 else rgb("f0e6d8"))
    ellipse(image, 3.5, 59, 2.6, 2.6, rope[2])
    return outline(image, INK)


def little_bell():
    image = blank(12, 14)
    gold = WARM_BELL
    rect(image, 5, 0, 2, 2, gold[2])
    ellipse(image, 5.5, 6.5, 4.4, 4.6, gold[3])
    ellipse(image, 4.2, 5, 1.6, 1.8, gold[4])
    rect(image, 2, 8, 8, 1, gold[1])
    rect(image, 5, 9, 2, 3, gold[0])
    return outline(image, gold[0])


BOARD = ["plain", "one", "two", "three", "both", "four", "home"]


def board(which):
    """The rules, as they were chalked up for whoever could not read yet. The line that is wanted has been gone over again."""
    w, h = 96, 64
    image = blank(w, h)
    wood = ramp("2a1720", "5f3632", "9a6549")
    rect(image, 1, 1, w - 2, h - 2, wood[1])
    rect(image, 1, 1, w - 2, 1, wood[2])
    rect(image, 4, 4, w - 8, h - 10, rgb("16262c"))
    for x, y, r in ((30, 22, 13), (62, 40, 16), (74, 14, 8)):  # where it has been wiped, and wiped
        for j in range(-r, r):
            for i in range(-r * 2, r * 2):
                if (i / 2) ** 2 + j * j < r * r and (i * 3 + j * 7) % 5 < 2 and 5 <= y + j < h - 7 and 5 <= x + i < w - 5:
                    put(image, x + i, y + j, rgb("1d3036"))
    rect(image, 8, h - 5, 14, 2, rgb("e8e2d2"))
    lit = dict(plain=(), one=(0,), two=(1,), three=(2,), both=(0, 1), four=(), home=(0, 1, 2, 3))[which]
    for row in range(4):
        y = 7 + row * 12
        bright, dull = rgb("fff6e0") if row in lit else rgb("8fa0a0"), rgb("5f7376")
        if row == 3 and which != "home":  # there was another, and somebody has rubbed it out
            for x in range(8, 80):
                if (x * 7 + x // 5) % 9 < 5 and x % 23 > 3:
                    put(image, x, y + 5 + x % 3, rgb("33494e"))
                    put(image, x, y + 3 + (x * 5) % 4, rgb("263a40"))
            continue
        for k in range(row + 1):
            line(image, 9 + k * 6, y + 1, 8 + k * 6, y + 9, bright, 2)
        chalk(image, row, 44, y, bright, dull if row not in lit else bright)
    return outline(image, INK)


def chalk(image, row, x, y, bright, dull):
    if row == 0:  # a coat
        for a, b, c, d in ((x + 4, y, x + 8, y), (x + 4, y, x + 1, y + 9), (x + 8, y, x + 11, y + 9), (x + 1, y + 9, x + 11, y + 9), (x + 3, y + 2, x - 2, y + 6), (x + 9, y + 2, x + 14, y + 6)):
            line(image, a, b, c, d, bright)
        for k in (3, 6):
            put(image, x + 6, y + k, dull)
    elif row == 1:  # a hand, up
        rect(image, x + 2, y + 5, 8, 4, bright)
        for k, top in enumerate((2, 0, 0, 1)):
            rect(image, x + 2 + k * 2, y + top, 1, 6, bright)
        line(image, x + 10, y + 6, x + 12, y + 3, bright)
    elif row == 2:  # a face that is keeping it shut
        for k in range(24):
            a = k / 24 * math.tau
            put(image, x + 6 + math.cos(a) * 5, y + 4.5 + math.sin(a) * 4.6, bright)
        rect(image, x + 4, y + 3, 1, 2, bright)
        rect(image, x + 8, y + 3, 1, 2, bright)
        rect(image, x + 4, y + 7, 5, 1, bright)
    else:  # a house, with its fire lit
        for a, b, c, d in ((x, y + 5, x + 7, y - 1), (x + 7, y - 1, x + 14, y + 5), (x + 2, y + 4, x + 2, y + 10), (x + 12, y + 4, x + 12, y + 10), (x + 2, y + 10, x + 12, y + 10)):
            line(image, a, b, c, d, bright)
        rect(image, x + 6, y + 6, 3, 4, rgb("ffc46a"))


def planks():
    """Over the hole in the floor that the rope goes down by."""
    image = blank(7 * 16, 16)
    wood = ramp("2a1720", "5f3632", "9a6549", "c08a5c")
    for k in range(7):
        x, y = k * 16, (k * 5) % 2
        rect(image, x, y, 16, 5, wood[1 + k % 2])
        rect(image, x, y, 16, 1, wood[3])
        rect(image, x + 15, y, 1, 5, wood[0])
    rect(image, 50, 0, 11, 6, wood[0])
    return outline(image, INK)


# --- What is left standing about ------------------------------------------


def pegs():
    """Six, each with a name over it. There is nothing on them."""
    image = blank(72, 14)
    wood = ramp("2a1720", "5f3632", "9a6549")
    rect(image, 1, 3, 70, 5, wood[1])
    rect(image, 1, 3, 70, 1, wood[2])
    for i in range(6):
        x = 6 + i * 11
        rect(image, x, 7, 2, 4, BRASS)
        rect(image, x - 1, 10, 4, 1, BRASS_LOW)
        rect(image, x - 2, 4, 7, 2, rgb("e8dcc0"))
        rect(image, x - 1, 5, 4 + i % 2, 1, rgb("6d5148"))
    return outline(image, INK)


def boots():
    """A pair for each, side by side. They all point the same way."""
    image = blank(76, 14)
    for i in range(6):
        c = ramp("231d2b", "3b3040", "57465a") if i % 2 else ramp("2e2022", "4c3434", "6d4c45")
        for k in range(2):
            x = 2 + i * 12 + k * 5
            tall = 7 + (i * 5 % 3)
            rect(image, x, 13 - tall, 4, tall, c[1])
            rect(image, x, 13 - tall, 1, tall, c[2])
            rect(image, x, 10, 6, 3, c[1])
            rect(image, x, 12, 6, 1, c[0])
            rect(image, x + 1, 9, 5, 1, rgb("e4f1ff"))  # and it has not melted
    return outline(image, INK)


def register():
    image = blank(26, 34)
    wood = ramp("2a1720", "5f3632", "9a6549")
    rect(image, 11, 10, 4, 21, wood[1])
    rect(image, 11, 10, 1, 21, wood[2])
    rect(image, 5, 31, 16, 3, wood[1])
    for x in range(1, 25):
        y = 8 - x // 6
        rect(image, x, y + 3, 1, 3, wood[2 if x < 12 else 1])
        rect(image, x, y, 1, 3, rgb("d9cfb6") if x != 12 else rgb("8f8570"))
        if x % 12 > 2 and x % 12 < 10:
            put(image, x, y + 1, rgb("7a6f63"))
    return outline(image, INK)


SCENERY = {"pegs": (pegs, -4), "boots": (boots, -3), "register": (register, -3)}


def pictures():
    coats = np.concatenate([strip([coat(cloth, **pose) for pose in POSES.values()]) for cloth in CLOTHS])
    bells = [bell(COLD_BELL, scarf=True), bell(COLD_BELL), bell(WARM_BELL, frost=False), bell(COLD_BELL, tongue=False)]
    return {"keyhole": keyhole(), "bell-pull": pull(), "school-planks": planks(), "little-bell": little_bell()}, {
        "school-coat": (coats, NAMES), "school-arm": (strip([arm(c) for c in CLOTHS]), [str(i) for i in range(6)]),
        "school-reach": (np.concatenate([stretch(c) for c in CLOTHS]), [str(i) for i in range(6)]), "school-hung": (strip([hung(c) for c in CLOTHS]), [str(i) for i in range(6)]),
        "school-bell": (strip(bells), ["tied", "cold", "warm", "empty"]), "school-board": (strip([board(b) for b in BOARD]), BOARD), "bolt": (strip([bolt(False), bolt(True)]), ["dead", "lit"])}


__all__ = ["ARM", "BOARD", "NAMES", "POSES", "SCENERY", "TALL", "WIDE", "pictures"]
