"""The last of them: the stilts, the veil, and the mouths; and a bear and a fox that one of them has got into.
What they do is in `looming.decay` and `beasts.decay`."""

import numpy as np

from forgotten import PLATE, PLATE_LOW
from ink import EYE, drawn, furred, inked, tendrils
from pixels import blank, paste, rgb
from shades import plate

STILTS, LEG, FOOT = (72, 56), (14, 96), (40, 16)


def stilts(doing, k):
    """What there is on top of two legs like that. It is not much."""
    low = {"stride": 30 + k, "looks": 26, "down": 15 - k}[doing]
    limbs = [(-9, low, 9, low + 1, 8, 9), (-15, low + 2, 15, low + 2, 4, 4), (6, low, 15, low - (9 if doing == "looks" else 3), 5, 5.5)]
    image = tendrils([(x, low - 4, -np.pi / 2 + np.sin(k * 2.1 + i) * 0.2, np.sin(k * 1.7 + i * 2) * 0.9, 0.6, long, 2) for i, (x, long) in enumerate(((-10, 19), (-4, 25), (2, 22), (-14, 12)))], k, STILTS)
    paste(image, inked(drawn(limbs, STILTS)), 0, 0)
    return plate(image, 17, low - (9 if doing == "looks" else 3), 2, 4)


def leg(_, k):
    """One length of it, upright, with a knob at each end."""
    return inked(drawn([(0, 4, 0.8, 30, 3.4, 1.8), (0.8, 30, -0.6, 64, 1.8, 1.9), (-0.6, 64, 0, 92, 1.9, 3.4), (1, 30, 3.4, 27, 1.4, 0.5), (-1, 66, -3.4, 63, 1.4, 0.5)], LEG))


def foot(_, k):
    return inked(drawn([(0, 9, 0, 6, 3.4, 4.4), *((0, 5, x, 0.8, 3, 0.7) for x in (-17, -9, 2, 11, 18))], FOOT))


VEIL = (88, 76)


def veil(doing, k):
    """A sheet, and somebody's shape under it."""
    wide, tall = VEIL
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall - v - 0.5
    if doing == "hang":  # by two corners of it, as washing does; what is in there has its face to it
        top = tall - 3 - 5 * np.cos(np.clip(x / 22, -1, 1) * np.pi / 2)
        hem = 16 + 3 * np.sin(x * 0.45 + k * 1.1) + 3 * np.sin(x * 0.17 + 2)
        inside = (np.abs(x) < 20 + 1.5 * np.sin(y * 0.2 + k)) & (y < top) & (y > hem)
    elif doing == "fall":  # all of it let out
        top = 50 - (x / 9) ** 2 * (0.7 - k * 0.2)
        inside = (np.abs(x) < 38 - k * 3) & (y < top) & (y > top - 22 - 5 * np.sin(x * 0.5 + k * 2))
    else:  # on somebody
        round_ = np.arctan2(y - 14, x)
        inside = (np.hypot(x / 17, (y - 13) / 15) < 1 + 0.09 * np.sin(round_ * 5 + k * 2.1)) & (y > 0)
    fold = inside & (np.sin(x * (0.55 if doing == "hang" else 0.8) + np.sin(y * 0.09 + k * 0.5) * 1.4) > 0.9)
    if doing == "hang":  # as white as anything is that hangs there; but for the hem
        image = blank(wide, tall)
        image[inside] = (*rgb("666280"), 255)
        image[fold] = (*rgb("4c4866"), 255)
        image[inside & (np.sin(x * 0.55 + np.sin(y * 0.09 + k * 0.5) * 1.4 + 0.9) > 0.9)] = (*rgb("7e7a98"), 255)
        up = hem + 5 + 4 * np.sin(x * 0.7 + 1) + 5 * np.maximum(0, np.sin(x * 0.33 + 2))
        image[inside & (y < up)] = (5, 6, 14, 255)
        image[inside & (y > 70 - 2)] = (*rgb("4c4866"), 255)
    else:
        image = inked(inside)
        image[fold] = (28, 32, 62, 255)
    if doing == "hang":  # a brow, and where the eyes and the mouth would be
        for px, py, rx, ry in ((-5, 50, 3, 2.4), (5, 50, 3, 2.4), (0, 40, 3.2, 4.5 + k)):
            hollow = np.hypot((x - px) / rx, (y - py) / ry) < 1
            image[hollow & inside] = (*rgb("383450"), 255)
            image[hollow & inside & (np.hypot((x - px) / rx, (y - py + 1.2) / ry) >= 1)] = (*rgb("26223a"), 255)
    return image


DARK = (480, 270)


def veiled(_, k):
    """What can be seen from under it."""
    wide, tall = DARK
    v, u = np.mgrid[0:tall, 0:wide]
    far = np.hypot(u + 0.5 - wide / 2, (v + 0.5 - tall / 2) * 1.1)
    thread = ((u + v) % 2 == 0) | (v % 4 == 0)
    image = blank(wide, tall)
    image[..., :3] = (4, 5, 12)
    image[..., 3] = np.where(far > 46, 250, np.where(far > 34, np.where(thread, 236, 190), np.where(far > 24, np.where(thread, 150, 90), 40)))
    return image


MOUTHS = (80, 60)
HEADS = ((-22, 9, 6.5), (-7, 10, 7.5), (10, 9, 7), (24, 8, 5.5), (-14, 24, 6.5), (3, 26, 7.5), (17, 22, 6), (-3, 41, 6.5), (9, 39, 5))


def mouths(doing, k):
    """A heap of them, and all they have is a mouth each."""
    wide, tall = MOUTHS
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall - v - 0.5
    shakes = (0, 1, -1)[k] if doing == "call" else 0
    image = inked(drawn([(-20, 3, 20, 3, 6, 6), (-16, 12, 16, 12, 10, 9), (-8, 26, 10, 25, 11, 9), (-3, 38, 7, 37, 7, 6), *((px, 2, px * 1.25, 0.8, 4, 1) for px in (-26, 26, -30, 31))], MOUTHS))
    for i, (px, py, r) in enumerate(HEADS):
        px += shakes * (-1) ** i
        face = np.hypot((x - px) / (r * 0.82), (y - py) / r) < 1
        image[face] = (*PLATE, 255)
        image[face & (np.hypot((x - px) / (r * 0.82), (y - py - 1.3) / r) >= 1)] = (*PLATE_LOW, 255)
        wide_ = {"still": (0.34, 0.1 + 0.08 * ((k + i) % 2)), "call": (0.46, 0.55 + 0.1 * ((k + i) % 3)), "hush": (0.2, 0.06)}[doing]
        image[np.hypot((x - px) / (r * wide_[0]), (y - py + r * 0.2) / (r * wide_[1] + 0.3)) < 1] = (5, 6, 14, 255)
    return image


HIDE = [rgb(c) for c in ("1d1a2c", "36304a", "54496a", "77688a", "a596b4")]
BEAR = (184, 132)
BEAR_ARMS = {"rear": ((2.9, 0.4, 0.5, 60), (2.6, 0.5, 0.6, 70), (2.3, 0.6, 0.6, 72), (2.0, 0.8, 0.5, 62), (1.7, 1.0, 0.5, 50)),
             "swipe": ((2.5, -2.4, 0.3, 84), (2.2, -2.3, 0.3, 92), (1.9, -2.2, 0.3, 90), (1.6, -2.0, 0.3, 80), (2.8, 1.4, 0.5, 46))}


def bear(doing, k):
    """More of it than there is doorway. Facing right."""
    opened = doing.startswith("open-")
    doing = doing.removeprefix("open-")
    if doing == "sleep":
        return _asleep(k)
    feet = [(-26, 0), (22, 0), (-36, 0), (30, 0)]
    hip, chest, head, jaw = (-26, 36), (18, 40), (48, 42), 0.0
    if doing == "walk":
        d = [(9, -8, -9, 8), (0, 0, 0, 0), (-9, 8, 9, -8), (0, 0, 0, 0)][k]
        high = [(0, 4, 0, 0), (4, 0, 0, 4), (0, 0, 4, 0), (0, 4, 4, 0)][k]
        feet = [(a + b, c) for (a, _), b, c in zip(feet, d, high)]
        head = (48, 40 + k % 2)
    elif doing == "rear":  # up on its hind legs, and one paw over its head
        feet, hip, chest, head, jaw = [(-10, 0), (38, 88), (-24, 0), (30, 104)], (-16, 32), (2, 72), (22, 94), 0.5
    elif doing == "swipe":
        feet, hip, chest, head, jaw = [(-12, 0), (40, 2), (-26, 0), ((62, 40), (56, 6))[k]], (-18, 32), (18, 50), (42, 56), 0.5
    elif doing == "roar":
        feet, hip, chest, head, jaw = [(-26, 0), (26, 0), (-36, 0), (34, 0)], (-26, 34), (18, 44), (46, 58 + k), 1.0
    elif doing == "reel":
        feet, hip, chest, head = [(-24, 0), (16, 0), (-34, 0), (26, 8)], (-28, 32), (12, 44), (34, 60)
    (hx, hy), (cx, cy), (x, y) = hip, chest, head

    def leg_(top, foot_, back):
        knee = ((top[0] + foot_[0]) / 2 + (-4 if back else 3), (top[1] + foot_[1]) / 2)
        return [(*top, *knee, 13 if back else 11, 9), (*knee, foot_[0], foot_[1] + 6, 8.6, 7), (foot_[0], foot_[1] + 4, foot_[0] + 7, foot_[1] + 3.4, 5, 4)]

    image = furred(leg_((hx + 5, hy - 4), feet[0], True) + leg_((cx - 2, cy - 4), feet[1], False), True, 1, BEAR, HIDE)
    near = furred([(hx, hy, cx, cy, 24, 25), (cx - 4, cy + 10, cx + 4, cy + 8, 17, 16), (cx + 4, cy + 4, x - 8, y, 19, 13), (x - 6, y + 1, x + 2, y, 13, 11),
                   (x + 2, y - 1 + jaw * 4, x + 16, y - 4 + jaw * 5, 8, 5), (x + 1, y - 6 - jaw * 3, x + 13, y - 8 - jaw * 7, 5, 3), (x - 8, y + 11, x - 9, y + 14, 4.4, 4),
                   *leg_((hx, hy - 2), feet[2], True), *leg_((cx + 2, cy - 4), feet[3], False)], False, 2 + k, BEAR, HIDE)
    paste(image, near, 0, 0)
    mid = (BEAR[1] - int(y + 3), BEAR[0] // 2 + int(x + 6))
    image[mid[0] - 1 : mid[0] + 1, mid[1] - 1 : mid[1] + 2] = (*EYE, 255)
    for fx, fy in (feet[3], feet[1]):
        for i in range(3):  # claws
            at = (min(BEAR[1] - 1, BEAR[1] - int(fy + 1.5)), BEAR[0] // 2 + int(fx + 9 + i * 1.5))
            if 0 <= at[0] and at[1] < BEAR[0]:
                image[at] = (*HIDE[4], 255)
    if jaw:
        for i in range(4):
            image[BEAR[1] - int(y - 6 + jaw * 3), BEAR[0] // 2 + int(x + 5 + i * 3)] = (*PLATE, 255)
    if opened:
        turn = k * np.pi / 2
        sways = [(2.7 - i * 0.45 + np.sin(turn + i * 1.3) * 0.1, (1.6, 1.4, -1.2, -1.5, -1.8)[i] + np.sin(turn + i * 1.9) * 0.5, 0.7, (50, 62, 68, 62, 48)[i]) for i in range(5)]
        back = ((hx + cx) / 2, (hy + cy) / 2 + 20)
        each = [(back[0] + (i - 2) * 5, back[1], *one, 6) for i, one in enumerate(BEAR_ARMS.get(doing, sways))]
        paste(image, tendrils([*each, (back[0], back[1] - 2, 0.1, 0, 0, 26, 7), (back[0], back[1] - 2, np.pi - 0.1, 0, 0, 26, 7)], turn, BEAR), 0, 0)
    return image


def _asleep(k):
    image = furred([(-24, 18, 16, 17 + k, 22, 20 + k), (16, 14, 38, 10, 15, 11), (38, 10, 54, 7, 7, 4.5), (32, 20, 31, 23, 4, 3.6), (-36, 8, -20, 7, 9, 8), (10, 6, 34, 4.6, 7, 5)], False, 4, BEAR, HIDE)
    image[BEAR[1] - 13, BEAR[0] // 2 + 42 : BEAR[0] // 2 + 46] = (*HIDE[0], 255)
    return image


PELT = [rgb(c) for c in ("4c2c3c", "8c4438", "c8683c", "ec9c5c", "fcdcb0")]
TIP = [rgb(c) for c in ("5a6890", "93a4c4", "c6d3e4", "f1f6fb", "ffffff")]
FOX = (80, 52)


def fox(doing, k):
    """Small, and all tail. Facing right."""
    if doing == "tail":  # the rest of it is down there
        lean = (-4, 5)[k]
        image = furred([(0, 0, lean * 0.5, 9, 3, 5), (lean * 0.5, 9, lean, 17, 5, 4)], False, 3, FOX, PELT)
        paste(image, furred([(lean, 18, lean * 1.4, 24, 3.8, 0.6)], False, 3, FOX, TIP), 0, 0)
        return image
    feet, hip, chest, head, tail, nose = [(-8, 0), (8, 0), (-12, 0), (11, 0)], (-9, 13), (7, 14), (17, 19), (-25, 13), -2.0
    if doing == "trot":
        d = [(5, -4, -5, 4), (0, 0, 0, 0), (-5, 4, 5, -4), (0, 0, 0, 0)][k]
        feet = [(x + a, (k + i) % 2 * 2) for i, ((x, _), a) in enumerate(zip(feet, d))]
        tail = (-25, 12 + k % 2 * 2)
    elif doing == "crouch":
        feet, hip, chest, head, tail = [(-6, 0), (11, 0), (-10, 0), (14, 0)], (-9, 12), (6, 7), (16, 9), (-22, 20 + k)
    elif doing == "leap":  # up, and over, and its nose the first of it
        feet, hip, chest, head, tail, nose = [(-9, 23), (12, 14), (-13, 21), (15, 12)], (-7, 31), (7, 28), (16, 20), (-22, 27), -7.0
    elif doing == "burst":
        feet, hip, chest, head, tail, nose = [(-12, 4), (10, 30), (-16, 2), (14, 32)], (-6, 17), (4, 30), (11, 39), (-16, 6), 3.0
    elif doing == "sit":
        feet, hip, chest, head, tail = [(-2, 0), (8, 0), (-6, 0), (11, 0)], (-6, 7), (5, 17), (12, 26), (-20, 4 + k * 2)
    (hx, hy), (cx, cy), (x, y) = hip, chest, head

    def leg_(top, foot_, back):
        knee = ((top[0] + foot_[0]) / 2 + (-2 if back else 1), (top[1] + foot_[1]) / 2)
        return [(*top, *knee, 3, 1.6), (*knee, *foot_, 1.6, 1.3)]

    image = furred(leg_((hx + 1, hy - 1), feet[0], True) + leg_((cx - 1, cy - 2), feet[1], False), True, 1, FOX, PELT)
    paste(image, furred([(hx, hy, cx, cy, 5, 5.6), (cx, cy, x - 2, y, 5, 4), (hx - 2, hy, *tail, 3, 5), (x - 1, y, x + 2, y - 0.5, 4.4, 3.6), (x + 2, y - 1, x + 9, y - 1 + nose * 0.7, 2.6, 0.8),
                         (x - 3, y + 3, x - 4, y + 10, 2.4, 0.6), (x, y + 3, x + 0.5, y + 10, 2.4, 0.6), *leg_((hx, hy), feet[2], True), *leg_((cx, cy - 1), feet[3], False)], False, 2 + k, FOX, PELT), 0, 0)
    paste(image, furred([(*tail, tail[0] - 7, tail[1] + (tail[1] - hy) * 0.3, 4, 0.6)], False, 3, FOX, TIP), 0, 0)
    at = (FOX[1] - int(y + 1), FOX[0] // 2 + int(x + 2))
    image[at[0], at[1] : at[1] + 2] = (*EYE, 255)
    return image


LOOK = {
    "stilts": (STILTS, {"stride": 2, "looks": 1, "down": 2}, stilts),
    "stilt-leg": (LEG, {"leg": 1}, leg),
    "stilt-foot": (FOOT, {"foot": 1}, foot),
    "veil": (VEIL, {"hang": 3, "fall": 2, "on": 3}, veil),
    "veiled": (DARK, {"dark": 1}, veiled),
    "mouths": (MOUTHS, {"still": 2, "call": 3, "hush": 1}, mouths),
    "bear": (BEAR, {"sleep": 2, "walk": 4, "rear": 1, "swipe": 2, "roar": 2, "reel": 1, "open-walk": 4, "open-rear": 1, "open-swipe": 2, "open-roar": 2, "open-reel": 1}, bear),
    "fox": (FOX, {"trot": 4, "crouch": 2, "leap": 1, "tail": 2, "burst": 1, "sit": 2}, fox),
}
PACE = {"stride": 0.3, "looks": 0.5, "on": 0.09, "still": 0.5, "call": 0.07, "sleep": 1.3, "roar": 0.08, "trot": 0.09, "tail": 0.22}
