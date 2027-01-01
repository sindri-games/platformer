"""Puts those nobody remembers where they are, and whoever they have got into. `dark.py` draws them."""

import numpy as np

from dark import LOOK, PACE
from scenes import PX, clips, flecks, script, sprite, thing

INKS = [[0.03, 0.035, 0.08, 1], [0.1, 0.12, 0.22, 0]]
WORN = dict(shader="shaders/worn.wgsl", shader_params=[0, 0, 0, 0])


def solid(level, column, y):
    return level.at(column, level.height - 1 - y) in "#%"


def holds(level, x, y, low, high):
    """Where a hand can go, from under a roof at X, Y and on, both ways, as far as LOW and HIGH: where that is, which way is up
    there, and how far down the ground is. On along it is to the left under a roof, and up the side to the left of that."""
    def on(cell, side, back):
        (cx, cy), (nx, ny) = cell, side
        dx, dy = (ny, -nx) if back else (-ny, nx)
        if solid(level, cx + dx, cy + dy):
            return cell, (dx, dy)
        if solid(level, cx + dx + nx, cy + dy + ny):
            return (cx + dx, cy + dy), side
        return (cx + dx + nx, cy + dy + ny), (-dx, -dy)

    first = ((int(x), int(y) - 1), (0, 1))
    assert solid(level, int(x), int(y)) and not solid(level, int(x), int(y) - 1), f"{level.name}: there is no roof at {x}, {y} for a crawler"
    ways = []
    for back in (True, False):
        at, way = first, []
        for _ in range(80):
            at = on(*at, back)
            if not low <= at[0][0] + 0.5 <= high or at[1] == (0, -1) or at == first:
                break
            way.append(at)
        ways.append(way)
    out = []
    for (cx, cy), (nx, ny) in [*reversed(ways[0]), first, *ways[1]]:
        under = next((cy - k for k in range(40) if solid(level, cx, cy - k - 1)), cy)
        out.append((cx + 0.5 + nx * 0.5, cy + 0.5 + ny * 0.5, {(0, 1): np.pi, (-1, 0): -np.pi / 2, (1, 0): np.pi / 2}[nx, ny], under))
    return out, len(ways[0])


def one(i, f, level):
    """One of them, and whatever goes along with it."""
    kind, (x, y), more = f["kind"], f["at"], f["more"]
    (w, h), frames, _ = LOOK[kind]
    first = next(iter(frames))
    name = f"{kind}-{i}"
    ink = flecks("speck-puff", max=140, speed=6, lifetime=0.7, offset=[0, 0.7], gravity=[0, -9], size=0.34, size_end=0.1, colors=INKS)
    look = {**sprite(f"{kind}.png#{first}-0", w * PX, h * PX, 5, oy=h / 2 * PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}, **(WORN if kind == "wolf" else {})),
            **clips(first, **{d: ([f"{d}-{k}" for k in range(many)], PACE.get(d, 0.2)) for d, many in frames.items()}), **ink}
    if kind == "ooze":
        return [thing(name, {**look, **script("dark", "Ooze", left=more[0], right=more[1])}, x, y)]
    if kind == "crawler":
        at, start = holds(level, x, y, *more)
        out = [thing(f"{name}-hold-{k}", script("dark", "Hold", up=round(up, 4), under=under), hx, hy) for k, (hx, hy, up, under) in enumerate(at)]
        return [*out, thing(name, {**look, **script("dark", "Crawler", on=name, many=len(at), first=start)}, x, y)]
    (sw, sh), run, _ = LOOK["ooze"]
    small = {**sprite("ooze.png#slide-0", sw * PX, sh * PX, 5, oy=sh / 2 * PX), **clips("slide", slide=([f"slide-{k}" for k in range(run["slide"])], 0.06)), **flecks("speck-puff", max=60, speed=2, lifetime=0.6, gravity=[0, -3], size=0.24, size_end=0.1, colors=INKS)}
    return [thing(name, {**look, **script("dark", "Wolf", left=more[0], right=more[1], key=f"wolf_{level.slug}", stray=f"{name}-stray")}, x, y), thing(f"{name}-stray", {**small, **script("dark", "Stray")}, x, y - 400)]
