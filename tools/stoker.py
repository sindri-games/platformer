"""Draws the stoker: a furnace on two short legs, with a shovel, and a scarf
that somebody once thought it ought to have.

It faces right. It is drawn as iron is made, in plates with rivets, and lit as
a barrel is: down the middle of its front, darker round both sides. Cold, half
alight and alight; its feet are on the bottom row but one.
"""

import math

import numpy as np

from pixels import blank, ellipse, line, outline, put, ramp, rect, rgb

WIDE, TALL = 128, 96
STAGES = ("cold", "half", "warm")
LINE = {"cold": rgb("0c1128"), "half": rgb("1d1830"), "warm": rgb("22131f")}
IRON = {
    "cold": ramp("141a34", "1f2948", "2f3d62", "455a84", "6b87b0", "9fbfdd"),
    "half": ramp("241f36", "35304a", "4b4660", "666078", "8a8294", "b9acae"),
    "warm": ramp("26161f", "3c232a", "583436", "7a4a40", "a56b4e", "d99a63"),
}
FIRE = {  # what is behind the door: its rim, and inwards
    "cold": [rgb(c) for c in ("0b0f26", "0e1432", "121a40", "18234f")],
    "half": [rgb(c) for c in ("1a0a12", "45141c", "8c2a22", "d9582a")],
    "warm": [rgb(c) for c in ("7c1f1c", "d9482a", "ff9a3c", "ffe08a")],
}
EYE = {"cold": rgb("dff6ff"), "half": rgb("ffb25c"), "warm": rgb("ffe9a8")}
SCARF = {"cold": ("54395e", "76527a"), "half": ("7a2f42", "a34552"), "warm": ("a8343c", "d9584a")}
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47


def barrel(image, stage, cx, foot, wide, tall, lean=0.0, squash=1.0):
    """The body: plates bent round, a domed top, and a row of rivets at each seam."""
    tones = IRON[stage]
    tall = tall * squash
    ground = TALL - 2
    for k in range(math.ceil(tall)):
        up = k / tall
        round_off = math.sqrt(max(0.0, 1 - ((up - 0.72) / 0.28) ** 2)) if up > 0.72 else 1 - 0.10 * (1 - up / 0.72) ** 2
        half = wide * round_off * (1 + (1 - squash) * 0.5)
        middle = cx + lean * up
        y = ground - foot - k
        for x in range(math.floor(middle - half), math.ceil(middle + half)):
            u = (x + 0.5 - middle) / max(half, 1)
            tone = 3.5 - 2.9 * abs(u + 0.22) ** 1.7 - (1 - up) * 0.8 + up * 0.5
            seam = min(abs(k - tall * s) for s in (0.06, 0.40, 0.76))
            if seam < 1.6:
                tone += 0.9
            elif seam < 2.6:
                tone -= 1.0
            if seam < 1.0 and (x - math.floor(middle)) % 6 == 0:
                tone += 1.6
            put(image, x, y, tones[int(np.clip(round(tone + BAYER[y % 4, x % 4] * 1.1), 0, 5))])
    return lambda out, up: (cx + lean * up + out * wide, ground - foot - up * tall)


def limb(image, stage, points, wide):
    tones = IRON[stage]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        line(image, x0, y0, x1, y1, tones[1], wide)
        line(image, x0 - 1, y0 - 1, x1 - 1, y1 - 1, tones[3], max(1, wide - 4))


def leg(image, stage, hip, foot, up, far):
    tones = IRON[stage]
    ground = TALL - 2
    knee = ((hip[0] + foot) / 2 + 3, (hip[1] + ground - up) / 2)
    limb(image, stage, [hip, knee, (foot, ground - up - 4)], 7)
    rect(image, round(foot) - 6, ground - up - 5, 14, 5, tones[1 if far else 2])
    rect(image, round(foot) - 6, ground - up - 5, 14, 1, tones[2 if far else 4])


def door(image, stage, at, wide, flicker):
    """Shut, it has three slits in it. Open, there is all the dark there is."""
    tones, fire = IRON[stage], FIRE[stage]
    x, y = at
    ellipse(image, x, y, 12.5, 11.5, tones[0])
    ellipse(image, x, y, 11.5, 10.5, tones[4])
    ellipse(image, x, y + 0.6, 10.5, 9.5, tones[1])
    if wide > 0:
        for k, colour in enumerate(fire):
            r = 9.6 - k * 2.3
            sway = math.sin(flicker * 2.1 + k * 1.3) * k * 0.5 if stage != "cold" else 0
            if k and stage == "cold":
                r = 8.6 - k * 2.4
            ellipse(image, x + sway, y + 0.6 + k * 1.1, max(r, 1), max(r * 0.92, 1), colour)
        # The door itself, swung out on its hinge.
        out = 11 * wide
        for i in range(math.ceil(out)):
            h = 9.4 * math.sqrt(max(0.0, 1 - ((i - out * 0.5) / (out * 0.62)) ** 2))
            for j in range(-math.floor(h), math.ceil(h)):
                put(image, x + 11 + i, y + j, tones[4 if i < 2 else 3 if abs(j) > h - 2 else 2])
        rect(image, round(x + 9 + out), round(y) - 2, 2, 5, tones[5])
        return
    for j in range(-8, 9):
        half = math.sqrt(max(0.0, 81 - j * j)) * 0.98
        for i in range(-math.floor(half), math.ceil(half)):
            put(image, x + i, y + 0.6 + j, tones[int(np.clip(round(3.2 - abs(i + 2) * 0.17 - j * 0.07 + BAYER[(j + 8) % 4, (i + 12) % 4]), 0, 5))])
    for j, half in ((-4, 5), (0, 7), (4, 5)):
        rect(image, round(x) - half, round(y) + j, half * 2, 2, fire[2 if stage != "cold" else 0])
        if stage != "cold":
            rect(image, round(x) - half + 2, round(y) + j, half * 2 - 4, 1, fire[3])
    rect(image, round(x) + 8, round(y) - 1, 4, 3, tones[5])


def shovel(image, stage, hand, tip, load=False):
    tones = IRON[stage]
    dx, dy = tip[0] - hand[0], tip[1] - hand[1]
    n = max(math.hypot(dx, dy), 1)
    dx, dy = dx / n, dy / n
    line(image, hand[0] - dx * 9, hand[1] - dy * 9, tip[0] - dx * 8, tip[1] - dy * 8, rgb("4a3228") if stage != "cold" else rgb("46558a"), 3)
    line(image, hand[0] - dx * 9 - dy * 3, hand[1] - dy * 9 + dx * 3, hand[0] - dx * 9 + dy * 3, hand[1] - dy * 9 - dx * 3, rgb("6d4a38") if stage != "cold" else rgb("6379ad"), 3)
    for i in range(14):
        half = 5.5 if i < 10 else 5.5 - (i - 9) * 1.2
        for j in range(-math.floor(half), math.floor(half) + 1):
            x, y = tip[0] - dx * (9 - i) - dy * j, tip[1] - dy * (9 - i) + dx * j
            put(image, x, y, tones[4 if abs(j) > half - 1.5 else 3])
            put(image, x + 0.5, y + 0.5, tones[4 if abs(j) > half - 1.5 else 3])
    if load:
        ellipse(image, tip[0] - 1, tip[1] - 5, 6.5, 5.5, rgb("171a30"))
        ellipse(image, tip[0] - 2, tip[1] - 6, 3.5, 2.5, rgb("343a5e"))
        put(image, tip[0] + 1, tip[1] - 4, rgb("d9582a"))
        put(image, tip[0] + 2, tip[1] - 4, rgb("ff9a3c"))


def stoker(stage, lean=0.0, squash=1.0, feet=((-9, 0), (9, 0)), hand=(20, 30), tip=(38, 12), open_=0.0, load=False, tick=0, pipe=0.0, eyes="open", at=56, sit=0, bare=False):
    image = blank(WIDE, TALL)
    tones = IRON[stage]
    ground = TALL - 2
    hips = ground - 15 + sit
    # What is behind: the far leg, and the pipe it breathes by.
    leg(image, stage, (at + 8, hips), at + feet[1][0], feet[1][1], True)
    top = 13 + 50 * squash - sit
    px, py = at - 8 + lean * 0.95, ground - top + 4
    for i in range(20):
        x = px + pipe * (i / 19) ** 1.5 * 6 - max(0, i - 12) * 0.5
        y = py - i * 0.95
        for k in range(-5, 6):
            put(image, x + k, y, tones[int(np.clip(3.4 - abs(k + 1.5) * 0.62, 0, 5))])
        if i in (7, 8, 17, 18):
            rect(image, round(x) - 6, round(y), 13, 1, tones[4 if i % 2 else 3])
    tx, ty = px + pipe * 6 - 4, py - 19
    rect(image, round(tx) - 7, round(ty) - 2, 15, 3, tones[3])
    rect(image, round(tx) - 5, round(ty) - 2, 11, 1, tones[0])
    rect(image, round(tx) - 9, round(ty) - 8, 19, 2, tones[4])  # its cap, a little way over
    rect(image, round(tx) - 6, round(ty) - 10, 13, 2, tones[3])
    for k in (-5, 5):
        rect(image, round(tx) + k, round(ty) - 6, 1, 4, tones[2])
    place = barrel(image, stage, at, 13 - sit, 23, 52, lean, squash)
    leg(image, stage, (at - 9 + lean * 0.05, hips), at + feet[0][0], feet[0][1], False)
    # The scarf, about as far up as a neck would be, and one end of it.
    dull, bright = (rgb(c) for c in SCARF[stage])
    for x in range(-22, 23):
        u = x / 22.5
        a, b = place(u * 0.86, 0.79)
        sag = 3.5 * math.sqrt(1 - u * u)
        for k in range(5):
            put(image, a, b + sag + k, bright if (k in (1, 2)) and (x + k) % 6 else dull)
    a, b = place(-0.62, 0.77)
    for k in range(15):
        swing = math.sin(k * 0.3 + tick * 1.6) * 1.4
        rect(image, round(a - 3 + swing), round(b + 4 + k), 6, 1, dull if k % 5 == 4 else bright)
    # A peephole, with the glass still in it.
    x, y = place(0.40, 0.675)
    ellipse(image, x, y, 5.4, 5.0, tones[0])
    ellipse(image, x, y, 4.4, 4.0, tones[4])
    if eyes == "shut":
        ellipse(image, x, y, 3.2, 2.9, tones[1])
        rect(image, round(x) - 3, round(y), 6, 1, tones[0])
    else:
        ellipse(image, x, y, 3.2, 2.9, EYE[stage])
        if eyes == "hard":  # its lid, half down
            rect(image, round(x) - 4, round(y) - 4, 8, 3, tones[2])
            rect(image, round(x) - 4, round(y) - 1, 8, 1, tones[0])
        elif eyes == "wild":
            put(image, x + math.cos(tick * 1.9) * 2, y + math.sin(tick * 1.9) * 2, LINE[stage])
    door(image, stage, place(0.40, 0.36), open_, tick)
    # Its arm, and what it has always had in its hand.
    grip, end = (at + hand[0], ground - hand[1]), (at + tip[0], ground - tip[1])
    if not bare:
        shovel(image, stage, grip, end, load)
    shoulder = place(-0.55, 0.58)
    elbow = ((shoulder[0] + grip[0]) / 2 - 3, max(shoulder[1], grip[1]) + 3 if hand[1] < 50 else (shoulder[1] + grip[1]) / 2 + 5)
    limb(image, stage, [shoulder, elbow, grip], 7)
    ellipse(image, *shoulder, 5.5, 5.5, tones[2])
    ellipse(image, shoulder[0] - 1, shoulder[1] - 1, 3, 3, tones[4])
    ellipse(image, *grip, 4.2, 4.2, tones[1])
    ellipse(image, grip[0] - 1, grip[1] - 1, 2.4, 2.4, tones[3])
    if stage != "warm":
        frozen(image, 1 if stage == "cold" else 3)
    return outline(image, LINE[stage])


def frozen(image, every):
    """Snow on the tops of it, and icicles from the undersides."""
    rng = np.random.default_rng(7)
    solid = image[..., 3] > 0
    for x in range(2, WIDE - 2):
        tops = np.flatnonzero(solid[1:, x] & ~solid[:-1, x]) + 1
        under = np.flatnonzero(solid[:-1, x] & ~solid[1:, x])
        if len(tops) and every == 1 and tops[0] < 70:
            rect(image, x, tops[0] - 1, 1, 2 + x % 3 // 2, (255, 255, 255))
        if x % (4 * every) == 0:
            for y in under:
                if 24 < y < TALL - 12 and rng.random() < 0.8:
                    for k in range(int(2 + rng.random() * 6)):
                        put(image, x, y + k, (255, 255, 255) if k < 2 else (170, 212, 240))


def poses():
    """Every pose there is, by name, each as it is at one moment of it."""
    out = {}
    for i, (hand, tip, load) in enumerate((((18, 30), (36, 6), False), ((14, 26), (32, 5), True), ((16, 36), (34, 30), True), ((20, 34), (24, 33), False))):
        out[f"shovel-{i}"] = dict(hand=hand, tip=tip, load=load and i == 9, lean=(3, 5, 1, 0)[i], tick=i, eyes="open", open_=1.0 if i in (2, 3) else 0.4)
    for i in range(2):
        out[f"stand-{i}"] = dict(squash=1 - i * 0.02, tick=i, hand=(20, 30 - i), tip=(30, 58 - i), eyes="hard")
    for i in range(4):
        step = (((-13, 0), (11, 0)), ((-4, 5), (6, 0)), ((9, 0), (-7, 0)), ((2, 0), (-1, 5)))[i]
        out[f"walk-{i}"] = dict(feet=step, squash=(0.97, 1.02, 0.97, 1.02)[i], lean=2 + i % 2 * 2, tick=i, hand=(20, 30 + i % 2 * 2), tip=(30, 58 + i % 2 * 3), eyes="hard")
    out["scoop-0"] = dict(lean=8, squash=0.95, hand=(20, 24), tip=(40, 5), load=True, eyes="hard")
    out["scoop-1"] = dict(lean=-6, squash=0.98, hand=(4, 34), tip=(-22, 22), load=True, eyes="hard", tick=1, pipe=-0.4)
    out["throw-0"] = dict(lean=9, squash=1.02, hand=(26, 48), tip=(46, 64), eyes="hard", tick=2, pipe=0.7)
    out["throw-1"] = dict(lean=5, hand=(24, 40), tip=(46, 42), eyes="hard", tick=3)
    out["raise-0"] = dict(lean=-7, squash=1.04, hand=(6, 66), tip=(-10, 86), eyes="hard", pipe=-0.5)
    out["raise-1"] = dict(lean=-9, squash=1.05, hand=(4, 68), tip=(-14, 86), eyes="hard", pipe=-0.7, tick=1)
    for i in range(2):
        out[f"stuck-{i}"] = dict(lean=11 - i, squash=0.92, hand=(26, 20), tip=(46, 4), eyes="shut" if i else "wild", tick=i, pipe=0.9, sit=2)
        out[f"open-{i}"] = dict(lean=-5 - i * 2, squash=1.03, hand=(-14, 28), tip=(-22, 6), open_=0.5 + i * 0.5, eyes="hard", tick=i, pipe=-0.5)
        out[f"draw-{i}"] = dict(lean=2 + i * 2, squash=0.98 + i * 0.04, hand=(-14, 28), tip=(-22, 6), open_=1.0, eyes="wild", tick=i * 2 + 1, pipe=0.3)
        out[f"bend-{i}"] = dict(lean=4 + i, squash=0.88 + i * 0.03, hand=(18, 22), tip=(30, 5), eyes="shut", tick=i, pipe=0.5, sit=3)
        out[f"cough-{i}"] = dict(lean=-3, squash=1.06 - i * 0.04, hand=(18, 30), tip=(36, 10), eyes="wild", tick=i, pipe=-0.3)
        out[f"home-{i}"] = dict(squash=0.98 + i * 0.015, hand=(-15, 26), tip=(-22, 5), open_=1.0, eyes="open", tick=i * 2, sit=2)
        out[f"plough-{i}"] = dict(lean=13 + i, squash=0.93 + i * 0.02, hand=(28, 16), tip=(50, 3 + i), eyes="hard", tick=i, pipe=-0.9, feet=((-15, 2 * i), (8, 2 - 2 * i)))
        out[f"sit-{i}"] = dict(squash=0.86 + i * 0.015, hand=(18, 17), tip=(18, 17), bare=True, open_=1.0, eyes="shut", tick=i * 2, sit=9, feet=((4, 0), (20, 0)))
    return out


POSES = poses()
NAMES = [f"{stage}-{pose}" for stage in STAGES for pose in POSES]


def sheet():
    return np.concatenate([np.concatenate([stoker(stage, **how) for how in POSES.values()], axis=1) for stage in STAGES], axis=0)


def dead_coal():
    """Two of them: as it is thrown, and as it goes back."""
    frames = []
    for dark, plain, light, heart in (("0e1024", "20243e", "3d4468", "b9442a"), ("7c1f1c", "d9482a", "ff9a3c", "fff0b0")):
        image = blank(20, 20)
        for k, (x, y, r) in enumerate(((10, 10, 6.4), (7, 11, 4.6), (13, 9, 4.6))):
            ellipse(image, x, y, r, r * 0.94, rgb(plain if k else dark))
        ellipse(image, 8.5, 7.5, 3.4, 2.4, rgb(light))
        line(image, 7, 12, 10, 10, rgb(heart), 1)
        line(image, 10, 10, 13, 12, rgb(heart), 1)
        put(image, 10, 10, rgb("ffce5c"))
        frames.append(outline(image, rgb("070818") if dark == "0e1024" else rgb("4a1220")))
    return np.concatenate(frames, axis=1)


def grating():
    """What the works breathe through: four tiles of it, let into the floor."""
    image = blank(64, 10)
    tones = IRON["half"]
    rect(image, 0, 0, 64, 10, tones[0])
    rect(image, 0, 0, 64, 2, tones[4])
    rect(image, 0, 8, 64, 2, tones[2])
    for x in range(1, 64, 6):
        rect(image, x, 2, 3, 6, tones[3])
        rect(image, x + 2, 2, 1, 6, tones[1])
    return image


def coal_pile():
    """What it threw that nobody lit: as it lies, and with a light in it."""
    frames = []
    rng = np.random.default_rng(11)
    lumps = sorted(((float(rng.uniform(4, 56)), float(rng.uniform(0, 1)), float(rng.uniform(3.4, 6.2))) for _ in range(46)), key=lambda l: l[1])
    for k in range(3):
        image = blank(60, 32)
        for n, (x, up, r) in enumerate(lumps):
            tall = 21 * (1 - ((x - 30) / 30) ** 2)
            y = 31 - r - up * tall * 0.9
            hot = k and (n * 7 + k * 3) % 5 < 3
            dark, plain, light = ("7c1f1c", "d9482a", "ff9a3c") if hot else ("0e1024", "20243e", "3d4468")
            ellipse(image, x, y, r, r * 0.86, rgb(dark))
            ellipse(image, x - 0.6, y - 0.7, r - 1.2, r * 0.86 - 1.2, rgb(plain))
            ellipse(image, x - 1.4, y - 1.8, r * 0.38, r * 0.26, rgb(light))
            if hot and n % 3 == 0:
                ellipse(image, x, y, 1.4, 1.2, rgb("ffe08a"))
        frames.append(outline(image, rgb("4a1220") if k else rgb("070818")))
    return np.concatenate(frames, axis=1)


def belt():
    """Four tiles of floor that goes: plates on a chain, and the wheels under them."""
    tones, frames = IRON["half"], []
    for k in range(4):
        image = blank(64, 10)
        rect(image, 0, 0, 64, 10, tones[0])
        rect(image, 0, 0, 64, 4, tones[3])
        rect(image, 0, 0, 64, 1, tones[5])
        for x in range(-16, 80, 16):
            at = x + k * 4
            for i, tone in ((0, 0), (1, 5), (2, 4)):
                rect(image, max(at + i, 0), 0, 1 if 0 <= at + i < 64 else 0, 4, tones[tone])
            for i in range(3):  # which way it is going
                if 0 <= at + 7 + i < 64:
                    put(image, at + 7 + i, 2, tones[1])
        for x in range(8, 64, 16):
            ellipse(image, x, 7, 3, 2.6, tones[2])
            put(image, x + (0, 1, 0, -1)[k], 7 + (-1, 0, 1, 0)[k], tones[5])
        frames.append(image)
    return np.concatenate(frames, axis=1)


def lever():
    image = blank(14, 48)
    tones = IRON["half"]
    line(image, 7, 46, 7, 8, tones[1], 4)
    line(image, 6, 46, 6, 8, tones[4], 1)
    ellipse(image, 7, 6, 5, 5, rgb("7a2f42"))
    ellipse(image, 6, 5, 3, 3, rgb("c2505a"))
    rect(image, 5, 3, 2, 1, rgb("f0a0a0"))
    return outline(image, LINE["half"])


def lever_foot():
    image = blank(28, 12)
    tones = IRON["half"]
    for x in range(28):
        tall = 10 * math.sqrt(max(0.0, 1 - ((x - 13.5) / 14) ** 2))
        rect(image, x, 12 - round(tall), 1, round(tall), tones[2 if x < 16 else 1])
        put(image, x, 12 - round(tall), tones[4])
    rect(image, 12, 3, 4, 6, tones[0])
    return outline(image, LINE["half"])


def shovel_hung():
    """On a nail, for the first time."""
    image = blank(14, 56)
    rect(image, 6, 0, 2, 3, IRON["warm"][5])
    shovel(image, "warm", (7, 13), (7, 50))
    return outline(image, LINE["warm"])


def tip():
    """A ladle on its two pins, full of what was in it when it all stopped."""
    image = blank(48, 36)
    tones = IRON["half"]
    for y in range(8, 34):
        u = (y - 8) / 26
        half = 20 - u * 5 - max(0.0, u - 0.8) * 22
        for x in range(math.floor(24 - half), math.ceil(24 + half)):
            v = (x + 0.5 - 24) / half
            put(image, x, y, tones[int(np.clip(round(3.6 - abs(v + 0.3) * 2.6 - u * 0.8 + BAYER[y % 4, x % 4]), 0, 5))])
    rect(image, 2, 6, 44, 4, tones[4])
    rect(image, 2, 9, 44, 1, tones[0])
    rect(image, 6, 18, 36, 2, tones[4])
    for x in range(8, 42, 6):
        put(image, x, 19, tones[0])
    ellipse(image, 24, 6, 19, 4, rgb("8d93ad"))
    ellipse(image, 21, 4.5, 11, 2.2, rgb("c3cadc"))
    for x in (1, 45):
        ellipse(image, x + 0.5, 9, 3, 3, tones[5])
    return outline(image, LINE["half"])


def ash(tall):
    """So many tiles of it, coming down: four of them, and round again."""
    rng = np.random.default_rng(5)
    high = tall * 16
    streaks = [(float(rng.uniform(3, 25)), float(rng.uniform(0, high)), float(rng.uniform(14, 60)), int(rng.integers(0, 3))) for _ in range(high // 5)]
    frames = []
    for k in range(4):
        image = blank(28, high)
        for y in range(high):
            wide = 9.5 + math.sin((y - k * 16) * 2 * math.pi / 64) * 1.6 + math.sin((y - k * 16) * 2 * math.pi / 64 * 3 + 1) * 1.1 + max(0, y - high + 18) * 0.16
            for x in range(math.floor(14 - wide), math.ceil(14 + wide)):
                u = abs(x + 0.5 - 14) / wide
                put(image, x, y, [rgb("4d536f"), rgb("6d7490"), rgb("9299b2")][int(np.clip(round(2.3 - u * 2.4 + BAYER[(y - k * 16) % 4, x % 4]), 0, 2))])
        for x, y, long_, tone in streaks:
            for i in range(int(long_)):
                at = int(y + i + k * high / 4) % high
                put(image, x, at, [rgb("c3cadc"), rgb("4d536f"), rgb("eef3fb")][tone])
        frames.append(image)
    return np.concatenate(frames, axis=1)


def embers():
    """A bed of it: swept, and black; alight; and as it burns with the whole draught under it."""
    frames = []
    heat = dict(cold=("0b0f26", "20243e", "3d4468"), lit=("7c1f1c", "d9482a", "ff9a3c"), blue=("12307a", "2f7fe0", "7fd8ff"))
    tips = dict(lit=("ff9a3c", "ffe08a"), blue=("3f9cf0", "e6fbff"))
    for name, k in [("cold", 0)] + [(kind, k) for kind in ("lit", "blue") for k in range(3)]:
        image = blank(56, 24)
        dark, plain, light = (rgb(c) for c in heat[name])
        if name != "cold":
            for x in range(5, 51):
                tall = 7 + 5 * math.sin(x * 0.42 + k * 2.1) + 3 * math.sin(x * 0.93 - k * 2.1)
                tall *= math.sqrt(max(0.0, 1 - ((x - 28) / 25) ** 2))
                for y in range(int(max(tall, 0))):
                    put(image, x, 15 - y, rgb(tips[name][0 if y > tall * 0.45 else 1]))
        for i in range(9):
            x = 6 + i * 5.5
            ellipse(image, x, 16 - (i % 2), 4, 3, dark)
            ellipse(image, x - 0.5, 15.4 - (i % 2), 2.8, 1.9, plain)
            if (i + k) % 2 == 0:
                ellipse(image, x - 1, 15 - (i % 2), 1.4, 0.9, light)
        tones = IRON["half" if name == "cold" else "warm"]
        rect(image, 1, 18, 54, 3, tones[3])
        rect(image, 1, 18, 54, 1, tones[5])
        for x in range(3, 54, 6):
            rect(image, x, 14, 2, 8, tones[2])
        for x in (5, 48):
            rect(image, x, 21, 3, 3, tones[1])
        frames.append(outline(image, LINE["half"]))
    return np.concatenate(frames, axis=1)
