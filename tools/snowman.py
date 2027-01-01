"""Draws the snowman by the lamp road: as big as the winters have made it, half of that, and as it was built.

It is drawn from where its parts are, as the hare is, facing right with its
feet on the bottom row. Those it makes for itself have no hat, no scarf and no
coals: whoever made it knew what a face is, and it does not.
"""

import math

import numpy as np

from pixels import blank, line, outline, paste, put, rgb, strip

WIDE, TALL = 96, 96  # six tiles either way
SIZES = {"whole": 1.0, "less": 0.78, "little": 0.58}
SNOW = [rgb(c) for c in ("ffffff", "e6f2fc", "bdd8ef", "8fb2db", "6788bd")]
LINE, COAL, SHINE = rgb("22376e"), rgb("12122a"), rgb("4a4f7c")
STICK, STICK_LOW = rgb("6e4a3c"), rgb("402b34")
CARROT, CARROT_LOW = rgb("d9773a"), rgb("96472f")
WOOL, WOOL_LOW = rgb("b5404a"), rgb("6f2a42")
TIN, TIN_LIT, TIN_LOW = rgb("6f7fa0"), rgb("a9bbd4"), rgb("414c70")


def ball(image, cx, cy, rx, ry, seed=0, flat=0.0):
    """Rolled by hand, lit from above on the left; `flat` is how much of the foot of it has settled."""
    for y in range(math.floor(cy - ry) - 1, math.ceil(cy + ry) + 2):
        for x in range(math.floor(cx - rx) - 1, math.ceil(cx + rx) + 2):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            a = math.atan2(v, u)
            edge = 1 + 0.028 * math.sin(a * 5 + seed) + 0.02 * math.sin(a * 9 + seed * 1.7)
            if math.hypot(u, v) > edge or v > 1 - flat:
                continue
            pat = math.sin(x * 0.7 + y * 0.33 + seed) * 0.07 + math.sin(y * 0.9 - x * 0.21 + seed * 2) * 0.07
            t = v * 0.72 + u * 0.30 + pat + 0.22 * max(0, math.hypot(u, v) - 0.72) * 3
            put(image, x, y, SNOW[0 if t < -0.52 else 1 if t < -0.02 else 2 if t < 0.46 else 3 if t < 0.86 else 4])


def twig(image, x0, y0, x1, y1, k, up=0.0):
    """An arm: bent once, and three fingers."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - 3 * k + up
    thick = 2 if k > 0.7 else 1
    line(image, x0, y0, mx, my, STICK_LOW, thick)
    line(image, mx, my, x1, y1, STICK, thick)
    a = math.atan2(y1 - my, x1 - mx)
    for spread, long_ in ((-0.75, 5), (0.05, 6.5), (0.8, 4.5)):
        line(image, x1, y1, x1 + math.cos(a + spread) * long_ * k, y1 + math.sin(a + spread) * long_ * k, STICK)


def coal(image, x, y, r):
    if 0.8 < r < 1.3:  # too small to be round
        for dy in (0, 1):
            for dx in (0, 1):
                put(image, x + dx - 0.5, y + dy - 0.5, COAL)
        return
    for dy in range(-math.ceil(r), math.ceil(r) + 1):
        for dx in range(-math.ceil(r), math.ceil(r) + 1):
            if dx * dx + dy * dy <= r * r + 0.3:
                put(image, x + dx, y + dy, COAL)
    if r >= 1:
        put(image, x - 0.5, y - 0.8, SHINE)


def head(image, cx, cy, k, turn=0.0, wide=0.0, hat=True, own=True, tilt=0.0, seed=3):
    """`turn` is where it faces: 1 along the way it goes, 0 out at whoever is watching. `wide` opens the mouth."""
    r = 10.5 * k
    ball(image, cx, cy, r, r * 0.95, seed)
    c, s = math.cos(tilt), math.sin(tilt)
    at = lambda u, v: (cx + (u * c - v * s) * r, cy + (u * s + v * c) * r)  # noqa: E731
    fx = turn * 0.42
    if own:
        for side in (-0.36, 0.36):
            coal(image, *at(fx + side * (1 - 0.25 * abs(turn)), -0.22), 1.9 * k)
        # A smile, of more coals than it needed.
        many = 7
        for i in range(many):
            u = (i / (many - 1) - 0.5) * 1.12
            coal(image, *at(fx + u * (1 - 0.2 * abs(turn)), 0.56 + wide * 0.18 - u * u * (0.75 + wide)), 0.75 * k)
        nx, ny = at(fx + 0.02, 0.08)
        tx, ty = at(fx + 0.12 + 0.95 * (turn if turn else 0.35), 0.16)
        for i in range(12):
            t = i / 11
            for w in range(-1, 2):
                if abs(w) <= (1 - t) * 1.8 * k:
                    put(image, nx + (tx - nx) * t, ny + (ty - ny) * t + w, CARROT if w < 1 else CARROT_LOW)
    else:
        # Two holes, pushed in with something, and not quite level.
        for side, dy in ((-0.36, -0.2), (0.38, -0.12)):
            x, y = at(fx + side, dy)
            for yy in range(-1, 3):
                put(image, x, y + yy, SNOW[4] if yy == 2 else LINE)
                put(image, x + 1, y + yy, SNOW[4] if yy == 2 else LINE)
    if hat and own:
        # A pail. It was the first thing to hand.
        hx, hy = at(-0.05, -0.80)
        w0, w1, h = 7.2 * k, 9.2 * k, 9.5 * k
        for j in range(math.ceil(h) + 1):
            t = j / h
            half = w0 + (w1 - w0) * (1 - t) if t > 0.05 else w1 + 1
            for i in range(math.floor(-half), math.ceil(half)):
                x, y = hx + i * c + j * s, hy + i * s - j * c
                put(image, x, y, TIN_LOW if i > half * 0.35 or t <= 0.05 else TIN_LIT if i < -half * 0.45 else TIN)


def scarf(image, x, y, k, blows=0.0):
    w = 9.5 * k
    for i in range(math.floor(-w), math.ceil(w) + 1):
        for j in range(max(2, round(4.2 * k))):
            put(image, x + i, y + j + round((i / w) ** 2 * -1.6 * k), WOOL if (i + j) % 4 else WOOL_LOW)
    for j in range(round(13 * k)):
        for i in range(max(2, round(4 * k))):
            put(image, x - 6.5 * k + i - blows * j * 0.5, y + 2 + j * (1 - abs(blows) * 0.3), WOOL if j % 5 > 1 else WOOL_LOW)


def snowman(k, lean=0.0, turn=0.0, tilt=0.0, near=(12, -4), far=(-13, -4), squash=1.0, own=True, headless=False, carried=None, wide=0.0, down=0.0, blows=0.0, bob=0.0):
    """`near` and `far` are where its hands are, from its shoulders; `down` is how much of it has gone into the ground."""
    image = blank(WIDE, TALL)
    x, ground = WIDE / 2, TALL
    q = squash
    foot, belly = 18 * k, 13.5 * k
    fy = ground - foot * 0.86 * q
    bx, by = x + lean * 5 * k, ground - (foot * 1.5 + belly * 0.74) * q
    hx, hy = x + lean * 11 * k, ground - (foot * 1.5 + belly * 1.5 + 8.6 * k) * q + bob
    sx, sy = bx, by - 3 * k
    twig(image, sx - 9 * k, sy, sx + far[0] * k - 9 * k, sy + far[1] * k, k)
    ball(image, x, fy, foot * (2 - q) ** 0.5, foot * 0.92 * q, 1, 0.08)
    ball(image, bx, by, belly, belly * 0.95 * q, 2)
    if own:
        for i in range(3):
            coal(image, bx + (2.5 + turn * 4) * k, by - 5 * k + i * 5.4 * k, 1.5 * k)
    if not headless:
        head(image, hx, hy, k, turn, wide, own=own, tilt=tilt)
    if own:
        scarf(image, bx + lean * 3 * k, by - belly * 0.98 * q, k, blows)
    outline(image, LINE)
    twig(image, sx + 9 * k, sy, sx + near[0] * k + 9 * k, sy + near[1] * k, k)
    if carried:
        top = blank(WIDE, TALL)
        head(top, hx + carried[0] * k, hy + carried[1] * k, k, 1.0, 0.6)
        paste(image, outline(top, LINE), 0, 0)
        for side in (-1, 1):
            line(image, sx + side * 9 * k, sy, hx + carried[0] * k + side * 10 * k, hy + (carried[1] + 5) * k, STICK, 2 if k > 0.7 else 1)
    if down:
        gone = round(TALL * down * (0.72 * k + 0.05))
        image = np.concatenate([blank(WIDE, gone), image[: TALL - gone]])
        # What it goes down into is turned over.
        for i in range(-round(24 * k), round(24 * k)):
            high = round((1 - (i / (24 * k)) ** 2) * 6 * k + 1.2 * math.sin(i * 1.3))
            for j in range(max(high, 0)):
                put(image, x + i, TALL - 1 - j, SNOW[1 if j >= high - 2 else 2])
    return image


def fallen(k, own=True, gape=0.0):
    """All in a heap, and the head lying on it."""
    image = blank(WIDE, TALL)
    x = WIDE / 2
    if own:
        twig(image, x - 14 * k, TALL - 10 * k, x - 27 * k, TALL - 19 * k, k)
        twig(image, x + 16 * k, TALL - 8 * k, x + 28 * k, TALL - 5 * k, k)
    ball(image, x - 11 * k, TALL - 8 * k, 14 * k, 10 * k, 5, 0.15)
    ball(image, x + 12 * k, TALL - 7 * k, 13 * k, 9 * k, 7, 0.15)
    ball(image, x + 1 * k, TALL - 11 * k, 13 * k, 10 * k, 9, 0.05)
    if own:
        head(image, x + 3 * k, TALL - 24 * k + gape * 2, k, 0.25, 0.4 + gape, hat=False, tilt=0.5)
    return outline(image, LINE)


def mound(k, own=True):
    """What is to be seen of it from above, on its way."""
    image = blank(WIDE, TALL)
    for i in range(-round(19 * k), round(19 * k)):
        high = round((1 - (i / (19 * k)) ** 2) * 7 * k + math.sin(i * 1.1) * 1.1)
        for j in range(max(high, 0)):
            put(image, WIDE / 2 + i, TALL - 1 - j, SNOW[0 if j >= high - 1 else 1 if j >= high - 3 else 2])
    if own:  # the rim of the pail
        for i in range(round(-7 * k), round(8 * k)):
            for j in range(2):
                put(image, WIDE / 2 + i, TALL - 1 - round(7 * k) - j, TIN_LOW if i > 3 * k else TIN)
    return outline(image, LINE)


def wall():
    """Shoulder to shoulder, and on each other's: two tiles by seven."""
    image = blank(32, 112)
    rng = np.random.default_rng(6)
    for row_ in range(4, -1, -1):
        for along in ((-3, 13, 29) if row_ % 2 else (5, 21)):
            one = snowman(0.46, near=(9, 2), far=(-9, 2), own=False, tilt=float(rng.uniform(-0.2, 0.2)))
            paste(image, one, along - WIDE // 2 + 3, 112 - TALL - row_ * 21 + 4)
    return image


def kindling():
    """One of its coals, and it is still in."""
    image = blank(16, 16)
    for y in range(16):
        for x in range(16):
            u, v = (x - 7.5) / 5.6, (y - 8.5) / 4.8
            r = math.hypot(u, v) + 0.09 * math.sin(math.atan2(v, u) * 5 + 1)
            if r <= 1:
                put(image, x, y, rgb("ffe08a") if r < 0.34 else rgb("ff9a3c") if r < 0.56 else rgb("c2452c") if r < 0.74 else COAL)
    return outline(image, SHINE)


def rolling(k, turn):
    """All of it in one, with what it had on it going round."""
    image = blank(WIDE, TALL)
    x, r = WIDE / 2, 17.5 * k
    y = TALL - r
    a = turn * math.pi / 2
    out = lambda b, far: (x + math.cos(b) * far, y + math.sin(b) * far)  # noqa: E731
    for b in (a + 0.6, a + 3.4):
        x0, y0 = out(b, r * 0.8)
        x1, y1 = out(b + 0.3, r * 1.45)
        line(image, x0, y0, x1, y1, STICK, 2 if k > 0.7 else 1)
        line(image, x1, y1, *out(b + 0.5, r * 1.6), STICK)
        line(image, x1, y1, *out(b + 0.1, r * 1.65), STICK)
    ball(image, x, y, r, r, 1 + turn)
    for side in (-0.28, 0.28):
        coal(image, *out(a + side, r * 0.62), 2 * k)
    for i in range(7):
        coal(image, *out(a + (i - 3) * 0.2, r * (0.18 + 0.05 * (i - 3) ** 2 * 0.4)), 0.8 * k)
    for i in range(round(14 * k)):
        b = a + 1.9 + i / (14 * k) * 1.3
        for far in range(4):
            put(image, *out(b, r * 0.86 - far), WOOL if (i + far) % 4 else WOOL_LOW)
    return outline(image, LINE)


def lone_head(k, turn):
    """In the middle of its picture, to be turned round by whoever throws it."""
    image = blank(WIDE, TALL)
    head(image, WIDE / 2, TALL / 2, k, 0.6, 0.8, hat=False, tilt=turn * math.pi / 2)
    return outline(image, LINE)


POSES = {
    # As it was left; and as it is, each time it has been looked away from.
    "stand-0": dict(near=(9, 3), far=(-9, 3)),
    "stand-1": dict(near=(12, -5), far=(-9, 2), turn=0.5, tilt=0.12),
    "stand-2": dict(near=(13, -9), far=(-8, -3), turn=1.0, tilt=0.24, lean=0.4),
    "stand-3": dict(near=(15, 1), far=(4, -4), turn=1.0, tilt=-0.2, lean=0.8, wide=0.3),
    "reach-0": dict(near=(9, -17), far=(-12, -17), turn=0.8, wide=0.7, lean=-0.4, blows=0.3),
    "reach-1": dict(near=(20, 5), far=(16, 3), turn=1.0, wide=1.0, lean=1.5, blows=0.8, squash=0.95),
    "squat-0": dict(near=(11, 6), far=(-12, 6), turn=1.0, wide=0.5, squash=0.74),
    "lift-0": dict(headless=True, carried=(1, -7), near=(0, 0), far=(0, 0)),
    "without-0": dict(headless=True, near=(15, 3), far=(-14, 3), lean=0.3),
    "without-1": dict(headless=True, near=(16, -2), far=(-15, 5), lean=-0.3),
    "sink-0": dict(near=(10, -9), far=(-10, -9), down=0.35),
    "sink-1": dict(near=(8, -16), far=(-8, -16), down=0.75),
}
NAMES_OF = [*POSES, "apart-0", "apart-1", *(f"roll-{i}" for i in range(4)), "head-0", "mound-0"]
NAMES = [f"{size}-{name}" for size in SIZES for name in NAMES_OF]
OTHERS = ["stand-0", "stand-1", "stand-2", "reach-0", "reach-1", "sink-0", "sink-1", "heap-0", "mound-0"]
SMALL = ["stand-0", "stand-1", "wave-0", "wave-1", "lean-0"]


def of_size(k):
    return strip([snowman(k, **pose) for pose in POSES.values()] + [fallen(k), fallen(k, gape=0.5)] + [rolling(k, i) for i in range(4)] + [lone_head(k, 0), mound(k)])


def small_hare(made):
    """What it is making: somebody with ears, as big as the hare is. `made` is whether it has got that far."""
    image = blank(WIDE, TALL)
    x, ground = WIDE / 2, TALL
    if made:
        ball(image, x - 8, ground - 6, 2.6, 2.4, 4)
    ball(image, x - 1, ground - 5.4, 7.6, 6.2, 1, 0.1)
    ball(image, x + 1.5, ground - 14.5, 5.6, 5.2, 2)
    if made:
        # Two sticks with snow pressed round them, not quite of a length.
        for foot, top, tall in ((-1.0, -3.4, 11), (3.2, 3.0, 9)):
            for i in range(tall * 2):
                t = i / (tall * 2 - 1)
                ball(image, x + foot + (top - foot) * t, ground - 18.5 - t * tall, 1.3 + 0.7 * math.sin(t * 3.0), 1.2, 1)
            line(image, x + top, ground - 19 - tall, x + top - 0.6, ground - 21.5 - tall, STICK)
    outline(image, LINE)
    if made:
        for side in (0.2, 4.4):
            for dy in range(2):
                put(image, x + side, ground - 15.6 + dy, COAL)
    return image


def track(wide=6):
    """Where something wide and heavy has gone along: one scoop after the other, less deep the further it got, with what it pushed up between them."""
    image = blank(wide * 16, 18)
    shade = rgb("3d5590")
    for n in range(wide * 2 // 3):
        k = 1 - 0.55 * n * 24 / (wide * 16)
        middle, half, deep = 12 + n * 24, 10, round(9 * k)
        for x in range(middle - half, middle + half + 1):
            down = round(deep * math.sqrt(1 - ((x - middle) / (half + 1)) ** 2))
            for y in range(6, 6 + down):
                put(image, x, y, SNOW[1] if y == 5 + down else shade if y < 6 + down * 0.45 else SNOW[4])
        for x in range(-4, 5):
            high = round(5 * k * (1 - abs(x) / 5))
            for y in range(6 - high, 7):
                put(image, middle + half + 2 + x, y, SNOW[0] if x < 1 else SNOW[2])
    return image


def pictures():
    others = [snowman(0.7, **{**POSES[name], "own": False}) for name in OTHERS[:-2]] + [fallen(0.7, own=False), mound(0.7, False)]
    k = 0.4
    small = [snowman(k, near=(11, -6), far=(-11, -6)), snowman(k, near=(11, -8), far=(-11, -4), bob=1), snowman(k, near=(11, -17), far=(-11, -2), tilt=0.1), snowman(k, near=(15, -14), far=(-11, -2), tilt=0.1), snowman(k, near=(15, 0), far=(9, 0), turn=0.8, lean=0.9)]
    return {"snow-wall": wall(), "snow-track": track(), "kindling": kindling()}, {"snowman": (np.concatenate([of_size(k) for k in SIZES.values()]), NAMES), "snow-folk": (strip(others), OTHERS), "snow-small": (strip(small), SMALL), "snow-hare": (strip([small_hare(False), small_hare(True)]), ["begun-0", "made-0"])}
