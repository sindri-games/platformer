"""Draws the quilt: a piece from every house in Hearthwick, sewn together for
the winter they all slept in one room.

It is one piece of cloth, so it is drawn as one: every pose says where each
point of it hangs, and the patches go along. Stiff with frost, half thawed,
and as it was made. Its lowest edge is on the bottom row but one.
"""

import math

import numpy as np

from pixels import blank, outline, rgb

WIDE, TALL = 128, 96
ACROSS, DOWN = 9, 6  # patches
STAGES = ("cold", "half", "warm")
LINE = {"cold": rgb("243a72"), "half": rgb("2e2a50"), "warm": rgb("3a2032")}
CLOTHS = {
    "warm": ["a8433f", "d98a3d", "4f6f86", "efe0b8", "7d8a4a", "7b4660", "e2b65a", "b9695a"],
    "cold": ["b9dcf0", "e6f6ff", "86b2dc", "fafeff", "a4cbe6", "7299cc", "d3ebf8", "98c0e2"],
}
CLOTHS = {k: np.array([rgb(c)[:3] for c in v], float) for k, v in CLOTHS.items()}
CLOTHS["half"] = CLOTHS["warm"] * 0.5 + CLOTHS["cold"] * 0.5
PIECES = np.random.default_rng(12).permutation(np.arange(ACROSS * DOWN) % 8).reshape(DOWN, ACROSS)
FLOOR = 1.0
MID = WIDE / 2


def cloth(stage, *sheets):
    """Each sheet is (u, v, x, y, near, light): y from the floor up, the nearer drawn over the further."""
    image = blank(WIDE, TALL)
    colours = CLOTHS[stage]
    for u, v, x, y, near, light in sheets:
        order = np.argsort(near, axis=None, kind="stable")
        column = np.clip((u * ACROSS).astype(int), 0, ACROSS - 1)
        row = np.clip((v * DOWN).astype(int), 0, DOWN - 1)
        paint = colours[PIECES[row, column]]
        # A seam runs round every patch, and is stitched over.
        in_u, in_v = u * ACROSS % 1, v * DOWN % 1
        seam = (np.minimum(in_u, 1 - in_u) < 0.07) | (np.minimum(in_v, 1 - in_v) < 0.09)
        border = (u < 0.03) | (u > 0.97) | (v > 0.95)
        tone = np.select([light > 0.45, light > -0.15, light > -0.6], [1.12, 0.94, 0.74], 0.54)
        paint = np.where(seam[..., None], paint * 0.72, paint)
        paint = np.where(border[..., None], colours[3] * 0.96, paint)
        shade = np.array([1.0, 1.0, 1.0]) if stage == "cold" else np.array([1.0, 0.98, 1.0])
        paint = np.clip(paint * tone[..., None] * shade + (1 - np.minimum(tone, 1))[..., None] * np.array([10, 14, 46]), 0, 255)
        px, py = np.floor(x).astype(int), TALL - 1 - np.floor(y + FLOOR).astype(int)
        inside = (px >= 1) & (px < WIDE - 1) & (py >= 1) & (py < TALL - 1)
        flat = order[inside.flat[order]]
        image[py.flat[flat], px.flat[flat], :3] = paint.reshape(-1, 3)[flat].astype(np.uint8)
        image[py.flat[flat], px.flat[flat], 3] = 255
    if stage != "warm":
        frozen(image, 3 if stage == "cold" else 8)
    return outline(image, LINE[stage])


def frozen(image, every):
    """What has frozen to its edge, and what lies on it."""
    rng = np.random.default_rng(5)
    for x in range(4, WIDE - 4, every):
        there = np.flatnonzero(image[:, x, 3])
        if len(there) == 0:
            continue
        for k in range(int(2 + rng.random() * 5)):
            if there[-1] + k < TALL - 2:
                image[there[-1] + k, x] = (*((255, 255, 255) if k < 2 else (170, 212, 240)), 255)
        if rng.random() < 0.6:
            image[max(1, there[0] - 1) : there[0] + 1, x : x + 2] = (255, 255, 255, 255)


def grid(across=520, down=340):
    v, u = np.mgrid[0:down, 0:across]
    return (u + 0.5) / across, (v + 0.5) / down


def standing(tall=70, wide=30, beat=0.0, lean=0.0, arms=0.0, lift=4.0, twist=0.0, bow=0.0):
    """Hanging off nothing, as if someone were under it: more than one someone."""
    u, v = grid()
    a = u * 2 - 1
    # Over a head, then a pair of shoulders, then down.
    round_ = np.clip(v / 0.24, 0, 1) * math.pi / 2
    half = wide * (0.36 * np.sin(round_) + 0.24 / (1 + np.exp((0.33 - v) * 28)) + 0.44 * np.clip(v - 0.2, 0, 1) ** 1.1)
    fold = a * 7.5 + v * 1.6 + beat * math.tau
    y = lift + tall * (1 - np.where(v < 0.24, 0.24 * (1 - np.cos(round_)), v)) - tall * 0.09 * a**2 * np.sin(round_) * (1 - v) - bow * np.exp(-((v / 0.3) ** 2))
    y += np.sin(fold) * 2.6 * v**2 + np.sin(beat * math.tau) * 1.2
    x = MID + a * half + lean * (1 - v) ** 1.5 + np.sin(v * 4.2 - beat * math.tau) * 2.6 * v + twist * np.sin(v * 6 + beat * math.tau) * 5
    # Its two top corners, held out before it.
    reach = np.clip((np.abs(a) - 0.52) / 0.48, 0, 1) ** 1.4 * np.exp(-(((v - 0.36) / 0.24) ** 2))
    x += np.sign(a) * reach * (6 + arms * 13)
    y += reach * arms * 34
    light = np.sin(fold) * 0.55 - np.abs(a) * 0.35 + 0.35 * (1 - v) - reach * 0.1
    light -= 0.9 * np.exp(-(((a - 0.22) / 0.3) ** 2) - (((v - 0.2) / 0.075) ** 2))  # nobody in there
    # The far side of it, seen under the hem.
    ub, vb = grid(400, 60)
    ab = ub * 2 - 1
    xb = MID + ab * wide * 0.98 + np.sin(4.2 - beat * math.tau) * 2.6
    yb = lift + 1.5 + vb * 7 * np.sqrt(np.clip(1 - ab**2, 0, 1)) + np.sin(ab * 7.5 + 1.6 + beat * math.tau) * 1.4
    return (ub, 0.9 + vb * 0.04, xb, yb, vb, np.full_like(vb, -0.9)), (u, v, x, y, v, light)


def spread(wide=60, high=58, sag=7, beat=0.0):
    """Let go of, and coming down flat."""
    u, v = grid()
    a = u * 2 - 1
    wave = np.sin(a * 6 + beat * math.tau)
    y = high + (0.5 - v) * 15 + sag * a**2 + wave * 2.6
    x = MID + a * wide * (0.9 + 0.1 * v)
    return ((u, v, x, y, v, wave * 0.6 + 0.2 - (v > 0.8) * 0.6),)


def lying(wide=58, thick=6, beat=0.0, rough=1.0, hump=0.0, hump_at=0.0):
    u, v = grid()
    a = u * 2 - 1
    wave = np.sin(a * 11 + beat * math.tau) * 1.3 * rough + np.sin(a * 5.3 + 1) * 1.6 * rough
    top = thick + wave + hump * np.exp(-(((a - hump_at) / 0.3) ** 2))
    y = np.maximum(0, top * (1 - v)) * (1 - np.abs(a) ** 8)
    x = MID + a * wide
    return ((u, v, x, y, v, np.cos(a * 11 + beat * math.tau) * 0.5 * rough + 0.4 - v * 0.8),)


def heap(tall=24, wide=34, breath=0.0):
    u, v = grid()
    a = u * 2 - 1
    lumps = np.sin(a * 6 + v * 7) * 2.2 + np.sin(a * 11 - v * 9 + 1) * 1.4
    y = np.maximum(0, (tall + breath) * (1 - np.abs(a) ** 2.4) * (1 - v**1.3) + lumps * (1 - v) * (1 - a**2))
    x = MID + a * wide * (0.86 + 0.14 * v) + np.sin(v * 8 + a * 3) * 2
    return ((u, v, x, y, v, np.sin(a * 6 + v * 11) * 0.7 + 0.2 - np.abs(a) * 0.4),)


def rolled(turn=0.0, r=15.0, x0=MID, tail=0.0):
    """Wound up on itself, end on."""
    around, out = grid(620, 160)
    angle, far = around * math.tau, out * r
    wound = (around + out * 3.2 + turn) % 1
    ring = np.abs((far - (angle / math.tau) * 4.6 + 40 * 4.6) % 4.6 - 2.3)
    x, y = x0 + np.cos(angle + turn * -math.tau) * far, r + np.sin(angle + turn * -math.tau) * far
    light = np.where(ring < 0.75, -0.9, 0.25 + 0.45 * np.sin(angle - turn * math.tau))
    sheets = [(wound, np.clip(1 - out, 0, 0.94), x, y, out, light)]
    if tail:
        u, v = grid()
        x = x0 - 2 - u * tail
        y = np.maximum(0, (4 + np.sin(u * 14 + turn * math.tau) * 1.2) * (1 - v))
        sheets.insert(0, (u, v, x, y, v, np.sin(u * 14) * 0.5 + 0.2 - v * 0.6))
    return tuple(sheets)


def draped(lift=0.0, beat=0.0):
    """Over two beds put together, and down both sides of them."""
    u, v = grid()
    a = u * 2 - 1
    wide = 50
    over = np.clip((v - 0.34) / 0.66, 0, 1)
    top = 15 + np.sin(a * 5 + 0.6) * 1.2 + 3.4 * np.exp(-(((a + 0.72) / 0.2) ** 2)) + math.sin(beat * math.tau) * 0.8 * np.exp(-(((a + 0.1) / 0.5) ** 2))
    y = top + (0.34 - np.minimum(v, 0.34)) * 13 - over * 12 + np.sin(a * 13) * 0.9 * over
    x = MID + a * wide + np.sign(a) * over * 1.5
    corner = np.clip((a - 0.62) / 0.38, 0, 1) ** 1.3 * over
    y += corner * lift * 20
    x += corner * lift * 5
    return ((u, v, x, y, v, np.sin(a * 13) * 0.45 * (over > 0) + np.where(over > 0, 0.0, 0.55) - corner * lift * 0.5),)


def poses():
    out = {f"heap-{i}": heap(breath=i * 2.0) for i in range(2)}
    out["low-0"] = standing(tall=30, wide=34, lift=0, bow=6)
    out["rise-0"] = standing(tall=52, wide=31, lift=0, bow=9, beat=0.3)
    out.update({f"stand-{i}": standing(beat=i / 4, bow=5) for i in range(4)})
    out.update({f"up-{i}": standing(tall=74, wide=27, beat=0.2 + i * 0.5, arms=1.0, lift=6) for i in range(2)})
    out.update({f"spread-{i}": spread(beat=i / 2) for i in range(2)})
    out.update({f"flat-{i}": lying(beat=i * 0.12) for i in range(2)})
    out.update({f"curl-{i}": rolled(turn=i * 0.06, r=11 + i, x0=MID + 14, tail=46) for i in range(2)})
    out.update({f"roll-{i}": rolled(turn=i / 4) for i in range(4)})
    out.update({f"dazed-{i}": lying(wide=54, thick=8, rough=2.0, beat=i * 0.3, hump=5, hump_at=0.1) for i in range(2)})
    out.update({f"shake-{i}": standing(tall=68, wide=29, arms=0.7, twist=1.0, beat=i / 2, lift=8) for i in range(2)})
    out.update({f"drape-{i}": draped(beat=i * 0.25) for i in range(2)})
    out.update({f"tuck-{i}": draped(lift=0.8 + i * 0.2, beat=i * 0.25) for i in range(2)})
    return out


def sheet():
    made = poses()
    return np.concatenate([np.concatenate([cloth(stage, *sheets) for sheets in made.values()], axis=1) for stage in STAGES])


def moth():
    """Pale, and once it is warm, gold; three beats of its wings each."""
    frames = []
    for wing, body in ((rgb("b9c4e6"), rgb("6a6f9c")), (rgb("ffd27a"), rgb("a85f2c"))):
        for beat in (4, 2, -1):
            image = blank(12, 12)
            for k in range(5):  # a wing either side, wider at the end
                for side in (-1, 1):
                    y = 6 - round(beat * k / 4)
                    x = 6 + side * (k + 1) - (side < 0)
                    image[max(1, y - 1 - (k > 2)) : y + 1 + (k > 1), x] = (*wing[:3], 255)
            image[4:9, 5:7] = (*body[:3], 255)
            image[3, 4] = image[3, 7] = (*body[:3], 255)
            frames.append(outline(image, rgb("262444")))
    return np.concatenate(frames, axis=1)


def lamp():
    """Hung on a chain: dead, and lit."""
    frames = []
    for lit in (False, True):
        image = blank(16, 40)
        iron, bright = (*rgb("3a3c56")[:3], 255), (*rgb("666a88")[:3], 255)
        image[0:22:2, 8] = iron
        image[1:22:2, 7] = iron
        image[22:24, 5:11] = bright
        image[24:26, 3:13] = iron
        image[26:35, 4:12] = (255, 196, 92, 255) if lit else (38, 40, 74, 255)
        image[26:35, 4] = image[26:35, 11] = image[26:35, 7] = iron
        if lit:
            image[29:34, 8:10] = (255, 246, 206, 255)
        else:
            image[27:29, 9] = (84, 92, 140, 255)
        image[35:37, 3:13] = iron
        image[37, 6:10] = bright
        frames.append(outline(image, rgb("1a1830")))
    return np.concatenate(frames, axis=1)


def needle():
    image = blank(10, 24)
    for y in range(1, 23):
        half = max(0, round(3.2 * (1 - y / 23)))
        image[y, 5 - half : 6 + half] = (190, 226, 248, 255)
        image[y, 5 - half] = (255, 255, 255, 255)
        image[y, 5 + half] = (120, 166, 214, 255)
    return outline(image, LINE["cold"])


def patches():
    """One piece out of it: every cloth there is, stiff with frost, and then as it was."""
    rows = []
    for stage in ("cold", "warm"):
        row = []
        for k, colour in enumerate(CLOTHS[stage]):
            image = blank(16, 16)
            other, hem = CLOTHS[stage][(k + 3) % 8], CLOTHS[stage][3]
            for y in range(2, 14):
                for x in range(2, 14):
                    edge = min(x - 2, y - 2, 13 - x, 13 - y)
                    paint = colour * (1.08 if x + y < 12 else 0.94 if x + y < 20 else 0.8)
                    if edge == 0:
                        paint = hem * 0.9
                    elif edge == 1 and (x + y) % 3:
                        paint = colour * 0.62
                    elif edge > 2 and [(x + y) % 5 == 0, x % 4 == 0, (x // 2 + y // 2) % 3 == 0, y % 4 == 1][k % 4]:
                        paint = paint * 0.6 + other * 0.4
                    image[y, x] = (*np.clip(paint, 0, 255).astype(int), 255)
            if stage == "cold":
                for x in range(3, 13, 3):
                    image[14 - (x % 2), x] = (255, 255, 255, 255)
                image[2, 3:9] = image[3, 2:4] = (255, 255, 255, 255)
            row.append(outline(image, LINE[stage]))
        rows.append(np.concatenate(row, axis=1))
    return np.concatenate(rows, axis=1)


def big_needle():
    """What it is sewn with, as long as a person, and a thread in its eye."""
    image = blank(14, 100)
    for y in range(1, 99):
        half = 2 if y < 80 else max(0, round(2 * (1 - (y - 80) / 19)))
        image[y, 7 - half : 8 + half] = (150, 176, 214, 255)
        image[y, 7 - half] = (240, 250, 255, 255)
        if half:
            image[y, 7 + half] = (84, 100, 150, 255)
    image[5:14, 6:9] = (14, 14, 40, 255)
    for y in range(0, 26):
        x = 9 + round(math.sin(y * 0.4) * 2)
        image[y, x : x + 2] = (*rgb("a8433f")[:3], 255)
    return outline(image, rgb("1a1c40"))


def dent():
    """Where it will come through."""
    v, u = np.mgrid[0:10, 0:28]
    there = ((u - 13.5) / 13) ** 2 + ((v - 4.5) / 4.5) ** 2
    image = blank(28, 10)
    image[there < 1] = (255, 236, 190, 190)
    image[there < 0.62] = (30, 14, 40, 255)
    image[there < 0.12] = (255, 246, 220, 255)
    return image


def stitch():
    """One that was never pulled tight: a loop of red, and day behind it."""
    image = blank(20, 20)
    v, u = np.mgrid[0:20, 0:20]
    far = np.hypot((u - 9.5) / 1.0, (v - 9.5) / 0.8)
    image[far < 7] = (255, 214, 138, 120)
    image[far < 4.4] = (255, 236, 190, 230)
    for t in np.linspace(0, math.tau * 1.15, 90):
        x, y = 9.5 + math.cos(t) * (6.5 - t * 0.45), 9.5 + math.sin(t) * (5 - t * 0.35)
        image[int(y), int(x)] = image[int(y), int(x) + 1] = (*rgb("c8453c")[:3], 255)
    return image


def seam():
    """A thread pulled tight. As long as is wanted: it is drawn one tile and stretched."""
    image = blank(16, 8)
    image[2] = image[5] = (120, 160, 214, 170)
    image[3] = (255, 255, 255, 255)
    image[4] = (196, 226, 250, 255)
    return image


def lump():
    """Somebody small, under the covers. Or not."""
    image = blank(34, 18)
    for x in range(2, 32):
        a = (x - 16.5) / 15
        tall = round(13 * (1 - abs(a) ** 2.6) + (2 if 0.1 < a < 0.6 else 0))
        for y in range(tall):
            piece = CLOTHS["warm"][(x // 6 + y // 5 * 3 + 2) % 8]
            light = 1.05 if y > tall - 4 else 0.85 if y > 4 else 0.66
            paint = piece * light * (0.7 if x % 6 == 0 or y % 5 == 0 else 1) * 0.6 + np.array([24, 30, 70])
            image[16 - y, x] = (*np.clip(paint, 0, 255).astype(int), 255)
    return outline(image, LINE["half"])


def shadow():
    v, u = np.mgrid[0:12, 0:112]
    there = ((u - 55.5) / 55) ** 2 + ((v - 5.5) / 5.5) ** 2
    image = blank(112, 12)
    image[there < 1] = (6, 6, 22, 150)
    image[there < 0.6] = (6, 6, 22, 235)
    return image


NAMES = [f"{stage}-{kind}" for stage in STAGES for kind in poses()]
