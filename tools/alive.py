"""What is still about, and what has been woken: birds, the mill, smoke over
warm roofs, and the mountain once it has lain down."""

import math

import numpy as np

import eyes
from art import BAYER
from land import LINE, bare_tree
from pixels import blank, outline, paste, put, ramp, rgb, smooth_noise, strip
from props import IRON, WOOD_, Pen
from scenes import clips, DUST, flecks, light, PX, script, sprite, thing, WARM

BIRD = (26, 22)
FLOCKS = {  # body, wing, light on it, beak
    "crow": ("171a34", "0e1024", "4a5688", "7a6a5c"),
    "finch": ("d9c9a0", "9a7b5c", "fff0c8", "d98a4a"),
}


def bird(kind, pose, beat=0):
    body, wing, light, beak = map(rgb, FLOCKS[kind])
    p = Pen(*BIRD)
    small = kind == "finch"
    rx, ry = (4, 3) if small else (6, 4)
    x, y = 12, 3 + ry
    if pose == "fly":
        y = 10
    hx, hy = x + rx - 1, y + ry
    if pose == "peck":
        hx, hy = x + rx + 2, y - 2
    elif pose == "doze":  # as round as it can be made
        hx, hy, ry = x + 2, y + 1, ry + 1
    p.poly([(x - rx - 5, y - (0 if pose == "fly" else 2)), (x - rx + 3, y + 2), (x - rx + 3, y - 2)], wing)
    if pose != "fly":
        for leg in (-1, 2):
            p.line(x + leg, 0, x + leg, y - ry + 1, beak)
    p.oval(x, y, rx, ry, body)
    r = 2 if small else 3
    p.oval(hx, hy, r, r, body)
    if pose == "doze":
        p.rect(hx, hy, 2, 1, light)
    else:
        down = pose == "peck"
        p.line(hx + r, hy - down, hx + r + (1 if small else 3), hy - 1 - down * 2, beak, 1 if small else 2)
        p.rect(hx + 1, hy, 1, 1, light)
    if pose == "fly":
        reach = (9, 3, -7, 2)[beat]
        p.poly([(x - 4, y + 1), (x + 3, y + 1), (x - 3, y + reach)], wing)
        p.line(x + 3, y + 1, x - 3, y + reach, light)
    else:
        p.line(x - rx + 1, y + 1, x + 2, y - 1, wing, 3)
        p.line(x - 2, y + ry - 1, x + 2, y + ry - 1, light)
    return outline(np.array(p.image), LINE) if small else np.array(p.image)


POSES = [("sit", 0), ("peck", 0), ("doze", 0), *(("fly", i) for i in range(4))]
FRAMES = ["sit", "peck", "doze", "fly-0", "fly-1", "fly-2", "fly-3"]


# --- The mill -------------------------------------------------------------


def mill_house():
    """Five floors of flour once. Boards, over a foot of stone, and a hoist at the gable."""
    p = Pen(176, 216)
    for y in range(0, 40):
        for x in range(14, 160):
            row = y // 8
            seam = y % 8 == 0 or (x + row % 2 * 9) % 18 == 0
            p.rect(x, y, 1, 1, rgb("241f3a") if seam else rgb("3b3557") if ((x + row % 2 * 9) // 18 * 5 + row * 3) % 4 else rgb("4a4468"))
    for y in range(40, 140, 8):
        p.beam(16, y, 142, 8)
    for x in (12, 84, 154):
        p.beam(x, 38, 7, 104)
    p.poly([(4, 138), (87, 208), (170, 138)], rgb("33263a"))
    for y in range(142, 204, 7):
        half = int((208 - y) / 70 * 83)
        p.line(87 - half, y, 87 + half, y, WOOD_["d"])
    dark = rgb("0e0b18")
    p.rect(92, 0, 30, 44, dark)
    p.beam(88, 44, 38, 4)
    p.line(92, 0, 120, 43, WOOD_["d"], 2)
    for x, y in ((34, 62), (104, 74), (34, 106), (114, 106)):
        p.rect(x, y, 18, 20, dark)
        p.rect(x + 8, y, 2, 20, WOOD_["m"])
        p.rect(x, y + 9, 18, 2, WOOD_["m"])
        p.snow(x - 1, y - 2, 20, 4)
    p.rect(75, 148, 24, 28, dark)  # where the sacks went in
    p.beam(72, 145, 30, 4)
    p.beam(84, 184, 46, 5)
    p.line(127, 184, 127, 158, rgb("6b5a4c"))
    p.rect(123, 146, 9, 12, rgb("8c7a68"))
    p.line(4, 139, 87, 210, rgb("dfe6fb"), 9)
    p.line(87, 210, 170, 139, rgb("8d9bd0"), 9)
    return p.done()


def mill_alight():
    """Its windows, once somebody has."""
    p = Pen(176, 216)
    warm = rgb("ffb74a")
    for x, y in ((34, 62), (104, 74), (34, 106)):
        for a, b in ((x, 0), (x + 10, 0), (x, 11), (x + 10, 11)):
            p.rect(a, y + b, 8, 9, warm)
            p.rect(a, y + b, 8, 3, rgb("ff8a34"))
    return np.array(p.image)


def mill_wheel():
    """Sixteen paddles, three times as tall as whoever built it."""
    size = 152
    p = Pen(size, size)
    c = size / 2
    at = lambda r, a: (c + r * math.cos(a), c + r * math.sin(a))  # noqa: E731
    for k in range(16):
        a = k * math.tau / 16
        p.line(*at(55, a), *at(74, a), WOOD_["l"], 5)
        p.line(*at(56, a + 0.05), *at(74, a + 0.05), WOOD_["d"], 2)
    for k in range(8):
        a = k * math.tau / 8 + 0.2
        p.line(*at(4, a), *at(66, a), WOOD_["d"], 7)
        p.line(*at(4, a), *at(66, a), WOOD_["m"], 4)
    for r, k, w in ((68, "d", 8), (67, "m", 5), (50, "d", 6), (49, "m", 3)):
        p.arc(c, c, r, r, 0, 360, WOOD_[k], w)
    p.oval(c, c, 11, 11, IRON["d"])
    p.oval(c, c, 8, 8, IRON["m"])
    p.oval(c, c, 3, 3, IRON["h"])
    return p.done()


def wheel_ice():
    """What it stopped in."""
    p = Pen(152, 152)
    rng = np.random.default_rng(31)
    ice = [rgb("5d8fd0"), rgb("9cc6f2"), rgb("e4f4ff")]
    for r in (72, 52):
        for i in range(46):
            a = math.pi * (0.04 + 0.92 * rng.random())
            x, y = 76 + r * math.cos(a), 76 + r * math.sin(a) - 3
            for k in range(int(5 + rng.random() * 15)):
                wide = max(1, 3 - k // 5)
                p.rect(int(x), int(y) - k, wide, 1, ice[1] if k % 5 else ice[0])
            p.rect(int(x) - 1, int(y), 5, 2, ice[2])
    return np.array(p.image)


# --- The mountain, lain down ----------------------------------------------

EYES = (218, 366)  # by the pixel, from the left; and how high
EYES_UP = 112


def resting():
    """It has put its chin on the snow. The rest of it goes back a long way."""
    wide, tall = 896, 400
    rng = np.random.default_rng(81)
    x = np.arange(wide)
    dome = lambda at, high, half, flat: high * np.clip(1 - np.abs((x - at) / half) ** flat, 0, 1) ** 0.5  # noqa: E731
    head = dome(292, 226, 236, 2.4)
    back = np.maximum(dome(640, 296, 250, 2.0), dome(470, 190, 230, 2.0))
    rough = (smooth_noise(rng, wide, 30) - 0.5) * 22 + (smooth_noise(rng, wide, 8) - 0.5) * 9
    head, back = (np.where(line > 2, line + rough * np.clip(line / 90, 0, 1), 0) for line in (head, back))
    image = blank(wide, tall)
    ys, xs = np.mgrid[0:tall, 0:wide]
    up = tall - ys
    dither = BAYER[ys % 4, xs % 4]
    fold = smooth_noise(rng, wide * 2, 30)[(xs + up // 3) % (wide * 2)] + smooth_noise(rng, wide * 2, 9)[(xs + up // 2) % (wide * 2)] * 0.5

    def lay(line, tones, snow, bright, foot):
        solid = up <= line[None, :]
        deep = line[None, :] - up
        steep = np.clip(1 - up / 170, 0, 1)
        image[solid, :3] = tones[np.clip(np.floor(fold * 1.8 + dither * 0.9 - steep * 0.9 + 0.5), 0, 3).astype(int)][solid]
        white = solid & (deep < 8 + fold * 34 * np.clip(up / 160, 0.25, 1))
        white |= solid & (up > 40) & (fold + smooth_noise(rng, tall, 40)[:, None] * 0.8 + dither * 0.14 > 1.74)
        image[white, :3] = rgb(snow)
        image[white & (deep < 5), :3] = rgb(bright)
        image[solid, 3] = 255
        # Snow has blown up against the foot of it.
        drift = solid & (up < foot + smooth_noise(rng, wide, 50)[None, :] * 22 + dither * 4)
        image[drift, :3] = rgb(snow)
        return solid

    def grown(line, many, low, colour, light):
        for _ in range(many):
            at, y = int(12 + rng.random() * (wide - 24)), int(low + rng.random() * 240)
            high = int(17 + rng.random() * 20)
            if y > line[at] - 10 or line is head and min(math.hypot((at - e) / 62, (y + high / 2 - EYES_UP) / 40) for e in EYES) < 1:
                continue
            for k in range(high):
                reach = 0.8 + k * 0.24 + (k % 7) * 0.5
                for j in range(-int(reach), int(reach) + 1):
                    put(image, at + j, tall - y - high + k, rgb(light if j < -reach + 2 and k % 7 > 3 else colour))

    lay(back, ramp("2a4668", "33547a", "3f648a", "4c749a"), "8fb4cc", "bcd8e2", 6)
    grown(back, 210, 24, "1b3652", "8fb4cc")
    for at, lean, high in ((196, 0.5, 150), (384, -0.46, 142)):
        tree = bare_tree(rng, high, "16263f", lean)
        paste(image, tree, at - tree.shape[1] // 2, tall - int(head[at]) - high + 14)
    solid = lay(head, ramp("1c3352", "254263", "305274", "3d6386"), "9fc3d8", "d8eef2", 14)
    pit = np.minimum(*(np.hypot((xs - at) / 54, (up - EYES_UP) / 24) for at in EYES))
    image[solid & (pit < 1 - dither * 0.35), :3] = rgb("14263f")
    grown(head, 130, 30, "10203a", "a9cbdc")
    return image


def pictures():
    out = {"resting": resting(), "mill-house": mill_house(), "mill-alight": mill_alight(), "mill-wheel": mill_wheel(), "wheel-ice": wheel_ice()}
    return out, {kind: (strip([bird(kind, *pose) for pose in POSES]), FRAMES) for kind in FLOCKS}


# --- And where they are ---------------------------------------------------


def size_of(image):
    return image.shape[1] * PX, image.shape[0] * PX


def at_rest(x, y, scale=1.0, who="Rests", layer=-19, prefix="resting", **more):
    """The whole of it, by the middle of its head and the ground it lies on. Its eyes are shut."""
    w, h = size_of(resting())
    off = (w / 2 - 292 * PX)
    parts = [thing(prefix, {**sprite("resting.png", w, h, layer, ox=off, oy=h / 2, unlit=True), **script("alive", who, **more)}, x, y)]
    parts[0]["transform_3d"]["scale"] = [scale, scale, 1]
    parts += eyes.near(prefix, [((along - 292) * PX, EYES_UP * PX) for along in EYES], layer, prefix)
    parts.append(thing(f"{prefix}-breath", flecks("speck-puff", max=160, lifetime=4.5, lifetime_spread=0.4, speed=2.4, speed_spread=0.5, direction=90, spread=130, shape="box", shape_size=[7, 0.6], gravity=[0, 0.12], drag=0.7, size=0.9, size_end=2.8, layer=layer + 5,
                                                  colors=[[0.86, 0.93, 1, 0], [0.86, 0.93, 1, 0.2], [0.8, 0.88, 1, 0]]), 0, 1.4, parent=prefix))
    return parts


def about(level):
    """Everything here that is alive, or that has begun to go again."""
    out = []
    flock = "finch" if level.region == "meadow" else "crow"
    for i, b in enumerate(level.birds):
        kind = "finch" if b["when"] else flock
        out.append(thing(f"bird-{i}", {**sprite(f"{kind}.png#sit", BIRD[0] * PX, BIRD[1] * PX, 5 if b["when"] else 3, oy=BIRD[1] * PX / 2), **script("alive", "Bird", when=b["when"], nerve=2.6 if kind == "finch" else 4.2),
                                       **clips("sit", sit=(["sit"], 1), peck=(["peck", "sit", "peck", "sit"], 0.16), doze=(["doze"], 1), fly=([f"fly-{k}" for k in range(4)], 0.07)),
                                       **flecks("speck-puff", speed=1.4, lifetime=0.5, gravity=[0, -4], size=0.16, colors=DUST)}, b["x"], b["y"]))
    for i, s in enumerate(level.smokes):
        out.append(thing(f"smoke-{i}", {**script("alive", "Smoke", when=s["when"]), **flecks("speck-puff", rate=0, max=60, lifetime=6, lifetime_spread=0.3, speed=0.9, direction=84, spread=16, shape="box", shape_size=[0.7, 0.1], gravity=[0.1, 0.05], drag=0.15,
                                                                                            size=0.4, size_end=1.5, layer=-3, colors=[[0.78, 0.76, 0.9, 0], [0.74, 0.74, 0.9, 0.5], [0.66, 0.68, 0.88, 0]])}, s["x"], s["y"]))
    for wheel in level.wheels:
        w, h = size_of(mill_house())
        x, y = wheel["house"]
        key = dict(when=wheel["when"])
        out.append(thing("mill-house", sprite("mill-house.png", w, h, -7, oy=h / 2 - PX), x, y))
        out.append(thing("mill-alight", {**sprite("mill-alight.png", w, h, -6, oy=h / 2 - PX, unlit=True, tint=[1, 1, 1, 0]), **script("alive", "Alit", **key)}, x, y))
        w, h = size_of(mill_wheel())
        x, y = wheel["at"]
        out.append(thing("mill-wheel", {**sprite("mill-wheel.png", w, h, -5), **script("alive", "Wheel", **key)}, x, y))
        out.append(thing("wheel-ice", {**sprite("wheel-ice.png", w, h, -4, tint=[1, 1, 1, 0.9]), **script("alive", "WheelIce", **key), **flecks("speck-shard", max=90, lifetime=1.3, speed=2.5, gravity=[0, -13], shape="box", shape_size=[8, 7], size=0.32, size_end=0.1)}, x, y))
        out.append(thing("wheel-drip", flecks("speck-spark", max=60, lifetime=0.9, speed=0.8, direction=270, spread=40, shape="box", shape_size=[7, 1], gravity=[0, -14], size=0.12, size_end=0.1, layer=-4, colors=[[0.7, 0.9, 1, 0.9], [0.6, 0.85, 1, 0.5]]), x, y + 2))
    for i, (x, y) in enumerate(level.kilns):
        w, h = 150 * PX, 84 * PX
        out.append(thing(f"kiln-{i}", sprite("kiln.png", w, h, -4, oy=h / 2 - PX), x, y))
        out.append(thing(f"kiln-glow-{i}", {**sprite("kiln-glow.png", w, h, -3, oy=h / 2 - PX, unlit=True), **light(WARM, 1.5, 12, 1.4, 2.4), **script("alive", "Kiln"),
                                            **flecks(glow=True, max=60, lifetime=2.4, speed=1.0, direction=90, spread=40, shape="box", shape_size=[3, 1], offset=[0, 2], gravity=[0, 0.8], size=0.16)}, x, y))
        out.append(thing(f"kiln-smoke-{i}", flecks("speck-puff", playing=True, rate=5, max=90, lifetime=6, lifetime_spread=0.3, speed=1.1, direction=70, spread=14, shape="box", shape_size=[7, 0.4], gravity=[0.05, 0.12], drag=0.1,
                                                   size=0.4, size_end=1.5, layer=-2, colors=[[0.62, 0.66, 0.8, 0], [0.62, 0.68, 0.82, 0.3], [0.6, 0.68, 0.85, 0]]), x + 12, y + 14))
    for i, (x, y, wide) in enumerate(level.sifts):
        out.append(thing(f"sift-{i}", {**script("alive", "Sheds", up=0), **flecks("speck-puff", max=60, lifetime=1.6, speed=0.4, direction=270, spread=30, shape="box", shape_size=[wide, 0.2], gravity=[0, -6], drag=0.3, size=0.2, size_end=0.1, colors=DUST)}, x, y))
    for i, (x, y) in enumerate(level.knocks):
        out.append(thing(f"knock-{i}", {**script("rooms", "Knock"), **flecks("speck-puff", max=30, lifetime=0.9, speed=0.6, direction=270, spread=60, shape="box", shape_size=[1.4, 1.2], gravity=[0, -6], size=0.14, size_end=0.06, colors=DUST)}, x, y + 1.6))
    if level.rests:
        out += at_rest(*level.rests)
    if level.region == "village":
        out.append(thing("windows", script("alive", "Windows")))
    if level.rooms:
        for i, (x, y, w, h) in enumerate(level.rooms):
            out.append(thing(f"boards-{i}", script("alive", "Boards", half_w=w / 2, half_h=h / 2), x + w / 2, y + h / 2))
    return out
