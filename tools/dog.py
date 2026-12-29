"""Draws the miller's dog: how it was left, half warm, and as it is.

It is drawn from where its parts are, as the hare is, facing right with its
feet on the bottom row but one.
"""

import math

import numpy as np

from pixels import blank, ellipse, line, outline, put, rect, rgb

WIDE, TALL = 64, 48
LINE = {"cold": rgb("22376e"), "half": rgb("2c2a4e"), "warm": rgb("33202f")}
# Lit, plain, in shade, on the far side; then the muzzle and chest.
FUR = {
    "cold": [rgb(c) for c in ("f1fbff", "bfe2f2", "86b9dc", "5a86ba")] + [rgb("ffffff")],
    "half": [rgb(c) for c in ("eadfd8", "b8a6a8", "86799a", "5b5a8a")] + [rgb("fbf4ee")],
    "warm": [rgb(c) for c in ("d99f5f", "b0713f", "7f4a33", "583430")] + [rgb("f6e4c6")],
}
STAGES = ("cold", "half", "warm")


def shaggy(image, cx, cy, rx, ry, tones, seed=0, shag=0.10):
    """A round of rough fur, lit from above, its edge in tufts."""
    light, plain, shade = tones
    for y in range(math.floor(cy - ry * 1.3), math.ceil(cy + ry * 1.35) + 1):
        for x in range(math.floor(cx - rx * 1.25), math.ceil(cx + rx * 1.25) + 1):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            a = math.atan2(v, u)
            tuft = math.sin(a * 13 + seed) * 0.6 + math.sin(a * 23 + seed * 2.3) * 0.4
            edge = 1 + shag * tuft * (1.5 if v > 0 else 0.7)
            r = math.hypot(u, v)
            if r > edge:
                continue
            # Locks that hang: the tone wanders along lines that fall to the left.
            lock = math.sin((x + y * 0.55) * 0.95 + seed) * 0.22 + math.sin((x * 0.4 - y) * 0.7 + seed) * 0.12
            t = v * 0.75 - u * 0.12 + lock
            put(image, x, y, light if t < -0.36 else plain if t < 0.36 else shade)


def limb(image, x0, y0, x1, y1, tone, foot, wide=5):
    line(image, x0, y0, x1, y1 - 2, tone, wide)
    rect(image, round(x1) - 3, round(y1) - 2, 7, 3, foot)


def dog(stage, body=(27, 25), chest=(39, 23.5), head=(50, 14), turn=0, legs=None, tail=((12, 20), (5, 11)), ear=(-3, 9), jaw=0, eye="open", squash=1.0, flat=False):
    image = blank(WIDE, TALL)
    light, plain, shade, far, pale = FUR[stage]
    tones = (light, plain, shade)
    ground = TALL - 2
    legs = legs or ((17, 17), (23, 24), (38, 38), (44, 45))
    hips = ground - 14 if not flat else ground - 6
    # The far side's legs, and what of the tail is behind.
    if not flat:
        for hip, foot in (legs[1], legs[3]):
            foot, up = foot if isinstance(foot, tuple) else (foot, 0)
            limb(image, hip, hips - 2, foot, ground - up, far, far)
    (x0, y0), (x1, y1) = tail
    for i in range(13):
        t = i / 12
        bend = math.sin(t * math.pi) * 3
        x, y = x0 + (x1 - x0) * t - bend, y0 + (y1 - y0) * t
        r = 3.4 * (1 - abs(t - 0.6) * 0.8)
        shaggy(image, x, y, r, r, tones if i < 9 else (pale, light, plain), i, 0.2)
    shaggy(image, *body, 16, 9.6 * squash, tones, 1)
    shaggy(image, *chest, 10.5, 10.5 * squash, tones, 4)
    shaggy(image, chest[0] + 4, chest[1] + 3, 6, 7 * squash, (pale, pale, light), 2, 0.16)
    if flat:
        for x in (chest[0] + 3, chest[0] + 9):
            rect(image, round(x), ground - 4, 11, 4, plain)
            rect(image, round(x) + 8, ground - 4, 4, 4, pale)
        rect(image, round(body[0]) - 16, ground - 4, 10, 4, shade)
    else:
        for hip, foot in (legs[0], legs[2]):
            foot, up = foot if isinstance(foot, tuple) else (foot, 0)
            shaggy(image, hip, hips - 1, 5, 6.5, (plain, plain, shade), 3)
            limb(image, hip, hips, foot, ground - up, plain, pale)
    hx, hy = head
    # The collar, with the bell on it.
    nx, ny = (chest[0] + hx) / 2, (chest[1] + hy) / 2
    line(image, nx - 4, ny - 4, nx + 5, ny + 5, rgb("a8343c") if stage != "cold" else rgb("5d5f9c"), 3)
    rect(image, round(nx + 4), round(ny + 6), 4, 4, rgb("f0cd84") if stage != "cold" else rgb("9fd0ea"))
    put(image, round(nx + 5), round(ny + 9), rgb("4a3228"))
    line(image, hx - 5, hy - 2, hx - 7 + ear[0] * 0.4, hy - 2 + ear[1] * 0.8, far, 4)
    shaggy(image, hx, hy, 8, 7.2, tones, 6, 0.07)
    # Muzzle, nose and jaw, turned up or down.
    mx, my = hx + 8.5, hy + 2.5 + turn
    if jaw:
        shaggy(image, mx - 1.5, my + 3 + jaw * 0.5, 4.2, 2, (light, plain, shade), 1, 0.05)
        rect(image, round(mx) - 4, round(my) + 1, 6, 1 + jaw, rgb("7c2434") if stage != "cold" else rgb("2f4f8f"))
        for k in (0, 4):
            put(image, round(mx) - 2 + k, round(my) + 2, (255, 255, 255))
    shaggy(image, mx, my, 5.4, 3.4, (pale, pale, light), 5, 0.05)
    rect(image, round(mx) + 3, round(my) - 3, 3, 3, LINE[stage])
    shaggy(image, hx + 2, hy - 3.6, 5, 2.4, (light, light, plain), 8, 0.2)  # it can hardly see out
    if eye == "open":
        rect(image, round(hx) + 3, round(hy) - 2, 2, 3, rgb("2a1a26") if stage != "cold" else rgb("e9ffff"))
        put(image, round(hx) + 4, round(hy) - 2, (255, 255, 255))
    elif eye == "hard":
        rect(image, round(hx) + 2, round(hy) - 1, 4, 2, rgb("ffce5c") if stage != "cold" else rgb("e9ffff"))
        line(image, hx + 1, hy - 3, hx + 6, hy - 1, LINE[stage], 1)
    elif eye == "shut":
        rect(image, round(hx) + 2, round(hy), 4, 1, LINE[stage])
    else:  # seeing stars
        for k in range(3):
            put(image, round(hx) + 2 + k, round(hy) - 2 + k, LINE[stage])
            put(image, round(hx) + 4 - k, round(hy) - 2 + k, LINE[stage])
    line(image, hx - 3, hy - 4, hx - 3 + ear[0], hy - 4 + ear[1], shade, 4)
    line(image, hx - 3, hy - 4, hx - 3 + ear[0] * 0.8, hy - 4 + ear[1] * 0.8, plain, 2)
    if stage != "warm":  # what has frozen to it, hanging down
        rng = np.random.default_rng(3)
        for x in range(12, 48, 3 if stage == "cold" else 7):
            under = np.flatnonzero(image[:, x, 3])
            if len(under) == 0 or under[-1] > ground - 3:
                continue
            for k in range(int(3 + rng.random() * 5)):
                put(image, x, under[-1] + k, (255, 255, 255) if k < 3 else FUR["cold"][1])
        for x in range(14, 50, 2 if stage == "cold" else 5):  # and what lies on it
            over = np.flatnonzero(image[:, x, 3])
            if len(over):
                rect(image, x, over[0] - 1, 2, 2, (255, 255, 255))
    return outline(image, LINE[stage])


def poses(stage):
    d = lambda **more: dog(stage, **more)  # noqa: E731
    lying = dict(body=(26, 36), chest=(37, 35.5), flat=True, squash=0.86, legs=())
    out = {
        "lie-0": d(**lying, head=(48, 36), eye="shut", tail=((12, 38), (4, 43))),
        "lie-1": d(**{**lying, "body": (26, 35.4), "squash": 0.92}, head=(48, 36), eye="shut", tail=((12, 38), (4, 43))),
        "wake-0": d(**lying, head=(49, 26), eye="hard", ear=(-2, -6), tail=((12, 38), (4, 43))),
        "stand-0": d(eye="hard"),
        "stand-1": d(body=(27, 25.6), chest=(39, 24.2), head=(50, 15), eye="hard", tail=((12, 20), (4, 13))),
    }
    low = dict(body=(25, 27), chest=(36, 31), eye="hard", ear=(-7, 1), jaw=1, tail=((10, 22), (3, 20)))
    out["crouch-0"] = d(**low, head=(49, 30), legs=((15, 11), (20, 17), (38, 44), (42, 50)))
    out["crouch-1"] = d(**low, head=(48, 31), legs=((15, 16), (20, 12), (38, 44), (42, 50)))
    coiled = dict(body=(22, 31), chest=(32, 26), eye="hard", ear=(-5, 5), tail=((8, 30), (2, 26)))
    out["coil-0"] = d(**coiled, head=(41, 14), turn=-2, legs=((13, 13), (18, 19), (32, 33), (36, 38)))
    out["coil-1"] = d(**{**coiled, "body": (21, 32)}, head=(40, 15), turn=-2, legs=((13, 13), (18, 19), (32, 33), (36, 38)))
    running = [(((16, (6, 5)), (22, (14, 7)), (38, (52, 6)), (43, (57, 8))), 0, 1.0), (((16, 15), (22, 21), (38, 45), (43, 49)), 1.5, 1.04),
               (((16, (25, 2)), (22, (31, 3)), (38, (33, 2)), (43, (38, 4))), -1, 1.1), (((16, (20, 1)), (22, (26, 4)), (38, (40, 5)), (43, (46, 7))), -2, 1.0)]
    for i, (legs, dip, squash) in enumerate(running):
        out[f"run-{i}"] = d(body=(26, 25 + dip), chest=(38, 24 + dip), head=(50, 19 + dip * 1.4), legs=legs, squash=squash, eye="hard", ear=(-8, 1 - dip), jaw=2, tail=((11, 20 + dip), (1, 17 - dip)))
    out["leap-0"] = d(body=(25, 24), chest=(37, 20), head=(48, 11), legs=((15, (6, 4)), (20, (10, 2)), (38, (50, 14)), (42, (55, 17))), eye="hard", ear=(-8, 3), jaw=2, tail=((11, 24), (2, 28)))
    out["dazed-0"] = d(**{**lying, "squash": 0.95}, head=(47, 31), eye="stars", ear=(-4, 8), tail=((12, 38), (5, 43)))
    out["dazed-1"] = d(**{**lying, "squash": 0.92}, head=(49, 32.5), eye="stars", ear=(-2, 9), jaw=1, tail=((12, 38), (5, 43)))
    out["rear-0"] = d(head=(49, 10), turn=-3, eye="shut", ear=(-6, 5))
    out["bark-0"] = d(body=(26, 25), chest=(38, 24), head=(50, 16), jaw=4, eye="hard", ear=(-7, 2), tail=((12, 20), (4, 15)))
    sitting = dict(body=(22, 33), chest=(31, 25), legs=((15, 21), (15, 21), (34, 35), (38, 39)), squash=1.02)
    out["sit-0"] = d(**sitting, head=(41, 12), jaw=1, tail=((7, 38), (2, 31)))
    out["sit-1"] = d(**sitting, head=(41, 12.5), jaw=2, tail=((7, 39), (1, 40)))
    out["sleep-0"] = d(**lying, head=(47, 37.5), eye="shut", ear=(-2, 6), tail=((12, 39), (6, 44)))
    out["sleep-1"] = d(**{**lying, "body": (26, 35.2), "squash": 0.94}, head=(47, 37.5), eye="shut", ear=(-2, 6), tail=((12, 39), (6, 44)))
    out["look-0"] = d(**lying, head=(48, 27), ear=(-3, 7), tail=((12, 38), (4, 34)))
    out["look-1"] = d(**lying, head=(48, 27.6), jaw=1, ear=(-3, 7), tail=((12, 38), (3, 42)))
    return out


def link():
    """Two links of what it is tied with, one seen from its edge."""
    dark, plain, lit = rgb("23284a"), rgb("8a93b8"), rgb("dfe8fb")
    image = blank(12, 7)
    rect(image, 1, 1, 6, 5, plain)
    rect(image, 1, 1, 6, 1, lit)
    image[2:5, 3:6] = 0
    rect(image, 5, 3, 6, 1, lit)
    return outline(image, dark)


def post():
    """What it is tied to, as far up as it breaks."""
    image = blank(16, 18)
    rect(image, 3, 4, 10, 14, rgb("6b4a4c"))
    rect(image, 3, 4, 3, 14, rgb("946860"))
    rect(image, 10, 4, 3, 14, rgb("452f40"))
    for x, up in ((3, 2), (5, 4), (7, 1), (9, 3), (11, 2)):
        rect(image, x, 4 - up, 2, up, rgb("d9b98c"))
    rect(image, 2, 9, 12, 3, rgb("7d86ab"))  # the ring's band
    rect(image, 2, 9, 12, 1, rgb("dfe8fb"))
    return outline(image, rgb("1b1a33"))


def post_top():
    image = blank(16, 26)
    rect(image, 3, 5, 10, 19, rgb("6b4a4c"))
    rect(image, 3, 5, 3, 19, rgb("946860"))
    rect(image, 10, 5, 3, 19, rgb("452f40"))
    for x, down in ((3, 1), (6, 2), (9, 1)):
        rect(image, x, 23, 2, down, rgb("d9b98c"))
    rect(image, 2, 2, 12, 4, rgb("dce9fb"))
    rect(image, 2, 5, 12, 1, rgb("9db6df"))
    for y in (12, 13, 17, 18):  # gnawed, on the one side, for a long time
        rect(image, 11, y, 2, 1, rgb("d9b98c"))
    return outline(image, rgb("1b1a33"))


def eyes():
    image = blank(16, 9)
    for x in (2, 9):
        rect(image, x, 3, 5, 3, rgb("7fd8ff"))
        rect(image, x + 1, 3, 3, 3, rgb("f4ffff"))
        line(image, x, 2, x + 4, 3 if x == 2 else 2, rgb("7fd8ff"), 1)
    return image


def bowl():
    """What it was fed from, with the snow in it."""
    image = blank(22, 11)
    rect(image, 3, 4, 16, 6, rgb("6f7aa3"))
    rect(image, 2, 7, 18, 3, rgb("59628c"))
    rect(image, 3, 4, 16, 1, rgb("aab6d8"))
    ellipse(image, 11, 4, 7, 2.6, rgb("eef6ff"))
    return outline(image, rgb("1b1a33"))


def clawed():
    """Where it stood up against something, more than once."""
    image = blank(30, 30)
    for i, (x, y, long_) in enumerate(((3, 2, 17), (8, 0, 21), (13, 1, 20), (18, 4, 15), (9, 14, 14), (14, 13, 16), (20, 15, 12))):
        line(image, x, y, x + 5 + i % 2, y + long_, rgb("0e0f24"), 2)
        line(image, x + 1, y, x + 6 + i % 2, y + long_, rgb("7f8bb4"), 1)
    return image


KINDS = list(poses("warm"))
NAMES = [f"{stage}-{kind}" for stage in STAGES for kind in KINDS]


def sheet():
    return np.concatenate([np.concatenate(list(poses(stage).values()), axis=1) for stage in STAGES])


def timber():
    """The upper yard. The same worn paint on the rising skid and its stop."""
    ink, iron, rim, ice, snow, red, flag, wood, grain = map(rgb, (
        "171932", "41456a", "8397b6", "b9e6f9", "f4ffff", "8b2948", "f06167", "815566", "bc8875"))
    rail = blank(128, 16)
    rect(rail, 0, 7, 128, 7, ink)
    rect(rail, 0, 8, 128, 3, wood)
    rect(rail, 0, 9, 128, 1, grain)
    rect(rail, 0, 6, 128, 2, rim)
    for x in (16, 80):
        rect(rail, x, 5, 6, 10, ink)
        rect(rail, x + 1, 5, 4, 7, iron)
        rect(rail, x + 2, 7, 2, 2, ice)
    skid = blank(80, 16)
    for x in (10, 69):
        for r, c in ((6, ink), (5, rim), (4, iron), (2, grain)):
            ellipse(skid, x, 9, r, r, c)
    rect(skid, 1, 1, 78, 7, ink)
    rect(skid, 2, 2, 76, 4, wood)
    rect(skid, 1, 1, 78, 1, ice)
    for x in range(4, 74, 8):
        line(skid, x, 5, x + 3, 2, flag, 2)
        put(skid, x + 4, 3, snow)
    stop = blank(32, 64)
    line(stop, 7, 29, 27, 60, ink, 8)
    line(stop, 7, 29, 27, 60, grain, 4)
    rect(stop, 1, 6, 12, 58, ink)
    rect(stop, 3, 6, 8, 54, red)
    for y in range(10, 54, 12):
        line(stop, 4, y + 5, 9, y, snow, 3)
        line(stop, 4, y + 9, 9, y + 4, flag, 2)
    rect(stop, 0, 4, 15, 4, rim)
    rect(stop, 0, 3, 15, 3, snow)
    rect(stop, 0, 55, 16, 7, iron)
    rect(stop, 5, 56, 3, 3, ice)
    stone = blank(32, 32)
    for r, c in ((16, ink), (15, snow), (14, ice), (12, iron), (11, rim), (9, iron)):
        ellipse(stone, 16, 16, r, r, c)
    for i in range(10):
        a = i * math.pi / 5
        line(stone, 16 + 5 * math.cos(a), 16 + 5 * math.sin(a),
             16 + 12 * math.cos(a + .35), 16 + 12 * math.sin(a + .35), ink, 2)
        line(stone, 16 + 10 * math.cos(a), 16 + 10 * math.sin(a),
             16 + 14 * math.cos(a + .22), 16 + 14 * math.sin(a + .22), snow, 2)
    for r, c in ((7, ink), (6, red), (5, flag), (4, ink), (2, ice)):
        ellipse(stone, 16, 16, r, r, c)
    return {"yard-rail": rail, "yard-skid": skid, "yard-stop": stop, "millstone": stone}
