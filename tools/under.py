"""Under the mountain: what is there while there is light on it. `under.decay` has how it goes, and `drawn.wgsl` how it looks."""

import numpy as np

import hand
from pixels import blank, outline, rgb
from props import SCENERY, shades
from scenes import PX, WARM, box, clips, flecks, light, script, sprite, thing

INK, PAPER = (52, 66, 110), (206, 216, 236)
FIRES = {"hearth-old": (2.4, 2.0, 0.125), "stove": (1.1, 0.95, 0.55)}  # what has a fire in it once it is remembered: how large, and how high up
WIDE, TALL = 96, 176  # what stands there


def as_it_is(kind):
    """How something looks where it is not forgotten."""
    by_hand = hand.pictures()
    if kind == "lamp":
        sheet = by_hand["lamp"].image
        return sheet[:, : sheet.shape[1] // 2]
    return by_hand[f"prop-{kind}"].image if f"prop-{kind}" in by_hand else SCENERY[kind][0]()


def faint(kind):
    """The same by somebody who does not quite remember: lines, and not all of them."""
    image = as_it_is(kind).copy()
    there = image[..., 3] > 0
    near = np.pad(there, 1)
    inside = near[:-2, 1:-1] & near[2:, 1:-1] & near[1:-1, :-2] & near[1:-1, 2:]
    bright = image[..., :3].astype(float).mean(axis=2)
    steps = np.abs(np.diff(bright, axis=1, prepend=bright[:, :1])) + np.abs(np.diff(bright, axis=0, prepend=bright[:1]))
    h, w = there.shape
    ys, xs = np.mgrid[0:h, 0:w]
    # It gives up towards one side.
    fades = (xs / w * 0.7 + (1 - ys / h) * 0.3) + np.sin(xs * 0.9 + ys * 0.6) * 0.06
    line = there & (~inside | (steps > 46)) & (fades < 0.86)
    out = np.zeros_like(image)
    out[there & (fades < 0.7)] = (*PAPER, 70)
    out[line] = (*INK, 255)
    return out


def the_white():
    """All of them that nobody remembers, shoulder to shoulder and head over head, and none of them with a face."""
    image = blank(WIDE, TALL)
    rng = np.random.default_rng(31)
    v, u = np.mgrid[0:TALL, 0:WIDE]
    pale, shade, edge, deep = (240, 245, 253), (196, 207, 228), (146, 160, 192), (96, 110, 148)
    rows = [(k, 14 + k * 17.5) for k in range(9)]
    for k, up in rows:  # the lowest are the nearest
        k = 8 - k
        up = 14 + k * 17.5
        half = 36 - k * 3.4
        many = max(1, 5 - k // 2)
        for i in range(many):
            x = WIDE / 2 + ((i + 0.5) / many - 0.5) * 2 * half * 0.86 + rng.normal(0, 1.6)
            y = up + rng.normal(0, 2)
            body = (np.abs(u - x) < 10.5 - np.clip((y - (TALL - v)) * 0.02, 0, 3)) & (TALL - v < y - 3) & (TALL - v > y - 40)
            round_ = ((u - x) / 10.5) ** 2 + ((TALL - v - y + 3) / 7) ** 2 < 1
            image[body | round_] = (*shade, 255)
            image[(body | round_) & (u - x > 6.5)] = (*edge, 255)
            lean = rng.normal(0, 1.4)
            head = ((u - x - lean) / 5.4) ** 2 + ((TALL - v - y - 8) / 7) ** 2
            image[head < 1.35] = (*edge, 255)
            image[head < 1] = (*pale, 255)
            image[(head < 1) & (u - x - lean > 2.6)] = (*shade, 255)
            image[(head >= 1.35) & (head < 1.62) & (TALL - v < y + 5) & (image[..., 3] > 0)] = (*deep, 255)
    # Below, it is not finished.
    grain = np.repeat(np.repeat(rng.random((TALL // 2 + 1, WIDE // 2 + 1)), 2, axis=0), 2, axis=1)[:TALL, :WIDE]
    image[grain > (TALL - v) / 26 + 0.1] = 0
    return image


# Who is in the hand, and what is left out of their pictures: what they hold does not fit in there.
IN_IT = ("look-up", "teacher", "ringer-stand", "shush", "baker", "walk-stick", "bucket", "lamplighter", "child-stand", "walk-bundle")
PALE = ((0, "42597f"), (70, "8ea4c4"), (125, "b4c5dc"), (165, "d8e3f0"), (205, "f3f7fc"))
WARMED = ((0, "2a1a22"), (60, "6b3a35"), (115, "a85f3f"), (160, "d8965a"), (205, "ffd9a0"))


def in_the_hand():
    """All of them twice: as nobody, pale and with a line round them, and as who it was."""
    by_hand = {**{f"shade-{name}": image for name, image in shades().items()}, **hand.pictures()}
    frames, names = [], []
    for what, folder, tones, round_ in (("nobody", "shade", PALE, "3b5378"), ("known", "awake", WARMED, "1c1220")):
        seen = by_hand if what == "nobody" else hand.awake(IN_IT)[0]
        for i, kind in enumerate(IN_IT):
            image = seen[f"{folder}-{kind}"]
            image = getattr(image, "image", image)
            out = blank(58, 68)
            there = image[..., 3] > 90
            bright = image[..., :3].max(axis=2)
            made = blank(image.shape[1], image.shape[0])
            for least, tone in tones:
                made[there & (bright >= least)] = (*rgb(tone), 255)
            out[1 : 1 + image.shape[0], 1 : 1 + image.shape[1]] = made
            outline(out, rgb(round_))
            frames.append(out)
            names.append(f"{what}-{i}")
    return np.hstack(frames), names


def pictures(all_levels):
    kinds = sorted({kind for level in all_levels for kind, _, _ in level.faded})
    return {"the-white": the_white(), "palm-wall": wall(), **{f"faint-{kind}": faint(kind) for kind in kinds}}, {"palm": in_the_hand()}


def kept_by(level, x, y, w, h):
    """The lamp that keeps something, if there is one near enough."""
    for i, (a, b, reach) in enumerate(level.marks):
        if max(0, abs(a - x - w / 2) - w / 2) ** 2 + max(0, abs(b + 0.7 - y - h / 2) - h / 2) ** 2 < reach**2:
            return {"kept_by": f"mark-{i}"}
    return {}


def part_of(level, x, y):
    """The place it is part of, if it is of any."""
    for place, (a, b, reach, _, _) in level.belongs.items():
        if abs(x - a) < reach and abs(y - b) < 9:
            return {"place": place}
    return {}


def the_hand(x, y):
    """What comes when that fire is lit: `palm.decay` has how it goes."""
    out = [thing("palm", script("palm", "TheHand", left=x - 21, right=x + 21, floor_y=y, fire_x=x), x, y),
           thing("palm-held", {**sprite("halo.png", 3, 3, 12, unlit=True), **light(WARM, 0, 9), **flecks(glow=True, max=90, speed=2, lifetime=0.7, size=0.26, layer=12)}, x, -400),
           thing("palm-dark", {**sprite("white.png", 66, 14, -3, unlit=True, tint=[0.05, 0.075, 0.19, 0])}, 127, y + 7),
           thing("palm-dust", flecks("speck-puff", max=160, direction=90, spread=150, speed=6, lifetime=0.8, shape="box", shape_size=[5, 0.2], gravity=[0, -6], drag=1.5, size=0.5, size_end=0.2, layer=9, colors=[[0.95, 0.97, 1, 0.9], [0.7, 0.8, 0.95, 0]]), x, y)]
    still = {f"{what}-{k}": ([f"{what}-{k}"], 1) for what in ("nobody", "known") for k in range(10)}
    for i in range(21):
        # The ends of the fingers in front of the rest of them, and those in front of the palm.
        layer = 7 if i < 11 else 8
        out.append(thing(f"palm-{i}", {**sprite(f"palm.png#nobody-{i % 10}", 58 * PX, 68 * PX, layer, oy=34 * PX - PX, unlit=True, tint=[1, 1, 1, 0], color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips(f"nobody-{i % 10}", **still),
                                       **flecks("speck-puff", glow=True, max=60, speed=4, lifetime=0.9, offset=[0, 1.2], colors=[[1, 0.9, 0.7, 0.9], [1, 0.7, 0.4, 0]], size=0.2)}, x, -400))
    for i, at in enumerate((x - 22.5, x + 22.5)):
        out.append(thing(f"palm-wall-{i}", {**sprite("palm-wall.png", 3, 16, 6, unlit=True), "sindri.physics2d.collider": {"pieces": [box(0, 0, 1, 16)]},
                                            "sindri.physics2d.rigid_body": {"kind": "kinematic_velocity", "pose": {"position": [0, 0], "rotation": 0}, "linear_velocity": [0, 0], "angular_velocity": 0, "gravity_scale": 0, "linear_damping": 0, "angular_damping": 0, "lock_rotation": True, "continuous_collision": False}}, at, -400))
    return out


def wall():
    """Nothing, as high as the hall: white, and less of it towards the edges."""
    image = blank(48, 256)
    rng = np.random.default_rng(12)
    v, u = np.mgrid[0:256, 0:48]
    grain = np.repeat(np.repeat(rng.random((128, 24)), 2, axis=0), 2, axis=1)
    there = grain < 1.25 * (1 - abs(u - 23.5) / 24) * np.clip(v / 30, 0, 1) + 0.0
    image[there] = (*rgb("dfe8f4"), 255)
    image[there & (abs(u - 23.5) < 9)] = (*rgb("f6f9fd"), 255)
    return image


def pieces(level):
    if not (level.drawn or level.faded):
        return []
    out = [thing("lantern-light", {**sprite("halo.png", 8, 8, 6, unlit=True, tint=[1, 0.78, 0.45, 0.3]), **light(WARM, 0.9, 6), **script("under", "Lantern")})]
    for i, (x, y, w, h) in enumerate(level.drawn):
        out.append(thing(f"drawn-{i}", {**sprite("white.png", w + 0.5, h + 0.5, 1, unlit=True, shader="shaders/drawn.wgsl", shader_params=[w, h, 0, i]), "sindri.physics2d.collider": {"pieces": [box(0, 0, w, h)]},
                                        **script("under", "Drawn", half_w=w / 2, half_h=h / 2, **kept_by(level, x, y, w, h), **part_of(level, x + w / 2, y + h))}, x + w / 2, y + h / 2))
    for i, (kind, x, y) in enumerate(level.faded):
        tall, wide = as_it_is(kind).shape[:2]
        w, h = wide * PX, tall * PX
        how = dict(half_w=w / 2, half_h=h / 2, solid=False, **kept_by(level, x, y, w, h), **part_of(level, x, y))
        out.append(thing(f"faint-{i}", {**sprite(f"faint-{kind}.png", w, h, -3, unlit=True, tint=[1, 1, 1, 0]), **script("under", "Drawn", **how)}, x, y + h / 2))
        if kind == "lamp":
            whole = {**sprite("lamp.png#lit", 1.75, 4.75, -2, oy=2.375 - PX, tint=[1, 1, 1, 0]), **clips("lit", lit=(["lit"], 1)), **light(WARM, 0, 9, 3.6, 1.8), **flecks(glow=True, speed=4, offset=[0, 3.6], lifetime=0.9)}
        else:
            tall, wide = SCENERY[kind][0]().shape[:2]
            whole = sprite(f"prop-{kind}.png", wide * PX, tall * PX, -2, oy=tall * PX / 2, tint=[1, 1, 1, 0])
        out.append(thing(f"whole-{i}", {**whole, **script("under", "Whole", place=how["place"], glows=kind == "lamp")}, x, y))
        if kind in FIRES:
            a, b, up = FIRES[kind]
            out.append(thing(f"whole-{i}-fire", {**sprite("house-fire.png#lit-0", a, b, -1, oy=b / 2 + up, unlit=True, tint=[1, 1, 1, 0]), **clips("lit", lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 12, 1.3, 1.8),
                                                 **script("under", "Whole", place=how["place"], glows=True), **flecks(glow=True, speed=4, offset=[0, 1.0], lifetime=0.9)}, x, y))
    for i, (x, y, _) in enumerate(level.marks):
        out.append(thing(f"mark-{i}", {**sprite("brazier.png#cold", 1.5, 2.5, 3, oy=0.72), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 10, 1.0, 1.8), **script("under", "KeptLamp"),
                                       **flecks(glow=True, speed=5, offset=[0, 0.9], lifetime=0.8)}, x, y + 0.5))
    at_the_fire = [i for i, (place, *_) in enumerate(level.somebody) if place == "all"]
    for i, (place, kind, x, y, facing) in enumerate(level.somebody):
        size = dict(oy=4.125 / 2 - PX)
        if place != "all":
            out.append(thing(f"nobody-{i}", {**sprite(f"shade-{kind}.png", 3.5, 4.125, 2, unlit=True, shader="shaders/nobody.wgsl", shader_params=[0, 0, 0, 0], **size), **script("under", "Nobody", place=place)}, x, y, sx=facing))
        out.append(thing(f"somebody-{i}", {**sprite(f"awake-{kind}.png", 3.5, 4.125, 2, unlit=True, shader="shaders/woken.wgsl", shader_params=[x, 9, 1, 0], **size), **script("under", "Somebody", place=place, **({"nth": at_the_fire.index(i)} if i in at_the_fire else {}))}, x, y, sx=facing))
    for i, (place, x, y, kind) in enumerate(level.mislaid):
        a, b, _, hx, hy = level.belongs[place]
        out.append(thing(f"mislaid-{i}", {**sprite(f"keepsake-{kind}.png", 1.35, 1.35, 5), **light((1, 0.86, 0.6), 0.8, 3), **script("under", "Mislaid", number=i + 1, place=place, to_x=a, to_y=b + 0.7, hangs_x=hx, hangs_y=hy),
                                          **flecks("speck-puff", glow=True, max=80, speed=3, lifetime=0.8, colors=[[1, 0.9, 0.7, 0.9], [1, 0.8, 0.5, 0]], size=0.16)}, x, y + 0.8))
    if level.company:
        x, y = level.company
        out.append(thing("company", {**sprite("hearth.png#cold", 4, 4, 1, oy=1.47), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 15, 0.5, 2.2), **script("under", "Gathering"),
                                     **flecks(glow=True, max=90, speed=9, offset=[0, 0.4], lifetime=1.3)}, x, y + 0.5))
        out += the_hand(x, y)
    if level.whites:
        w, h = WIDE * PX, TALL * PX
        out.append(thing("the-white", {**sprite("the-white.png", w, h, 0, oy=h / 2, unlit=True), **script("white", "TheWhite", **{f"{what}_{i}": v for i, stretch in enumerate(level.whites) for what, v in zip(("from", "to", "floor"), stretch)}),
                                       **flecks("speck-puff", max=160, speed=3, lifetime=1.6, shape="box", shape_size=[w * 0.8, h * 0.8], offset=[0, h / 2], gravity=[0, 1], size=0.2, size_end=0.05, colors=[[1, 1, 1, 0.9], [0.9, 0.94, 1, 0]], layer=7)}, 0, -900))
        out.append(thing("not-looking", {**sprite("white.png", 90, 60, 60, unlit=True, tint=[0.01, 0.014, 0.03, 0]), **script("white", "NotLooking")}))
    return out
