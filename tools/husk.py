"""Draws what was in the miller's dog, and the dog while it comes up.

It is put together as it goes, by `chase.decay`: a body, a head with a face that
comes open, and eight arms of two lengths and a hand, so that it can take hold of
whatever there is. Everything faces right. The arms lie along, from the left.
"""

import math

import numpy as np
from PIL import Image

import dog
import forgotten
from forgotten import DARK, DEEP, PLATE, PLATE_LOW, SHINE, WET
from ink import RIM, drawn, tendrils
from pixels import blank, paste, rgb

INK = (5, 6, 14)
MAW, GUM, TOOTH, TOOTH_LOW = rgb("2a0b1c"), rgb("5c1a35"), rgb("f2ecdf"), rgb("a79fb4")
CRACK = rgb("2b2f4a")


def black(inside, seed=1, far=False):
    """Wet, and black all through: an edge to it, and light lying where it bulges."""
    image = blank(inside.shape[1], inside.shape[0])
    near = np.pad(inside, 1)
    up, down, left, right = near[:-2, 1:-1], near[2:, 1:-1], near[1:-1, :-2], near[1:-1, 2:]
    image[inside] = (*INK, 255)
    if far:
        return image
    edge = inside & ~(up & down & left & right)
    image[edge] = (*DEEP, 255)
    image[inside & ~up] = (*RIM, 255)
    lit = np.pad(inside & ~up, 1)[:-2, 1:-1] & inside
    glint = np.repeat(np.random.default_rng(seed).random((inside.shape[0], inside.shape[1] // 3 + 1)) < 0.34, 3, axis=1)[:, : inside.shape[1]]
    image[lit & glint] = (*SHINE, 255)
    image[inside & ~up & glint] = (*WET, 255)
    return image


BODY = (104, 72)


def body(doing, k):
    """Drawn out thin: its hips, next to no waist, a cage of ribs, and shoulders that the neck goes in between."""
    wide, tall = BODY
    turn = k * math.pi / 2
    sway = math.sin(turn) * 1.6
    if doing == "limp":
        spine = [(-32, 26 - k), (-14, 31), (6, 36), (24, 30)]
    elif doing == "low":
        spine = [(-33, 32 + sway), (-14, 35), (6, 40), (26, 34)]
    elif doing == "high":  # all of it drawn up, and about to come down
        spine = [(-27, 26), (-15, 38 + k), (2, 50 + k), (21, 50)]
    else:
        spine = [(-33, 37 + sway), (-14, 38 - sway * 0.6), (5, 45), (25, 39 + sway * 0.6)]
    thick = (6.6, 3.9, 11, 7.4)
    limbs = [(*spine[i], *spine[i + 1], thick[i], thick[i + 1]) for i in range(3)]
    along = lambda of, t: of[min(2, int(t))] + (of[min(2, int(t)) + 1] - of[min(2, int(t))]) * (t - min(2, int(t)))  # noqa: E731
    xs, ys = [p[0] for p in spine], [p[1] for p in spine]
    # Its back is all knuckles.
    for i in range(12):
        t = i / 11 * 3
        x, y, r = along(xs, t), along(ys, t), along(thick, t)
        limbs.append((x, y + r - 0.6, x - 2, y + r + 2.2 + (i % 3 == 1) * 1.6, 2.1, 0.7))
    # And what hangs from it, in strings.
    for at, long_ in ((-31, 15), (-25, 8), (-3, 9), (3, 17), (10, 12), (17, 20), (23, 9)):
        swing = math.sin(turn + at)
        y = np.interp(at, xs, ys) - np.interp(at, xs, thick) + 2
        limbs += [(at, y, at - 1 + swing, y - long_ * 0.5, 2.0, 0.6), (at - 1 + swing, y - long_ * 0.5, at - 2 + 2 * swing, y - long_, 0.6, 1.0)]
    image = tendrils([(xs[0] - 3, ys[0], way + 0.16 * sway, bend, 0.5, long_, 3.6) for way, bend, long_ in ((3.0, 0.8, 24), (3.5, 1.1, 22), (4.0, 0.5, 18))], turn, BODY)
    inside = drawn(limbs, BODY)
    paste(image, black(inside, 3 + k), 0, 0)
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall - v - 0.5
    # Ribs, as if something had been drawn in tight over them; and between them, only dark.
    for i in range(6):
        at = -4 + i * 4.4
        mid = np.interp(at, xs, ys)
        bow = at + 3.4 * np.sin(np.clip((y - mid + 9) / 16, 0, 1) * math.pi)
        far = abs(i - 2.5)
        rib = (np.abs(x - bow) < 0.8) & (y < mid + 6.5 - far) & (y > mid - 8.5 + far * 1.5)
        image[rib & inside] = (*(WET if doing == "high" else RIM), 255)
    return image


HEAD = (64, 64)


def head(doing, k):
    """A face with nothing on it. It opens down the middle, and there is somewhere behind it."""
    wide, tall = HEAD
    v, u = np.mgrid[0:tall, 0:wide]
    x, y = u + 0.5 - wide / 2, tall / 2 - v - 0.5
    apart = {"shut": 0, "split": 2 + k * 3.5, "scream": (12, 15, 13.5)[k % 3]}[doing]
    lean = apart * 0.032
    crown = [(-4, 1, 1, 1, 12, 11.5), (-3, 9, -14, 17, 5, 0.6), (-1, 10, -6, 23, 4, 0.6), (-8, 3, -19, 8, 5, 0.6), (-7, -5, -17, -9, 5, 0.6), (-3, -9, -9, -20, 4, 0.5)]
    shift = [(a, b + tall / 2, c, d + tall / 2, e, f) for a, b, c, d, e, f in crown]
    image = black(drawn(shift, HEAD), 9 + k)
    if apart > 4:  # the inside of it
        hole = np.hypot(x / (apart * 0.95), y / (14 + apart * 0.35)) < 1
        image[hole] = (*GUM, 255)
        image[np.hypot(x / (apart * 0.8), y / (12.5 + apart * 0.3)) < 1] = (*MAW, 255)
        image[np.hypot(x / (apart * 0.52), y / (9 + apart * 0.2)) < 1] = (*INK, 255)
    for side in (-1, 1):
        c, s = math.cos(lean * side), math.sin(lean * side)
        px, py = x - side * apart * 0.86, y
        qx, qy = px * c - py * s * 0.6, px * s * 0.6 + py * c
        plate = (np.hypot(qx / 9.6, qy / 13.4) < 1) & (qx * side > -0.4)
        image[np.hypot(qx / 11, qy / 14.8) < 1] = np.where((qx * side > -1.4)[np.hypot(qx / 11, qy / 14.8) < 1][:, None], (*INK, 255), image[np.hypot(qx / 11, qy / 14.8) < 1])
        image[plate] = (*PLATE_LOW, 255)
        image[plate & (np.hypot((qx + 1.3) / 8.2, (qy - 1.4) / 11.4) < 1)] = (*PLATE, 255)
        # Two hollows, where somebody has pushed a thumb in.
        for r, tone in ((2.5, PLATE_LOW), (1.5, CRACK)):
            image[plate & (np.hypot((qx - side * 4.2) / r, (qy - 2.6) / (r * 1.25)) < 1)] = (*tone, 255)
        if apart > 4:  # its teeth are along the two edges, and they fit
            for j in range(9):
                at = -10.5 + j * 2.6 + (side > 0) * 1.3
                long_ = (5.6 if j % 3 == 1 else 3.8) * min(1, apart / 9) * (1 - abs(at) / 17)
                tooth = (np.abs(qy - at) < 1.15 * np.clip(1 + (qx * side) / max(long_, 0.1), 0, 1)) & (qx * side <= 0) & (qx * side > -long_)
                image[tooth] = (*(TOOTH if j % 2 else TOOTH_LOW), 255)
    if doing == "shut":
        line = np.abs(x - 0.7 * np.sin(y * 0.9)) < 0.5
        image[line & (np.abs(y) < 12)] = (*CRACK, 255)
    if doing == "scream" or (doing == "split" and k):  # threads of it, between
        for j, at in enumerate((-9, -3.5, 4, 9.5)):
            sag = at - 2.2 * (1 - (x / max(apart, 1)) ** 2) + math.sin(k * 2 + j)
            image[(np.abs(y - sag) < 0.6) & (np.abs(x) < apart * 0.8)] = (*INK, 255)
    return image


UPPER, LOWER = (56, 14), (64, 12)


def length(which):
    """One length of an arm, lying along, from a knob to a knob."""
    far = which.startswith("far")
    upper = which.endswith("upper")
    wide, tall = UPPER if upper else LOWER
    m = tall / 2
    end = wide / 2 - 4
    limbs = [(-end, m, 0, m, 3.6, 2.5), (0, m, end, m, 2.5, 3.9)] if upper else [(-end, m, -end + 12, m, 3.9, 2.3), (-end + 12, m, end, m, 2.3, 1.7)]
    if upper:
        limbs += [(end - 2, m + 1, end - 9, m + 5.6, 2, 0.5), (-4, m - 1, -8, m - 5, 1.6, 0.5)]
    else:
        limbs += [(-end + 1, m + 1, -end - 2, m + 5, 2, 0.5), (2, m - 1, -3, m - 4.6, 1.4, 0.5)]
    return black(drawn(limbs, (wide, tall)), 5, far)


HAND = (36, 28)


def hand(doing, k=0):
    """Too many joints, and not the same number of fingers as anybody."""
    wide, tall = HAND
    if doing == "plant":  # down, by the tips of them
        limbs = [(0, 9, 0, 12, 3, 2.2)]
        for x, high in ((-13, 9), (-7.5, 11), (5, 11.5), (11.5, 9.5), (15.5, 6.5)):
            limbs += [(0, 9, x * 0.62, high, 2, 1.5), (x * 0.62, high, x, 0.6, 1.5, 0.6)]
    elif doing == "reach":  # all of them out ahead
        limbs = [(-12, 14, -7, 14, 2.4, 3.2)]
        for i, way in enumerate((1.05, 0.5, 0.05, -0.45, -1.05)):
            kx, ky = -6 + math.cos(way) * 10, 14 + math.sin(way) * 9
            limbs += [(-7, 14, kx, ky, 2, 1.5), (kx, ky, kx + math.cos(way * 0.25 - 0.1) * (11 if i % 2 else 9), ky + math.sin(way * 0.25 - 0.35) * 8, 1.5, 0.5)]
    else:  # shut on something
        limbs = [(-12, 14, -5, 14, 2.4, 3.6)]
        for way in (0.9, 0.4, -0.1, -0.6):
            kx, ky = -5 + math.cos(way) * 9, 14 + math.sin(way) * 9
            limbs += [(-5, 14, kx, ky, 2.2, 1.7), (kx, ky, kx - 2, ky - 7, 1.7, 0.7)]
    return black(drawn(limbs, HAND), 7 + k)


def strand():
    """What it still hangs by: thick at the ends, and next to nothing in the middle."""
    return black(drawn([(-22, 4, -6, 4, 3, 0.9), (-6, 4, 8, 4, 0.9, 0.8), (8, 4, 22, 4, 0.8, 2.6)], (48, 8)), 2)


STAIN = (64, 18)


def stain(k):
    """It comes up between the boards, and it boils."""
    x = np.arange(STAIN[0]) + 0.5 - STAIN[0] / 2
    high = 1.2 + 3.4 * np.sqrt(np.clip(1 - (x / 30) ** 2, 0, 1))
    for i, at in enumerate((-19, -8, 3, 13, 22)):
        high = np.maximum(high, (4 + 9 * abs(math.sin(k * 1.05 + i * 1.9))) * np.sqrt(np.clip(1 - ((x - at) / (4.4 + i % 2)) ** 2, 0, 1)))
    v, _ = np.mgrid[0 : STAIN[1], 0 : STAIN[0]]
    return black(((STAIN[1] - v - 0.5) < high[None, :]) & (np.abs(x)[None, :] < 30), 4 + k)


CLOSING = (160, 270)


def closing():
    """What is at the edge of the eye with it that near: it comes in from the side it is on."""
    wide, tall = CLOSING
    v, u = np.mgrid[0:tall, 0:wide]
    rng = np.random.default_rng(8)
    y = np.arange(tall)
    base = 20 + 9 * np.sin(y * 0.045 + 1) + 6 * np.sin(y * 0.11 + 2)
    for at in rng.uniform(0, tall, 26):
        base = np.maximum(base, rng.uniform(44, 132) * np.clip(1 - np.abs(y - at - 0) / rng.uniform(6, 15), 0, 1) ** 1.7)
    image = blank(wide, tall)
    inside = u < base[:, None]
    soft = np.clip((base[:, None] + 16 - u) / 30, 0, 1)
    image[..., :3] = INK
    image[..., 3] = np.where(inside, 246, (soft * 120 * ((u + v) % 2)).astype(np.uint8))
    near = np.pad(inside, 1)
    image[inside & ~near[:-2, 1:-1]] = (*DEEP, 250)
    return image


TORN = (96, 80)


def turned_about(image, angle, pivot):
    """The same, turned about `pivot`, a pixel for a pixel."""
    tall, wide = image.shape[:2]
    v, u = np.mgrid[0:tall, 0:wide]
    dx, dy = u - pivot[0], v - pivot[1]
    c, s = math.cos(angle), math.sin(angle)
    x, y = np.rint(pivot[0] + dx * c - dy * s).astype(int), np.rint(pivot[1] + dx * s + dy * c).astype(int)
    ok = (x >= 0) & (x < wide) & (y >= 0) & (y < tall)
    out = np.zeros_like(image)
    out[ok] = image[y[ok], x[ok]]
    return out


def torn(doing, k):
    """The dog, with something coming up. Its head is thrown back as far as it goes, and then its jaws go further than that."""
    wide, tall = TORN
    light, plain, shade, _, pale = dog.FUR["cold"]
    at = lambda x, y: (x + 16, y + 32)  # noqa: E731  as `dog.dog` has them
    image = blank(wide, tall)
    gag = doing == "gag"
    body_, chest = (((25, 24 - k), (37, 27 + k)) if gag else ((24, 27), (36, 23 - k * 0.6)))
    feet = ((14, 11), (20, 17), (38, 43), (43, 49)) if gag else ((14, 8), (20, 14), (37, 42), (42, 49))
    # All of it but its head.
    rest = dog.dog("cold", body=body_, chest=chest, head=(-60, -60), legs=feet, tail=((10, 24), (4, 35)), eye="shut", squash=1.0 if gag else 1.04)
    paste(image, rest, 16, 32)
    hx, hy = at(*((48, 36 + k * 2) if gag else (44 - k, 9 - k)))
    neck = blank(wide, tall)
    cx, cy = at(chest[0] + 2, chest[1] - 2)
    for i in range(9):  # and its throat, with what is in it
        t = i / 8
        swell = 1 + (0.4 * math.exp(-(((t - (0.2 + k * 0.3)) / 0.22) ** 2)) if not gag or k else 0)
        dog.shaggy(neck, cx + (hx - cx) * t, cy + (hy - cy) * t, 7.6 * swell, 7.2 * swell, (light, plain, shade), i, 0.08)
    paste(image, dog.outline(neck, dog.LINE["cold"]), 0, 0)
    up, down = ((0.35, 0.95 + k * 0.25) if gag else ((-1.1, -0.1), (-1.6, 0.15), (-1.95, 0.5))[k])
    long_ = 1.0 if gag else 1.3
    jaw = blank(wide, tall)
    dog.shaggy(jaw, hx + 7 * long_, hy + 1.5, 7 * long_, 2.6, (light, plain, shade), 1, 0.05)
    for j in range(5):
        dog.rect(jaw, round(hx + 4 + j * 2.6 * long_), round(hy) - 3 + (j < 4), 1, 3 - (j < 4), (255, 255, 255))
    jaw = turned_about(jaw, -down, (hx, hy + 1))
    top = blank(wide, tall)
    dog.shaggy(top, hx - 1, hy - 3, 7.6, 6.6, (light, plain, shade), 6, 0.07)
    dog.shaggy(top, hx + 8 * long_, hy - 2.8, 7 * long_, 3.6, (pale, pale, light), 5, 0.05)
    dog.rect(top, round(hx + 13 * long_), round(hy - 7), 4, 4, dog.LINE["cold"])
    for j in range(5):
        dog.rect(top, round(hx + 4 + j * 2.6 * long_), round(hy), 1, 4 if j == 4 else 2, (255, 255, 255))
    dog.rect(top, round(hx), round(hy - 6), 4, 3, rgb("e9ffff"))  # wide open, all white
    top = turned_about(top, -up, (hx, hy))
    ear = blank(wide, tall)
    dog.line(ear, hx - 5, hy - 3, hx - 12, hy + (3 if gag else 8), shade, 5)
    dog.line(ear, hx - 5, hy - 3, hx - 11, hy + (2 if gag else 7), plain, 2)
    # Between them there is nothing to be seen.
    v, u = np.mgrid[0:tall, 0:wide]
    way = np.arctan2(v - hy, u - hx)
    open_ = (way > up - 0.1) & (way < down + 0.1) & (np.hypot(u - hx, v - hy) < 12 * long_)
    for part in (jaw, top, ear):
        paste(image, dog.outline(part, dog.LINE["cold"]), 0, 0)
    there = open_ & ~((image == 255).all(axis=-1)) & (np.hypot(u - hx, v - hy) < (10 if gag else 11))
    inner = (way > up + 0.22) & (way < down - 0.18)
    image[there & inner] = (*MAW, 255)
    image[there & inner & (np.hypot(u - hx, v - hy) < 8.5)] = (*INK, 255)
    for j in range(3 if gag else 0):  # it runs out of it
        x, y = hx + 9 + j * 2, hy + 9 + j
        dog.rect(image, round(x), round(y), 1, 4 + j * 3 + k * 3, INK)
    # In the colours it has been painted in since.
    for was, now in (("f1fbff", "b1e6f8"), ("bfe2f2", "80b4d6"), ("86b9dc", "547cab"), ("5a86ba", "344b78"), ("22376e", "192043"), ("ffffff", "f4ffff")):
        image[(image[..., :3] == rgb(was)).all(axis=-1) & (image[..., 3] > 0)] = (*rgb(now), 255)
    return image


SHEETS = {
    "husk-body": (dict(go=8, low=2, high=2, limp=1), body),
    "husk-head": (dict(shut=1, split=3, scream=3), head),
    "husk-hand": (dict(plant=3, reach=3, grip=3), hand),
    "husk-stain": (dict(boil=6), lambda _, k: stain(k)),
    "dog-torn": (dict(gag=2, wide=3), torn),
}
WARM = "dog-torn-warm"


def miller(there):
    """Who it was, until he is painted: what is left of him when he comes out, and himself.

    He is the one with flour on his cap, who has his hand out to the wheel, and the other is the tall ones, made small."""
    tall = [Image.fromarray(one) for one in np.hsplit(there["forgotten"], len(forgotten.NAMES))]

    def small(name, up=1.0):
        w, h = SMALL
        one = tall[forgotten.NAMES.index(name)].resize((42, max(2, round(h * up))), Image.Resampling.NEAREST)
        out = Image.new("RGBA", SMALL)
        out.paste(one, ((w - 42) // 2, h - one.height))
        return np.array(out)

    left = [small("spent-0", 0.15), small("spent-1", 0.45), small("spent-0", 0.75), small("spent-1"), *(small(f"stand-{k}") for k in range(3)), small("draw-0"), small("draw-1")]
    head = there["awake-baker"][:24]
    up, down = there["awake-look-up"].copy(), there["awake-watcher"].copy()
    up[:23], down[:31] = 0, 0
    up[:23], down[8:31] = head[:23], head[:23]
    return {"miller-dark": np.hstack(left), "awake-miller": np.hstack([up] + [down] * MILLER["awake-miller"]["kneel"])}


def warmed(torn, whole):
    """The dog while that goes back in, which has thawed by then: every colour of it is what the same place on the whole dog is once it is warm.

    `whole` is the sheet of the dog: cold on top, half, and warm at the bottom. What is not the dog's own colour, or next to it, stays."""
    tall = len(whole) // 3
    cold, warm = whole[:tall].reshape(-1, 4), whole[2 * tall :].reshape(-1, 4)
    collar = (warm[:, 1] > warm[:, 0]) & (warm[:, 1] > 80)
    both = (cold[:, 3] > 0) & (warm[:, 3] > 0) & ~collar
    becomes = {}
    for was in np.unique(cold[both][:, :3], axis=0):
        there, many = np.unique(warm[both & (cold[:, :3] == was).all(axis=1)][:, :3], axis=0, return_counts=True)
        becomes[tuple(int(c) for c in was)] = there[many.argmax()]
    out, known = torn.copy(), np.array(list(becomes))
    for one in np.unique(torn[torn[..., 3] > 0][:, :3], axis=0):
        far = np.abs(known - one.astype(int)).sum(axis=1)
        if far.min() < 24:
            out[(torn[..., :3] == one).all(axis=-1) & (torn[..., 3] > 0), :3] = becomes[tuple(int(c) for c in known[far.argmin()])]
    return out


PACE = {"go": 0.06, "plant": 0.095, "reach": 0.075, "grip": 0.12, "low": 0.1, "high": 0.12, "scream": 0.05, "boil": 0.07, "rises": 0.25, "shakes": 0.34, "shrinks": 0.2, "stand": 0.5, "kneel": 0.31}
# Who it was, at the end of it: what is left of him when he comes out, and himself. `miller` has who stands in for him.
MILLER = {"miller-dark": dict(rises=4, shakes=3, shrinks=2), "awake-miller": dict(stand=1, kneel=4)}
SMALL = 48, 53  # one of him, as long as he is black


def names(kind):
    return [f"{doing}-{k}" for doing, many in (MILLER[kind] if kind in MILLER else SHEETS[kind][0]).items() for k in range(many)]


def pictures():
    sheets = {kind: (np.concatenate([draw(doing, k) for doing, many in frames.items() for k in range(many)], axis=1), names(kind)) for kind, (frames, draw) in SHEETS.items()}
    alone = {f"husk-{far}{which}": length(f"{far}{which}") for far in ("", "far-") for which in ("upper", "lower")}
    sheets[WARM] = sheets["dog-torn"]  # coloured last, once whatever is painted has been taken in
    return {**alone, "husk-strand": strand(), "husk-closing-left": closing(), "husk-closing-right": closing()[:, ::-1]}, sheets


__all__ = ["DARK"]
