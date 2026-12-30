"""Under the mountain: what is there while there is light on it. `under.decay` has how it goes, and `drawn.wgsl` how it looks."""

from props import SCENERY
from scenes import PX, WARM, box, clips, flecks, light, script, sprite, thing


def kept_by(level, x, y, w, h):
    """The lamp that keeps something, if there is one near enough."""
    for i, (a, b, reach) in enumerate(level.marks):
        if max(0, abs(a - x - w / 2) - w / 2) ** 2 + max(0, abs(b + 0.7 - y - h / 2) - h / 2) ** 2 < reach**2:
            return {"kept_by": f"mark-{i}"}
    return {}


def belongs(level, x):
    """Whether it is part of the place that the thing that was mislaid belongs in."""
    return {"kept": True} if level.belongs and abs(x - level.belongs[0]) < level.belongs[2] else {}


def pieces(level):
    if not (level.drawn or level.faded):
        return []
    out = [thing("lantern-light", {**sprite("halo.png", 8, 8, 6, unlit=True, tint=[1, 0.78, 0.45, 0.3]), **light(WARM, 0.9, 6), **script("under", "Lantern")})]
    for i, (x, y, w, h) in enumerate(level.drawn):
        out.append(thing(f"drawn-{i}", {**sprite("white.png", w + 0.5, h + 0.5, 1, unlit=True, shader="shaders/drawn.wgsl", shader_params=[w, h, 0, i]), "sindri.physics2d.collider": {"pieces": [box(0, 0, w, h)]},
                                        **script("under", "Drawn", half_w=w / 2, half_h=h / 2, **kept_by(level, x, y, w, h), **belongs(level, x + w / 2))}, x + w / 2, y + h / 2))
    for i, (kind, x, y) in enumerate(level.faded):
        draw, layer = SCENERY[kind]
        tall, wide = draw().shape[:2]
        w, h = wide * PX, tall * PX
        out.append(thing(f"faded-{i}", {**sprite(f"prop-{kind}.png", w, h, min(layer, 0), tint=[1, 1, 1, 0]), **script("under", "Drawn", half_w=w / 2, half_h=h / 2, solid=False, **kept_by(level, x, y, w, h), **belongs(level, x))}, x, y + h / 2 - PX))
    for i, (x, y, _) in enumerate(level.marks):
        out.append(thing(f"mark-{i}", {**sprite("brazier.png#cold", 1.5, 2.5, 3, oy=0.72), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 10, 1.0, 1.8), **script("under", "KeptLamp"),
                                       **flecks(glow=True, speed=5, offset=[0, 0.9], lifetime=0.8)}, x, y + 0.5))
    if level.mislaid and level.belongs:
        kind, x, y = level.mislaid
        hearth = next((a, b) for what, a, b in level.faded if what == "hearth-old")
        out.append(thing("remembered", {**sprite("house-fire.png#lit-0", 2.4, 2, -1, oy=1.0 + 2 * PX, unlit=True, tint=[1, 1, 1, 0]), **clips("lit", lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 12, 1.3, 1.8), **script("under", "Remembered"),
                                        **flecks(glow=True, speed=4, offset=[0, 1.0], lifetime=0.9)}, *hearth))
        out.append(thing("mislaid", {**sprite(f"keepsake-{kind}.png", 1.35, 1.35, 5), **light((1, 0.86, 0.6), 0.8, 3), **script("under", "Mislaid", to_x=level.belongs[0], to_y=level.belongs[1] + 0.7, hangs_x=hearth[0] - 1.9, hangs_y=hearth[1] + 3.0), **flecks(glow=True, speed=3, lifetime=1.0)}, x, y + 0.65))
    return out
