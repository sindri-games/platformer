"""Under the mountain: what is there while there is light on it. `under.decay` has how it goes, and `drawn.wgsl` how it looks."""

import numpy as np

import hand
from pixels import blank
from props import SCENERY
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


def pictures(all_levels):
    kinds = sorted({kind for level in all_levels for kind, _, _ in level.faded})
    return {"the-white": the_white(), **{f"faint-{kind}": faint(kind) for kind in kinds}}, {}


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
    for i, (place, kind, x, y, facing) in enumerate(level.somebody):
        size = dict(oy=4.125 / 2 - PX)
        if place != "all":
            out.append(thing(f"nobody-{i}", {**sprite(f"shade-{kind}.png", 3.5, 4.125, 2, unlit=True, shader="shaders/nobody.wgsl", shader_params=[0, 0, 0, 0], **size), **script("under", "Nobody", place=place)}, x, y, sx=facing))
        out.append(thing(f"somebody-{i}", {**sprite(f"awake-{kind}.png", 3.5, 4.125, 2, unlit=True, shader="shaders/woken.wgsl", shader_params=[x, 9, 1, 0], **size), **script("under", "Somebody", place=place)}, x, y, sx=facing))
    for i, (place, x, y, kind) in enumerate(level.mislaid):
        a, b, _, hx, hy = level.belongs[place]
        out.append(thing(f"mislaid-{i}", {**sprite(f"keepsake-{kind}.png", 1.35, 1.35, 5), **light((1, 0.86, 0.6), 0.8, 3), **script("under", "Mislaid", number=i + 1, place=place, to_x=a, to_y=b + 0.7, hangs_x=hx, hangs_y=hy),
                                          **flecks("speck-puff", glow=True, max=80, speed=3, lifetime=0.8, colors=[[1, 0.9, 0.7, 0.9], [1, 0.8, 0.5, 0]], size=0.16)}, x, y + 0.8))
    if level.company:
        x, y = level.company
        out.append(thing("company", {**sprite("hearth.png#cold", 4, 4, 1, oy=1.47), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 15, 0.5, 2.2), **script("under", "Gathering"),
                                     **flecks(glow=True, max=90, speed=9, offset=[0, 0.4], lifetime=1.3)}, x, y + 0.5))
    if level.whites:
        w, h = WIDE * PX, TALL * PX
        out.append(thing("the-white", {**sprite("the-white.png", w, h, 0, oy=h / 2, unlit=True), **script("white", "TheWhite", **{f"{what}_{i}": v for i, stretch in enumerate(level.whites) for what, v in zip(("from", "to", "floor"), stretch)}),
                                       **flecks("speck-puff", max=160, speed=3, lifetime=1.6, shape="box", shape_size=[w * 0.8, h * 0.8], offset=[0, h / 2], gravity=[0, 1], size=0.2, size_end=0.05, colors=[[1, 1, 1, 0.9], [0.9, 0.94, 1, 0]], layer=7)}, 0, -900))
        out.append(thing("not-looking", {**sprite("white.png", 90, 60, 60, unlit=True, tint=[0.01, 0.014, 0.03, 0]), **script("white", "NotLooking")}))
    return out
