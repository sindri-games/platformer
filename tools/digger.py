"""What listens under the Buried Wood: a mole as big as a bed, with a star for a face.

The dark of it is velvet, and has no eyes. Everything it knows, it knows with its
nose and its hands. What it does is in `assets/scripts/digger.decay`."""

import math

import numpy as np

from pixels import blank, ellipse, line, outline, put, rgb, strip
from scenes import LOAM, PX, WARM, clips, flecks, light, script, sprite, thing

WIDE, TALL = 96, 80
FUR = [rgb(c) for c in ("1d1926", "2a2436", "3a3249", "51475f")]
SKIN = [rgb(c) for c in ("8c4a5c", "c9788a", "f0aeb4", "ffd8d6")]
CLAW, INK = rgb("f4ead2"), rgb("110d18")
NAMES = ["out-0", "out-1", "burst", "daze", "sits-0", "sits-1"]


def fur(image, cx, cy, rx, ry, seed):
    """A heap of it, lit from over the left, and brushed downwards."""
    rng = np.random.default_rng(seed)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if u * u + v * v > 1:
                continue
            lit = -u * 0.6 - v * 0.9 + math.sin(x * 1.9 + y * 0.35) * 0.16 + (rng.random() - 0.5) * 0.3
            put(image, x, y, FUR[3 if lit > 0.82 else 2 if lit > 0.35 else 1 if lit > -0.45 else 0])


def star(image, cx, cy, wide, turn=0.0):
    """The nose: a ring of fingers, feeling for whoever it is."""
    for k in range(11):
        a = turn + k / 11 * math.tau
        far = wide * (1 + 0.16 * math.sin(k * 2.4 + turn * 5))
        for step in range(3, int(far) + 1):
            bend = a + 0.25 * math.sin(step * 0.3 + k + turn * 4)
            thick = 1.5 - step / far * 0.6
            ellipse(image, cx + math.cos(bend) * step, cy + math.sin(bend) * step * 0.92, thick, thick, SKIN[2 if step > far * 0.6 else 1])
        put(image, cx + math.cos(a + 0.25 * math.sin(far * 0.3 + k + turn * 4)) * far, cy + math.sin(a) * far * 0.92, SKIN[3])
    ellipse(image, cx, cy, 3.6, 3.3, SKIN[1])
    for side in (-1.4, 1.4):
        put(image, cx + side, cy, SKIN[0])


def hand(image, x, y, side, up):
    """Broad as a spade, and turned out. `up` is how far round it is held."""
    ellipse(image, x, y, 6.6, 5.2, SKIN[0])
    ellipse(image, x - 0.6, y - 0.8, 5.6, 4.2, SKIN[1])
    ellipse(image, x - 1.4, y - 1.8, 2.8, 1.8, SKIN[2])
    for k in range(5):
        a = -math.pi / 2 * up + side * (k - 1.2) * 0.33 + (0 if up else (0 if side > 0 else math.pi))
        x0, y0 = x + math.cos(a) * 5.4, y + math.sin(a) * 4.4
        line(image, x0, y0, x + math.cos(a) * 12, y + math.sin(a) * 10.5, CLAW, 2)


def shut_eyes(image, cx, cy):
    for side in (-1, 1):
        for i in range(3):
            put(image, cx + side * 7 + i - 1, cy + (1 if i == 1 else 0), INK)


def digger(doing):
    image = blank(WIDE, TALL)
    x, ground = WIDE / 2, TALL
    if doing.startswith("sits"):
        fur(image, x, ground - 17, 21, 18, 3)
        fur(image, x, ground - 36, 14, 13, 4)
        ellipse(image, x, ground - 13, 11, 10, FUR[2])
        for side in (-1, 1):
            ellipse(image, x + side * 13, ground - 3, 7, 3.2, SKIN[1])
            for k in range(3):
                line(image, x + side * (15 + k * 2), ground - 3, x + side * (18 + k * 2), ground - 1, CLAW)
        outline(image, INK)
        for side in (-1, 1):  # its hands together, like somebody waiting to be told
            ellipse(image, x + side * 5.5, ground - 19, 6, 4.4, SKIN[1])
            ellipse(image, x + side * 5, ground - 20.4, 3.4, 1.8, SKIN[2])
            for k in range(4):
                line(image, x + side * (3 + k * 2.4), ground - 16, x + side * (1.6 + k * 2.2), ground - 12, CLAW)
        up = 2 if doing == "sits-1" else 0
        shut_eyes(image, x, ground - 41 - up)
        star(image, x, ground - 34 - up, 8.5, 0.25 if up else 0.0)
        return image
    wide_open = doing == "burst"
    top = 47 if wide_open else 40
    # Up to its elbows; and the rest of it is still down there.
    fur(image, x, ground - 8, 21, 22, 5)
    fur(image, x, ground - top + 17, 16.5, 19, 6)
    lean = {"out-0": -3, "out-1": 3, "daze": 0, "burst": 0}[doing]
    outline(image, INK)
    if wide_open:
        # A mouth, under all of that, with a good deal in it.
        ellipse(image, x, ground - top + 21, 10, 10.5, INK)
        ellipse(image, x, ground - top + 24, 6, 5, SKIN[0])
        for k in range(6):
            for j in range(3 - abs(k % 2)):
                put(image, x - 7.5 + k * 3, ground - top + 13 + j + abs(k - 2.5) * 0.7, CLAW)
                put(image, x - 6.5 + k * 2.6, ground - top + 30 - j - abs(k - 2.5) * 0.8, CLAW)
        for side in (-1, 1):
            line(image, x + side * 14, ground - 16, x + side * 24, ground - 32, FUR[0], 8)
            line(image, x + side * 14, ground - 17, x + side * 23, ground - 32, FUR[1], 5)
            hand(image, x + side * 26, ground - 37, side, 1)
        star(image, x, ground - top + 8, 12.5, 0.4)
        return image
    for side in (-1, 1):
        hand(image, x + side * 25, ground - 5, side, 0)
    if doing == "daze":
        shut_eyes(image, x, ground - top + 9)
        star(image, x, ground - top + 19, 7, 1.0)
        ellipse(image, x + 3, ground - top + 29, 2.4, 4, SKIN[1])
        return image
    shut_eyes(image, x + lean, ground - top + 8)
    star(image, x + lean, ground - top + 15, 10.5, 0.2 * lean)
    return image


def mound():
    """What is to be seen of it when it is under: the grass, going up and down."""
    image = blank(48, 16)
    earth, green = [rgb(c) for c in ("2a1a18", "3d2720", "553629")], [rgb(c) for c in ("27502f", "4c8a3f", "86bd55")]
    for i in range(48):
        u = (i - 23.5) / 23
        high = round((1 - u * u) * 9 + math.sin(i * 1.3) * 0.9)
        for j in range(max(high, 0)):
            put(image, i, 15 - j, green[2 if j == high - 1 else 1] if j >= high - 2 else earth[2 if (i * 3 + j * 5) % 7 == 0 else 1 if (i + j) % 3 else 0])
    for i in (9, 17, 26, 35):
        line(image, i, 9, i + (2 if i < 24 else -2), 3, green[1])
    return outline(image, INK)


def ring():
    image = blank(64, 64)
    for y in range(64):
        for x in range(64):
            if 28.5 < math.hypot(x - 31.5, y - 31.5) <= 31:
                put(image, x, y, rgb("ffffff"))
    return image


def pictures():
    return {"digger-mound": mound(), "digger-ring": ring()}, {"digger": (strip([digger(n) for n in NAMES]), NAMES)}


def the_digger(level, name):
    """It, what is to be seen of it from above, and what it hears."""
    if not level.digger:
        return []
    (x, y), (left, right) = level.digger["at"], level.digger["ends"]
    earth = flecks("speck-puff", max=160, direction=90, spread=130, speed=6.5, lifetime=0.8, shape="box", shape_size=[1.8, 0.5], offset=[0, 0.4], gravity=[0, -13], drag=0.4, size=0.32, size_end=0.14, colors=LOAM)
    out = [thing("digger", {**sprite("digger.png#out-0", 6, 5, -1, oy=2.5 - PX), **clips("out-0", **{n: ([n], 1) for n in NAMES}), **light(WARM, 0, 6, 1.8), **script("digger", "DiggerBody", left=left, right=right)}, x, y),
           thing("digger-earth", earth, x, y),
           thing("digger-mound", sprite("digger-mound.png", 3, 1, 5, oy=0.5 - PX, tint=[1, 1, 1, 0]), x, y - 0.1), *name]
    return out + [thing(f"heard-{i}", {**sprite("digger-ring.png", 2, 2, 7, unlit=True, tint=[1, 1, 1, 0]), **script("digger", "Heard")}, x, y) for i in range(4)]
