"""What they are all drawn with: fur on whoever it is, and the black in them, which is smooth, and drawn out to nothing."""

import numpy as np

from pixels import blank, rgb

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


def finger_hand(x, y, way, open_, size=1.0):
    """One hand on the end of something: where the wrist is, which way it goes, and how far its fingers are apart."""
    out = [(x, y, x + np.cos(way) * 3 * size, y + np.sin(way) * 3 * size, 2 * size, 2.3 * size)]
    for i in range(4):
        to = way + (i - 1.5) * open_
        k = (x + np.cos(way) * 3 * size + np.cos(to) * 3.4 * size, y + np.sin(way) * 3 * size + np.sin(to) * 3.4 * size)
        out += [(x + np.cos(way) * 2 * size, y + np.sin(way) * 2 * size, *k, 1.1, 0.95), (*k, k[0] + np.cos(to - 0.25) * 3.4 * size, k[1] + np.sin(to - 0.25) * 3.4 * size, 0.95, 0.6)]
    return out


def drawn(limbs, size):
    """Black, out of limbs as `shape` has them."""
    wide, tall = size
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall - v - 0.5
    inside = np.zeros((tall, wide), bool)
    for ax, ay, bx, by, ra, rb in limbs:
        dx, dy = bx - ax, by - ay
        along = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
        inside |= np.hypot(x - ax - along * dx, y - ay - along * dy) < ra + (rb - ra) * along
    return inside
