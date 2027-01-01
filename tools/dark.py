"""Draws those nobody remembers in the other shapes they have, and the wolf one of them has got into.
What they do is in `dark.decay`; what holds them together is in `docs/enemies.md`."""

import numpy as np

from forgotten import DARK, DEEP, EDGE, PLATE, PLATE_LOW, row, shape, wet
from pixels import blank, paste, rgb

OOZE_W, OOZE_H = 56, 44


def heightened(tops, seed):
    """Black, as high as `tops` says at each step across."""
    v, _ = np.mgrid[0:OOZE_H, 0:OOZE_W]
    return wet((OOZE_H - v - 0.5) < tops[None, :], seed)


def ooze(doing, k):
    x = np.arange(OOZE_W) + 0.5 - OOZE_W / 2
    round_ = lambda half, high: high * np.sqrt(np.clip(1 - (x / half) ** 2, 0, 1))  # noqa: E731
    spike = lambda at, high, wide: np.clip(high * (1 - np.abs(x - at) / wide), 0, None)  # noqa: E731
    if doing == "lie":
        turn = k / 6 * 2 * np.pi
        tops = round_(20, 4) + np.sin(x * 0.7 + turn) * (np.abs(x) < 17)
        for at, phase in ((-8, 0), (5, 2.4), (12, 4.1)):
            tops = np.maximum(tops, spike(at, 11 * max(0, np.sin(turn + phase)), 3.5))
    elif doing == "slide":  # going right, the front of it up, like a wave that has somewhere to be
        front = np.clip(1 - np.abs(x - 15) / 8, 0, 1) ** 0.7 * (7 + k % 2)
        tops = np.maximum(round_(25, 3) + np.sin(x * 0.9 - k * 1.6) * (np.abs(x) < 22), front * (x < 23))
    elif doing == "gather":  # drawn in, and boiling
        tops = round_(13 - k % 2, 7 + k % 2) + np.abs(np.sin(x * 1.1 + k * 2.2)) * 3 * (np.abs(x) < 11)
    elif doing == "rise":
        full = (0.55, 1, 0.94)[k]
        tops = round_(15, 5)
        for at, high, wide in ((0, 42, 4.6), (-7, 29, 3.8), (7, 32, 3.8), (-13, 16, 3.4), (13, 19, 3.4)):
            tops = np.maximum(tops, spike(at + (k == 2), high * full, wide))
    else:  # spent: what is left standing of that, running down
        tops = round_(17 + k, 6 - k) + np.abs(np.sin(x * 0.6 + 1)) * (5 - k * 2) * (np.abs(x) < 13)
    image = heightened(tops, 3 + k)
    if doing in ("gather", "rise", "spent"):
        # There is somebody down there, looking up.
        at = (OOZE_H - 6, OOZE_W // 2 + (1 if doing == "spent" else 0))
        image[at[0] : at[0] + 3, at[1] - 2 : at[1] + 2] = (*PLATE, 255)
        image[at[0] + 3, at[1] - 1 : at[1] + 1] = (*PLATE_LOW, 255)
    return image


CRAWL_W, CRAWL_H = 84, 56


def crawler(doing, k):
    """On its hands and feet, belly up as often as not, with its elbows over its back and its head hung the wrong way round."""
    def limbs(body_y, hands, elbows, head):
        out = [(-13, body_y, 12, body_y + 2, 4.5, 5.5), (-3, body_y + 1, 6, body_y + 3, 5, 5)]
        for (hx, hy), (ex, ey), at in zip(hands, elbows, (-12, -7, 7, 12)):
            out += [(at, body_y, ex, ey, 2.6, 1.9), (ex, ey, hx, hy, 1.9, 1.3)]
            out += [(hx, hy, hx + d, max(0.5, hy - 1 + abs(d) * 0.1), 1.1, 0.7) for d in (-3, 0, 3)]
        return [*out, (12, body_y + 2, *head, 3, 2.6), (head[0] - 1, head[1] - 1, head[0] + 1, head[1] + 1, 4.6, 4.6)]

    if doing == "crawl":
        g = [(0, 5, -5, 0), (4, 0, 0, 5), (0, -5, 5, 0), (-4, 0, 0, -5)][k]
        up = [(0, 3, 0, 0), (0, 0, 3, 0), (0, 0, 0, 3), (3, 0, 0, 0)][k]
        hands = [(x + d, 1 + u) for x, d, u in zip((-34, -19, 20, 35), g, up)]
        elbows = [(x + d * 0.5, y) for x, d, y in zip((-25, -14, 15, 26), g, (25, 31, 32, 26))]
        made, face = limbs(13 + k % 2, hands, elbows, (22, 10)), (23, 10, 3.2, 4.4)
    elif doing == "stare":  # flat to it, and the head comes round
        hands, elbows = [(-36, 1), (-22, 1), (23, 1), (37, 1)], [(-26, 17), (-16, 23), (17, 24), (27, 18)]
        made, face = limbs(8, hands, elbows, (22, 15 + k * 2)), (23, 16 + k * 2, 3.6, 4.8)
    elif doing == "fall":  # all of it reached out ahead
        hands, elbows = [(-26, 47), (-15, 52), (16, 52), (27, 47)], [(-30, 31), (-17, 36), (18, 36), (31, 31)]
        made, face = limbs(20, hands, elbows, (1, 9)), (1, 8, 3.8, 5)
    else:  # down: it has come flat on its face
        hands, elbows = [(-37, 2), (-27, 1), (28, 1), (37, 2)], [(-25, 9 - k), (-17, 12 - k), (18, 12 - k), (26, 9 - k)]
        made, face = limbs(5, hands, elbows, (22, 5)), (24, 5, 3.6, 4)
    return shape(CRAWL_W, CRAWL_H, made, face, 0, 30 + k)


FUR = [rgb(c) for c in ("2c3557", "5a6890", "93a4c4", "c6d3e4", "f1f6fb")]
WOLF_W, WOLF_H = 132, 72


def furred(limbs, far=False, seed=0, size=(WOLF_W, WOLF_H), coat=FUR):
    """A beast out of limbs, as `shape` has them, with the moon on its back."""
    wide, tall = size
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall - v - 0.5
    rng = np.random.default_rng(seed + 9)
    tuft = np.repeat(rng.random((tall, wide // 2 + 1)), 2, axis=1)[:, :wide]
    image = blank(wide, tall)
    best = np.full((tall, wide), -99.0)
    tone = np.zeros((tall, wide), int)
    for ax, ay, bx, by, ra, rb in limbs:
        dx, dy = bx - ax, by - ay
        along = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
        r = ra + (rb - ra) * along
        cx, cy = ax + along * dx, ay + along * dy
        inside = r - np.hypot(x - cx, y - cy)
        lit = ((y - cy) * 0.9 - (x - cx) * 0.25) / r + (tuft - 0.5) * 0.45
        near = (inside > 0) & (inside / r > best)
        best[near] = (inside / r)[near]
        tone[near] = np.digitize(lit, (-0.55, 0.0, 0.5, 0.95))[near]
    there = best > 0
    if far:
        tone = np.minimum(tone, 1)
    image[there] = np.array([(*c, 255) for c in coat], np.uint8)[tone[there]]
    grown = np.pad(there, 1)
    rim = ~there & (grown[:-2, 1:-1] | grown[2:, 1:-1] | grown[1:-1, :-2] | grown[1:-1, 2:])
    image[rim] = (*rgb("0d1120"), 255)
    return image


EYE = (255, 190, 64)  # the shader knows it by this, and makes it white for as long as somebody else looks out of it


def wolf(doing, k):
    """Thin, and longer in the leg than it should be. Facing right."""
    # Hip and shoulder; where the head is, and how it is held; the tail; the four feet, far ones first.
    low = 0
    stand = [(-15, 0), (11, 0), (-20, 0), (16, 0)]
    if doing == "prowl":
        d = [(5, -4, -5, 4), (1, -1, -1, 1), (-5, 4, 5, -4), (-1, 1, 1, -1)][k]
        up = [(0, 2, 0, 0), (2, 0, 0, 2), (0, 0, 2, 0), (0, 2, 2, 0)][k]
        feet = [(x + a, b) for (x, _), a, b in zip(stand, d, up)]
        hip, chest, head, tail = (-15, 20), (11, 21), (27, 20 - k % 2), (-32, 13)
    elif doing == "crouch":
        feet, low = [(-12, 0), (14, 0), (-17, 0), (20, 0)], 1
        hip, chest, head, tail = (-16, 17 + k), (9, 12), (26, 11), (-33, 24)
    elif doing == "spring":
        feet = [(-31, 8), (28, 9), (-36, 12), (33, 13)]
        hip, chest, head, tail = (-15, 23), (12, 27), (29, 29), (-34, 27)
    elif doing == "skid":
        feet = [(-8, 0), (22, 0), (-13, 0), (27, 1)]
        hip, chest, head, tail = (-17, 14), (8, 19), (23, 24), (-32, 20)
    elif doing == "reel":
        feet = [(-12, 0), (8, 0), (-17, 0), (13, 2)]
        hip, chest, head, tail = (-17, 15), (7, 22), (15, 33), (-31, 9)
    elif doing == "shake":
        feet = stand
        hip, chest, head, tail = (-15, 20), (11, 21), (25, 22 + k * 3), (-31, 20 + k * 7)
    else:  # sit: as a dog does
        feet = [(-4, 0), (10, 0), (-9, 0), (14, 0)]
        hip, chest, head, tail = (-10, 9), (7, 24), ((17, 36 + k) if doing == "sit" else (14, 41)), (-26, 3 + k * 2)
    (hx, hy), (cx, cy), (x, y) = hip, chest, head
    def leg(top, foot, back):
        knee = ((top[0] + foot[0]) / 2 + (-4 if back else 2.5), (top[1] + foot[1]) / 2 + (1 if back else 0.5))
        return [(*top, *knee, 5 if back else 4, 2.4), (*knee, foot[0], foot[1] + 2, 2.3, 1.6), (foot[0], foot[1] + 1.4, foot[0] + 3, foot[1] + 1.2, 1.6, 1.3)]

    far = furred(leg((hx + 2, hy - 2), feet[0], True) + leg((cx - 1, cy - 3), feet[1], False), True, 1)
    up = 7 if doing == "howl" else 1 if doing in ("spring", "sit", "reel") else 0
    near = furred([(hx, hy, cx, cy, 7, 8.5), (cx, cy, x - 4, y + 1, 8, 5.5), (cx + 2, cy + 3, x - 6, y + 4, 7, 4), (hx - 4, hy + 2, *tail, 3.6, 4.2), (*tail, tail[0] - 5, tail[1] - 2, 4, 0.8),
                   (x - 3, y + 1, x + 2, y, 5.6, 4.8), (x + 2, y - 0.5, x + 11, y - 2.5 + up, 3.6, 1.9), (x + 1, y - 4, x + 8, y - 5.5 + up * 0.5, 2, 1.1),
                   (x - 5, y + 5, x - 8, y + 12, 2.6, 0.7), (x - 1, y + 5, x - 2, y + 12.5, 2.6, 0.7), *leg((hx, hy - 1), feet[2], True), *leg((cx + 1, cy - 2), feet[3], False)], seed=2 + k)
    paste(far, near, 0, 0)
    at = (WOLF_H - int(y + 2), WOLF_W // 2 + int(x + 3))
    far[at[0] - 1 : at[0] + 1, at[1] - 1 : at[1] + 2] = (*EYE, 255)
    far[WOLF_H - int(y - 1 + up), WOLF_W // 2 + int(x + 11)] = (*rgb("0d1120"), 255)
    if doing in ("crouch", "spring"):
        for i in (3, 5, 7):  # teeth
            far[WOLF_H - int(y - 2.4 + up * 0.5), WOLF_W // 2 + int(x + i)] = (*FUR[4], 255)
    return far


RIM = (62, 72, 112)  # only so much that there is an edge to them at night


def inked(inside):
    """Smooth, and black all through."""
    image = blank(inside.shape[1], inside.shape[0])
    image[inside] = (5, 6, 14, 255)
    grown = np.pad(inside, 1)
    lit = ~inside & (grown[2:, 1:-1] | grown[1:-1, 2:])  # from over its shoulder, as the moon is
    image[lit] = (*RIM, 255)
    return image


def tendrils(each, seed=0, size=(WOLF_W, WOLF_H)):
    """What has come out of it: (x, y, which way it starts, how far round it bends, how much it wavers, how long, how thick).
    Smooth, and black all through, and drawn out to nothing at the end."""
    wide, tall = size
    v, u = np.mgrid[0:tall, 0:wide]
    px, py = u + 0.5 - wide / 2, tall - v - 0.5
    inside = np.zeros((tall, wide), bool)
    for i, (x, y, way, bend, waver, long, thick) in enumerate(each):
        for j in range(110):
            s = j / 110
            now = way + bend * s * s + waver * np.sin(s * 5.2 + i * 1.7 + seed) * s
            inside |= np.hypot(px - x, py - y) < max(0.55, thick * (1 - s) ** 0.75)
            x, y = x + np.cos(now) * long / 110, y + np.sin(now) * long / 110
    return inked(inside)


# What each of them does, by what the wolf does: which way it starts, how far round it bends, how much it wavers, and how long it is.
ARMS = {
    "tear": [((2.3, 0.3, 0.2, 9), (1.9, 0.2, 0.2, 12), (1.5, 0, 0.2, 14), (1.1, -0.2, 0.2, 12), (0.8, -0.3, 0.2, 9)),
             ((2.5, 0.6, 0.3, 26), (2.0, 0.3, 0.3, 36), (1.6, 0, 0.3, 42), (1.1, -0.3, 0.3, 36), (0.7, -0.6, 0.3, 26)),
             ((2.7, 1.4, 0.6, 38), (2.1, 1.2, 0.6, 48), (1.6, -0.8, 0.7, 52), (1.0, -1.3, 0.6, 48), (0.6, -1.6, 0.6, 38))],
    "lash-back": [((2.9, -1.6, 0.4, 38), (2.6, -2.2, 0.3, 50), (2.3, -2.4, 0.3, 54), (2.0, -2.5, 0.3, 48), (1.9, 1.9, 0.5, 34))] * 2,
    "lash": [((2.6, 1.8, 0.5, 36), (1.0, -2.9, 0.1, 100), (0.85, -2.7, 0.1, 108), (0.65, -2.6, 0.1, 96), (2.2, 1.6, 0.5, 32))] * 2,
    "open-spring": [((3.0, 0.5, 0.5, 40), (2.8, 0.3, 0.6, 46), (2.6, 0.5, 0.6, 48), (2.4, 0.8, 0.5, 42), (2.1, 1.2, 0.4, 34))],
    "open-crouch": [((3.3, -0.5, 0.5, 34), (3.1, -0.6, 0.5, 42), (2.9, -0.8, 0.5, 44), (2.7, -1.0, 0.5, 40), (2.5, -1.4, 0.4, 30)), ((3.4, -0.7, 0.3, 34), (3.2, -0.8, 0.3, 42), (3.0, -1.0, 0.3, 44), (2.8, -1.2, 0.3, 40), (2.6, -1.6, 0.3, 30))],
    "open-skid": [((2.4, -1.4, 0.4, 34), (1.8, -1.9, 0.4, 46), (1.4, -1.9, 0.4, 50), (1.1, -1.8, 0.4, 44), (0.7, -1.4, 0.4, 34))],
    "open-reel": [((3.2, -1.6, 0.7, 36), (2.5, 1.8, 0.7, 42), (1.8, -1.9, 0.8, 46), (1.0, 2.2, 0.7, 42), (0.3, 1.6, 0.7, 34))],
    "slack": [((2.9, 1.9, 0.3, 30), (2.4, 2.8, 0.3, 36), (1.3, -2.9, 0.3, 36), (0.8, -2.3, 0.3, 40), (0.5, -1.9, 0.3, 32))] * 2,
}
UNDER = {"tear": ("reel", 0), "lash-back": ("crouch", 0), "lash": ("skid", 0), "slack": ("crouch", 1), "open-spring": ("spring", 0), "open-crouch": ("crouch", 0), "open-skid": ("skid", 0), "open-reel": ("reel", 0)}
BACK = {"prowl": (-4, 26), "crouch": (-6, 21), "spring": (-3, 31), "skid": (-7, 22), "reel": (-7, 24)}


def opened(doing, k):
    """Its back has come open along the middle, and that is where what was in it is: as many arms as it wants, and no face."""
    beast_does, beast_k = UNDER.get(doing, ("prowl", k))
    image = wolf(beast_does, beast_k)
    x, y = BACK[beast_does]
    # As if it were under water.
    turn = k * np.pi / 2
    sways = [(2.5 - i * 0.44 + np.sin(turn + i * 1.3) * 0.1, (1.7, 1.5, -1.3, -1.6, -1.9)[i] + np.sin(turn + i * 1.9) * 0.5, 0.7, (36, 46, 50, 46, 35)[i]) for i in range(5)]
    each = [(x + (i - 2) * 2.4, y - 2, *one, 3.3) for i, one in enumerate(ARMS[doing][k] if doing in ARMS else sways)]
    # Where it has come open, they are one.
    each += [(x, y - 2.5, way, 0.0, 0.0, 12, 3.4) for way in (0.0, np.pi)]
    paste(image, tendrils(each, turn if doing not in ARMS else k * 0.5), 0, 0)
    return image


HANDS_W, HANDS_H = 96, 60


def finger_hand(x, y, way, open_, size=1.0):
    """One hand on the end of something: where the wrist is, which way it goes, and how far its fingers are apart."""
    out = [(x, y, x + np.cos(way) * 3 * size, y + np.sin(way) * 3 * size, 2 * size, 2.3 * size)]
    for i in range(4):
        to = way + (i - 1.5) * open_
        k = (x + np.cos(way) * 3 * size + np.cos(to) * 3.4 * size, y + np.sin(way) * 3 * size + np.sin(to) * 3.4 * size)
        out += [(x + np.cos(way) * 2 * size, y + np.sin(way) * 2 * size, *k, 1.1, 0.95), (*k, k[0] + np.cos(to - 0.25) * 3.4 * size, k[1] + np.sin(to - 0.25) * 3.4 * size, 0.95, 0.6)]
    return out


def hands(doing, k):
    """Only those. There is a stain on the floor, and they come out of it."""
    limbs = [(-30, 0.4, 30, 0.4, 2, 2)]
    if doing == "wait":
        for i, x in enumerate((-23, -9, 7, 20)):  # the ends of some fingers
            up = 5 if (k + i) % 4 == 0 else 2.6
            limbs += [(x + j * 3, 0, x + j * 3 + 0.8, up + (j in (1, 2)) * 1.6, 1.4, 1.0) for j in range(4)]
    elif doing == "reach":
        for i, x in enumerate((-26, -13, 3, 17, 28)):
            high, lean = (14, 27, 20, 30, 12)[i] * (0.55 + 0.45 * k), (4, -3, 2, -4, -5)[i]
            limbs += [(x, 0, x + lean * 0.3, high * 0.5, 3, 2.2), (x + lean * 0.3, high * 0.5, x + lean, high, 2.2, 1.9), *finger_hand(x + lean, high, np.pi / 2 - lean * 0.03, 0.42, 1.7)]
    elif doing == "hold":  # all of them, in on whoever it is
        for i, x in enumerate((-31, -21, 20, 32, -12, 13)):
            side, high = (1 if x < 0 else -1), (24, 37, 34, 21, 10, 11)[i] + (k + i) % 2
            elbow = (x - side * 5, high * 0.62)
            wrist = (x + side * (13, 8, 8, 14, 3, 3)[i], high)
            limbs += [(x, 0, *elbow, 3.4, 2.4), (*elbow, *wrist, 2.4, 1.9), *finger_hand(*wrist, (0 if side > 0 else np.pi) - side * 0.45, 0.36, 1.7)]
    else:  # gone slack, all over the floor
        for i, x in enumerate((-20, -8, 7, 19)):
            side = -1 if i < 2 else 1
            limbs += [(x, 0, x + side * 7, 7 - k * 2, 2.8, 2.1), (x + side * 7, 7 - k * 2, x + side * 13, 2.4, 2.1, 1.7), *finger_hand(x + side * 13, 2.4, (0 if side > 0 else np.pi) - side * 0.1, 0.25, 1.3)]
    v, u = np.mgrid[0:HANDS_H, 0:HANDS_W]
    x, y = u + 0.5 - HANDS_W / 2, HANDS_H - v - 0.5
    inside = np.zeros((HANDS_H, HANDS_W), bool)
    for ax, ay, bx, by, ra, rb in limbs:
        dx, dy = bx - ax, by - ay
        along = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
        inside |= np.hypot(x - ax - along * dx, y - ay - along * dy) < ra + (rb - ra) * along
    return inked(inside)


def shred(doing, k):
    """A bit of somebody, as of burnt paper: ragged, and turning over as it goes."""
    inside = np.zeros((18, 18), bool)
    v, u = np.mgrid[0:18, 0:18]
    x, y = u + 0.5 - 9, 9 - v - 0.5
    lean = 0.5 + k * 0.55
    along, over = x * np.cos(lean) + y * np.sin(lean), (y * np.cos(lean) - x * np.sin(lean)) / (1.0, 0.62, 0.3, 0.7)[k]
    way, off = np.arctan2(over, along), np.hypot(along, over)
    edge = 4.6 + 1.7 * np.sin(way * 3 + 0.6) + 1.5 * np.sin(way * 5 + 2.1) + 0.9 * np.sin(way * 9)
    inside |= off < np.maximum(edge, 1.6)
    image = blank(18, 18)
    image[inside] = (5, 6, 14, 255)
    shine = inside & ~np.roll(inside, 1, 0)  # only the top of it, and dimly: it is ash
    image[shine] = (78, 86, 138, 255)
    return image


TURNED = (80, 64)  # by the middle of it


def turned(doing, k):
    """What a crow is for as long as it comes at somebody. There is not much bird in it."""
    wide, tall = TURNED
    def at(limbs):
        v, u = np.mgrid[0:tall, 0:wide]
        x, y = u + 0.5 - wide / 2, tall / 2 - v - 0.5
        inside = np.zeros((tall, wide), bool)
        for ax, ay, bx, by, ra, rb in limbs:
            dx, dy = bx - ax, by - ay
            along = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
            inside |= np.hypot(x - ax - along * dx, y - ay - along * dy) < ra + (rb - ra) * along
        return inked(inside)

    half = tall / 2
    if doing == "turn":  # it swells, and comes out of itself, and hangs there on that
        grown = (0.3, 0.7, 1.0)[k]
        image = tendrils([(-3 + i * 1.6, half + 1, way, bend, 0.5, long * grown, 2.6 + grown) for i, (way, bend, long) in enumerate(
            ((3.5, -1.2, 30), (2.9, -1.3, 36), (2.3, 1.1, 38), (1.7, -0.9, 34), (1.2, -1.4, 30), (4.2, 1.0, 26), (5.0, -0.8, 24)))], k, TURNED)
        paste(image, at([(-5, 0, 7, 2, 5 + 2 * grown, 4.6 + grown), (7, 3, 12, 4, 4.4 + grown, 3.4), (12, 6, 12 + 9 * grown, 8 + 2 * grown, 1.8, 0.5), (12, 2, 12 + 8 * grown, -2 - 3 * grown, 1.8, 0.5)]), 0, 0)
        face = (9, 5)
    else:  # down, along its own beak, with everything else after it
        image = tendrils([(-2, half + 2, way + (k - 0.5) * 0.12, bend, 0.7, long, 3.4) for way, bend, long in ((2.9, 0.5, 36), (2.6, -0.5, 42), (2.35, 0.6, 46), (2.1, -0.6, 42), (1.8, 0.5, 34))], k * 1.5, TURNED)
        paste(image, at([(-4, 4, 8, -7, 5.4, 5.2), (8, -7, 22, -20, 3.6, 0.6), (4, -8, 9, -21, 1.9, 0.6), (11, -3, 24, -9, 1.9, 0.6)]), 0, 0)
        face = (6, -4)
    x, y = wide // 2 + int(face[0]), tall // 2 - int(face[1])
    image[y - 2 : y + 2, x - 1 : x + 2] = (*PLATE, 255)
    image[y + 2, x] = (*PLATE_LOW, 255)
    return image


HIDE = [rgb(c) for c in ("2e2740", "54425c", "82666c", "b0928a", "dcc8b4")]
HORN = [rgb(c) for c in ("4a4058", "857a90", "c9c2cc", "f2eee6", "ffffff")]
STAG = (152, 110)
SMALLER = 0.8  # than it is measured out below
STAG_ARMS = {"charge": ((3.0, 0.3, 0.5, 60), (2.8, 0.4, 0.6, 70), (2.6, 0.6, 0.6, 74), (2.4, 0.9, 0.5, 62), (2.2, 1.2, 0.5, 50)),
             "stuck": ((2.9, 1.9, 0.7, 50), (2.3, -2.0, 0.7, 60), (1.7, 1.8, 0.8, 66), (1.1, -2.2, 0.7, 58), (0.5, -1.6, 0.6, 46))}


def stag(doing, k):
    """Very large, and facing right. What it has on its head it cannot lay back."""
    opened_ = doing.startswith("open-")
    doing = doing.removeprefix("open-")
    feet = [(-22, 0), (20, 0), (-29, 0), (27, 0)]
    hip, chest, head, up = (-24, 42), (20, 46), (46, 74), 0.0
    if doing == "walk":
        d = [(8, -7, -8, 7), (0, 0, 0, 0), (-8, 7, 8, -7), (0, 0, 0, 0)][k]
        high = [(0, 3, 0, 0), (3, 0, 0, 3), (0, 0, 3, 0), (0, 3, 3, 0)][k]
        feet = [(x + a, b) for (x, _), a, b in zip(feet, d, high)]
        head = (46, 73 + k % 2)
    elif doing == "scrape":  # one foot going, and the head down
        feet[3] = ((36, 7), (24, 2))[k]
        chest, head, up = (20, 42), (47, 42), -0.5
    elif doing == "charge":
        feet = [[(-44, 6), (40, 10), (-52, 12), (48, 4)], [(-10, 2), (6, 6), (-18, 8), (14, 0)], [(-30, 10), (30, 0), (-36, 4), (22, 8)]][k]
        hip, chest, head, up = (-24, 44 + k), (20, 42 + k), (50, 40 + k), -0.6
    elif doing == "stuck":
        feet = [(-24, 0), (14, 0), (-32, 0 if k else 3), (21, 0)]
        hip, chest, head, up = (-24, 40), (18, 44), (46, 48 + k * 2), -0.7
    elif doing == "reel":
        feet = [(-22, 0), (14, 0), (-29, 0), (24, 8)]
        hip, chest, head = (-26, 36), (16, 48), (34, 80)
    (hx, hy), (cx, cy), (x, y) = hip, chest, head

    def leg(top, foot, back):
        knee = ((top[0] + foot[0]) / 2 + (-7 if back else 3), (top[1] + foot[1]) / 2 - 2)
        return [(*top, *knee, 8 if back else 6.5, 3.2), (*knee, foot[0], foot[1] + 5, 2.8, 2), (foot[0], foot[1] + 4, foot[0] + 1.5, foot[1] + 2, 2.3, 2.7)]

    def less(limbs):
        return [[one * SMALLER for one in limb] for limb in limbs]

    image = furred(less(leg((hx + 4, hy - 4), feet[0], True) + leg((cx - 2, cy - 6), feet[1], False)), True, 1, STAG, HIDE)

    def branches(side):  # up from the brow, and back, and a point of it forward for each
        base = (x - 4 + side * 2, y + 7)
        out, at, way = [], base, 1.9 + up + side * 0.22
        for i in range(5):
            to = (at[0] + np.cos(way) * 8.5, at[1] + np.sin(way) * 8.5)
            out.append((*at, *to, 2.3 - i * 0.28, 2.0 - i * 0.28))
            point = way - 1.0 - i * 0.05
            out.append((*to, to[0] + np.cos(point) * (11 - i), to[1] + np.sin(point) * (11 - i), 1.6, 0.7))
            at, way = to, way - 0.2
        return out

    paste(image, furred(less(branches(-1)), True, 5, STAG, HORN), 0, 0)
    body = [(hx, hy, cx, cy, 13, 15.5), (hx - 5, hy + 4, hx - 15, hy + 1, 4, 1.5), (cx + 4, cy + 5, x - 6, y - 2, 12, 6.5), (cx + 6, cy - 2, x - 7, y - 7, 9, 4),
            (x - 4, y, x + 4, y - 2, 6.4, 5.4), (x + 4, y - 3, x + 16, y - 8 - up * 2, 4.8, 3), (x - 7, y + 4, x - 15, y + 7, 2.4, 1)]
    paste(image, furred(less(body + leg((hx, hy - 2), feet[2], True) + leg((cx + 2, cy - 5), feet[3], False)), False, 2 + k, STAG, HIDE), 0, 0)
    paste(image, furred(less(branches(1)), False, 6, STAG, HORN), 0, 0)
    at = (STAG[1] - int((y + 1) * SMALLER), STAG[0] // 2 + int((x + 3) * SMALLER))
    image[at[0] - 1 : at[0] + 2, at[1] - 1 : at[1] + 2] = (*EYE, 255)
    if opened_:
        turn = k * np.pi / 2
        sways = [(2.6 - i * 0.48 + np.sin(turn + i * 1.3) * 0.1, (1.7, 1.5, -1.3, -1.6, -1.9)[i] + np.sin(turn + i * 1.9) * 0.5, 0.7, (48, 60, 66, 60, 46)[i]) for i in range(5)]
        each = [(-5 + (i - 2) * 3.4, 42, *one, 4.4) for i, one in enumerate(STAG_ARMS.get(doing, sways))]
        each += [(-5, 41, way, 0, 0, 17, 4.8) for way in (0.0, np.pi)]
        paste(image, tendrils(each, turn, STAG), 0, 0)
    return image


LOOK = {  # one frame's size, and how many of each
    "ooze": ((OOZE_W, OOZE_H), dict(lie=6, slide=4, gather=4, rise=3, spent=2), ooze),
    "crawler": ((CRAWL_W, CRAWL_H), dict(crawl=4, stare=2, fall=1, down=2), crawler),
    "wolf": ((WOLF_W, WOLF_H), {"sit": 2, "prowl": 4, "crouch": 2, "spring": 1, "skid": 1, "reel": 1, "shake": 2, "tear": 3, "open-prowl": 4, "open-crouch": 2, "open-spring": 1, "open-skid": 1, "open-reel": 1, "lash-back": 2, "lash": 2, "slack": 2, "howl": 1},
             lambda doing, k: opened(doing, k) if doing in UNDER or doing == "open-prowl" else wolf(doing, k)),
    "hands": ((HANDS_W, HANDS_H), {"wait": 4, "reach": 2, "hold": 2, "spent": 2}, hands),
    "shred": ((18, 18), {"turn": 4}, shred),
    "stag": (STAG, {"stand": 1, "walk": 4, "scrape": 2, "charge": 3, "stuck": 2, "reel": 1, "open-walk": 4, "open-scrape": 2, "open-charge": 3, "open-stuck": 2, "open-reel": 1, "open-stand": 2}, stag),
    "turned": (TURNED, {"turn": 3, "dive": 2}, turned),
}
PACE = {"dive": 0.06, "wait": 0.28, "reach": 0.16, "hold": 0.1, "turn": 0.11, "lie": 0.2, "slide": 0.09, "gather": 0.07, "rise": 0.05, "spent": 0.4, "crawl": 0.07, "stare": 0.2, "down": 0.3, "sit": 0.9, "prowl": 0.14, "crouch": 0.16, "shake": 0.07, "tear": 0.16, "open-prowl": 0.14, "open-crouch": 0.16, "lash-back": 0.12, "lash": 0.08, "slack": 0.3}


DOWN = {"wolf": 4, "stag": 3}  # so many rows, for a sheet that would be too wide


def names(kind):
    return [f"{doing}-{k}" for doing, many in LOOK[kind][1].items() for k in range(many)]


def pictures():
    out = {}
    for kind, (_, frames, draw) in LOOK.items():
        made = [draw(doing, k) for doing, many in frames.items() for k in range(many)]
        across = len(made) // DOWN.get(kind, 1)
        out[kind] = np.concatenate([row(made[k : k + across]) for k in range(0, len(made), across)]), names(kind)
    return out


__all__ = ["DARK", "DEEP", "EDGE", "LOOK", "PACE", "names", "pictures"]
