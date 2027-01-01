"""More of those nobody remembers, by themselves: the swollen one, and what it throws up; the bulge; the folded one.
What they do is in `lurking.decay`."""

import numpy as np

from forgotten import PLATE, PLATE_LOW
from ink import drawn, finger_hand, inked, tendrils
from pixels import paste


def plate(image, x, y, wide=2, tall=3):
    """A bit of a face, by the middle of it. X is from the middle of the picture, and Y from the floor."""
    u, v = image.shape[1] // 2 + int(x), image.shape[0] - int(y)
    image[v - tall : v + tall, u - wide : u + wide] = (*PLATE, 255)
    image[v + tall - 1, u - wide : u + wide] = (*PLATE_LOW, 255)
    return image


SWOLLEN = (88, 80)


def swollen(doing, k):
    """Round, and too full. It has legs, of a kind; there is hardly room for them under it, and something goes round in there."""
    wide, tall = SWOLLEN
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall - v - 0.5
    way = {"waddle": k * np.pi / 2, "heave": k * 1.3, "spit": 0.4, "full": k * 1.9}[doing]
    lean, fat, high = {"waddle": (np.sin(way) * 2.5, 20, 23), "heave": (-4 - k * 2, 21 + k * 2, 25 + k), "spit": (6, 18, 20), "full": (0, 28 + k * 2, 30 + k)}[doing]
    at = high + 4
    round_ = np.arctan2(y - at, x - lean)
    edge = 1 + 0.05 * np.sin(round_ * 3 + way) + 0.04 * np.sin(round_ * 5 - way * 1.4) + (0.07 * np.sin(round_ * 7 + way * 2) if doing == "full" else 0)
    inside = np.hypot((x - lean) / fat, (y - at) / high) < edge
    step = np.sin(way) * 2.5 if doing == "waddle" else 0
    inside |= drawn([(-9, 12, -13, 2 + max(0, step), 5, 4), (9, 12, 13, 2 + max(0, -step), 5, 4), (-13, 2 + max(0, step), -18, 1.4 + max(0, step), 2.4, 1.2), (13, 2 + max(0, -step), 18, 1.4 + max(0, -step), 2.4, 1.2)], SWOLLEN)
    # It runs down off it, and hangs there.
    for i, off in enumerate((-15, -6, 4, 14)):
        inside |= drawn([(lean + off, 10, lean + off + 0.5, 4 + (i * 3 + k * 2) % 5, 2.4, 0.9)], SWOLLEN)
    if doing in ("heave", "spit"):  # all of that wants out the same way
        mouth = (lean + fat * 0.55, at + high * 0.5)
        inside |= drawn([(*mouth, mouth[0] + (4 if doing == "heave" else 12), mouth[1] + (4 if doing == "heave" else 9), 9, 5 if doing == "heave" else 7)], SWOLLEN)
    image = inked(inside)
    # What can be seen in under the skin of it, where that is thinnest.
    dim = (26, 30, 58, 255)
    for i in range(3 if doing != "full" else 5):
        a = way * 0.5 + i * 2.1
        bulge = np.abs(np.hypot((x - lean - np.cos(a) * fat * 0.45) / 7, (y - at - np.sin(a) * high * 0.4) / 5.5) - 1) < 0.16
        image[bulge & inside & (y > at + np.sin(a) * high * 0.4)] = dim
    plate(image, lean + fat * 0.42, at + high * 0.35, 2, 3)
    if doing == "full":
        plate(image, lean - fat * 0.4, at + high * 0.1, 2, 2)
        plate(image, lean - 2, at - high * 0.3, 1, 2)
    return image


GOO = (36, 22)


def goo(doing, k):
    """What one of them has thrown up. As long as it lies there it is not to be walked in."""
    if doing == "fly":
        back = [(-2 - i * 3.4, 11 + np.sin(i * 1.7 + k * 2) * 1.5, -3 - i * 3.4, 11, 4.6 - i * 1.1, 3.8 - i * 1.1) for i in range(4)]
        return inked(drawn([(3, 11, 5, 11, 6 - k * 0.6, 5.2 + k * 0.6), *back], GOO))
    turn = k * np.pi / 2
    limbs = [(-13 + i * 3, 0.4, -12 + i * 3, 0.4, 2.4 + np.sin(i * 1.9 + turn) * 0.9, 2.4) for i in range(9)]
    if doing == "lie":
        limbs += [(x, 1, x + np.sin(turn + i) * 1.5, high * max(0.25, np.sin(turn + i * 2.2)), 2, 0.6) for i, (x, high) in enumerate(((-8, 9), (-1, 12), (6, 8)))]
    else:  # going
        limbs = limbs[2 + k * 2 : 7 - k]
    return inked(drawn(limbs, GOO))


BULGE = (48, 72)


def bulge(doing, k):
    """Hanging, by what it has of a thread, from up under there: the roof is at the top of the picture."""
    _, tall = BULGE
    long, fat = {"hang": ((20, 24, 27, 24)[k], (8, 8.6, 9.2, 8.6)[k]), "swell": (34 + k * 6, 11 + k * 1.5), "fall": (0, 11)}[doing]
    if doing == "fall":
        return plate(inked(drawn([(0, 14, 0, 20, 12, 9), (0, 20, 1, 44, 7, 0.6), (-7, 16, -11, 32, 3, 0.5), (7, 16, 10, 35, 3, 0.5)], BULGE)), 0, 12, 2, 3)
    low = tall - long
    limbs = [(-20, tall, 20, tall, 3, 3), (-12, tall, 12, tall, 5, 5), (0, tall, 0, low + fat, 5 if doing == "hang" else 3, 2.6), (0, low + 2, 0, low - 2, fat, fat * 0.92)]
    limbs += [(x, tall, x + 0.5, tall - high - (k * 3 + i * 2) % 5, 2, 0.7) for i, (x, high) in enumerate(((-15, 7), (-8, 12), (9, 10), (16, 6)))]
    image = inked(drawn(limbs, BULGE))
    if doing == "swell":  # somebody is looking out
        plate(image, 0, low - 3, 2 + k, 3)
    return image


FOLDED = (128, 112)


def folded(doing, k):
    """A black stick, leant on the wall, until whoever it was has gone by. It is mostly elbows."""
    if doing == "lean":
        image = inked(drawn([(-3, 0, 1, 52, 1.9, 1.6), (-1, 0, 2.6, 46, 1.5, 1.2), (1, 52, 2.4, 57, 2.6, 1.4)], FOLDED))
        if k:  # it is only a stick
            image[112 - 54, 64 + 1 : 64 + 3] = (*PLATE, 255)
        return image
    if doing == "unfold":
        up = (40, 58, 74)[k]
        open_ = (0.3, 0.65, 1.0)[k]
        hands = [(8 + 20 * open_, up + 12 * open_), (-8 - 22 * open_, up + 6 * open_)]
        elbows = [(6 + 22 * open_, up - 12), (-6 - 18 * open_, up + 18 * open_)]
        knees, feet = [(7 + 12 * open_, up * 0.52), (-5 - 12 * open_, up * 0.5)], [(5 + 7 * open_, 1), (-4 - 9 * open_, 1)]
        head = (4 + 5 * open_, up + 7)
        hip, chest = (0, up * 0.55), (2, up)
    elif doing == "slash":  # all of one arm, down over there
        up, hip, chest, head = 60, (0, 38), (12, 58), (22, 62)
        hands, elbows = ([(34, 88), (-26, 66)], [(26, 72), (-10, 74)]) if k == 0 else ([(58, 4), (-30, 70)], [(38, 42), (-12, 76)])
        knees, feet = [(17, 28), (-16, 30)], [(14, 1), (-22, 1)]
    else:  # stuck: how far out that was
        up, hip, chest, head = 46, (-2, 32), (11, 45), (22, 41 - k * 2)
        hands, elbows = [(58, 3), (-18, 12)], [(37, 34 + k), (-8, 33)]
        knees, feet = [(16, 24), (-17, 26)], [(13, 1), (-22, 1)]
    limbs = [(*hip, *chest, 3, 4), (*chest, *head, 2.2, 2.4), (head[0], head[1], head[0] + 2, head[1] + 1, 4.8, 4.2)]
    for hand, elbow in zip(hands, elbows):
        limbs += [(*chest, *elbow, 2.5, 1.9), (*elbow, *hand, 1.9, 1.5), *finger_hand(*hand, np.arctan2(hand[1] - elbow[1], hand[0] - elbow[0]), 0.3, 1.9)]
    for knee, foot in zip(knees, feet):
        limbs += [(*hip, *knee, 2.6, 2), (*knee, *foot, 2, 1.4), (*foot, foot[0] + 5, 0.9, 1.5, 0.8)]
    image = inked(drawn(limbs, FOLDED))
    paste(image, tendrils([(chest[0] - 2, chest[1], 2.6, 0.8, 0.5, 18, 2.4), (hip[0], hip[1], 3.4, 0.7, 0.5, 14, 2)], k, FOLDED), 0, 0)
    return plate(image, head[0] + 2, head[1] + 1, 2, 4)


LOOK = {
    "swollen": (SWOLLEN, {"waddle": 4, "heave": 2, "spit": 1, "full": 3}, swollen),
    "goo": (GOO, {"fly": 2, "lie": 4, "dry": 2}, goo),
    "bulge": (BULGE, {"hang": 4, "swell": 2, "fall": 1}, bulge),
    "folded": (FOLDED, {"lean": 2, "unfold": 3, "slash": 2, "stuck": 2}, folded),
}
PACE = {"waddle": 0.16, "heave": 0.14, "full": 0.07, "fly": 0.08, "dry": 0.2, "hang": 0.3, "swell": 0.13, "lean": 2.1, "unfold": 0.14, "slash": 0.09, "stuck": 0.4}
