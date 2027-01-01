"""What holds up the lake: `assets/scripts/giant.decay` is what it does.

It is drawn as what everybody took for the wall of the Long Drip: rock, moss
that hangs like hair, frost, and the lamps that have frozen into it. The two
pillars of the area are its shins, and the two that hang from the roof its arms."""

import math

import numpy as np

from levels import LEDGE_THICK
from pixels import blank, depth_in, ellipse, line, outline, put, rgb, smooth_noise, strip
from scenes import LEDGE_BIT, PX, WARM, box, clips, flecks, light, one_way, script, sprite, thing

ROCK = [rgb(c) for c in ("0d1730", "152346", "1f335f", "2d497c", "44689c")]
HAIR = [rgb(c) for c in ("0f2036", "183149", "24485f", "3a6b7c")]
FROST = [rgb(c) for c in ("4f86b8", "8fc4e4", "d8f2ff")]
INK = rgb("070c1c")
FACES = ["shut", "looks-0", "looks-1", "looks-2", "winces", "sleeps"]
# The pieces of the floor of the lake: where the top of each comes to lie, how
# wide it is and how thick, and whether that is on water. None is ground, only a
# ledge, so nothing that could be got to before is shut off by one; and the hand
# goes up and down between them.
SLABS = [(51.6, 64.0, 16.6, 4, False), (71.0, 55.0, 9.6, 3, False), (32.6, 52.0, 6.6, 3, False), (68.0, 92.5, 9.0, 3, False),
         (34.5, 91.5, 8.0, 3, False), (51.0, 41.0, 11.0, 3, False), (21.6, 14.4, 7.4, 2, True), (30.0, 14.4, 6.6, 2, True), (51.6, 14.4, 9.6, 2, True),
         (51.2, 97.6, 26.0, 4, False)]  # and the last of them, which it never quite put down: it is over its shoulders
HANDS = ["feels", "fist", "flat", "open"]


def stone(image, mask, seed, lit=1.0):
    """What is in `mask`, as cut rock: lit from over it, and cracked."""
    h, w = mask.shape
    rng = np.random.default_rng(seed)
    inside = depth_in(np.pad(mask, 24), 24)[24:-24, 24:-24]
    ys, xs = np.mgrid[0:h, 0:w]
    lumps = np.zeros((h, w))
    for size, much in ((31, 1.0), (13, 0.7), (6, 0.35)):
        across, down = smooth_noise(rng, w * 2, size), smooth_noise(rng, h * 2, size)
        lumps += (across[(xs + ys // 3) % (w * 2)] + down[(ys + xs // 2) % (h * 2)] - 1) * much
    slope = np.gradient(lumps, axis=0) * -9 + np.gradient(np.minimum(inside, 16).astype(float), axis=0) * 1.4
    tone = 1.3 + slope * lit + np.minimum(inside, 10) * 0.03 + (rng.random((h, w)) - 0.5) * 0.35
    crack = np.abs(lumps - np.round(lumps * 1.4) / 1.4) < 0.012
    tone[crack] -= 1.4
    tones = np.array(ROCK)
    pick = np.clip(np.floor(tone), 0, 4).astype(int)
    image[mask, :3] = tones[pick[mask]]
    image[mask, 3] = 255


def heap(w, h, blobs):
    ys, xs = np.mgrid[0:h, 0:w]
    mask = np.zeros((h, w), dtype=bool)
    for x, y, rx, ry in blobs:
        mask |= ((xs - x) / rx) ** 2 + ((ys - y) / ry) ** 2 <= 1
    return mask


def hair(image, mask, spots, rng):
    """Let down from where it holds on, a strand at a time."""
    h, w = mask.shape
    for x, y, long_ in spots:
        at, sway = float(x), rng.random() * 6
        tone = int(rng.integers(0, 3))
        for k in range(int(long_)):
            at += math.sin(k * 0.09 + sway) * 0.35
            for i in range(3 if k < long_ * 0.6 else 2 if k < long_ * 0.85 else 1):
                put(image, int(at) + i, int(y) + k, HAIR[min(tone + (i == 0), 3)])


def rime(image, mask, rng, much=0.5):
    """On top of whatever is out in the drip."""
    h, w = mask.shape
    for x in range(w):
        column = np.flatnonzero(mask[:, x] & ~np.roll(mask[:, x], 1))
        for y in column:
            if rng.random() < much:
                for k in range(int(1 + rng.random() * 4)):
                    put(image, x, y + k, FROST[2 if k == 0 else 1 if k < 3 else 0])


def body():
    """Hips, belly, chest and shoulders, and the arms going up into the roof: 40 tiles by 38."""
    w, h = 640, 608
    rng = np.random.default_rng(77)
    mid = w / 2
    sides = []
    for s in (-1, 1):
        sides += [(mid + s * 118, 190, 92, 74), (mid + s * 150, 250, 54, 92)]  # shoulders, and what hangs under them
        for k in range(12):  # an upper arm, up and in to where the pillar comes down
            u = k / 11
            sides.append((mid + s * (150 - 88 * u), 176 - 176 * u, 48 - 8 * u, 40))
    # The thighs, down and out to either knee: the left one is the higher.
    for k in range(16):
        u = k / 15
        sides.append((mid - 70 - 122 * u, 430 + 32 * u + math.sin(u * 3.1) * -24, 66 - 16 * u, 58 - 14 * u))
        sides.append((mid + 70 + 118 * u, 430 + 134 * u + math.sin(u * 3.1) * -30, 66 - 16 * u, 58 - 14 * u))
    mask = heap(w, h, [(mid, 250, 142, 148), (mid, 372, 116, 110), (mid, 440, 124, 66), *sides])
    image = blank(w, h)
    stone(image, mask, 5)
    # Ribs of it, either side of where its heart is.
    for s in (-1, 1):
        for k in range(5):
            for step in range(70):
                u = step / 70
                x, y = mid + s * (34 + 88 * math.sin(u * 1.5)), 158 + k * 30 + u * u * 46
                for j in range(3):
                    put(image, x, y + j, ROCK[0] if j else ROCK[3])
    ellipse(image, mid, 142, 46, 44, ROCK[0])
    ellipse(image, mid, 142, 38, 37, INK)
    for k in range(9):  # and how it holds that shut
        a = k / 9 * math.tau
        line(image, mid + math.cos(a) * 45, 142 + math.sin(a) * 43, mid + math.cos(a + 0.35) * 24, 142 + math.sin(a + 0.35) * 23, ROCK[1], 4)
    tops = np.argwhere(mask & ~np.roll(mask, 1, axis=0))
    picks = tops[rng.integers(0, len(tops), 420)]
    hair(image, mask, [(x, y + 2, 14 + rng.random() * 62) for y, x in picks if y > 20], rng)
    rime(image, mask, rng, 0.62)
    for s, x, y in ((-1, 128, 250), (1, 170, 330), (1, 120, 214), (-1, 88, 396), (-1, 176, 340), (1, 60, 470)):
        lamp(image, mid + s * x, y)
    return outline(image, INK)


def lamp(image, x, y):
    """One they sank, and that it did not like to brush off."""
    for i in range(-3, 4):
        for j in range(9):
            put(image, x + i, y + j, rgb("ffd27a") if abs(i) < 3 and 1 < j < 8 else rgb("2a2233"))
    put(image, x, y - 1, rgb("2a2233"))
    put(image, x, y + 4, rgb("fff6d0"))


def head(doing):
    """Bowed under all of that, and most of it hair. It has two eyes, and one of them is seen: 14 tiles by 13."""
    w, h = 224, 208
    rng = np.random.default_rng(9)
    mid = w / 2
    mask = heap(w, h, [(mid, 74, 88, 66), (mid, 118, 74, 62), (mid, 152, 50, 40), (mid - 70, 96, 24, 34), (mid + 70, 96, 24, 34)])
    image = blank(w, h)
    stone(image, mask, 12)
    for i in range(-62, 63):  # a brow
        y = 88 + (i / 62) ** 2 * 11
        for j in range(12):
            put(image, mid + i, y + j - 6, ROCK[4 if j < 2 else 3 if j < 5 else 1])
    ellipse(image, mid, 128, 15, 22, ROCK[2])
    ellipse(image, mid - 2, 122, 9, 18, ROCK[3])
    ellipse(image, mid, 146, 17, 8, ROCK[1])
    look = {"looks-0": -9, "looks-1": 0, "looks-2": 9}.get(doing)
    for s in (-1, 1):
        ex, ey = mid + s * 38, 110
        ellipse(image, ex, ey, 23, 13, INK)
        if look is None:
            wide = 2 if doing == "winces" else 1
            for i in range(-17, 18):
                bend = (i / 17) ** 2 * (6 if doing == "sleeps" else -5 if doing == "winces" else 3)
                for j in range(wide + 1):
                    put(image, ex + i, ey + 3 - bend + j, FROST[0] if j == 0 and doing != "shut" else ROCK[2])
            continue
        ellipse(image, ex, ey, 19, 10, rgb("aacbd8"))
        ellipse(image, ex, ey + 1, 17, 8, rgb("dcefee"))
        ellipse(image, ex + look, ey, 8, 8.6, rgb("5f8fb5"))
        ellipse(image, ex + look, ey, 4.4, 5.4, INK)
        put(image, ex + look - 2, ey - 3, rgb("ffffff"))
        put(image, ex + look - 1, ey - 3, rgb("ffffff"))
    mouth = {"winces": 9, "sleeps": 1}.get(doing, 3)
    ellipse(image, mid, 170, 25, mouth, INK)
    if doing == "winces":
        for k in range(6):
            for j in range(5):
                put(image, mid - 18 + k * 7, 163 + j, ROCK[4])
                put(image, mid - 17 + k * 7, 163 + j, ROCK[3])
    over = [(mid + (rng.random() - 0.5) * 168, 14 + rng.random() * 40, 50 + rng.random() * 90) for _ in range(110)]
    # Over one side of its face, and well over it.
    over += [(mid + 10 + rng.random() * 66, 36 + rng.random() * 30, 74 + rng.random() * 70) for _ in range(46)]
    hair(image, mask, [s for s in over if s[0] > mid + 8 or s[0] < mid - 66 or s[1] + s[2] < 98], rng)
    for k in range(15):  # what has frozen to its chin
        x, long_ = mid - 46 + k * 6.6, 12 + rng.random() * 26
        for j in range(int(long_)):
            for i in range(max(1, int(4 * (1 - j / long_)))):
                put(image, x + i, 176 - abs(k - 7) * 3.4 + j, FROST[2 if i == 0 else 1 if i < 2 else 0])
    rime(image, mask, rng, 0.7)
    return outline(image, INK)


def hand(doing):
    """8 tiles by 6: from above it is only knuckles; and then it is open."""
    w, h = 128, 96
    image = blank(w, h)
    if doing in ("fist", "feels"):
        spread = 0 if doing == "fist" else 1
        blobs = [(64, 34, 42, 30), (64, 8, 25, 26)]
        for k in range(4):
            blobs += [(28 + k * 24, 58 + spread * (8 - abs(k - 1.5) * 4), 13, 24 + spread * 6)]
        mask = heap(w, h, blobs)
        stone(image, mask, 21)
        for k in range(3):
            for j in range(34):
                put(image, 40 + k * 24, 50 + j, INK)
                put(image, 41 + k * 24, 50 + j, ROCK[0])
    elif doing == "flat":
        blobs = [(56, 58, 38, 32), (18, 60, 28, 20), (30, 26, 12, 24)]
        for k in range(4):
            blobs += [(98 + (6 if k in (1, 2) else 0), 32 + k * 16, 26, 8.6)]
        mask = heap(w, h, blobs)
        stone(image, mask, 22)
    else:
        blobs = [(64, 70, 44, 22), (64, 90, 30, 10)]
        for k in range(4):
            blobs += [(16 + k * 32, 50 - (10 if k in (1, 2) else 2), 11, 28)]
        blobs += [(108, 72, 20, 11)]
        mask = heap(w, h, blobs)
        stone(image, mask, 23)
        ellipse(image, 64, 72, 19, 10, ROCK[0])
        ellipse(image, 64, 72, 15, 7.6, rgb("b2532f"))
        ellipse(image, 63, 71, 9, 4.4, rgb("ffb45e"))
    rng = np.random.default_rng(4)
    hair(image, mask, [(20 + rng.random() * 88, 4 + rng.random() * 30, 8 + rng.random() * 20) for _ in range(16)] if doing != "open" else [], rng)
    rime(image, mask, rng, 0.5)
    return outline(image, INK)


def palm():
    """Held out flat, to be stood on. Its top is at the top: 8 tiles by 4."""
    w, h = 128, 64
    image = blank(w, h)
    mask = heap(w, h, [(64, 26, 52, 25), (64, 46, 26, 20), (14, 15, 14, 13), (114, 15, 14, 13)])
    mask[:4] = False
    mask[4:14, 8:120] = True
    stone(image, mask, 31)
    for k in range(3):
        for j in range(12):
            put(image, 34 + k * 30 + j * 0.3, 14 + j, ROCK[0])
    rime(image, mask, np.random.default_rng(3), 0.8)
    return outline(image, INK)


def shin():
    """Ten tiles of a leg, that go on into the next ten: long bone and sinew, with
    the warmth in it showing, and what is left of the rock dark at either side."""
    w, h = 112, 160
    ys, xs = np.mgrid[0:h, 0:w]
    turn = 2 * math.pi * ys / h
    bend = 3 * np.sin(turn) + 1.5 * np.sin(2 * turn + 1)
    u = (xs - w / 2 - bend) / (40 + 2 * np.sin(turn + 2))
    image = blank(w, h)
    image[..., :3], image[..., 3] = INK, 255
    round_ = np.sqrt(np.clip(1 - u ** 2, 0, 1))
    strand = np.sin(u * 15 + 0.8 * np.sin(turn + u * 3)) + 0.5 * np.sin(u * 31 + np.sin(2 * turn))
    grain = np.random.default_rng(41).random((h, w)) * 0.5
    tone = np.clip(np.floor(0.2 + round_ * 2.5 + strand * 0.7 - u * 0.8 + grain), 0, 4).astype(int)
    leg = np.abs(u) < 1
    image[leg, :3] = np.array(ROCK)[tone[leg]]
    # What was let out runs in the hollows of it, brightest in the middle.
    glow = [rgb(c) for c in ("6b2a2a", "c9562a", "ff9a45", "ffe08a")]
    for at, much in ((-0.42, 0.7), (0.02, 1.0), (0.4, 0.6)):
        off = np.abs(u - at - 0.07 * np.sin(2 * turn + at * 9) - 0.03 * np.sin(5 * turn)) * 40
        wide = (1.6 + 1.4 * np.sin(turn * 2 + at * 20)) * much + 0.6
        for k, over in enumerate((3.0, 1.6, 0.6, -0.6)):
            image[leg & (off < wide + over), :3] = glow[k]
    return image


def knee():
    """Ice, over a joint that has not been bent since: 8 tiles by 3."""
    w, h = 128, 48
    image = blank(w, h)
    rng = np.random.default_rng(8)
    for x in range(w):
        u = (x - 63.5) / 63
        high = (1 - u * u) * 17 + 5 * math.sin(x * 0.31) + rng.random() * 3
        for j in range(int(max(high, 0)) + int(rng.random() * 9) + 6):
            y = 8 + 6 * u * u * 2 + j
            put(image, x, y, FROST[2 if j < 2 else 1 if j < 6 + (x % 5) else 0], 255 if j < 12 else 205)
    return outline(image, rgb("23456f"))


def heart():
    image = blank(48, 48)
    ellipse(image, 24, 24, 20, 20, rgb("5b2430"))
    for r, c in ((17, "a63f36"), (13, "e8743c"), (9, "ffb45e"), (4.5, "fff3c4")):
        ellipse(image, 24 - (17 - r) * 0.1, 24 - (17 - r) * 0.12, r, r * 0.96, rgb(c))
    for k in range(7):
        a = k / 7 * math.tau + 0.3
        line(image, 24 + math.cos(a) * 11, 24 + math.sin(a) * 11, 24 + math.cos(a + 0.5) * 20, 24 + math.sin(a + 0.5) * 20, rgb("5b2430"), 2)
    return outline(image, INK)


def shard():
    image = blank(24, 40)
    for y in range(40):
        wide = 9 * (1 - y / 40) ** 0.7 + math.sin(y * 0.6)
        for x in range(24):
            if abs(x - 11.5 - math.sin(y * 0.2)) < wide:
                put(image, x, y, FROST[2 if x < 9 else 1 if x < 14 else 0])
    return outline(image, rgb("23456f"))


def slab(w, h, seed):
    """What was the floor of the lake: ice over it, and in the ice whatever had stopped there."""
    rng = np.random.default_rng(seed)
    image = blank(w, h)
    under = smooth_noise(rng, w, 23) * 0.6 + smooth_noise(rng, w, 7) * 0.4
    ice = 13 + (smooth_noise(rng, w, 17) * 7).astype(int)
    ys, xs = np.mgrid[0:h, 0:w]
    ends = np.minimum(xs, w - 1 - xs)
    deep = (h - 3) * (0.42 + 0.58 * under) * np.clip(ends / (h * 0.55) + 0.32, 0, 1)
    mask = ys < np.maximum(deep, 9)
    stone(image, mask, seed + 1)
    cold = mask & (ys < ice)
    for k, (upto, c) in enumerate(((3, FROST[2]), (6, FROST[1]), (99, rgb("3f77a8")))):
        image[cold & (ys < upto) & (ys >= (0, 3, 6)[k]), :3] = c
    for _ in range(w // 26):  # cracks
        x = int(rng.integers(6, w - 6))
        for y in range(3, 14):
            x += int(rng.integers(-1, 2))
            put(image, min(max(x, 1), w - 2), y, FROST[1])
    for _ in range(w // 70):  # and a fish
        x, y = int(rng.integers(14, w - 14)), 10
        ellipse(image, x, y, 5, 2.2, rgb("c9b27a"))
        for j in range(-2, 3):
            put(image, x + 6 + abs(j) // 2, y + j, rgb("a88b52"))
        put(image, x - 3, y - 1, INK)
    for _ in range(w // 9):  # weed, that hung on
        x, long_ = int(rng.integers(8, w - 8)), int(rng.integers(5, 15))
        for j in range(long_):
            put(image, x + round(math.sin(j * 0.5)), int(max(deep[0, x], 9)) + j - 3, HAIR[1 + (j < 4)])
    return outline(image, INK)


def ray():
    """What comes down through the lake, once there is nobody in the way of it: 12 tiles by 52."""
    w, h = 192, 832
    ys, xs = np.mgrid[0:h, 0:w]
    down = ys / h
    wide = 22 + 62 * down
    off = np.abs(xs - (w * 0.62 - 44 * down)) / wide
    much = np.clip(1 - off, 0, 1) ** 0.8 * (1 - down) ** 0.7 * (0.8 + 0.2 * np.sin(xs * 0.21 + down * 4))
    image = blank(w, h)
    image[..., :3] = rgb("8fd2f4")[:3]
    # In steps, as everything here is.
    image[..., 3] = (np.floor(much * 7 + ((xs + ys) % 2) * 0.5) / 7 * 120).clip(0, 120)
    return image


def pictures():
    return ({"giant": body(), "giant-knee": knee(), "giant-heart": heart(), "giant-shin": shin(), "giant-palm": palm(), "giant-ice": shard(), "giant-ray": ray(), **{f"giant-slab-{i}": slab(int(w * 16), int(h * 16), 60 + i) for i, (_, _, w, h, _) in enumerate(SLABS)}},
            {"giant-head": (strip([head(n) for n in FACES]), FACES), "giant-hand": (strip([hand(n) for n in HANDS]), HANDS)})


def the_giant(level, name):
    if not level.giant:
        return []
    still = lambda names: {n: ([n], 1) for n in names}  # noqa: E731
    ice = dict(colors=[[0.85, 0.96, 1, 1], [0.5, 0.75, 0.95, 0.9], [0.3, 0.5, 0.8, 0]])
    rides = {"sindri.physics2d.collider": {"pieces": [box(0, 0, 7, LEDGE_THICK, LEDGE_BIT)]}, **one_way(),
             "sindri.physics2d.rigid_body": {"kind": "kinematic_velocity", "pose": {"position": [0, 0], "rotation": 0}, "linear_velocity": [0, 0], "angular_velocity": 0, "gravity_scale": 0, "linear_damping": 0, "angular_damping": 0, "lock_rotation": True, "continuous_collision": False}}
    out = [thing("giant", {**sprite("giant.png", 40, 38, -9, tint=[0.24, 0.3, 0.46, 0.5]), **script("giant", "GiantBody")}, 51, 87.5),
           thing("giant-heart", {**sprite("giant-heart.png", 3, 3, -8, unlit=True, tint=[1, 1, 1, 0]), **light(WARM, 0, 13, 0.5)}, 51, 98.6),
           thing("giant-head", {**sprite("giant-head.png#shut", 14, 13, -7, tint=[0.24, 0.3, 0.46, 0.5]), **clips("shut", **still(FACES))}, 51, 89),
           thing("giant-dust", flecks("speck-puff", max=220, direction=-90, spread=30, speed=3, lifetime=2.4, shape="box", shape_size=[40, 1], gravity=[0, -9], drag=0.4, size=0.4, size_end=0.15, layer=6, colors=[[0.75, 0.85, 1, 0.9], [0.4, 0.55, 0.8, 0]]), 52, 103),
           thing("giant-drip", flecks("speck-shard", max=60, direction=-90, spread=20, speed=7, lifetime=0.9, shape_size=[0.4, 0.2], gravity=[0, -16], drag=0, size=0.3, size_end=0.2, layer=7, **ice), 52, 103), *name]
    for i, (x, y) in enumerate(((39.5, 76.9), (62.8, 69.9))):
        out.append(thing(f"giant-knee-{i}", {**sprite("giant-knee.png", 8.4, 3, 3, oy=-0.6, tint=[1, 1, 1, 0]), **light(WARM, 0, 8, 0.6),
                                             **flecks("speck-spark", max=120, direction=90, spread=50, speed=3.2, speed_spread=0.6, lifetime=1.3, shape="box", shape_size=[6, 0.2], offset=[0, -0.2], gravity=[0, 1.5], drag=0.6, size=0.4, size_end=0.12, layer=7,
                                                      colors=[[1, 0.9, 0.55, 1], [1, 0.55, 0.2, 0.9], [0.7, 0.2, 0.1, 0]])}, x, y))
        out.append(thing(f"giant-ember-{i}", {**sprite("giant-heart.png", 2.6, 2.6, 4, unlit=True, tint=[1, 1, 1, 0]), **light(WARM, 0, 7)}, x, y - 2.3))
        # The leg in the pillar, seen once the rock that grew over it is off.
        middle, wide = ((39.5, 7), (63, 6))[i]
        out.append(thing(f"giant-crust-{i}", flecks("speck-shard", max=260, direction=90, spread=200, speed=6, speed_spread=0.7, lifetime=1.9, shape="box", shape_size=[wide + 0.6, 9], gravity=[0, -26], drag=0.2, size=1.15, size_end=0.6, layer=7,
                                                    colors=[[0.62, 0.78, 0.98, 1], [0.3, 0.42, 0.66, 1], [0.14, 0.2, 0.36, 0]]), middle, y))
        for k in range(6):
            top = (77, 70)[i] - 0.3 - k * 10
            out.append(thing(f"giant-shin-{i}-{k}", sprite("giant-shin.png", wide, 10, 3, unlit=True, tint=[1, 1, 1, 0]), middle, top - 5))
        out.append(thing(f"giant-shards-{i}", flecks("speck-shard", max=90, direction=90, spread=120, speed=8, lifetime=0.9, shape="box", shape_size=[6, 0.4], gravity=[0, -18], drag=0.5, size=0.42, size_end=0.14, layer=7, **ice), x, y))
    # What goes up from each of them once it is warm: the two knees, and a hand.
    for which, x, y in (("0", 39.5, 77), ("1", 62.8, 70), ("hand", 51, 110)):
        out.append(thing(f"giant-lit-{which}", flecks("speck-spark", max=90, direction=90, spread=40, speed=2.6, speed_spread=0.7, glow=True, lifetime=2.2, shape="box", shape_size=[6, 0.4], gravity=[0, 1.2], drag=0.4, size=0.36, size_end=0.1, layer=7,
                                                      colors=[[1, 0.92, 0.6, 1], [1, 0.62, 0.24, 0.9], [0.8, 0.25, 0.1, 0]]), x, y))
    for i in range(2):
        out.append(thing(f"giant-hand-{i}", {**sprite("giant-hand.png#fist", 8, 6, 6, oy=1.2, tint=[1, 1, 1, 0]), **clips("fist", **still(HANDS)), **light(WARM, 0, 7), **script("giant", "GiantHand", side=i),
                                             **flecks("speck-shard", max=90, direction=90, spread=150, speed=9, lifetime=0.8, shape="box", shape_size=[6, 0.6], offset=[0, -1.2], gravity=[0, -18], drag=0.5, size=0.4, size_end=0.12, **ice)}, 51, 110, sx=1 if i == 0 else -1))
        out.append(thing(f"giant-palm-{i}", {**sprite("giant-palm.png", 8, 4, 2, oy=-1.55, tint=[1, 1, 1, 0]), "sindri.tags": {"tags": ["ledge"]}, **rides, **script("giant", "GiantPalm", side=i)}, 51, -400))
    for i, (x, y, wide) in enumerate(((46.5, 90, 1), (55.5, 92, 0.8), (72, 93, 0.9))):
        out.append(thing(f"giant-ray-{i}", {**sprite("giant-ray.png", 12 * wide, 52 * wide, -6, unlit=True, tint=[1, 1, 1, 0]), **light((0.62, 0.86, 1.0), 0, 30, 14)}, x, y))
    out.append(thing("giant-motes", flecks("speck-spark", max=80, direction=-90, spread=60, speed=0.7, lifetime=7, shape="box", shape_size=[34, 26], gravity=[0, -0.1], drag=0.1, size=0.16, size_end=0.1, layer=5, colors=[[0.8, 0.95, 1, 0], [0.85, 0.97, 1, 0.8], [0.7, 0.9, 1, 0]]), 54, 86))
    for i, (x, y, wide, thick, wet) in enumerate(SLABS):
        still_ = {**rides, "sindri.physics2d.collider": {"pieces": [box(0, 0, wide, LEDGE_THICK, LEDGE_BIT)]}}
        out.append(thing(f"giant-slab-{i}", {**sprite(f"giant-slab-{i}.png", wide, thick, 1 if i < 9 else -5, oy=LEDGE_THICK / 2 - thick / 2, tint=[1, 1, 1, 0]), "sindri.tags": {"tags": ["ledge"]}, **still_,
                                             **script("giant", "GiantSlab", rest_y=round(y - LEDGE_THICK / 2, 4), after=round(0.6 + i * 0.42, 2), floats=wet, borne=i == 9),
                                             **flecks("speck-shard", max=90, direction=90, spread=160, speed=8, lifetime=0.9, shape="box", shape_size=[wide, 0.6], gravity=[0, -18], drag=0.5, size=0.42, size_end=0.14, **ice)}, x, -400 - i * 8))
    return out + [thing(f"giant-ice-{i}", {**sprite("giant-ice.png", 1.5, 2.5, 5, tint=[1, 1, 1, 0]), **script("giant", "GiantIce"),
                                           **flecks("speck-shard", max=40, speed=6, lifetime=0.6, gravity=[0, -14], size=0.35, size_end=0.1, **ice)}, 51, 104) for i in range(4)]
