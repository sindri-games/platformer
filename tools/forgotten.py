"""The ones nobody remembers: what stands behind the people when they have gone out.

They are the shape of somebody, with nobody in it: a hole in the light with a
pale edge, a smooth plate where there was a face, and arms that have been let
grow. The tall one is the same, and is what all of them come from.
"""

import numpy as np

from ink import drawn
from pixels import blank, paste, rgb

WIDE, TALL = 96, 96  # six tiles either way
BIG_WIDE, BIG_TALL = 192, 176  # twelve, and eleven
ARM_WIDE, ARM_TALL = 48, 192

DARK, DEEP, EDGE, PLATE, PLATE_LOW = (7, 8, 17), (15, 17, 33), (176, 196, 222), (232, 238, 246), (150, 166, 196)


def shape(wide, tall, limbs, plate=None, frays=10, seed=1):
    """Made of limbs, each (x, y, x, y, how thick at one end, and at the other), from the middle of the foot of it."""
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall - v - 0.5
    rng = np.random.default_rng(seed)
    inside = np.zeros((tall, wide), bool)
    for ax, ay, bx, by, ra, rb in limbs:
        dx, dy = bx - ax, by - ay
        along = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
        inside |= np.hypot(x - ax - along * dx, y - ay - along * dy) < ra + (rb - ra) * along
    # What it stands in has eaten into it.
    column = np.repeat(rng.random(wide // 3 + 1), 3)[:wide] * frays
    inside &= y > column
    image = blank(wide, tall)
    near = np.pad(inside, 1)
    rim = inside & ~(near[:-2, 1:-1] & near[2:, 1:-1] & near[1:-1, :-2] & near[1:-1, 2:])
    fold = np.sin(x * 0.55 + y * 0.12 + seed) > 0.72
    image[inside] = (*DARK, 255)
    image[inside & fold & (y > frays)] = (*DEEP, 255)
    low = np.clip(y / max(frays * 2.2, 1), 0, 1)
    image[rim & (rng.random(rim.shape) < 0.25 + 0.75 * low)] = (*EDGE, 255)
    if plate:
        px, py, rx, ry = plate
        r = ((x - px) / rx) ** 2 + ((y - py) / ry) ** 2
        image[r <= 1] = (*PLATE_LOW, 255)
        image[((x - px + rx * 0.14) / (rx * 0.86)) ** 2 + ((y - py - ry * 0.12) / (ry * 0.86)) ** 2 <= 1] = (*PLATE, 255)
    return image


def standing(sway, seed):
    s = sway
    return shape(WIDE, TALL, [(0, 0, s, 44, 9, 6.5), (s, 44, s * 1.6, 50, 8, 3), (s * 1.6, 55, s * 1.8, 61, 5.4, 5), (s - 6, 45, -10 + s, 26, 2.4, 1.8), (-10 + s, 26, -9 + s * 0.5, 7, 1.8, 1.2),
                              (s + 6, 45, 10 + s, 27, 2.4, 1.8), (10 + s, 27, 11 + s * 0.4, 8, 1.8, 1.2)], (s * 1.7 + 1.4, 58, 3.7, 5), 12, seed)


def drawing(back, seed):
    """Facing right, and leaning away from it, with an arm drawn back."""
    b = back
    return shape(WIDE, TALL, [(-2, 0, -8 - b, 40, 10, 7), (-8 - b, 40, -9 - b, 47, 8, 3), (-8 - b, 50, -6 - b, 56, 5.4, 5), (-13 - b, 42, -27 - b, 50, 2.6, 2), (-27 - b, 50, -36 - b, 38, 2, 1.2),
                              (-3 - b, 41, 9, 36, 2.6, 2), (9, 36, 20, 41, 2, 1.1)], (-4.4 - b, 53, 3.6, 5), 12, seed)


def reaching(long_, seed):
    """All of it goes into the one arm."""
    return shape(WIDE, TALL, [(-40, 12, -8, 17, 1.5, 7), (-34, 22, -6, 20, 1, 6), (-8, 17, 9, 17, 8, 5), (9, 18, long_, 14, 3, 1.4), (6, 12, long_ - 9, 7, 2.4, 1), (10, 21, 17, 22, 5, 5)], (19, 21.5, 3.6, 4.8), 2, seed)


def bent(low, seed):
    """There is nothing left in it for a while."""
    return shape(WIDE, TALL, [(-9, 0, -5, 26 - low, 9, 8), (-5, 26 - low, 6, 32 - low * 1.5, 8, 5), (9, 30 - low * 2, 13, 27 - low * 2, 5.2, 5), (2, 28 - low, 10, 9, 2.4, 1.6), (10, 9, 19, 3, 1.6, 1.2), (-6, 26 - low, 2, 8, 2.4, 1.4)],
                 (15, 25.5 - low * 2, 3.6, 4.8), 7, seed)


def falling(seed):
    return shape(WIDE, TALL, [(0, 30, 0, 84, 7, 1), (0, 26, 0, 36, 6, 7), (-4, 30, -5, 4, 2.4, 1.2), (4, 30, 6, 7, 2.4, 1.2), (0, 19, 0, 25, 5, 5), (-5, 50, -10, 78, 1.8, 0.8), (5, 50, 8, 74, 1.8, 0.8)], (0, 20, 3.7, 5), 0, seed)


def looming(sway, seed):
    s = sway
    return shape(BIG_WIDE, BIG_TALL, [(0, 0, s, 96, 30, 22), (s, 96, s, 122, 30, 13), (s, 126, s * 1.5, 134, 7, 7), (s * 1.6, 145, s * 1.8, 153, 13, 11), (-24 + s, 112, -52, 70, 7, 4.5), (-52, 70, -44, 14, 4.5, 2.5), (24 + s, 112, 52, 70, 7, 4.5), (52, 70, 46, 16, 4.5, 2.5)],
                 (s * 1.8, 147, 9.5, 13), 26, seed)


def bowing(low, open_, seed):
    """Down over the fire, facing right: as if to say something to it."""
    y = low
    return shape(BIG_WIDE, BIG_TALL, [(-46, 0, -44, 66, 28, 24), (-44, 66, -20, 78, 26, 16), (-20, 78, 4, 58 + y, 14, 7), (12, 44 + y, 18, 36 + y, 13, 11), (-40, 76, -66, 44, 6, 4), (-66, 44, -58, 6, 4, 2.4), (-22, 74, -6, 34, 6, 4), (-6, 34, 2, 5, 4, 2.4)],
                 (20 + open_, 38 + y, 10 + open_, 12), 24, seed)


def arm(open_, seed):
    """Down from above, with a hand on it like a rake."""
    o = open_
    fingers = [(k * 1.2, 22, k * (2.6 + o * 0.5), 10, 3, 2.2) for k in (-3, -1, 1, 3)] + [(k * (2.6 + o * 0.5), 10, k * (2.4 + o * 0.9), 0, 2.2, 1) for k in (-3, -1, 1, 3)]
    return shape(ARM_WIDE, ARM_TALL, [(0, 30, 2, 110, 5, 7), (2, 110, 0, 200, 7, 9), (0, 32, 0, 22, 5, 7), *fingers], None, 0, seed)


def over_the_edge():
    """Standing down there, against the rock, with its hands on the edge: that is three tiles up, and eight pixels to the right."""
    return shape(64, 80, [(-9, 0, -5, 42, 9, 6), (-5, 42, -3, 50, 7, 3), (-1, 57, 0, 62, 5.6, 5), (-3, 44, 5, 52, 2.4, 1.8), (5, 52, 11, 50, 1.8, 1.4), (-8, 44, -2, 54, 2.2, 1.6),
                          *[(10, 50, 13 + k, 49.4 - k * 0.2, 1.4, 0.9) for k in (0, 3, 6)]], (2, 59.5, 3.8, 5.2), 12, 21)


def footprint():
    """Somebody's, and not a hare's: a heel and a sole, pressed into the snow, with the light on the far side of it."""
    out = blank(12, 5)
    dark, deep, light = ((*rgb(c), 255) for c in ("37427f", "1f2757", "f2f5ff"))
    out[0, 1:3] = out[0, 5:11] = dark
    out[1, 0:4] = out[1, 5:12] = deep
    out[2, 0:4] = out[2, 5:12] = deep
    out[3, 1:3] = out[3, 6:11] = dark
    out[4, 1:3] = out[4, 6:10] = light
    return out


WET, SHINE = (38, 44, 74), (150, 168, 206)
THIN = (88, 100, 148)  # where there is so little of it that it has to be seen on bark as well


def wet(inside, seed, rim=WET):
    """What they leave: black, with a little light lying on it where it bulges."""
    image = blank(inside.shape[1], inside.shape[0])
    near = np.pad(inside, 1)
    up, left, right = near[:-2, 1:-1], near[1:-1, :-2], near[1:-1, 2:]
    image[inside] = (*DARK, 255)
    image[inside & (~left | ~right)] = (*DEEP, 255)
    image[inside & ~up] = (*rim, 255)
    rng = np.random.default_rng(seed)
    image[inside & ~up & (rng.random(inside.shape) < 0.3)] = (*SHINE, 255)
    return image


PHASES = 6


def pool(k):
    """Lying on the ground, and not quite still: now and then a finger of it comes up, and feels about."""
    wide, tall = 48, 16
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall - v - 0.5
    turn = k / PHASES * 2 * np.pi
    high = 5.2 * np.sqrt(np.clip(1 - (x / 23) ** 2, 0, 1)) + 0.8 * np.sin(x * 0.7 + turn) * (np.abs(x) < 20)
    inside = y < high
    for at, lean, phase in ((-9, 1.5, 0), (6, -2, 2.4), (13, 1, 4.1)):
        long_ = 3 + 8 * max(0, np.sin(turn + phase))
        inside |= (np.abs(x - at - lean * y / 8 * np.sin(turn + phase)) < 3.2 - y / (long_ + 3) * 2.6) & (y < long_ + 3)
    return wet(inside, 3)


def drips(k, wide=32, tall=30, seed=5):
    """Hung over whatever it is on, by the top of it, and running down."""
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[0:tall, 0:wide]
    x = u + 0.5 - wide / 2
    over = 1 - (x / (wide / 2)) ** 2
    top = 4 - 4 * np.clip(over, 0, 1) ** 0.5 + 0.7 * np.sin(x * 0.8 + 1)
    inside = (v >= top) & (v < top + 4 + 4 * np.clip(over, 0, 1)) & (over > 0.03)
    for i in range(wide // 6):
        at = (i + 0.5) * 6 - wide / 2 + rng.uniform(-1, 1)
        long_ = rng.uniform(0.3, 0.9) * tall * (1 - (at / (wide / 2)) ** 2 * 0.5)
        now = long_ * (0.82 + 0.18 * np.sin(k / PHASES * 2 * np.pi + i * 1.9))
        bulb = np.hypot(x - at, v - now) < 1.9
        inside |= ((np.abs(x - at) < 0.8 + 3.4 * np.exp(-np.clip(v - 5, 0, 99) / 3.5)) & (v > 5) & (v < now)) | bulb
    return wet(inside, seed)


HAND = (36, 52)


def fingers(k=0):
    """A hand laid flat against something, as it is seen from the side that is not there. What has touched is the heel of it,
    the pad under each finger, and every joint by itself; and there is a joint more in each than there ought to be."""
    limbs = [(-3.2, 15, 1.5, 13.5, 2.6, 3.4), (-3.8, 19.5, 3.8, 20.5, 2.3, 2.5), (-1, 16, 2, 19, 2.6, 2.6)]
    for i, (sx, sy, way, long_) in enumerate(((-5.8, 15.5, 2.5, 4.3), (-4.8, 23.6, 1.9, 5.6), (-1.5, 24.9, 1.65, 6.4), (1.9, 24.8, 1.42, 6.1), (5, 23.2, 1.08, 5.0))):
        x, y, to = sx, sy, way
        for j, thick in enumerate((1.5, 1.35, 1.2, 1.05)[: 3 if i == 0 else 4]):
            limbs.append((x, y, x + np.cos(to) * (long_ - 2.9), y + np.sin(to) * (long_ - 2.9), thick, thick * 0.85))
            x, y = x + np.cos(to) * long_, y + np.sin(to) * long_
            to += (0.1 if way > 1.6 else -0.1) + (0.12 * np.sin(k / PHASES * 2 * np.pi + i * 1.3) if j else 0)
        # And what it has at the end of it has scratched.
        limbs.append((x - np.cos(to) * 1.6, y - np.sin(to) * 1.6, x + np.cos(to) * 1.4, y + np.sin(to) * 1.4, 0.6, 0.5))
    return limbs


def hand_print(k, dry=False):
    """Where it has leant on something: it still runs, or it has dried in."""
    wide, tall = HAND
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall - v - 0.5
    inside = drawn(fingers(0 if dry else k), HAND)
    for i, (at, top, long_) in enumerate(((-4.5, 13, 5), (-0.5, 12, 11), (3.5, 12, 7), (-4.9, 24, 2), (5, 23, 3))):
        long_ *= 0.45 if dry else 0.82 + 0.18 * np.sin(k / PHASES * 2 * np.pi + i * 1.7)
        end = top - long_
        inside |= (np.abs(x - at) < 0.9) & (y > end) & (y < top)
        inside |= np.hypot(x - at, y - end) < (0.6 if dry or i > 2 else 1.4)
    return left_dry(inside, 6) if dry else wet(inside, 6, THIN)


def left_dry(inside, seed):
    """Long ago: it has sunk in and come off in places, and there is no light on it."""
    image = blank(inside.shape[1], inside.shape[0])
    near = np.pad(inside, 1)
    edge = inside & ~(near[:-2, 1:-1] & near[2:, 1:-1] & near[1:-1, :-2] & near[1:-1, 2:])
    image[inside] = (*DEEP, 255)
    image[edge] = (*DARK, 255)
    image[inside & ~near[:-2, 1:-1]] = (*THIN, 255)
    gone = np.random.default_rng(seed).random(inside.shape)
    image[inside & (gone < np.where(edge, 0.22, 0.1))] = 0
    return image


TRACKS = (96, 15)


def tracks(k, dry=False):
    """Over the ground, three of them to a stretch: hands, one after the other, going to the right, and nothing between them that could be a foot."""
    wide, tall = TRACKS
    v, u = np.mgrid[0:tall, 0:wide]
    inside = np.zeros((tall, wide), bool)
    for i, (at, low, way) in enumerate(((14, 5.5, 1), (46, 9.5, -1), (78, 6, 1))):
        x, y = u + 0.5 - at, tall - v - 0.5 - low
        for across, along, across1, along1, ra, rb in fingers(0 if dry else k + i * 2):
            ax, ay, bx, by = (along - 27) * 0.74, across * 0.38 * way, (along1 - 27) * 0.74, across1 * 0.38 * way
            dx, dy = bx - ax, by - ay
            part = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
            inside |= np.hypot((x - ax - part * dx) * 0.95, (y - ay - part * dy) * 1.55) < (ra + (rb - ra) * part) * 0.82
    return left_dry(inside, 7) if dry else wet(inside, 7 + k)


def row(made):
    out = blank(sum(i.shape[1] for i in made), made[0].shape[0])
    x = 0
    for image in made:
        paste(out, image, x, 0)
        x += image.shape[1]
    return out


NAMES = ["stand-0", "stand-1", "stand-2", "draw-0", "draw-1", "reach-0", "reach-1", "spent-0", "spent-1", "fall-0"]
BIG_NAMES = ["loom-0", "loom-1", "bow-0", "bow-1", "blow-0", "hurt-0"]


BLACK = {"hand": hand_print, "tracks": tracks, "pool": pool, "drips": drips, "lamp": lambda k: drips(k, 24, 34, 9)}

DRIES = ("hand", "tracks")  # those that are somewhere it was a long time ago as well


def pictures():
    small = [standing(-1.5, 1), standing(0, 2), standing(1.5, 3), drawing(0, 4), drawing(4, 5), reaching(41, 6), reaching(46, 7), bent(0, 8), bent(3, 9), falling(10)]
    big = [looming(-2, 11), looming(2, 12), bowing(0, 0, 13), bowing(-3, 1, 14), bowing(-6, 4, 15), looming(9, 16)]
    return {"footprint": footprint(), "over-the-edge": over_the_edge()}, {"forgotten": (row(small), NAMES), "forgotten-tall": (row(big), BIG_NAMES), "forgotten-arm": (row([arm(0, 17), arm(4, 18)]), ["over-0", "down-0"]),
           **{f"black-{kind}": (row([make(k) for k in range(PHASES)] + ([make(0, dry=True)] if kind in DRIES else [])), [f"still-{k}" for k in range(PHASES)] + (["dry"] if kind in DRIES else [])) for kind, make in BLACK.items()}}
