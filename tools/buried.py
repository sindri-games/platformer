"""The Buried Wood: everything that grows there, and how it leans; the loose
earth, and the bell that was to tell it what time of year it is."""

import math

import numpy as np

from levels import LEDGE_THICK, groups, rectangles
from pixels import TILE, blank, depth_in, ellipse, line, outline, put, rect, rgb, smooth_noise, strip
from scenes import LEDGE_BIT, LOAM, PX, SHEER_BIT, WARM, box, clips, flecks, light, one_way, script, sprite, thing

INK = rgb("0d2119")
D, M, L, H, P = (rgb(c) for c in ("17402e", "2a6b43", "55a556", "9ad46c", "e2f7a8"))  # of leaves, from the dark side to the light
PETAL = {"bloom": ("e88fb0", "ffd0dc", "fff3c4"), "star": ("8fb7f2", "d6e8ff", "fff3c4"), "sun": ("eab04a", "ffe08a", "5a3320")}
SEASON = dict(shader="shaders/season.wgsl", shader_params=[0, 0, 0, 0])

# --- Leaves to stand on ---------------------------------------------------

LEAF = (80, 48)
LEAF_TOP = 22  # so many pixels from the top of its picture is what is stood on


def leaf(doing):
    """A leaf on the end of its stalk: rolled up tight, or as wide as a table."""
    w, h = LEAF
    image = blank(w, h)
    mid, top = w / 2, LEAF_TOP
    if doing in ("shut", "stir"):
        fat = 6.5 if doing == "shut" else 8.5
        for k in range(30):
            t = k / 29
            half = fat * math.sin(math.pi * min(1, 0.12 + t * 0.88)) ** 0.8 * (1 - 0.25 * t)
            y = top + 13 - k
            for x in range(round(-half), round(half) + 1):
                turn = (x / max(half, 1) + t * 1.6) % 1.0
                put(image, mid + x, y, P if turn < 0.1 else H if x < -half * 0.35 else L if turn < 0.55 else M if x < half * 0.6 else D)
        if doing == "stir":
            for side in (-1, 1):
                for k in range(9):
                    line(image, mid + side * (5 + k), top - 2 - k * 0.8, mid + side * (5 + k), top + 1 - k * 0.6, H if side < 0 else L)
        return outline(image, INK)
    wide = 34 if doing == "open" else 22
    for x in range(-wide, wide + 1):
        t = abs(x) / wide
        lift = 0 if doing == "open" else 9 * t * t
        curl = 5 * max(0, (t - 0.9) / 0.1) if doing == "open" else 0
        y0 = top - lift - curl
        thick = 2 + 7 * (1 - t) ** 0.7
        for k in range(round(thick)):
            put(image, mid + x, y0 + k, P if k == 0 else H if k == 1 else L if k < thick * 0.45 else M if k < thick * 0.75 else D)
        if abs(x) % 8 == 4 and t < 0.86:  # its veins, which hold it up
            line(image, mid + x, y0 + 2, mid + x * 0.72, y0 + thick, H)
    for k in range(9):
        rect(image, round(mid) - 2 + k // 5, top + 8 + k, 4 - k // 5, 1, M)
    return outline(image, INK)


def stalk(tall):
    """What holds one up, from the ground, or from whatever is under it."""
    tall = round(tall * 16)
    image = blank(32, tall)
    rng = np.random.default_rng(tall)
    sway, bend = rng.random() * 6, 5 if tall > 60 else 2
    at = lambda y: 16 + math.sin(y / 34 + sway) * bend * math.sin(math.pi * y / tall)  # noqa: E731
    for y in range(tall):
        half = 1.6 + 1.6 * y / tall
        for x in range(-round(half), round(half) + 1):
            put(image, at(y) + x, y, H if x < -half * 0.4 else L if x < 0.6 else M)
    for y in range(12, tall - 10, 15):
        side = 1 if (y // 15) % 2 else -1
        for k in range(8):
            line(image, at(y) + side * (2 + k), y - k * 0.7, at(y) + side * (2 + k), y - k * 0.7 + 2.4 * math.sin(math.pi * (k + 1) / 9), L if side < 0 else M)
    return outline(image, INK)


# --- What grows -----------------------------------------------------------

GROWN = (40, 48)
GROWS = ("fern", "bloom", "star", "reed")
STEPS = 4  # of opening, for whatever comes near


def grown(kind, i):
    """One plant, and how far open: from its foot in the middle, so that it can be leant."""
    w, h = GROWN
    image = blank(w, h)
    rng = np.random.default_rng({"fern": 3, "bloom": 5, "star": 7, "reed": 9}[kind])
    much, mid, foot = i / (STEPS - 1), w / 2, h - 1
    if kind == "fern":
        for k, lean in enumerate((-1.0, -0.55, -0.12, 0.3, 0.68, 1.05)):
            long_ = 30 - abs(lean) * 9 + rng.random() * 5
            x, y, way = mid, float(foot), lean * 0.42
            for step in range(int(long_)):
                t = step / long_
                way += lean * 0.03 + (1.0 - much) * (0.16 if t > 0.55 else 0) * (1 if lean > 0 else -1)
                x, y = x + math.sin(way), y - math.cos(way)
                put(image, x, y, L if k % 2 else M)
                if step % 3 == 0 and 0.12 < t:
                    for side in (-1, 1):
                        reach = (5.4 * (1 - t) + 1) * (0.35 + 0.65 * much)
                        line(image, x, y, x + side * reach * math.cos(way), y + side * reach * math.sin(way) + 1.4, H if side < 0 and k % 2 else L if k % 2 else M)
    elif kind == "reed":
        for k in range(7):
            lean, long_ = (k - 3) * 0.09 + (rng.random() - 0.5) * 0.1, 22 + rng.random() * 20
            for step in range(int(long_)):
                t = step / long_
                put(image, mid + (k - 3) * 1.5 + lean * step * (0.5 + t), foot - step, L if (k + step // 9) % 2 else M)
            x, y = mid + (k - 3) * 1.5 + lean * long_ * 1.5, foot - long_
            ellipse(image, x, y, 1.6 + much, 2.6 + much * 1.4, rgb("e8f4a0") if much > 0.6 else H)
    else:
        a, b, c = (rgb(v) for v in PETAL[kind])
        for k, (lean, long_) in enumerate(((0.05, 33), (-0.32, 24), (0.36, 20))):
            x = y = 0.0
            for step in range(long_):
                x, y = mid + lean * step * (0.4 + 0.6 * step / long_), foot - step
                put(image, x, y, M)
                put(image, x - 1, y, L)
            for step in (8, 14):
                side = 1 if (step + k) % 4 else -1
                for j in range(6):
                    put(image, mid + lean * step + side * (1 + j), foot - step - j * 0.6, H if side < 0 else L)
            size = (6.6, 5.0, 4.4)[k]
            if much < 0.3:  # shut, and hanging its head
                ellipse(image, x, y + 1, 2.6, 4, M)
                ellipse(image, x, y + 3, 1.6, 2, a)
                continue
            for j in range(7):
                turn = j / 7 * math.tau + 0.3
                reach = size * (0.35 + 0.65 * much)
                ellipse(image, x + math.cos(turn) * reach * 0.62, y + math.sin(turn) * reach * 0.62 * (0.5 + 0.5 * much), 2.5, 2.2, b if math.sin(turn) < 0 else a)
            ellipse(image, x, y, 2.0, 1.8, c)
    return outline(image, INK)


def vine(tall):
    """Let down from above. The end of it is what looks."""
    tall *= 16
    image = blank(24, tall)
    for y in range(tall - 8):
        x = 12 + math.sin(y / 13) * 2.2 * y / tall
        put(image, x, y, M)
        put(image, x - 1, y, L)
        if y % 7 == 3:
            side = 1 if (y // 7) % 2 else -1
            for k in range(5):
                put(image, x + side * (1 + k), y + k * 0.8, H if side < 0 else L)
                put(image, x + side * (1 + k), y + 1 + k * 0.8, M)
    x = 12 + 2.2 * math.sin((tall - 8) / 13)
    for k in range(20):  # curled, like something asleep
        turn = k / 20 * 5.0
        put(image, x + math.sin(turn) * (4 - k * 0.17), tall - 8 + 3 - math.cos(turn) * (4 - k * 0.17), H if k < 9 else P)
    return outline(image, INK)


GREAT = (96, 96)


def great_bloom(i):
    """A flower as big as a door, and which way it has its face: 0 is left, and 4 is right."""
    w, h = GREAT
    image = blank(w, h)
    a, b, c = (rgb(v) for v in PETAL["sun"])
    look = (i - 2) / 2
    cx, cy = w / 2 + look * 5, h / 2
    thin = 1 - 0.38 * abs(look)
    for ring, (far, colour, many) in enumerate(((38, a, 16), (31, b, 14))):
        for k in range(many):
            turn = (k + ring * 0.5) / many * math.tau
            x, y = cx + math.cos(turn) * far * 0.68 * thin, cy + math.sin(turn) * far * 0.68
            for step in range(-13, 14):
                t = step / 13
                ellipse(image, x + math.cos(turn) * step * thin, y + math.sin(turn) * step, 4.2 * (1 - t * t) + 0.8, 4.2 * (1 - t * t) + 0.8, colour if (k % 3) else (b if ring == 0 else rgb("fff0b8")))
    ex = cx + look * 7
    ellipse(image, ex, cy, 17 * thin, 17, rgb("35201c"))
    ellipse(image, ex, cy, 14.5 * thin, 14.5, c)
    rng = np.random.default_rng(4)
    for k in range(90):  # its seeds, all round, and there is a place in the middle with none
        turn, far = k * 2.39996, 5.2 + 8.6 * math.sqrt(k / 90)
        put(image, ex + math.cos(turn) * far * thin + look * 2, cy + math.sin(turn) * far, rgb(("8a5230", "a86a38", "c98a48")[int(rng.random() * 3)]))
    ellipse(image, ex + look * 3, cy, 4.4 * thin, 4.4, rgb("1c0f12"))
    return outline(image, INK)


def tendrils(i):
    """What comes up round the feet of whatever stands still here."""
    w, h = 40, 28
    image = blank(w, h)
    for k, at in enumerate((-13, -8, -3, 3, 9, 14)):
        tall = (5 + (k * 5) % 7) * (i + 1) * 0.62
        x, side = w / 2 + at, -1 if at > 0 else 1
        for step in range(int(tall)):
            t = step / max(tall, 1)
            put(image, x, h - 1 - step, L if k % 2 else H)
            put(image, x + 1, h - 1 - step, M)
            x += side * (0.15 + 0.75 * t)
        if i > 1:
            ellipse(image, x, h - 1 - tall, 1.6, 1.4, P)
        if i == 3 and k % 2:
            ellipse(image, x, h - 2 - tall, 2.2, 2, rgb("ffd0dc"))
            put(image, x, h - 2 - tall, rgb("fff3c4"))
    return outline(image, INK)


# --- Loose earth ----------------------------------------------------------


def earth(level, cells):
    """One bed of it: brown, warm to look at, and coming apart at every edge."""
    c0, c1, r0, r1 = min(c for c, _ in cells), max(c for c, _ in cells), min(r for _, r in cells), max(r for _, r in cells)
    pad = 1
    wide, tall = (c1 - c0 + 1 + pad * 2) * TILE, (r1 - r0 + 1 + pad * 2) * TILE
    rng = np.random.default_rng([level.number, c0, r0])
    there = np.zeros((tall // TILE, wide // TILE), dtype=bool)
    for c, r in cells:
        there[r - r0 + pad, c - c0 + pad] = True
    grow = there.copy()  # into the rock beside it, so that there is no line between
    rock = np.array([[0 <= c < level.width and 0 <= r < level.height and level.rows[r][c] in "#%|" for c in range(c0 - pad, c1 + pad + 1)] for r in range(r0 - pad, r1 + pad + 1)])
    for roll, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
        grow |= np.roll(there, roll, axis) & rock
    big = lambda a: np.repeat(np.repeat(a, TILE, 0), TILE, 1)  # noqa: E731
    mask, own = big(grow), big(there)
    outside = depth_in(~own, 16)
    along = smooth_noise(rng, wide, 5)[None, :] * 5 + smooth_noise(rng, tall, 4)[:, None] * 5
    mask &= own | (outside < along)
    if hangs(level, cells):  # nothing beside it to be square against
        ys, xs = np.mgrid[0:tall, 0:wide]
        across, up = np.abs(xs + 0.5 - wide / 2) / (wide / 2 - TILE), np.abs(ys + 0.5 - tall / 2) / (tall / 2 - TILE)
        lower = ys > tall / 2  # flat to stand on, and round under it
        mask &= np.where(lower, across**3 + up**3, across**9 + up**9) < 1.02 + smooth_noise(rng, wide, 4)[None, :] * 0.1
    inward = depth_in(np.pad(mask | big(rock), 8, mode="edge"), 40)[8:-8, 8:-8]
    mask &= inward > smooth_noise(rng, wide, 3)[None, :] * 2.6
    ys, xs = np.mgrid[0:tall, 0:wide]
    lumps = sum((smooth_noise(rng, wide * 2, s)[(xs + ys * k) % (wide * 2)] + smooth_noise(rng, tall * 3, s)[(ys * 2 + xs // k) % (tall * 3)]) * m for s, k, m in ((9, 1, 0.5), (5, 2, 0.35), (3, 3, 0.25)))
    tones = np.array([rgb(c) for c in ("2a1a18", "3d2720", "553629", "6e4934", "8a6143")])
    shade = lumps * 2.5 - 0.6 + np.clip(4 - inward, 0, 4) * 0.35 + (rng.random((tall, wide)) - 0.5) * 0.9
    image = blank(wide, tall)
    image[..., :3] = tones[np.clip(np.floor(shade), 0, 4).astype(int)]
    image[..., 3] = np.where(mask, 255, 0)
    for _ in range(len(cells) * 2):
        x, y, kind = int(rng.integers(0, wide)), int(rng.integers(0, tall)), rng.random()
        if kind < 0.35:  # a stone
            stone = blank(8, 6)
            ellipse(stone, 4, 3, 2.4 + rng.random(), 1.8 + rng.random() * 0.6, rgb("7d7468"))
            ellipse(stone, 3.4, 2.4, 1.2, 0.9, rgb("b3a994"))
            for j, i in np.argwhere(stone[..., 3] > 0):
                if y + j < tall and x + i < wide and mask[y + j, x + i]:
                    image[y + j, x + i] = stone[j, i]
        elif kind < 0.75:  # a thread of root, which it does not hold together by
            a, b, way = float(x), float(y), rng.random() * math.tau
            for _ in range(int(8 + rng.random() * 16)):
                way += (rng.random() - 0.5) * 0.9
                a, b = a + math.cos(way), b + math.sin(way)
                if 0 <= int(b) < tall and 0 <= int(a) < wide and mask[int(b), int(a)]:
                    image[int(b), int(a), :3] = rgb("a58a68" if kind < 0.6 else "6f8a4a")
        elif mask[y, x]:  # something that shines
            image[y, x, :3] = rgb("ffd98a")
    return image, ((c0 + c1 + 1) / 2, level.height - (r0 + r1 + 1) / 2)


def beds(level):
    return groups(level, ":")


def hangs(level, cells):
    """Whether there is nothing at all beside it that would hold it up."""
    near = {(c + i, r + j) for c, r in cells for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    return not any(0 <= r < level.height and 0 <= c < level.width and level.rows[r][c] in "#%|" for c, r in near)


def held(level, cells):
    """What does: roots of the trees up there, out of one wall, round it and into the other."""
    c0, c1, r0, r1 = min(c for c, _ in cells), max(c for c, _ in cells), min(r for _, r in cells), max(r for _, r in cells)
    solid = lambda c: not 0 <= c < level.width or level.rows[r0][c] in "#%|"  # noqa: E731
    left, right = c0, c1
    while not solid(left - 1):
        left -= 1
    while not solid(right + 1):
        right += 1
    rng = np.random.default_rng([level.number, c0, r0, 7])
    over, under = 5, 4
    wide, tall = (right - left + 3) * TILE, (r1 - r0 + 1 + over + under) * TILE
    image = blank(wide, tall)
    near, far = (c0 - left + 1) * TILE, (c1 - left + 2) * TILE
    top, foot = over * TILE, (over + r1 - r0 + 1) * TILE
    for k in range(9):
        side = k % 2
        a, b = (0.0, near + 4 + rng.random() * (far - near) * 0.6) if side == 0 else (float(wide - 1), far - 4 - rng.random() * (far - near) * 0.6)
        y0, y1 = rng.random() * TILE * 3, top + 4 + rng.random() * (foot - top) * 0.8
        thick = 1.0 + rng.random() * 1.7
        phase, tone = rng.random() * 6, ("3a2c28", "4c3a30", "5f4a3a")[k % 3]
        for step in range(161):
            t = step / 160
            x = a + (b - a) * t + math.sin(t * 9 + phase) * 1.6
            y = y0 + (y1 - y0) * (t**1.7) + math.sin(t * 7 + phase) * 2.4
            ellipse(image, x, y, thick * (1.25 - t * 0.6), thick * (1.25 - t * 0.6), rgb(tone))
        x, y = b, foot - 6.0  # and what has come out under it again
        for step in range(int(16 + rng.random() * 40)):
            x += (rng.random() - 0.5) * 1.3
            put(image, int(x), int(y + step), rgb(tone))
            if step < 22:
                put(image, int(x) + 1, int(y + step), rgb(tone))
    return outline(image, rgb("1c1518")), ((left + right + 1) / 2, level.height - (r0 - over + r1 + under + 1) / 2)


# --- The bell, and the two that live here ----------------------------------

SNAPPER = (36, 32)
CURL = (28, 24)
CREATURES = {"snapper": ["shut", "gape", "wide", "snap", "bloom"], "curl": ["ball", "peek", "walk-0", "walk-1", "lie"]}


def snapper(doing):
    """The head of one. It is only a flower that has not seen the sun for a long time."""
    w, h = SNAPPER
    image = blank(w, h)
    cx, cy = 13, h / 2
    wide = {"shut": 0.1, "gape": 0.5, "wide": 0.95, "snap": 0.0, "bloom": 1.25}[doing]
    red, pink = rgb("a8375c"), rgb("e87a94")
    for side in (-1, 1):
        for k in range(22):
            t = k / 21
            x, y = cx + math.cos(side * wide) * k * 0.95, cy + math.sin(side * wide) * k * 0.95
            thick = 7.0 * math.sin(math.pi * (0.16 + 0.8 * t)) ** 0.7
            for j in range(round(thick)):
                put(image, x - math.sin(side * wide) * side * -j * 0.0, y + side * j, pink if j == 0 and wide > 0.2 else red if j < 2 and wide > 0.2 else L if side < 0 and j > thick - 3 else M if side < 0 else D)
            if wide > 0.2 and doing != "bloom" and k % 4 == 3:  # teeth, or they were eyelashes
                line(image, x, y, x + 1, y - side * 4, P)
    if doing == "bloom":
        for j in range(9):
            turn = (j / 8 - 0.5) * 2.7
            for step in range(4, 17):
                ellipse(image, cx + math.cos(turn) * step, cy + math.sin(turn) * step, 1.8, 1.8, rgb("ffd0dc") if j % 2 else pink)
        ellipse(image, cx + 4, cy, 4.5, 4.5, rgb("ffe08a"))
        ellipse(image, cx + 5, cy - 1, 2, 2, rgb("fff6d0"))
    ellipse(image, cx, cy, 5.5, 5.5, M)
    ellipse(image, cx - 1, cy - 1, 3.5, 3.5, L)
    return outline(image, INK)


def bead():
    image = blank(10, 10)
    ellipse(image, 5, 5, 3.4, 3.4, M)
    ellipse(image, 4.4, 4.4, 1.8, 1.8, L)
    return outline(image, INK)


def curl(doing):
    """A hedgehog, in all the leaves that would stay on. It was only going to be until spring."""
    w, h = CURL
    image = blank(w, h)
    brown, tan, dark = rgb("7a5a3c"), rgb("c9a878"), rgb("3f2c26")
    rng = np.random.default_rng(6)
    if doing == "ball":
        cx, cy, rx, ry = 14, 12, 9, 9
    else:
        cx, cy, rx, ry = 12, 14 if doing != "lie" else 16, 9.5, 7.5 if doing != "lie" else 6
    ellipse(image, cx, cy, rx, ry, dark)
    for k in range(46):
        turn, far = rng.random() * math.tau, math.sqrt(rng.random())
        x, y = cx + math.cos(turn) * rx * far, cy + math.sin(turn) * ry * far
        if doing != "ball" and math.cos(turn) > 0.55 and math.sin(turn) > 0:
            continue
        a, b = math.cos(turn) * 3.2, math.sin(turn) * 3.2 - (0 if doing == "ball" else 1)
        line(image, x, y, x + a, y + b, (brown, tan, L, H)[k % 4])
    if doing != "ball":
        fy = cy + 3
        ellipse(image, 21, fy, 4.4, 3.2, tan)
        rect(image, 25, round(fy), 2, 2, INK)
        if doing == "lie":
            rect(image, 21, round(fy) - 1, 2, 1, INK)
        else:
            rect(image, 21, round(fy) - 2, 2, 2, INK)
            put(image, 21, round(fy) - 2, rgb("ffffff"))
        for x in ((7, 16) if doing in ("walk-0", "peek", "lie") else (9, 14)):
            rect(image, x, h - 3, 3, 3, tan)
    return outline(image, INK)


def spade():
    """What a child digs with: tin, and a red handle that has been painted twice."""
    image = blank(24, 24)
    red, tin, shine = rgb("d9432f"), rgb("8c93b8"), rgb("dfe8ff")
    for k in range(11):
        rect(image, 15 - k, 5 + k, 3, 2, red)
        put(image, 15 - k, 5 + k, rgb("ff9a7a"))
    line(image, 13, 3, 20, 8, red, 2)
    for k in range(9):
        half = 4 - max(0, k - 5)
        for x in range(-half, half + 1):
            put(image, 6 - k * 0.55 + x * 0.75 + 1, 15 + k * 0.8 + x * 0.6, shine if x < -1 else tin)
    return outline(image, INK)


def mole(i):
    """What is to be seen of a hare that is under: that it is lit, and has ears."""
    image = blank(28, 20)
    for far, colour in ((8.5, "c2571f"), (6.5, "f0923a"), (4.2, "ffd06a"), (2.0, "fff6d0")):
        ellipse(image, 17, 11, far * 1.05, far * 0.86, rgb(colour))
    for k in range(2):  # its ears, laid back along it
        for step in range(11):
            t = step / 10
            ellipse(image, 13 - step, 8 - k * 3 - math.sin(t * 2 + i) * 1.4, 1.7 * (1 - t) + 0.7, 1.4 * (1 - t) + 0.6, rgb("ffd06a" if k else "f0923a"))
    return outline(image, rgb("2a1a18"))


def pictures(levels):
    out = {"stalk-bead": bead(), "gift-burrow": spade()}
    for level in levels:
        for i, cells in enumerate(beds(level)):
            out[f"earth-{level.number}-{i}"] = earth(level, cells)[0]
            if hangs(level, cells):
                out[f"held-{level.number}-{i}"] = held(level, cells)[0]
        for x, y, w, foot in level.leaves:
            out[f"stalk-{round(y - foot, 2)}"] = stalk(y - foot)
        for _, y, foot in level.great_blooms:
            out[f"stalk-{round(y - foot, 2)}"] = stalk(y - foot)
        for _, _, tall in level.vines:
            out[f"vine-{int(tall)}"] = vine(int(tall))
    out.update({f"vine-{tall}": vine(tall) for tall in HANGS})
    sheets = {"mole": (strip([mole(i) for i in range(2)]), ["dig-0", "dig-1"]),
              "leaf": (strip([leaf(n) for n in ("shut", "stir", "half", "open")]), ["shut", "stir", "half", "open"]),
              "great-bloom": (strip([great_bloom(i) for i in range(5)]), [f"look-{i}" for i in range(5)]),
              "tendrils": (strip([tendrils(i) for i in range(4)]), [f"up-{i}" for i in range(4)]),
              "snapper": (strip([snapper(n) for n in CREATURES["snapper"]]), CREATURES["snapper"]),
              "curl": (strip([curl(n) for n in CREATURES["curl"]]), CREATURES["curl"])}
    for kind in GROWS:
        sheets[f"grown-{kind}"] = (strip([grown(kind, i) for i in range(STEPS)]), [f"open-{i}" for i in range(STEPS)])
    return out, sheets


# --- And where they are ----------------------------------------------------


def loose(level):
    """Every bed of it: a body that is not there for whoever is under, and a picture that stays."""
    out = []
    for i, cells in enumerate(beds(level)):
        image, (x, y) = earth(level, cells)
        boxes = [(a, level.height - b - h, w, h) for a, b, w, h in rectangles(cells)]
        half_w, half_h = image.shape[1] / 32 - 1, image.shape[0] / 32 - 1
        out.append(thing(f"earth-{i}", {"sindri.physics2d.collider": {"pieces": [box(a + w / 2 - x, b + h / 2 - y, w, h, SHEER_BIT) for a, b, w, h in boxes]}, **script("buried", "Loose", half_w=half_w, half_h=half_h, number=i, boxes=len(boxes))}, x, y))
        out.append(thing(f"earth-seen-{i}", {**sprite(f"earth-{level.number}-{i}.png", image.shape[1] * PX, image.shape[0] * PX, 2), **flecks("speck-puff", max=60, speed=2.4, lifetime=0.7, shape="box", shape_size=[half_w * 2, half_h * 2], gravity=[0, -9], drag=0.4, size=0.24, size_end=0.12, colors=LOAM)}, x, y))
        if hangs(level, cells):
            by, at = held(level, cells)
            out.append(thing(f"held-{i}", sprite(f"held-{level.number}-{i}.png", by.shape[1] * PX, by.shape[0] * PX, 1), *at))
        # Its corners, one to a box, for whoever swims in it to know.
        out += [thing(f"earth-{i}-{k}", {}, a, b, sx=w, sy=h) for k, (a, b, w, h) in enumerate(boxes)]
    return out


HANGS = (2, 3, 5)


def plant(id_, kind, x, y, size, phase):
    w, h = GROWN
    return thing(id_, {**sprite(f"grown-{kind}.png#open-0", w * PX, h * PX, 5 if phase < 0.35 else 1, oy=h * PX / 2 - 2 * PX, **SEASON), **clips("open-0", **{f"open-{k}": ([f"open-{k}"], 1) for k in range(STEPS)}), **script("buried", "Leans", phase=round(phase, 3), much=0.62 if kind in ("bloom", "star") else 0.42, opens=True)}, x, y, sx=size, sy=size)


def grows(level):
    """The wood: all that is in flower, let down, or looking."""
    out = []
    if level.region != "buried":
        return out
    out.append(thing("wood", {**light((1.0, 0.72, 0.34), 0, 34, 0, 6, 1.0), **script("buried", "Season")}))
    out.append(thing("falling-leaves", FALLS, 0, -400))
    w, h = 40, 28
    out.append(thing("tendrils", {**sprite("tendrils.png#up-0", w * PX, h * PX, 7, oy=h * PX / 2 - 2 * PX, tint=[1, 1, 1, 0], **SEASON), **clips("up-0", **{f"up-{k}": ([f"up-{k}"], 1) for k in range(4)}), **script("buried", "Tendrils"),
                                  **flecks("speck-puff", speed=2.6, lifetime=0.6, gravity=[0, -6], size=0.2, size_end=0.1, colors=[[0.6, 0.83, 0.42, 1], [0.2, 0.42, 0.26, 0]])}, 0, -400))
    for i, (x, y, foot) in enumerate(level.great_blooms):
        out.append(thing(f"great-stalk-{i}", sprite(f"stalk-{round(y - foot, 2)}.png", 4, y - foot, -7, tint=[0.42, 0.54, 0.48, 1], **SEASON), x, (y + foot) / 2))
        out.append(thing(f"great-bloom-{i}", {**sprite("great-bloom.png#look-2", 6, 6, -6, tint=[0.66, 0.70, 0.62, 1], **SEASON), **clips("look-2", **{f"look-{k}": ([f"look-{k}"], 1) for k in range(5)}), **script("buried", "GreatBloom", number=i, phase=(i * 0.37) % 1)}, x, y))
    rng = np.random.default_rng(6100 + level.number)
    taken = [(s["x"], s["y"], 1.5) for s in level.scenery] + [(x, y, 1.4) for x, y in level.braziers] + [(g["x"], g["y"], 1.8) for g in level.gifts] + [(*f["at"], 1.4) for f in level.small] + [(*k["at"], 0.9) for k in level.looks]
    if level.digger:  # nothing to hide behind, for either of them
        left, right = level.digger["ends"]
        taken.append(((left + right) / 2, level.digger["at"][1], (right - left) / 2 - 2))
    last = -9
    for r in range(1, level.height):
        for c in range(level.width):
            y = level.height - r
            floor = level.rows[r][c] == "#" and level.rows[r - 1][c] == " " and level.at(c - 1, r) == "#" and level.at(c + 1, r) == "#"
            roof = level.rows[r - 1][c] == "#" and level.rows[r][c] == " " and level.at(c - 1, r - 1) == "#" and level.at(c + 1, r - 1) == "#"
            chance, x = rng.random(), c + 0.2 + rng.random() * 0.6
            if floor and chance < 0.62 and not any(abs(x - a) < far and abs(y - b) < 2 for a, b, far in taken):
                kind = ("fern", "reed", "fern", "bloom", "star", "fern")[int(rng.random() * 6)]
                out.append(plant(f"grown-{len(out)}", kind, x, y, round(0.62 + rng.random() ** 2 * 0.75, 3), rng.random()))
            elif roof and chance < 0.3 and abs(c - last) > 1:
                room = next((k for k in range(12) if level.at(c, r + k) != " "), 12)
                fits = [t for t in HANGS if t < room - 2]
                last = c
                if fits:
                    hang(out, f"vine-{len(out)}", x, y, fits[int(rng.random() * len(fits))], rng.random())
    for x, y, tall in level.vines:
        hang(out, f"vine-{len(out)}", x, y, int(tall), 0.4)
    return out


def hang(out, id_, x, y, tall, phase):
    out.append(thing(id_, {**sprite(f"vine-{tall}.png", 1.5, tall, 5 if phase < 0.2 else -1, oy=0.2 - tall / 2, **SEASON), **script("buried", "Leans", phase=round(phase, 3), much=0.3, hangs=True)}, x, y))


def leaves(level):
    out = []
    w, h = LEAF
    for i, (x, y, wide, foot) in enumerate(level.leaves):
        mid = x + wide / 2
        out.append(thing(f"leaf-stalk-{i}", sprite(f"stalk-{round(y - foot, 2)}.png", 2, y - foot, 1, **SEASON), mid, (y + foot) / 2 - 0.35))
        out.append(thing(f"leaf-{i}", {"sindri.tags": {"tags": ["ledge"]}, "sindri.physics2d.collider": {"pieces": [box(0, 0, wide, LEDGE_THICK, LEDGE_BIT)]}, **one_way(), **script("buried", "Leaf", number=i, wide=wide)}, mid, y - LEDGE_THICK / 2 - 400))
        out.append(thing(f"leaf-seen-{i}", {**sprite("leaf.png#shut", w * PX * wide / 4.25, h * PX, 3, oy=(LEAF_TOP - h / 2) * PX, **SEASON), **clips("shut", **{k: ([k], 1) for k in ("shut", "stir", "half", "open")}),
                                            **flecks("speck-spark", glow=True, max=40, speed=2.2, lifetime=0.8, shape="box", shape_size=[wide, 0.3], gravity=[0, -1.5], size=0.18, colors=[[0.94, 1, 0.7, 1], [0.6, 0.9, 0.4, 1], [0.3, 0.6, 0.3, 0]])}, mid, y))
    return out


FALLS = flecks("speck-puff", rate=0, max=300, lifetime=7, lifetime_spread=0.4, speed=0.9, direction=262, spread=60, shape="box", shape_size=[34, 8], gravity=[0, -0.35], drag=0.5, size=0.26, size_end=0.2, layer=8, colors=[[1, 0.8, 0.35, 0], [1, 0.72, 0.3, 1], [0.86, 0.42, 0.2, 1], [0.6, 0.3, 0.2, 0]])


def the_bell(level):
    """The ringer's: hung from the greatest of the roots, with a rope down to where he could reach it."""
    out = []
    for x, y, foot in level.wood_bells:
        long = y - foot - 7.8
        out.append(thing("wood-bell", {**sprite("bell-great.png", 6, 6.5, -2, oy=-3.2), **light(WARM, 0.25, 8, -3), **script("buried", "WoodBell", rope=long), **flecks(glow=True, max=90, speed=4, lifetime=1.4, offset=[0, -5], shape_size=[2, 0.4], gravity=[0, -1])}, x, y))
        roof = next(k for k in range(int(y) + 1, level.height) if level.at(int(x), level.height - 1 - k) == "#")
        out.append(thing("wood-hanger", sprite("white.png", 0.25, roof - y + 0.4, -3, oy=(roof - y + 0.4) / 2, tint=[0.2, 0.17, 0.2, 1]), x, y - 0.2))
        out.append(thing("wood-rope", sprite("white.png", 0.14, long, -1, oy=-long / 2, tint=[0.62, 0.52, 0.44, 1]), 0, -5.2, parent="wood-bell"))
        out.append(thing("wood-knot", sprite("stalk-bead.png", 10 * PX, 10 * PX, 0, tint=[1, 0.72, 0.6, 1]), 0, -5.2 - long, parent="wood-bell"))
    return out


def small_one(i, f):
    """A snapper or a curl; nothing, for any other."""
    (x, y), kind, more = f["at"], f["kind"], f["more"]
    name = f"{kind}-{i}"
    leafy = flecks("speck-puff", max=60, speed=3.2, lifetime=0.7, gravity=[0, -6], size=0.24, size_end=0.1, colors=[[0.6, 0.83, 0.42, 1], [0.2, 0.42, 0.26, 0]])
    if kind == "snapper":
        w, h = SNAPPER
        out = [thing(f"{name}-bead-{k}", sprite("stalk-bead.png", 10 * PX, 10 * PX, 2), x, y) for k in range(7)]
        return [*out, thing(name, {**sprite("snapper.png#shut", w * PX, h * PX, 4, ox=(w / 2 - 13) * PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("shut", **{n: ([n], 1) for n in CREATURES[kind]}), **light(WARM, 0, 4.5), **leafy, **script("buried", "Snapper", number=i)}, x, y + 1.6)]
    if kind == "curl":
        w, h = CURL
        return [thing(name, {**sprite("curl.png#ball", w * PX, h * PX, 4, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("ball", ball=(["ball"], 1), peek=(["peek"], 1), walk=(["walk-0", "walk-1"], 0.14), lie=(["lie"], 1)), **light(WARM, 0, 3.6), **leafy, **script("buried", "Curl", range=more[0])}, x, y + 0.72)]
    return []
