"""Puts those nobody remembers where they are, and whoever they have got into. `dark.py` draws them."""

import numpy as np

from alive import BIRD
from dark import LOOK, PACE
from scenes import PX, clips, flecks, script, sprite, thing

KINDS = ("ooze", "crawler", "wolf", "hands", "shreds", "stag", "crows", "swollen", "bulge", "folded", "likeyou", "stilts", "veil", "mouths", "bear", "fox")
VEILED = 2.2  # so many times as large as it is drawn, for what is seen past the edge of a wide screen
CALLED = 3  # as many as come
GOOS = 6  # as much as one of them has in it at a time
SHREDS = 14  # bits to one of them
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


def goo(name, x, y):
    """What somebody throws up, before that."""
    (w, h), frames, _ = LOOK["goo"]
    look = {**sprite("goo.png#fly-0", w * PX, h * PX, 6, oy=h / 2 * PX), **clips("fly", **{d: ([f"{d}-{k}" for k in range(many)], PACE.get(d, 0.2)) for d, many in frames.items()})}
    return thing(name, {**look, **flecks("speck-puff", max=30, speed=3, lifetime=0.5, offset=[0, 0.2], gravity=[0, -8], size=0.24, size_end=0.08, colors=INKS), **script("lurking", "Goo")}, x, y - 400)


def look_of(kind, layer=5, **more):
    """Its picture, by its feet, all it does, and what comes off it."""
    (w, h), frames, _ = LOOK[kind]
    first = next(iter(frames))
    return {**sprite(f"{kind}.png#{first}-0", w * PX, h * PX, layer, oy=h / 2 * PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}, **more),
            **clips(first, **{d: ([f"{d}-{k}" for k in range(many)], PACE.get(d, 0.2)) for d, many in frames.items()}),
            **flecks("speck-puff", max=140, speed=6, lifetime=0.7, offset=[0, 0.7], gravity=[0, -9], size=0.34, size_end=0.1, colors=INKS)}


def stray(name, x, y):
    """What comes out of somebody, and gets away."""
    (w, h), run, _ = LOOK["ooze"]
    small = {**sprite("ooze.png#slide-0", w * PX, h * PX, 5, oy=h / 2 * PX), **clips("slide", slide=([f"slide-{k}" for k in range(run["slide"])], 0.06)), **flecks("speck-puff", max=60, speed=2, lifetime=0.6, gravity=[0, -3], size=0.24, size_end=0.1, colors=INKS)}
    return thing(f"{name}-stray", {**small, **script("dark", "Stray")}, x, y - 400)


def one(i, f, level, kept=False):
    """One of them, and whatever goes along with it."""
    kind, (x, y), more = f["kind"], f["at"], f["more"]
    if kind == "shreds":
        ash = flecks("speck-puff", max=80, speed=4, lifetime=0.7, gravity=[0, -2], size=0.22, size_end=0.06, colors=INKS)
        bit = sprite("shred.png#turn-0", 18 * PX, 18 * PX, 5)
        # No two of them as far round, or as fast.
        turns = [clips("turn", turn=([f"turn-{(j + k) % 4}" for j in range(4)], round(0.07 + k % 5 * 0.018, 3))) for k in range(SHREDS)]
        bits = [thing(f"shreds-{i}-{k}", {**bit, **turns[k], **script("shapes", "Shred", of=f"shreds-{i}", k=k, many=SHREDS)}, x + np.cos(k * 2.4) * 1.4, y + np.sin(k * 2.4)) for k in range(SHREDS)]
        return [thing(f"shreds-{i}", {**ash, **script("shapes", "Shreds", range=more[0])}, x, y), *bits]
    if kind == "crows":
        out = [thing(f"crows-{i}", script("worn", "Crows", left=more[0], right=more[1], many=5), x, y)]
        # A crow like any other, out of `alive.py`; and what is in it.
        (w, h), frames, _ = LOOK["turned"]
        look = {**sprite("crow.png#sit", BIRD[0] * PX, BIRD[1] * PX, 5, oy=BIRD[1] * PX / 2), **clips("sit", sit=(["sit"], 1), peck=(["peck", "sit", "peck", "sit"], 0.16), fly=([f"fly-{k}" for k in range(4)], 0.07)),
                **flecks("speck-puff", max=40, speed=4, lifetime=0.7, offset=[0, 0.7], gravity=[0, -6], size=0.26, size_end=0.08, colors=INKS)}
        inside = {**sprite("turned.png#turn-0", w * PX, h * PX, 6, tint=[1, 1, 1, 0]), **clips("turn", **{d: ([f"{d}-{k}" for k in range(many)], 0.21 if d == "turn" else 0.06) for d, many in frames.items()})}
        for k, off in enumerate((0, 2.3, 3.5, 5.6, 6.9)):
            bird = f"crow-{i}-{k}"
            out += [thing(bird, {**look, **script("worn", "Crow", of=f"crows-{i}", k=k)}, x + off, y), thing(f"{bird}-in", {**inside, **script("worn", "Turned", of=bird)}, 0, 0.7, parent=bird)]
        return out
    if kind == "stilts":
        name = f"stilts-{i}"

        def part(what, layer):
            (w, h), _, _ = LOOK[what]
            return sprite(f"{what}.png#{what.removeprefix('stilt-')}-0", w * PX, h * PX, layer, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]})
        foot = part("stilt-foot", 6)
        foot["sindri.sprite"]["offset"][1] = LOOK["stilt-foot"][0][1] / 2 * PX
        out = [thing(f"{name}-mark", sprite("white.png", 2.4, 0.14, 5, tint=[0.72, 0.84, 1, 0], unlit=True), x, y + 0.07)]
        for k in range(2):
            out += [thing(f"{name}-thigh-{k}", part("stilt-leg", 4), x, y), thing(f"{name}-shin-{k}", part("stilt-leg", 4), x, y), thing(f"{name}-foot-{k}", foot, x, y)]
        return [*out, thing(name, {**look_of(kind), **script("looming", "Stilts", left=more[0], right=more[1], of=name)}, x, y)]
    if kind == "veil":
        name = f"veil-{i}"
        (w, h), _, _ = LOOK["veiled"]
        dark = sprite("veiled.png#dark-0", w * PX * VEILED, h * PX * VEILED, 40, tint=[1, 1, 1, 0], unlit=True)
        return [thing(f"{name}-dark", dark, x, y), thing(name, {**look_of(kind, 6), **script("looming", "Veil", floor_y=more[0], dark=f"{name}-dark")}, x, y)]
    if kind == "mouths":
        down = {"kind": "ooze", "at": (x, y), "more": more[1:]}
        called = [one(f"{i}-{k}", down, level, kept=True)[0] for k in range(CALLED)]
        return [thing(f"mouths-{i}", {**look_of(kind, 4), **script("looming", "Mouths", range=more[0], others=f"ooze-{i}-", many=CALLED)}, x, y), *called]
    if kind in ("bear", "fox"):
        name = f"{kind}-{i}"
        looks = look_of(kind, 4, **WORN)
        if kind == "fox":
            # It leans one way, and the picture is turned for the other.
            looks["sindri.animation.sprite"]["clips"]["tail"]["frames"] = ["tail-1"]
        return [thing(name, {**looks, **script("beasts", kind.title(), left=more[0], right=more[1], key=f"{kind}_{level.slug}", stray=f"{name}-stray")}, x, y), stray(name, x, y)]
    if kind == "likeyou":
        # Whoever it is, in black.
        look = {**sprite("likeyou.png#idle-0", 2, 2, 5, oy=1 - PX), **clips("idle", idle=([f"idle-{k}" for k in range(4)], 0.2), run=([f"run-{k}" for k in range(8)], 0.06), jump=(["jump"], 1))}
        drips = flecks("speck-puff", max=120, speed=2, lifetime=0.6, offset=[0, 0.5], gravity=[0, -7], size=0.26, size_end=0.08, colors=INKS)
        return [thing(f"likeyou-{i}", {**look, **drips, **script("lurking", "LikeYou", range=more[0])}, x, y)]
    name = f"{kind}-{i}"
    look = look_of(kind, **(WORN if kind in ("wolf", "stag") else {}))
    if kind == "ooze":
        return [thing(name, {**look, **script("dark", "Ooze", left=more[0], right=more[1], **({"kept": True} if kept else {}))}, x, y)]
    if kind == "crawler":
        at, start = holds(level, x, y, *more)
        out = [thing(f"{name}-hold-{k}", script("dark", "Hold", up=round(up, 4), under=under), hx, hy) for k, (hx, hy, up, under) in enumerate(at)]
        return [*out, thing(name, {**look, **script("dark", "Crawler", on=name, many=len(at), first=start)}, x, y)]
    if kind == "swollen":
        out = [goo(f"{name}-goo-{k}", x, y) for k in range(GOOS)]
        return [thing(name, {**look, **script("lurking", "Swollen", left=more[0], right=more[1], goo=f"{name}-goo-", many=GOOS)}, x, y), *out]
    if kind == "bulge":
        look["sindri.sprite"]["offset"][1] = -LOOK[kind][0][1] / 2 * PX
        down = {"kind": "ooze", "at": (x, more[0]), "more": more[1:]}
        return [thing(name, {**look, **script("lurking", "Bulge", floor_y=more[0], ooze=f"ooze-{i}")}, x, y), *one(i, down, level, kept=True)]
    if kind == "folded":
        look |= clips("lean", lean=(["lean-0"] * 14 + ["lean-1"], 0.2), unfold=([f"unfold-{k}" for k in range(3)], 0.15), slash=(["slash-0", "slash-1"], 0.09), stuck=(["stuck-0", "stuck-1"], 0.4), fold=(["unfold-2", "unfold-1", "unfold-0"], 0.15))
        return [thing(name, {**look, **script("lurking", "Folded")}, x, y)]
    if kind == "hands":
        return [thing(name, {**look, **script("shapes", "Hands")}, x, y)]
    return [thing(name, {**look, **script(*{"wolf": ("dark", "Wolf"), "stag": ("worn", "Stag")}[kind], left=more[0], right=more[1], key=f"{kind}_{level.slug}", stray=f"{name}-stray")}, x, y), stray(name, x, y)]


def crowds(level):
    """All of them at once, by what is left of the warmth: on the ice that is shut before it, and where it is cold in there."""
    out, rng = [], np.random.default_rng(level.number)
    still = dict(unlit=True, shader="shaders/forgotten.wgsl", shader_params=[1, 0.1, 0, 0], color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]})
    does = {"stand": (["stand-0", "stand-1", "stand-2", "stand-1"], 0.34), "draw": (["draw-0", "draw-1"], 0.2), "reach": (["reach-0", "reach-1"], 0.06), "spent": (["spent-0", "spent-1"], 0.5)}

    def somebody(name, first, x, y, own):
        # Not two of them one on the other: some are further off.
        layer = 6 if len(out) % 2 else 4
        look = {**sprite(f"forgotten.png#{first}-0", 6, 6, layer, oy=3, **still), **clips(first, **does)}
        out.append(thing(name, {**look, **flecks("speck-puff", max=60, speed=4, offset=[0, 1.4], lifetime=0.8, gravity=[0, 3], size=0.28, size_end=0.08, colors=INKS), **own}, round(x, 2), y))

    for i, old in enumerate(level.old):
        x, y, w, h = old["box"]
        ice = range(x, x + w)
        room = [c for c in range(x - 9, x + w + 9) if (c in ice or solid(level, c, y + h - 1)) and not solid(level, c, y + h)]
        where = [room[round(k * (len(room) - 1) / max(1, old["crowd"] - 1))] + 0.5 + rng.uniform(-0.3, 0.3) for k in range(old["crowd"])]
        for k, at in enumerate(where):
            somebody(f"kneels-{i}-{k}", "spent", at, y + h, script("crowd", "Kneels", key=f"old_{level.number}_{i}", hole=x + w / 2, late=round(rng.random(), 2), last=at == min(where, key=lambda one: abs(one - x + 0.5))))
            out[-1]["transform_3d"]["scale"][0] = 1.0 if at < x + w / 2 else -1.0
    for i, (x, y, w, h, *many) in enumerate(level.pockets):
        for k in range(sum(many)):
            at = x + w * (k + 0.5) / many[0]
            # In between the others, or to the wall.
            faces = -1 if at > x + w / 2 or (many[0] == 1 and solid(level, x - 1, y)) else 1
            somebody(f"huddled-{i}-{k}", "stand", at, y, script("crowd", "Huddled", left=x, right=x + w, high=h, number=k, many=many[0], faces=faces))
    return out
