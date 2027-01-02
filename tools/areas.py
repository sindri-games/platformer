"""Turns an area into a scene: its ground and sky, what stands in it, what can
be met there, and what is on the screen over it."""

import math

import numpy as np

import alive
import dog
import eyes
import flume
import foes
import forgotten
import gates
import buried
import cellars
import doors
import clapper
import colossus
import digger
import giant
import gorge
import harbour
import husk
import under
import land
import nobody
import quilt
import school
import snowman
import wearer
import stoker
from land import CHUNK, met_at, way_to
from levels import BEACON, CELL, GIFTS, HEARTHS, KEEPSAKES, LAST, LATER, LEDGE_THICK, LINE
from props import MEMORIES, NEW, SCENERY, spyglass
from scenes import (BLUE, BLUE_SPARKS, CREAM, DUST, EMBER_TEXT, FROST, GROUND, ICE_BIT, LEDGE, LEDGE_BIT, PALE, PX, TEXT, WARM, bindings, box, braziers, button, camera, clips, flecks, hare, hints, light, named, nine, one_way, panel, picture, plate, scene,
                    script, sprite, thing, thumb_pads, ways_out, words, workings)

LOOK = {  # what falls on everything, the colour behind it all, and which song
    "house": dict(ambient=[0.36, 0.40, 0.70], background=[0.02, 0.02, 0.07, 1], song=5),
    "snowfield": dict(ambient=[0.50, 0.56, 0.90], background=[0.03, 0.04, 0.13, 1], song=6),
    "bellwood": dict(ambient=[0.42, 0.56, 0.68], background=[0.03, 0.07, 0.10, 1], song=7),
    "village": dict(ambient=[0.46, 0.43, 0.78], background=[0.03, 0.03, 0.11, 1], song=8),
    "watch": dict(ambient=[0.52, 0.52, 0.88], background=[0.02, 0.02, 0.10, 1], song=10),
    "frostwood": dict(ambient=[0.50, 0.58, 0.88], background=[0.02, 0.05, 0.12, 1], song=1),
    "caves": dict(ambient=[0.40, 0.54, 0.70], background=[0.02, 0.05, 0.09, 1], song=2),
    "works": dict(ambient=[0.60, 0.50, 0.62], background=[0.06, 0.04, 0.09, 1], song=3),
    "peak": dict(ambient=[0.54, 0.52, 0.88], background=[0.03, 0.03, 0.13, 1], song=17),
    "harbour": dict(ambient=[0.5, 0.58, 0.74], background=[0.03, 0.05, 0.12, 1], song=4),
    "white": dict(ambient=[0.86, 0.90, 1.0], background=[0.12, 0.15, 0.22, 1], song=17),
    "core": dict(ambient=[0.66, 0.44, 0.42], background=[0.07, 0.02, 0.03, 1], song=3),
    "undercroft": dict(ambient=[0.36, 0.35, 0.58], background=[0.02, 0.02, 0.06, 1], song=11),
    "meadow": dict(ambient=[0.62, 0.70, 0.66], background=[0.04, 0.08, 0.10, 1], song=12),
    "gorge": dict(ambient=[0.40, 0.44, 0.76], background=[0.02, 0.03, 0.09, 1], song=26),
    "buried": dict(ambient=[0.46, 0.62, 0.50], background=[0.02, 0.07, 0.05, 1], song=29),
    "lake": dict(ambient=[0.34, 0.46, 0.76], background=[0.01, 0.03, 0.09, 1], song=13),
}
SKY = {"house": "snowfield"}  # the house stands in the snowfield
TREAD = {"caves": 1, "undercroft": 1, "lake": 1, "gorge": 1, "works": 3, "meadow": 2, "buried": 2, "core": 1, "harbour": 0, "white": 0}  # snow, stone, grass or iron underfoot, by number
AIR = {"snowfield": 1, "village": 1, "frostwood": 1, "caves": 2, "undercroft": 2, "lake": 2, "gorge": 2, "works": 3, "house": 4, "bellwood": 5, "meadow": 6, "buried": 6, "core": 3, "harbour": 1, "white": 1}  # `shell.decay` has their names
UNDER = ("caves", "works", "undercroft", "lake", "gorge", "buried", "core", "white")  # no sky, and nothing falling out of it
# Where the mountain is from each place, how big, how low, and how it moves.
# It is to be seen from the south until it gets up, and from the north after.
MOUNTAIN = {
    "keeper": dict(at_x=330, wide=15, low=-1.6),
    "road": dict(at_x=440, wide=30, low=0.2, nears=(127, 236, 296)),
    "wick": dict(at_x=400, wide=38, low=1.0, nears=(58, 118, 176), tint=[0.86, 0.78, 1, 1]),
    "watch": dict(at_x=245, wide=42, low=1.6, head=-4.9, aside=4.6, tint=[0.92, 0.88, 1, 1]),
    "frost": dict(at_x=112, up=0.34, turned=True, low=-4.6, tint=[0.62, 0.82, 0.92, 1], after=True, strides=True),
    "crossing": dict(at_x=130, up=0.27, low=-4.8, behind=True, tint=[0.62, 0.82, 0.92, 1], after=True),
    "mill": dict(at_x=-40, up=0.27, turned=True, low=-4.8, behind=True, tint=[0.62, 0.82, 0.92, 1], after=True),
}
FALLING = [[1, 1, 1, 0], [1, 1, 1, 0.8], [1, 1, 1, 0.8], [1, 1, 1, 0]]
WEATHER = {
    "snowfield": dict(rate=34, max=400, lifetime=11, lifetime_spread=0.3, speed=0.9, direction=250, spread=30, shape="box", shape_size=[46, 22], gravity=[0, -0.06], size=0.14, size_end=0.12, colors=FALLING, offset=[3, 4]),
    "bellwood": dict(rate=9, max=120, lifetime=11, speed=0.3, shape="box", shape_size=[44, 24], gravity=[0, -0.03], size=0.12, size_end=0.1, colors=[[0.8, 1, 1, 0], [0.8, 1, 1, 0.55], [0.8, 1, 1, 0]]),
    "village": dict(rate=20, max=300, lifetime=12, speed=0.5, direction=265, spread=40, shape="box", shape_size=[46, 24], gravity=[0, -0.05], size=0.13, size_end=0.12, colors=FALLING, offset=[0, 4]),
    "frostwood": dict(rate=30, max=360, lifetime=9, lifetime_spread=0.3, speed=1.1, direction=250, spread=30, shape="box", shape_size=[46, 22], gravity=[0, -0.1], size=0.14, size_end=0.12, colors=FALLING, offset=[3, 4]),
    "peak": dict(rate=64, max=400, lifetime=4, lifetime_spread=0.3, speed=6, speed_spread=0.4, direction=200, spread=14, shape="box", shape_size=[40, 22], gravity=[0, -0.4], size=0.15, size_end=0.13, colors=FALLING, offset=[9, 3]),
    "caves": dict(rate=7, max=60, lifetime=7, speed=0.25, shape="box", shape_size=[30, 16], gravity=[0, 0.03], size=0.12, size_end=0.09, colors=[[0.4, 0.95, 0.95, 0], [0.5, 1, 0.95, 0.5], [0.4, 0.9, 1, 0]]),
    "works": dict(rate=8, max=80, lifetime=6, speed=0.5, direction=90, spread=50, shape="box", shape_size=[30, 16], gravity=[0, 0.1], size=0.12, size_end=0.05, colors=[[1, 0.6, 0.3, 0], [1, 0.6, 0.3, 0.7], [0.8, 0.3, 0.2, 0]]),
    "harbour": dict(rate=30, max=260, lifetime=7, speed=2.2, direction=205, spread=16, shape="box", shape_size=[40, 24], gravity=[-0.1, -0.1], size=0.13, size_end=0.1, colors=[[0.9, 0.97, 1, 0], [0.9, 0.97, 1, 0.8], [0.9, 0.97, 1, 0]]),
    "white": dict(rate=6, max=60, lifetime=9, speed=0.2, shape="box", shape_size=[30, 16], gravity=[0, 0.02], size=0.1, size_end=0.08, colors=[[0.95, 0.97, 1, 0], [0.95, 0.97, 1, 0.5], [0.95, 0.97, 1, 0]]),
    "core": dict(rate=26, max=260, lifetime=6, speed=1.2, direction=90, spread=40, shape="box", shape_size=[36, 22], gravity=[0, 0.25], size=0.13, size_end=0.05, colors=[[1, 0.75, 0.35, 0], [1, 0.6, 0.25, 0.9], [0.8, 0.2, 0.12, 0]]),
    "undercroft": dict(rate=6, max=60, lifetime=9, speed=0.15, shape="box", shape_size=[30, 16], gravity=[0, -0.02], size=0.1, size_end=0.08, colors=[[0.9, 0.85, 1, 0], [0.9, 0.85, 1, 0.3], [0.9, 0.85, 1, 0]]),
    "gorge": dict(rate=16, max=220, lifetime=13, speed=0.5, direction=268, spread=30, shape="box", shape_size=[40, 26], gravity=[0, -0.03], size=0.13, size_end=0.11, colors=FALLING, offset=[0, 4]),
    "lake": dict(rate=10, max=90, lifetime=9, speed=0.35, direction=90, spread=40, shape="box", shape_size=[40, 24], gravity=[0, 0.05], size=0.14, size_end=0.06, colors=[[1, 0.8, 0.45, 0], [1, 0.8, 0.45, 0.55], [1, 0.7, 0.4, 0]]),
    "meadow": dict(rate=16, max=200, lifetime=12, speed=0.35, direction=80, spread=60, shape="box", shape_size=[48, 26], gravity=[0, 0.03], size=0.13, size_end=0.1, colors=[[0.7, 0.85, 0.5, 0], [0.75, 0.88, 0.55, 0.6], [0.6, 0.75, 0.45, 0]]),
    "buried": dict(rate=22, max=240, lifetime=11, speed=0.4, direction=90, spread=120, shape="box", shape_size=[40, 24], gravity=[0, 0.02], size=0.15, size_end=0.1, colors=[[0.95, 1, 0.6, 0], [0.95, 1, 0.6, 0.7], [0.7, 0.95, 0.5, 0.5], [0.6, 0.9, 0.4, 0]]),
    "watch": dict(rate=60, max=400, lifetime=5, lifetime_spread=0.3, speed=5, speed_spread=0.4, direction=196, spread=12, shape="box", shape_size=[56, 30], gravity=[0, -0.25], size=0.14, size_end=0.12, colors=FALLING, offset=[10, 3]),
}


def chunks(level):
    return [(c, r) for r in range(-(-level.height // CHUNK)) for c in range(-(-level.width // CHUNK))]


def cut(level, name, layer, has, **more):
    """A picture as wide as the area, as the pieces it is kept in."""
    out = []
    for c, r in chunks(level):
        x, top = c * CHUNK, level.height - r * CHUNK
        w, h = min(CHUNK, level.width - x), min(CHUNK, top)
        if not has(c, r):
            continue
        extra = {k: v.format(f"{name}-{level.number}-{c}-{r}") for k, v in more.items()}
        out.append(thing(f"{name}-{c}-{r}", sprite(f"{name}-{level.number}-{c}-{r}.png", w, h, layer, **extra), x + w / 2, top - h / 2))
    return out


def solid_in(level, c, r):
    return any(ch in "#%|:^v<>" for row in level.rows[r * CHUNK : (r + 1) * CHUNK] for ch in row[c * CHUNK : (c + 1) * CHUNK])


def room_in(level, c, r):
    top = level.height - r * CHUNK
    return any(x < (c + 1) * CHUNK and x + w > c * CHUNK and y < top and y + h + 0.2 > top - CHUNK for x, y, w, h in level.rooms + level.hollows)


def world(region):
    look = LOOK[region]
    return [
        thing("environment", {"sindri.environment": {"background": look["background"], "shadows": {"enabled": False, "map_size": 1024, "distance": 48, "bias": 0.002}, "lighting_2d": {"enabled": True, "ambient": look["ambient"]}}}),
        thing("physics", {"sindri.physics2d.world": {"gravity": [0, -30], "layers": ["ground", "hare", "hazard", "ice", "ledge", "sheer"]}, **bindings()}),
    ]


# From the bottom: the sky, the far hills, the mountain, and what is nearer. Over each of them is what there is of the next place.
LAYER = {"sky": -40, "far": -33, "mountain": -31, "mid": -29, "near": -25}
MOON = {"snowfield": (5.0, 3.3, 1.88), "bellwood": (-0.56, 3.69, 2.0), "village": (-4.0, 2.3, 2.2), "watch": (-6.94, 2.44, 1.84)}  # from the middle of the picture, and half as wide as it is


def distance(behind, name="", over=0, x=0.0, y=0.0, **more):
    """A sky and the three strips that stand under it, each three times over, side by side."""
    out = [thing(f"{name}sky", sprite(f"{behind}-sky.png", 40, 25, LAYER["sky"] + over, unlit=True, **(more if name or behind == "buried" else {})), x, y)]
    for strip in ("far", "mid", "near"):
        out.append(thing(name + strip, {}, x, y))
        for i in (-1, 0, 1):
            out.append(thing(f"{name}{strip}-{i + 1}", sprite(f"{behind}-{strip}.png", 80.02, 28, LAYER[strip] + over * 2 - (over and strip == "far"), ox=i * 80, unlit=True, **more), parent=name + strip))
    if behind == "village":  # its windows, and what comes out of its chimneys, once there is a fire under them
        for strip in ("mid", "near"):
            for what in ("lit", "smoke"):
                for i in (-1, 0, 1):
                    out.append(thing(f"{name}{strip}-{what}-{i + 1}", sprite(f"{behind}-{strip}-{what}.png", 80.02, 28, LAYER[strip] + over * 2 + 1, ox=i * 80, unlit=True, tint=[1, 1, 1, 0], **more), parent=name + strip))
    return out


def sky(region, x=0.0, y=0.0, falling=12, behind="", **more):
    region = SKY.get(region, region)
    out = distance(behind or region, x=x, y=y, **more)
    out.append(thing("weather", flecks("speck-spark" if region in ("caves", "works", "lake") else "speck-puff", playing=True, drag=0, layer=falling, glow=True, **WEATHER[region]), x, y))
    return out


def middle_of(level):
    """How high the camera is when the distance stands as it was drawn."""
    return level.height / 2 if level.region in UNDER else next(iter(level.braziers), level.hearth or (0, level.height / 2))[1] + 2.0


def open_ways(level):
    """The ways out to the side with the distance behind them, and not a wall, that lead to where it is another."""
    for m in level.meets:
        e = way_to(level, m)
        x = 0.5 if e["side"] == "left" else level.width - 0.5
        if e["side"] in ("left", "right") and not any(a <= x < a + w and b <= e["low"] + 1 < b + h for a, b, w, h in level.rooms + level.hollows):
            yield m, e


def beyond(level, areas):
    """What the next place has behind it, by the way there."""
    out = []
    for i, (m, e) in enumerate(open_ways(level)):
        there = next(a for a in areas if a.slug == m["to"])
        (x, y), (tx, ty) = level.corner, there.corner
        if there.sky == "village":
            out.append(thing(f"beyond-{i}-windows", script("alive", "Windows", whose=f"beyond-{i}-")))
        moon, other = MOON.get(level.region), MOON.get(there.region)
        moon, other = (moon, other) if moon and other else ((0, 0, 1), (0, 0, 1))
        out += distance(SKY.get(there.sky, there.sky), f"beyond-{i}-", 1, 0, -400, shader="shaders/beyond.wgsl", shader_params=[0, 0, 0, 2])
        out.append(thing(f"beyond-{i}", script("sights", "Beyond", index=i, lights=1 if level.sky == "village" else 2 if there.sky == "village" else 0, at_x=0 if e["side"] == "left" else level.width, at_y=(e["low"] + e["high"]) / 2, toward=-1 if e["side"] == "left" else 1,
                                              off_x=x - tx, off_y=y - ty, middle_y=middle_of(there), moon_x=moon[0], moon_y=moon[1], moon_r=moon[2], other_x=other[0], other_y=other[1], other_r=other[2])))
    return out


def level_number(slug):
    return {"road": 9, "wick": 11}[slug]


def mountain(slug, x=0.0, y=0.0, still=False):
    how = MOUNTAIN[slug]
    if "up" in how:  # it has got up, and is out there somewhere
        return colossus.standing("mountain", LAYER["far"] - 1 if how.get("behind") else LAYER["mountain"], how["tint"], how["up"], how.get("turned", False), y=-400,
                                 here=script("sights", "Mountain", at_x=how["at_x"], low=how["low"], after=True, up=True, strides=how.get("strides", False)))
    wide = how["wide"]
    k = wide / 736
    parts = sprite("mountain.png", wide, 432 * k, LAYER["mountain"], unlit=True, tint=how.get("tint", [1, 1, 1, 1]))
    if slug == "watch":  # from its other side, with its head toward whoever comes: what lies on it can go off it
        parts["sindri.sprite"].update(shader="shaders/slides.wgsl", shader_params=[0, 1, *how["tint"][:2]])
    if not still:
        parts.update(script("sights", "Mountain", at_x=how["at_x"], low=how["low"], **{k: how[k] for k in ("head", "aside") if k in how}, **({f"nears_{i}": x for i, x in enumerate(how["nears"])} | {"area": level_number(slug)} if "nears" in how else {})))
    tint = how.get("tint", [1, 1, 1, 1])
    mist = [a * b for a, b in zip((0.2747, 0.3325, 0.5520, 1), tint)]  # the colour of its foot, which goes on down
    out = [thing("mountain", parts, x, y), thing("mountain-foot", sprite("white.png", wide * 0.96, 16, LAYER["mountain"], unlit=True, tint=mist), 0, -216 * k - 8 + 0.1, parent="mountain")]
    return out


# --- An area --------------------------------------------------------------


def hanging(x, y, texture, w, h, layer, oy, who, **more):
    return {**sprite(texture, w, h, layer, oy=oy), **script("story", who, **more), **flecks("speck-puff", speed=2, lifetime=0.7, gravity=[0, -3], size=0.2, colors=DUST)}


def area_scene(level, areas):
    region, w, h, n = level.region, level.width, level.height, level.number
    dug = bool(level.rooms) or region in UNDER or level.slug in ("crossing", "mill")
    # The hare is first, so that everything else sees where it is this step.
    # Nothing is seen of what is over the top: the ground stops there, in a line,
    # and a flame can get that high.
    out = [*hare(level), camera([w, h])]
    out[-1]["components"]["sindri.camera"]["vertical_size"] = 13
    out += [*world(region), *sky(region, falling=8 if region in UNDER else -12 if dug else 12, behind=SKY.get(level.sky, level.sky), **({"shader": "shaders/beyond.wgsl", "shader_params": [0, 0, 0, 0]} if any(open_ways(level)) else buried.SEASON if region == "buried" else {})), *beyond(level, areas)]  # it does not snow indoors
    out.append(thing("depths", script("sights", "Depths", middle_y=middle_of(level))))
    if level.slug in MOUNTAIN:
        out += mountain(level.slug)
    if level.slug == "still":
        out += [thing("under", script("sights", "UnderIce", **{"from": 86, "to": 128, "ice": 4}), 90, -400), *eyes.near("under", [(-3.5, 0), (3.5, 0)], 3, "under")]
    out.append(thing("eye", script("sights", "Eye")))
    if level.rooms or level.hollows:
        out += cut(level, "rooms", -10, lambda c, r: room_in(level, c, r))
    out += cut(level, "ground", 0, lambda c, r: solid_in(level, c, r), normal_map="textures/{}_n.png")
    out.append(thing("ground", {"sindri.physics2d.collider": {"pieces": [box(x + a / 2, y + b / 2, a, b) for x, y, a, b in level.firm]}}))
    out += workings(level, LEDGE.get(region, "frostwood"))
    out += scenery(level) + people(level) + lights(level) + followed(level) + under.pieces(level) + cellars.painted(level) + cellars.doors(level) + gorge.swings(level) + gorge.pieces(level) + gorge.bridge(level) + buried.loose(level) + buried.grows(level) + buried.leaves(level) + buried.the_bell(level) + digger.the_digger(level, named("SOMEBODY/LISTENING")) + giant.the_giant(level, named("WHAT HOLDS UP/THE LAKE")) + harbour.the_light(level, named("WHAT IS LEFT OF/THE LIGHT")) + ([*named("EVERYBODY/NOBODY REMEMBERS")] if level.company else []) + bells(level) + homes(level) + left_behind(level) + alive.about(level)
    out += met(level) + the_dog(level) + the_flume(level) + the_snowman(level) + the_quilt(level) + the_stoker(level) + the_school(level) + undercroft(level) + on_the_mountain(level) + meetings(level) + braziers(level) + beacons(level) + lines(level) + ways_out(level, areas) + zones(level)
    signs = [dict(s, when="") for s in level.signs]
    if level.hearth and level.slug != LAST:
        out.append(thing("travel", script("things", "Travel", key=f"hearth_{n}"), *level.hearth))
        signs.append(dict(x=level.hearth[0], y=level.hearth[1] + 4.1, action="travel", text="TRAVEL", when=f"hearth_{n}"))
    out += hints(signs) + small_things(level) + put_away(level) + hud(level)
    out += [narrow(one) for one in out if one["id"] in ("foe-over", "foe-name")]
    return scene(level.name, out)


def narrow(name):
    """The same name for a screen that is held upright, which has no room for all of it."""
    more = name["components"]["sindri.ui.text"]
    size = min(more["font_size"], round(1.55 / len(more["text"]), 4))
    small = {**more, "font_size": size, "line_height": round(size * 1.25, 4), "outline": {**more["outline"], "width": round(size * 0.09, 4)}}
    return {**name, "id": name["id"] + "-narrow", "name": name["id"] + "-narrow", "components": {"sindri.ui.text": small}}


# Of whom it is seen how much of the cold is off.
THAWS = dict(shader="shaders/thawed.wgsl", shader_params=[0, 0, 0, 0])

# Those with somebody in them, and how much of them that is.
THEIRS = {"drift": 0.95, "owl": 0.75, "cat": 0.85, "goat": 0.5, "pike": 0.3}


def small_one(i, f, level):
    """One of those that belong to a place."""
    kind, (x, y), more = f["kind"], f["at"], f["more"]
    if kind in buried.CREATURES:
        return buried.small_one(i, f)
    if kind in nobody.KINDS:
        return nobody.one(i, f, level)
    black = kind == "drift"  # a heap, and somebody in under it
    of = "heap" if black else kind
    (w, h), doing = foes.LOOK[of]
    first = next(iter(doing))
    look = {**sprite(f"{of}.png#{first}-0", w * PX, h * PX, 4, oy=(h / 2 - 1) * PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}, **(THAWS if kind == "heap" else dict(shader="shaders/worn.wgsl", shader_params=[THEIRS.get(kind, 0), 0, 0, 0]) if kind in THEIRS else {})),
            **clips(first, **{d: ([f"{d}-{k}" for k in range(many)], foes.PACE.get(d, 0.2)) for d, many in doing.items()})}
    shards = flecks("speck-shard", max=60, speed=5, offset=[0, 0.6], gravity=[0, -12], size=0.3, colors=FROST)
    name = f"{kind}-{i}"
    if kind == "heap":
        return [thing(name, {**look, **shards, **script("foes", "Heap", range=more[0])}, x, y)]
    if black:
        return [thing(name, {**look, **shards, **script("foes", "Heap", range=more[0], goo=f"{name}-goo-")}, x, y), *(nobody.goo(f"{name}-goo-{k}", x, y) for k in range(2))]
    if kind == "hanger":
        look["sindri.sprite"]["offset"][1] = -h / 2 * PX
        return [thing(name, {**look, **shards, **script("foes", "Hanger", floor_y=more[0])}, x, y)]
    if kind == "owl":
        feathers = flecks("speck-puff", max=40, speed=3, lifetime=0.9, offset=[0, 0.4], gravity=[0, -2], drag=2, size=0.24, colors=DUST)
        look["sindri.sprite"]["layer"] = 5
        return [thing(f"{name}-bough", sprite("owl-bough.png", 34 * PX, 10 * PX, -1, oy=-3 * PX), x, y),
                thing(name, {**look, **feathers, **light((1.0, 0.85, 0.5), 0.3, 1.8, 0.8), **script("foes", "Owl", range=more[0])}, x, y)]
    if kind == "drop":
        # Its place is the middle of its picture: it hangs under that, and stands on it.
        look["sindri.sprite"]["offset"][1] = 0
        return [thing(name, {**look, **shards, **script("foes", "Drop", floor_y=more[0], phase=more[1])}, x, y)]
    if kind == "cat":
        return [thing(name, {**look, **shards, **script("foes", "Cat", left=more[0], right=more[1])}, x, y)]
    if kind == "hill":
        moss = flecks("speck-puff", max=60, speed=2.4, lifetime=0.7, direction=90, spread=150, shape="box", shape_size=[2, 0.2], gravity=[0, -6], size=0.2, size_end=0.1, colors=[[0.45, 0.6, 0.35, 1], [0.3, 0.4, 0.25, 0]])
        return [thing(name, {**look, **moss, **light(WARM, 0, 4.5, 0.6), **script("foes", "Hill", range=more[0])}, x, y)]
    if kind == "goat":
        snow = flecks("speck-puff", max=60, speed=4, lifetime=0.6, direction=90, spread=130, offset=[0, 0.3], gravity=[0, -5], size=0.3, size_end=0.1, colors=DUST)
        return [thing(name, {**look, **snow, **script("foes", "Goat", left=more[0], right=more[1])}, x, y)]
    look["sindri.sprite"]["layer"] = 3
    look["sindri.sprite"]["offset"][1] = 0
    return [thing(name, {**look, **script("foes", "Pike", left=more[0], right=more[1], ice=f"{name}-ice")}, x, y),
            thing(f"{name}-ice", flecks("speck-shard", max=80, shape="box", shape_size=[1.6, 0.1], direction=90, spread=70, speed=6, gravity=[0, -14], size=0.3, colors=FROST), x, y)]


def met(level):
    """What helps, what hurts, and what is there to be found."""
    out = []
    for i, (x, y) in enumerate(level.springs[len(level.bells):] if level.bells else level.springs):
        out.append(thing(f"spring-{i}", {**sprite("toadstool.png", 1.5, 1, 3, oy=0.47), **script("things", "Spring"), **flecks("speck-puff", direction=90, spread=120, speed=4, offset=[0, 0.7], colors=DUST, size=0.2)}, x, y))
    for i, (x, y) in enumerate(level.coals):
        out.append(thing(f"coal-{i}", {**sprite("coal.png#burn-0", 1.5, 1.5, 4, unlit=True), **clips("burn", burn=([f"burn-{k}" for k in range(4)], 0.11)), **light(WARM, 1.1, 3.4), **script("things", "Coal"), **flecks(glow=True, speed=4)}, x, y))
    for i, f in enumerate(level.foes):
        if "lamp" in f:
            continue
        kind = "frostling" if f["walks"] else "wisp"
        frames = [f"walk-{k}" for k in range(4)] if f["walks"] else [f"drift-{k}" for k in range(4)]
        size, lift = ((22 * PX, 20 * PX), 0.22) if f["walks"] else ((22 * PX, 24 * PX), 0.0)
        extra = {} if f["walks"] else light((0.55, 0.8, 1.0), 0.6, 2.6)
        out.append(thing(f"{kind}-{i}", {**sprite(f"{kind}.png#{frames[0]}", *size, 4, oy=lift, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}, **THAWS), **clips("go", go=(frames, 0.13)), **extra,
                                         **script("things", "Foe", to_x=f["dx"], to_y=f["dy"], period=round(f["period"], 5), phase=f["phase"], walks=f["walks"]),
                                         **flecks("speck-shard", speed=5, gravity=[0, -12], size=0.34, colors=FROST)}, f["x"], f["y"]))
    for i, f in enumerate(level.small):
        out += small_one(i, f, level)
        if f["after"]:
            out.append(thing(f"later-{i}", script("foes", "Later", of=f"{f['kind']}-{i}", after=f["after"].removeprefix("until_"), until=f["after"].startswith("until_"))))
    for i, (x, y, a, b) in enumerate(level.draughts):
        out.append(thing(f"draught-{i}", {**sprite("white.png", a, b, 3, unlit=True, shader="shaders/draught.wgsl", shader_params=[a, b, 0, 0]), **script("things", "Draught", half_w=a / 2, half_h=b / 2)}, x + a / 2, y + b / 2))
    for i, (x, y) in enumerate(level.cinders):
        out.append(thing(f"ember-{i}", {**sprite("cinder.png#burn-0", 0.75, 0.875, 3, unlit=True), **clips("burn", burn=([f"burn-{(k + i) % 6}" for k in range(6)], 0.09)), "sindri.tags": {"tags": ["ember"]}, **light(WARM, 0.8, 2.6), **script("things", "Ember", key=f"ember_{level.number}_{i}")}, x, y))
    out.append(thing("ember-burst", flecks(glow=True, speed=2.6, lifetime=0.4, size=0.2)))
    for i, (x, y) in enumerate(level.hearts):
        out.append(thing(f"heart-{i}", {**sprite("heart.png", 1, 1, 4, unlit=True), **light((1, 0.5, 0.3), 0.9, 3), **script("things", "Heart", key=f"heart_{level.number}_{i}"), **flecks(glow=True, speed=5, lifetime=0.8)}, x, y))
    for i, g in enumerate(level.gifts):
        out.append(thing(f"gift-cup-{i}", sprite("cup.png", 1.5, 1, 2), g["x"], g["y"]))
        out.append(thing(f"gift-{i}", {**sprite(f"gift-{g['kind']}.png" if g["kind"] in ("blue", "throw", "great", "hook", "burrow") else f"gifts.png#{g['kind']}", 1.5, 1.5, 5, unlit=True), **light(BLUE if g["kind"] == "blue" else WARM, 1.6, 5), **script("things", "Gift", kind=GIFTS.index(g["kind"])),
                                       **flecks(glow=True, max=90, speed=8, lifetime=1.1)}, g["x"], g["y"] + 1.1))
    for i, (x, y) in enumerate(level.oils):
        out.append(thing(f"oil-{i}", {**sprite("oil.png", 1, 1.25, 4), **light(WARM, 0.75, 3.2), **script("things", "Oil", key=f"oil_{level.number}_{i}"), **flecks(glow=True, speed=5, lifetime=0.9)}, x, y + 0.6))
    for i, (x, y, a, b) in enumerate(level.deep):
        out.append(thing(f"deep-{i}", {**sprite("deep-dark.png", a, b, 9, unlit=True), **script("things", "Deep", half_w=a / 2, half_h=b / 2)}, x + a / 2, y + b / 2))
    for i, (x, y, a, b) in enumerate(level.bitter):
        out.append(thing(f"bitter-{i}", {**sprite("white.png", a, b, 8, unlit=True, shader="shaders/bitter.wgsl", shader_params=[a, b, 0, 0]), **script("things", "Bitter", half_w=a / 2, half_h=b / 2)}, x + a / 2, y + b / 2))
    if level.beacon:
        x, y, sea = level.beacon
        beam = dict(speed=BEACON["speed"], period=BEACON["period"], wide=BEACON["wide"])
        out.append(thing("beam", {**sprite("harbour-lit.png", level.width, level.height, 7, unlit=True, shader="shaders/beam.wgsl", shader_params=[0, x, y, sea]), **script("harbour", "Beam", lamp_x=x, lamp_y=y, sea=sea, **beam)}, level.width / 2, level.height / 2))
        w, h = harbour.TOWER["size"]
        out.append(thing("lighthouse", sprite("lighthouse.png", w, h, 3), x + w / 2 - harbour.TOWER["lamp"][0], y + h / 2 - harbour.TOWER["lamp"][1]))
        out.append(thing("harbour-lamp", {**sprite("harbour-lamp.png#cold", 4, 4, 4, unlit=True, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("cold", cold=(["cold"], 1), warm=([f"warm-{k}" for k in range(4)], 0.11))}, x, y))
        w, h = harbour.SHIP["size"]
        for which, a, b in level.ships:
            out.append(thing(f"ship-{int(a)}", sprite(f"ship-{int(which)}.png", w, h, 3), a - harbour.SHIP["hull"][0] + w / 2, b + h / 2))
        out.append(thing("beacon", {**sprite("halo.png", 9, 9, 6, unlit=True, tint=[0.75, 0.93, 1, 0.9]), **light((0.7, 0.9, 1.0), 2.2, 22), **script("harbour", "HarbourLamp")}, x, y))
        out += harbour.answers()
    out += nobody.crowds(level)
    if level.heat:
        out.append(thing("swelter", {**sprite("halo.png", 3.4, 3.4, 7, unlit=True, tint=[1, 0.7, 0.3, 0]), **light(WARM, 0, 6), **script("core", "Swelter")}, 0, -900))
    for i, (x, y, a, b, *_) in enumerate(level.pockets):
        out.append(thing(f"pocket-{i}", {**sprite("white.png", a, b, -2, unlit=True, shader="shaders/pocket.wgsl", shader_params=[a, b, 0.35 if a > 20 else 1, 0]), **light((0.35, 0.62, 1.0), 0.9, max(a, b)), **script("core", "Pocket", half_w=a / 2, half_h=b / 2),
                                         **flecks("speck-puff", rate=3, max=20, lifetime=3, speed=0.25, shape="box", shape_size=[a - 1, b - 1], gravity=[0, -0.05], size=0.12, size_end=0.05, colors=FROST)}, x + a / 2, y + b / 2))
    for i, (x, y) in enumerate(level.bowls):
        out.append(thing(f"bowl-{i}", {**sprite("brazier.png#cold", 1.5, 2.5, 3, oy=0.72), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 7, 1.0, 1.8),
                                       **script("core", "Bowl", key=f"bowl_{level.number}_{i}", all=f"bowls_{level.number}", number=i, many=len(level.bowls)), **flecks(glow=True, speed=5, offset=[0, 0.9], lifetime=0.8)}, x, y))
    if level.ember:
        out.append(thing("ember", {**sprite("halo.png", 5, 5, 4, unlit=True, tint=[1, 0.6, 0.25, 0.9]), **light(WARM, 2.6, 16), **script("core", "OwnEmber"), **flecks(glow=True, max=160, speed=7, lifetime=1.2)}, level.ember[0], level.ember[1] + 1.4))
        out.append(thing("ember-heart", sprite("prop-own-ember.png", 46 * PX, 46 * PX, 5, unlit=True), 0, 0, parent="ember"))
    return out


def cord(id_, a, b, layer, rope=False):
    """A wire pulled straight from one place to another, or a rope."""
    out = thing(id_, sprite("line-cord.png" if rope else "line-wire.png", math.dist(a, b), 0.25 if rope else 0.125, layer, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    half = math.atan2(b[1] - a[1], b[0] - a[0]) / 2
    out["transform_3d"]["rotation"] = [0, 0, round(math.sin(half), 6), round(math.cos(half), 6)]
    return out


def lines(level):
    """A basket on a line, tied up over a bowl that wants lighting: `throw.decay`."""
    out = []
    for i, s in enumerate(level.signals):
        (x, y), start, end = s["at"], s["start"], s["end"]
        plumb = start[0] == end[0]
        # The way the tie goes, from the basket to the bowl.
        # All of it wire, but for the last, which is rope and burns.
        ties = [start, *s["by"], (x, y + 2.7), (x, y + 1.5)]
        if not plumb:
            out.append(thing(f"line-post-{i}", sprite("line-post.png", 1, 3, 1, oy=1.2 - PX), end[0], end[1] - LINE))
        out += [thing(f"line-ring-{i}-{k}", sprite("line-hook.png", 0.5, 0.5, 1), *at) for k, at in enumerate(s["by"])]
        out += [cord(f"line-tie-{i}-{k}", a, b, 2, rope=k == len(ties) - 2) for k, (a, b) in enumerate(zip(ties, ties[1:]))]
        out += [
                thing(f"line-from-{i}", sprite("line-post.png", 1, 3, 1, oy=1.2 - PX - LINE), *start) if s["post"] else thing(f"line-from-{i}", sprite("line-hook.png", 0.75, 0.75, 1), *start),
                cord(f"line-rope-{i}", start, (start[0], start[1] - 1) if plumb else end, 2),
                thing(f"line-basket-{i}", {**sprite("line-basket.png#shut", 1.5, 1.75, 5, oy=-0.8), **clips("shut", shut=(["shut"], 1), open=(["open"], 1)), **flecks("speck-puff", speed=2.4, lifetime=0.5, offset=[0, -1.2], gravity=[0, -6], size=0.24, size_end=0.1, colors=DUST)}, *start),
                thing(f"signal-{i}", {**sprite("signal.png#cold", 1.5, 2.5, 3, oy=1.25 - PX), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 7, 1.7, 1.8), **flecks(glow=True, speed=5, offset=[0, 1.7], lifetime=0.8),
                                      **script("throw", "Signal", key=f"signal_{level.number}_{i}", number=i, ties=len(ties) - 1, heart=s["heart"], from_x=start[0], from_y=start[1], to_x=end[0], to_y=round(end[1], 5))}, x, y)]
    return out


def beacons(level):
    """Every fire and lamp, once it is lit, as something for a flame to live on and leap to."""
    n = level.number
    at = [(x, y + 0.5, f"brazier_{n}_{i}") for i, (x, y) in enumerate(level.braziers)] + [(x, y + 1.6, f"lamp_{n}_{i}") for i, (x, y) in enumerate(level.lamps)]
    at += [(f["x"], f["y"] + 0.6, f"fire_{f['house']}") for f in level.fires] + [(x, y, "fire_6") for x, y in level.moth_lamps]
    at += [(s["at"][0], s["at"][1] + 1.6, f"signal_{n}_{i}") for i, s in enumerate(level.signals)]
    if level.hearth:
        at.append((level.hearth[0], level.hearth[1] + 0.5, f"hearth_{n}"))
    at += [(x, y + 0.7, f"wick_{n}_{i}") for i, (x, y) in enumerate(level.wicks)]
    return [thing(f"beacon-{i}", {**sprite("halo.png", 6, 6, 16, unlit=True, tint=[1, 0.72, 0.36, 0]), "sindri.tags": {"tags": ["beacon"]}, **script("flame", "Beacon", key=key)}, x, y) for i, (x, y, key) in enumerate(at)]


INK_DROPS = [[0.05, 0.05, 0.11, 1], [0.03, 0.03, 0.08, 1], [0.02, 0.02, 0.06, 0]]


def the_flume(level):
    """The trough along the top of the mill, and what comes along it after the hare: `chase.decay`."""
    if not level.flume:
        return []
    left, right, weak, strong = level.flume
    tall = len(level.rows)
    full = lambda x, y: level.rows[tall - 1 - y][x : x + 1] in ("#", "%")  # noqa: E731
    top = [next(y for y in range(tall - 1, 0, -1) if full(x, y)) + 1 for x in range(left, right)]
    out = []
    for i in range(0, right - left - 1, 2):
        if top[i] == top[i + 1]:
            k = (0, 1, 0, 2, 1, 0, 3, 1, 0, 1, 2)[i // 2 % 11]
            weakly = weak <= left + i < strong
            out.append(thing(f"weak-side-{(left + i - weak) // 2}" if weakly else f"flume-{i // 2}", sprite(f"flume.png#side-{0 if weakly else k}", 2, 1.5, -1, oy=0.72, tint=[0.72, 0.74, 0.86, 1]), left + i + 1, top[i]))
    under = [y for y in range(tall) if full(left + 40, y) and y > 20][0]
    for x in range(left + 8, right - 3, 13):
        if any(abs(x - w["at"][0]) < 7 for w in level.wheels) or weak - 3 < x < strong + 2:
            continue
        foot = next(y for y in range(under - 1, 0, -1) if full(x, y)) + 1
        for k in range(-(-(under - foot) // 4)):
            out.append(thing(f"trestle-{x}-{k}", sprite("flume-trestle.png", 3, 4, -3, tint=[0.42, 0.45, 0.62, 1]), x, under - 2 - k * 4))
    out += [thing(f"weak-board-{k}", {**sprite(f"flume-piece-{k}.png", 2, 2, 1), **flecks("speck-shard", max=40, direction=90, spread=140, speed=6, lifetime=0.9, shape="box", shape_size=[1.8, 0.4], gravity=[0, -16], size=0.28, colors=[[0.85, 0.72, 0.55, 1], [0.42, 0.29, 0.27, 0]])}, weak + 1 + 2 * k, top[weak - left] - 1) for k in range((strong - weak) // 2)]
    out.append(thing("weak-pole", sprite("flume-pole.png", strong - weak + 1, 9 * PX, -1, oy=-3.5 * PX), (weak + strong) / 2, top[weak - left]))
    # How high it is, from where on: the thing has a great many feet to put somewhere.
    steps = [i for i in range(len(top)) if i == 0 or top[i] != top[i - 1]]
    out += [thing(f"deck-{k}", {}, left + i, top[i]) for k, i in enumerate(steps)]
    return out + what_was_in_it(level, len(steps))


def what_was_in_it(level, steps):
    """What came up out of the dog: it is put together from these, every frame."""
    (x, y), away = level.dog["at"], -400
    drips = dict(shape="box", shape_size=[3.6, 0.8], direction=-90, spread=60, speed=2.5, lifetime=0.8, gravity=[0, -16], size=0.26, size_end=0.1, colors=INK_DROPS)
    parts = {name: [f"{name}-{k}" for k in range(many)] for name, many in husk.SHEETS["husk-body"][0].items()}
    faces = {name: ([f"{name}-{k}" for k in range(many)], husk.PACE.get(name, 1)) for name, many in husk.SHEETS["husk-head"][0].items()}
    fingers = {name: ([f"{name}-{k}" for k in range(many)], husk.PACE[name]) for name, many in husk.SHEETS["husk-hand"][0].items()}
    out = [thing("husk", {**sprite("husk-body.png#go-0", 6.5, 4.5, 7, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("go", **{name: (frames, husk.PACE.get(name, 1)) for name, frames in parts.items()}),
                          **flecks("speck-puff", max=160, **drips), **script("chase", "CameOut", dog_x=x, dog_y=y, decks=steps, weak=level.flume[2], strong=level.flume[3])}, x, away),
           thing("husk-head", {**sprite("husk-head.png#shut-0", 4, 4, 9, unlit=True, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("shut", **faces, **{f"split-{k}": ([f"split-{k}"], 1) for k in range(3)}), **light((0.8, 0.86, 1), 0.5, 4.5)}, x, away),
           thing("husk-neck", sprite("husk-lower.png", 4, 0.75, 8), x, away)]
    for i in range(8):
        far = i % 2 == 0
        over = 4 if far else 8
        out += [thing(f"husk-upper-{i}", sprite(f"husk-{'far-' if far else ''}upper.png", 3.5, 0.875, over), x, away), thing(f"husk-lower-{i}", sprite(f"husk-{'far-' if far else ''}lower.png", 4, 0.75, over), x, away),
                thing(f"husk-hand-{i}", {**sprite("husk-hand.png#plant-0", 2.25, 1.75, over, oy=0.875 - PX), **clips("plant", **fingers)}, x, away)]
    out += [thing(f"husk-strand-{i}", sprite("husk-strand.png", 3, 0.5, 6), x, away) for i in range(4)]
    out += [thing(f"husk-stain-{i}", {**sprite("husk-stain.png#boil-0", 4, 1.125, 7, oy=0.5), **clips("boil", boil=([f"boil-{k}" for k in range(6)], husk.PACE["boil"])), **flecks("speck-puff", max=80, direction=90, spread=70, speed=6, lifetime=0.6, shape="box", shape_size=[1.2, 0.2], gravity=[0, -16], size=0.26, size_end=0.1, colors=INK_DROPS)}, x, away) for i in range(2)]
    out += [thing(torn, {**sprite(f"{torn}.png#gag-0", 6, 5, 5, oy=2.5 - PX), **clips("gag-0", **{name: ([name], 1) for name in husk.names("dog-torn")})}, x, away) for torn in ("dog-torn", husk.WARM)]
    # And who that was, once it is out of there for good.
    away_with = lambda colors, fall: flecks("speck-puff", max=90, direction=90, spread=120, speed=2.5, shape="box", shape_size=[0.9, 2.4], offset=[0, 1.5], lifetime=0.9, gravity=[0, fall], size=0.26, size_end=0.08, colors=colors)  # noqa: E731
    does = lambda kind: {name: ([f"{name}-{k}" for k in range(many)], husk.PACE[name]) for name, many in husk.MILLER[kind].items()}  # noqa: E731
    small_w, small_h = husk.SMALL[0] * PX, husk.SMALL[1] * PX
    out += [thing("miller-pool", {**sprite("husk-stain.png#boil-0", 4, 1.125, 4, oy=0.5), **clips("boil", boil=([f"boil-{k}" for k in range(6)], husk.PACE["boil"]))}, x, away),
            thing("miller-dark", {**sprite("miller-dark.png#rises-0", small_w, small_h, 6, oy=small_h / 2, unlit=True, shader="shaders/forgotten.wgsl", shader_params=[1, 0.1, 0, 0]), **clips("rises", **does("miller-dark")), **away_with(INK_DROPS, -12)}, x, away),
            thing("miller", {**sprite("awake-miller.png#stand-0", 3.5, 4.125, 6, oy=4.125 / 2 - PX, unlit=True, shader="shaders/woken.wgsl", shader_params=[0, 7, 1, 0]), **clips("stand", **does("awake-miller")),
                             **light(WARM, 0, 5, 1.6), **away_with(DUST, 3), **script("miller", "Miller")}, x, away)]
    out.append(thing("dog-drool", flecks("speck-puff", max=80, direction=90, spread=130, speed=4, lifetime=0.7, gravity=[0, -14], size=0.24, size_end=0.08, colors=INK_DROPS), x, away))
    return out + [picture(f"husk-closing-{side}", f"husk-closing-{side}", 1.2, 2.02, anchor=side, layer=58, tint=[1, 1, 1, 0]) for side in ("left", "right")]


def the_dog(level):
    """The miller's dog: in the yard it was told to keep, or by the fire it went home to."""
    if not level.dog:
        return []
    x, y = level.dog["at"]
    kinds = {}
    for name in dog.NAMES:
        kinds.setdefault(name.rsplit("-", 1)[0], []).append(name)
    pace = {"run": 0.075, "crouch": 0.07, "lie": 0.9, "sleep": 0.9, "stand": 0.3, "look": 0.22}
    playing = "cold-lie" if level.dog["ends"] else "warm-sleep"
    seen = {**sprite(f"dog.png#{playing}-0", 4, 3, 5, oy=1.5 - PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}),
            **clips(playing, **{kind: (frames, pace.get(kind.split("-")[1], 0.16)) for kind, frames in kinds.items()})}
    if not level.dog["ends"]:
        seen["sindri.sprite"]["tint"] = [0.72, 0.72, 0.8, 1]  # it lies very near the fire
        return [thing("dog", {**seen, **script("dog", "DogAtHome")}, x, y)]
    left, right = level.dog["ends"]
    out = [thing("dog", {**seen, **light((0.55, 0.8, 1.0), 0.4, 5, 1.0), **script("dog", "Dog", left=left, right=right),
                         **flecks("speck-puff", max=90, direction=90, spread=150, speed=4, lifetime=0.6, shape="box", shape_size=[2.4, 0.3], offset=[0, 0.3], gravity=[0, -6], size=0.34, size_end=0.1, colors=DUST)}, x, y),
           thing("dog-warmth", flecks(glow=True, max=90, speed=5, lifetime=0.8, shape_size=[1.2, 0.7], offset=[0, 1.1]), parent="dog"),
           thing("frost-run", {**sprite("frost-run.png", 1.75, 1.25, 5, oy=0.6), **light((0.55, 0.8, 1.0), 0.9, 2.6, 0.5), **script("dog", "FrostRun"),
                               **flecks("speck-shard", speed=3, lifetime=0.4, offset=[0, 0.2], gravity=[0, -9], size=0.26, colors=FROST)}, x, y - 400)]
    post = level.dog["post"]
    dust = flecks("speck-puff", max=90, direction=90, spread=120, speed=4, lifetime=0.6, shape="box", shape_size=[0.8, 0.2], offset=[0, 0.2], gravity=[0, -7], size=0.32, size_end=0.1, colors=DUST)
    splinters = flecks("speck-shard", max=60, direction=90, spread=130, speed=5, lifetime=0.8, shape_size=[0.6, 0.8], offset=[0, 1], gravity=[0, -14], size=0.26, colors=[[0.85, 0.72, 0.55, 1], [0.42, 0.29, 0.27, 0]])
    out += [{**out[2], "id": "frost-run-1", "name": "frost-run-1"},
            thing("dog-breath", flecks("speck-puff", speed=0.7, lifetime=1.1, direction=70, spread=30, offset=[1.4, 0.6], gravity=[0, 0.6], size=0.2, size_end=0.44, colors=[[0.8, 0.88, 1, 0.5], [0.7, 0.8, 1, 0]]), parent="dog"),
            thing("dog-eyes", {**sprite("dog-eyes.png", 16 * PX, 9 * PX, 12, unlit=True, tint=[1, 1, 1, 0]), **light((0.5, 0.85, 1.0), 0, 4, 1.0)}, x, -400),
            thing("dog-post", {**sprite("dog-post.png", 16 * PX, 18 * PX, 3, oy=9 * PX - PX), **splinters, **script("chain", "Post")}, post, y),
            thing("dog-post-top", sprite("dog-post-top.png", 16 * PX, 26 * PX, 3), 0, 1 + 13 * PX - PX, parent="dog-post"),
            thing("chain-dust", dust, x, -400),
            thing("chain", script("chain", "Chain", floor_y=y + 0.1, ring_y=y + 0.62)),
            thing("whiteout", {**sprite("white.png", 1, 1, 10, unlit=True, shader="shaders/storm.wgsl", shader_params=[0, 0, 7.4, 0]), **script("chain", "Whiteout")}, x, y),
            *named("THE MILLER'S/DOG")]
    out += [thing(f"link-{i}", sprite("chain-link.png", 12 * PX, 7 * PX, 6), post, y) for i in range(14)]
    for i, (at, wide, tall) in enumerate(((left + 0.5, 1, 6), (right + 1, 2, 9))):
        # Down, it is in the ground, and behind it.
        out.append(thing(f"rime-{i}", {**nine("ice", wide, tall, -1), "sindri.physics2d.collider": {"pieces": [box(0, 0, wide, tall)]}, **script("dog", "Rime", tall=tall),
                                       **flecks("speck-shard", shape="box", shape_size=[wide, 1], offset=[0, tall / 2 - 0.5], speed=3, gravity=[0, -12], size=0.3, colors=FROST)}, at, y - tall / 2 - 0.02))
    return out


def the_snowman(level):
    """What three children made by the lamp road; whom it made; and what is left when it is warm."""
    out = [thing(f"strayed-{i}", {**sprite("snowman.png#whole-stand-0", 6, 6, 4, oy=3 - PX), **script("snowman", "Strayed", to=to)}, x, y) for i, (x, y, to) in enumerate(level.strayed)]
    for i, (x, y, wide) in enumerate(level.snow_tracks):
        out.append(thing(f"snow-track-{i}", {**sprite("snow-track.png", wide, 1.125, 3, oy=-0.19), **script("snowman", "SnowTrack")}, x + wide / 2, y))
    for step, x, y, waits in level.snow_hares:
        frame = "made-0" if step > 1 else "begun-0"
        out.append(thing(f"snow-hare-{step:.0f}", {**sprite(f"snow-hare.png#{frame}", 6, 6, 4, oy=3 - PX), **script("snowman", "SnowHare", step=step, waits=waits)}, x, y))
    if not level.snowman:
        return out
    (x, y), (left, right) = level.snowman["at"], level.snowman["ends"]
    still = lambda names: {n: ([n], 1) for n in names}  # noqa: E731
    snow = flecks("speck-puff", max=160, direction=90, spread=140, speed=4, lifetime=0.7, shape="box", shape_size=[1.8, 0.5], offset=[0, 0.4], gravity=[0, -8], size=0.34, size_end=0.1, colors=DUST)
    out += [thing("snowman", {**sprite("snowman.png#whole-stand-0", 6, 6, 5, oy=3 - PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("whole-stand-0", **still(snowman.NAMES)), **light(WARM, 0, 5, 1.8),
                              **script("snowman", "Snowman", left=left, right=right), **snow}, x, y),
            thing("closer", {**sprite("white.png", 120, 50, 3, unlit=True, tint=[0.002, 0.002, 0.009, 0]), **script("snowman", "Closer")}, (left + right) / 2, y + 6),
            thing("snowman-warmth", flecks(glow=True, max=90, speed=5, lifetime=0.8, shape_size=[1, 1], offset=[0, 1.8]), parent="snowman"),
            thing("wearer", {**sprite("wearer.png#all-stand-0", 12, 11, 7, oy=5.5 - PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("all-stand-0", **still(wearer.NAMES)), **light(WARM, 0, 5, 2.4), **script("wearer", "Wearer"),
                             **flecks("speck-puff", max=200, direction=90, spread=150, speed=6, lifetime=0.9, shape="box", shape_size=[2.2, 2.4], offset=[0, 2.4], gravity=[0, -9], size=0.4, size_end=0.1, colors=DUST)}, x, y),
            thing("wearer-hands", snow, x, y),
            thing("snow-small", {**sprite("snow-small.png#stand-0", 6, 6, 4, oy=3 - PX), **clips("stand-0", **still(snowman.SMALL)), **script("snowman", "SnowSmall", left=left + 1, right=right - 1)}, x + 13.6, y),
            thing("kindling", {**sprite("kindling.png", 1, 1, 6, unlit=True), **light(WARM, 1, 4), **script("snowman", "Kindling"), **flecks(glow=True, speed=5, lifetime=0.9)}, x + 11, y),
            thing("overhead", flecks("speck-puff", max=80, lifetime=1.2, speed=0.5, direction=270, spread=40, shape="box", shape_size=[0.9, 0.1], gravity=[0, -7], drag=0.3, size=0.2, size_end=0.1, layer=6, colors=DUST), x, y - 1.1),
            *named("SOMEBODY TO/WAIT WITH")]
    for i in range(3):
        out.append(thing(f"snow-lump-{i}", {**sprite("snow-lump.png", 2, 2, 8), **script("wearer", "SnowLump"), **snow}, x, y))
        # In the ground, and behind it.
        out.append(thing(f"grasp-{i}", {**sprite("grasp.png", 3, 5, -1, oy=-2.5), **script("wearer", "Grasp"), **snow}, x, y))
        out.append(thing(f"snow-folk-{i}", {**sprite("snow-folk.png#stand-0", 6, 6, 4, oy=3 - PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("stand-0", **still(snowman.OTHERS)), **script("snowman", "SnowFolk", number=i), **snow}, x, y))
    memory = dict(unlit=True, shader="shaders/shade.wgsl", shader_params=[0, -400, 0, 0])
    for i, (kind, off, after) in enumerate((("child-stand", -1.9, 2.6), ("child-wave", 2.1, 3.1), ("child-stand", 3.7, 3.5))):
        out.append(thing(f"maker-{i}", {**sprite(f"shade-{kind}.png", 3.5, 4.125, 4, oy=4.125 / 2 - PX, **memory), **script("snowman", "Makers", off=off, after=after)}, x, y - 400, sx=-1 if off > 0 else 1))
    for i, at in enumerate((left - 1, right + 1)):
        # Down, it is in the ground, and behind it.
        out.append(thing(f"rime-{i}", {**sprite("snow-wall.png", 2, 7, -1), "sindri.physics2d.collider": {"pieces": [box(0, 0, 2, 7)]}, **script("dog", "Rime", tall=7), **flecks("speck-puff", shape="box", shape_size=[2, 1], offset=[0, 3], speed=3, gravity=[0, -8], size=0.34, colors=DUST)}, at, y - 3.52))
    return out


def the_school(level):
    """Six coats at their desks, three more upstairs, and the bell they are all waiting for."""
    if not level.school:
        return []
    (left, right), (x, y), free, tied = level.school["ends"], level.school["at"], level.school["free"], level.school["tied"]
    n = level.number
    still = lambda names: {k: ([k], 1) for k in names}  # noqa: E731
    cloth = dict(color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]})
    w, h = school.WIDE * PX, school.TALL * PX
    puff = flecks("speck-puff", max=70, speed=3, lifetime=0.8, offset=[0, 1.2], gravity=[0, -2], drag=1, size=0.28, size_end=0.1, colors=DUST)
    out = [thing("school-board", {**sprite("school-board.png#plain", 6, 4, -6), **clips("plain", **still(school.BOARD)), **script("school", "SchoolBoard")}, 84, y + 6.6)]
    seats = [s["x"] for s in level.scenery if s["kind"] == "desk" and s["y"] == y and abs(s["x"] - free) > 0.6]
    for i, at in enumerate(seats):
        out.append(thing(f"pupil-{i}", {**sprite(f"school-coat.png#{i}-sit", w, h, 3, oy=h / 2 - PX, **cloth), **clips(f"{i}-sit", **still([k for k in school.NAMES if k[0] == str(i)])), **light(WARM, 0, 3, 1.4), **puff, **script("school", "SchoolCoat", number=i)}, at - 0.5, y))
        # Down, it is in the ground, and behind it.
        out.append(thing(f"school-arm-{i}", {**sprite(f"school-arm.png#{i}", 1.5, 5.25, -1, oy=-5.25 / 2 + 0.25), "sindri.physics2d.collider": {"pieces": [box(0, -LEDGE_THICK / 2, 1.3, LEDGE_THICK, LEDGE_BIT)]}, **one_way(), "sindri.tags": {"tags": ["ledge"]},
                                             **flecks("speck-puff", max=40, speed=4, lifetime=0.5, direction=90, spread=80, gravity=[0, -8], size=0.24, colors=DUST), **script("school", "SchoolArm", number=i)}, at, y))
        out.append(thing(f"peg-{i}", {**sprite(f"school-hung.png#{i}", 20 * PX, 30 * PX, -3, oy=-13 * PX, tint=[1, 1, 1, 0]), **puff, **script("school", "SchoolPeg", number=i)}, 51.4 + (i - 2.5) * 11 * PX, y + 2.5))
    # The bell sees where they all are, and says what is next.
    out.append(thing("school-bell", {**sprite("school-bell.png#tied", 3.5, 4, 4, **cloth), **clips("tied", **still(["tied", "cold", "warm", "empty"])), **light(WARM, 0, 9), **flecks("speck-puff", max=60, speed=2.5, lifetime=1.0, offset=[0, -1.7], gravity=[0, -3], size=0.26, colors=[[0.75, 0.3, 0.32, 1], [0.5, 0.2, 0.3, 0]]),
                                     **script("school", "SchoolBell", left=left, right=right, floor_y=y, free_x=free)}, x, tied))
    out += [thing("bell-warmth", flecks(glow=True, max=120, speed=5, lifetime=0.8, shape_size=[1.2, 1.4]), parent="school-bell"),
            thing("bell-shine", {**sprite("halo.png", 2.6, 2.6, 10, unlit=True, tint=[0.75, 0.86, 1, 0]), **flecks("speck-shard", max=30, speed=2.5, lifetime=0.4, gravity=[0, 0], size=0.2, layer=11, colors=[[0.9, 0.96, 1, 1], [0.6, 0.75, 1, 0]])}, x, tied),
            thing("school-reach", {**sprite("school-reach.png#0", 4, 0.75, 11, ox=1.875), **clips("0", **still([str(i) for i in range(6)])), **script("school", "SchoolReach")}, x, y),
            thing("school-dark", {**sprite("white.png", 1, 1, 10, unlit=True, shader="shaders/schooldark.wgsl", shader_params=[0, 0, 6, 0], tint=[1, 1, 1, 0]), **script("school", "SchoolDark")}, x, y),
            thing("little-bell", {**sprite("little-bell.png", 12 * PX, 14 * PX, 6, unlit=True), **light(WARM, 0.9, 4), **flecks(glow=True, speed=5, lifetime=0.9), **script("school", "LittleBell")}, x, y),
            thing("count", {**flecks("speck-puff", max=40, speed=0.6, lifetime=0.9, direction=270, spread=30, shape="box", shape_size=[7, 0.1], gravity=[0, -5], size=0.2, size_end=0.12, colors=DUST), **script("school", "SchoolCount", steps_x=26)}, x, y),
            *named("WHAT THEY WERE TOLD/TO WAIT FOR")]
    out += who_rings(x, y)
    for k in range(2):
        out.append(thing(f"bell-rope-{k}", sprite("white.png", 2 * PX, 1, 3, tint=[0.55, 0.45, 0.34, 1]), x, tied))
    out.append(thing("bell-pull", {**sprite("bell-pull.png", 8 * PX, 4, 3, oy=-2), **light(WARM, 0.5, 2.5, -3.6)}, x, y))
    a, b, wide = level.boards[0]
    out.append(thing("school-boards", {**sprite("school-planks.png", wide, 1, 1, oy=-0.32), "sindri.physics2d.collider": {"pieces": [box(0, -LEDGE_THICK / 2, wide - 0.05, LEDGE_THICK, LEDGE_BIT)]}, **one_way(), "sindri.tags": {"tags": ["ledge"]},
                                       **flecks("speck-puff", max=90, speed=6, lifetime=0.9, shape="box", shape_size=[wide, 0.3], gravity=[0, -14], size=0.36, colors=[[0.6, 0.42, 0.3, 1], [0.3, 0.2, 0.2, 0]]), **script("school", "SchoolBoards")}, a + wide / 2, b))
    for i, at in enumerate((left - 1.4, right + 1.4)):
        # It comes down out of the wall over the doorway.
        out.append(thing(f"rime-{i}", {**nine("gate-door", 1, 4, -1), "sindri.physics2d.collider": {"pieces": [box(0, 0, 1, 4)]}, **script("dog", "Rime", tall=-4, wood=True), **flecks("speck-puff", shape="box", shape_size=[1, 0.2], offset=[0, -2], speed=3, gravity=[0, -5], size=0.3, colors=DUST)}, at, y + 6))
    # What holds the bolt.
    door, end = level.doors[0]["box"], level.wicks[0]
    a, b = door[0] + 1.6, end[0]
    out += [thing("school-cord", {**sprite("white.png", 1, 2 * PX, -4, tint=[0.66, 0.54, 0.36, 1]), **script("school", "SchoolCord", key=f"wick_{n}_0", wide=round(b - a, 3), from_x=a)}, (a + b) / 2, y + 1.45),
            thing("cord-end", {**light(WARM, 0, 4), **flecks(glow=True, max=80, speed=2, lifetime=0.5)}, b, y + 1.45)]
    if level.older:
        x0, y0, every = level.older
        for i in range(3):
            out.append(thing(f"older-{i}", {**sprite(f"school-coat.png#{i + 1}-sit", w * 1.12, h * 1.12, 3, oy=h * 0.56 - PX, tint=[0.72, 0.7, 0.8, 1]), **clips(f"{i + 1}-sit", **still([f"{i + 1}-{p}" for p in ("sit", "turn", "out")])), **script("school", "SchoolOlder", number=i, first_x=x0, every=every)}, x0, y0))
            out.append(thing(f"peg-{6 + i}", {**sprite(f"school-hung.png#{i + 1}", 23 * PX, 34 * PX, -3, oy=-15 * PX, tint=[1, 1, 1, 0]), **puff, **script("school", "SchoolPeg", number=6 + i)}, x0 + 1 + i * 1.4, y0 + 3.4))
    return out


def who_rings(x, y):
    """What hangs in the school bell, where its tongue should be: out of sight, until it is not."""
    black = dict(colors=[[0.02, 0.02, 0.05, 1], [0.02, 0.02, 0.05, 0]], gravity=[0, -16], size=0.26, size_end=0.1, lifetime=1.1)
    away = y - 400
    faces = {**{name: ([name], 1) for name in clapper.NAMES}, "ball": (["ball-0"], 1), "shut": (["shut-0"], 1), "scream": ([f"scream-{k}" for k in range(3)], 0.06)}
    fingers = {"plant": ([f"plant-{k}" for k in range(3)], husk.PACE["plant"])}
    out = [thing("clapper", {**sprite("clapper.png#ball-0", 3, 3, 11, unlit=True, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("ball", **faces),
                             **flecks("speck-puff", max=70, speed=1.2, direction=270, spread=70, shape="box", shape_size=[1, 0.4], offset=[0, -0.6], **black), **script("clapper", "SchoolClapper")}, x, y),
           thing("clapper-drips", flecks("speck-puff", max=30, speed=0.6, direction=270, spread=30, shape="box", shape_size=[1.6, 0.1], **black), x, y),
           thing("clapper-dust", flecks("speck-puff", max=70, speed=6, lifetime=0.6, shape="box", shape_size=[1.6, 0.2], offset=[0, 0.2], direction=90, spread=150, gravity=[0, -8], size=0.34, size_end=0.1, colors=DUST), x, y)]
    out += [thing(f"clapper-knuckle-{i}", sprite("clapper-knuckle.png", 18 * PX, 1, 3), x, away) for i in range(7)]
    for i in range(2):
        out += [thing(f"clapper-{which}-{i}", sprite(f"clapper-{which}.png", wide * PX, tall * PX, 8), x, away) for which, (wide, tall) in (("upper", clapper.UPPER), ("lower", clapper.LOWER))]
        out.append(thing(f"clapper-hand-{i}", {**sprite("husk-hand.png#plant-0", 2.25, 1.75, 9, oy=0.875 - PX), **clips("plant", **fingers)}, x, away))
    return out


def put_away(level):
    """Whatever there is to be found here, for a little bell to ring by, and the bell."""
    n = level.number
    at = [(x, y, f"heart_{n}_{i}") for i, (x, y) in enumerate(level.hearts)] + [(k["x"], k["y"] + 0.6, f"keep_{KEEPSAKES.index(k['kind'])}") for k in level.keepsakes]
    at += [(x, y + 0.6, f"oil_{n}_{i}") for i, (x, y) in enumerate(level.oils)] + [(x, y + 0.7, f"wick_{n}_{i}") for i, (x, y) in enumerate(level.wicks)]
    return [thing(f"hidden-{i}", script("school", "Hidden", key=key), x, y) for i, (x, y, key) in enumerate(at)] + [
        thing("jingle", {**sprite("little-bell.png", 12 * PX, 14 * PX, 12, unlit=True, tint=[1, 1, 1, 0]), **script("school", "Jingle")}, *(level.start or (1, 1)))]


def the_quilt(level):
    """What Hearthwick sewed, and what it shakes out."""
    if not level.quilt:
        return []
    (left, right), (x, y) = level.quilt["ends"], level.quilt["at"]
    kinds = {}
    for name in quilt.NAMES:
        kinds.setdefault(name.rsplit("-", 1)[0], []).append(name)
    pace = {"roll": 0.07, "stand": 0.2, "heap": 0.9, "drape": 1.1, "tuck": 0.6, "shake": 0.08, "dazed": 0.3, "flat": 0.4}
    out = [thing("quilt", {**sprite("quilt.png#cold-heap-0", 8, 6, 7, oy=3 - PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}),
                           **clips("cold-heap", **{kind: (frames, pace.get(kind.split("-")[1], 0.14)) for kind, frames in kinds.items()}), **light((0.55, 0.8, 1.0), 0.5, 6, 2.0),
                           **script("quilt", "Quilt", left=left, right=right),
                           **flecks("speck-shard", max=90, speed=3, lifetime=0.7, shape="box", shape_size=[3, 3], offset=[0, 2], gravity=[0, -9], size=0.26, colors=FROST)}, x, y),
           thing("quilt-warmth", flecks(glow=True, max=90, speed=4, lifetime=0.9, shape_size=[1.6, 1.4], offset=[0, 1.6]), parent="quilt"),
           thing("quilt-dust", flecks("speck-puff", max=90, speed=5, lifetime=0.6, shape="box", shape_size=[7, 0.2], offset=[0, 0.2], direction=90, spread=160, gravity=[0, -5], size=0.34, size_end=0.1, colors=DUST), parent="quilt"),
           thing("quilt-shadow", sprite("quilt-shadow.png", 7, 0.75, 3, tint=[1, 1, 1, 0]), x, y - 0.12),
           # Down, it is in the ground, and behind it.
           thing("rime-0", {**nine("ice", 2, 7, -1), "sindri.physics2d.collider": {"pieces": [box(0, 0, 2, 7)]}, **script("dog", "Rime", tall=7),
                            **flecks("speck-shard", shape="box", shape_size=[2, 1], offset=[0, 3], speed=3, gravity=[0, -12], size=0.3, colors=FROST)}, right + 1, y - 3.52)]
    out += quilt_pieces(left, right, y)
    for i in range(8):
        out.append(thing(f"needle-{i}", {**sprite("needle.png", 10 * PX, 1.5, 5), **light((0.55, 0.8, 1.0), 0.7, 1.8), **script("quilt", "Needle"),
                                         **flecks("speck-shard", speed=3, lifetime=0.4, gravity=[0, -9], size=0.24, colors=FROST)}, x, -400))
    return out


def quilt_pieces(left, right, y):
    """What it comes apart into, the inside of it, and what it sews the room up with."""
    cold = (0.55, 0.8, 1.0)
    middle, wide = (left + right) / 2, right - left + 4
    out = [thing("lining", {**sprite("white.png", wide, 15.4, -2, oy=7.7, shader="shaders/lining.wgsl", shader_params=[0, 0, 0, 0], tint=[1, 1, 1, 0]), **script("patches", "Lining")}, middle, y - 0.1),
           thing("rolling", {**sprite("white.png", wide - 4, 3, 7, oy=1, shader="shaders/rolling.wgsl", shader_params=[0, 0, 0, 0]), **script("patches", "Rolling")}, middle, y),
           thing("under", {**sprite("white.png", 1, 1, 5, unlit=True, shader="shaders/covered.wgsl", shader_params=[0, 0, 7, 0], tint=[1, 1, 1, 0]), **script("patches", "Under")}, middle, y),
           thing("lump", {**sprite("quilt-lump.png", 34 * PX, 18 * PX, 3, oy=8 * PX, tint=[1, 1, 1, 0]), **script("patches", "Lump")}, 113, y + 0.62),
           thing("dent", {**sprite("needle-dent.png", 28 * PX, 10 * PX, 6, unlit=True), **flecks("speck-puff", max=60, speed=3, lifetime=0.4, direction=90, spread=120, gravity=[0, -6], size=0.24, size_end=0.1, colors=DUST)}, middle, -400),
           thing("big-needle", {**sprite("needle-big.png", 14 * PX, 100 * PX, 7), **light(cold, 0.8, 3), **script("patches", "BigNeedle")}, middle, -400),
           thing("seam-ash", flecks(glow=True, max=90, speed=6, lifetime=0.6), middle, -400),
           *named("WHAT FORTY HOUSES/SEWED")]
    for i, way in enumerate((-1, 1)):
        out.append(thing(f"fold-{i}", {"sindri.physics2d.collider": {"pieces": [box(0, 0, 2, 18)]}, **script("patches", "Fold", way=way)}, middle, -400))
    for i in range(3):
        out.append(thing(f"stitch-{i}", {**sprite("stitch.png", 20 * PX, 20 * PX, 6, unlit=True, tint=[1, 1, 1, 0]), **light(WARM, 0, 3), **script("patches", "Stitch", number=i), **flecks(glow=True, max=60, speed=6, lifetime=0.7)}, middle, -400))
    for i in range(6):
        out.append(thing(f"seam-{i}", {**sprite("seam.png", 1, 0.5, 8, unlit=True), **script("patches", "Seam")}, middle, -400))
    for i in range(40):
        out.append(thing(f"patch-{i}", {**sprite(f"patch.png#cold-{i * 5 % 8}", 1, 1, 7, tint=[1, 1, 1, 0], color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}),
                                        **clips("cold", cold=([f"cold-{i * 5 % 8}"], 1), warm=([f"warm-{i * 5 % 8}"], 1)), **light(WARM, 0, 2.6), **script("patches", "Patch", number=i)}, middle, y + 1))
    for i in range(8):
        out.append(thing(f"patch-step-{i}", {"sindri.physics2d.collider": {"pieces": [box(0, -LEDGE_THICK / 2, 2.95, LEDGE_THICK, LEDGE_BIT)]}, **one_way(), **flecks(glow=True, max=40, speed=4, lifetime=0.6, shape="box", shape_size=[2.6, 0.3]), **script("patches", "PatchStep", number=i)}, middle, -400))
    asleep = {"unlit": True, "shader": "shaders/shade.wgsl", "shader_params": [0, 0, 0, 0]}
    for i, x in enumerate((113, 108, 103, 94, 89.5, 86.5, 79)):
        out.append(thing(f"sleeper-{i}", {**sprite("shade-child-sleep.png", 3.5, 4.125, 4, oy=4.125 / 2 - PX, **asleep), **script("patches", "Sleeper")}, x, y + 0.9, sx=1))
    return out


def the_stoker(level):
    """What the old works breathe by, and what has kept their fires."""
    out = []
    for i, b in enumerate(level.breaths):
        x, y, w, h = b["box"]
        out.append(thing(f"breath-{i}", {**sprite("white.png", w, h, 3, unlit=True, shader="shaders/draught.wgsl", shader_params=[w, h, 1, 1]), **script("works", "Breath", half_w=w / 2, half_h=h / 2, period=b["period"], phase=b["phase"]),
                                         **flecks("speck-puff", shape="box", shape_size=[w - 0.8, 0.2], offset=[0, 0.4 - h / 2], direction=90, spread=24, speed=4, lifetime=0.5, gravity=[0, 1], size=0.24, size_end=0.4, colors=DUST)}, x + w / 2, y + h / 2))
        if b["period"] and not any(d["box"][:3:2] == (x, w) and d["box"][1] + d["box"][3] == y for d in level.doors):
            out.append(thing(f"grating-{i}", sprite("grating.png", w, 10 * PX, 1, oy=-5 * PX), x + w / 2, y))
    if not level.stoker:
        return out
    (left, right), (x, y) = level.stoker["ends"], level.stoker["at"]
    kinds = {}
    for name in stoker.NAMES:
        kinds.setdefault(name.rsplit("-", 1)[0], []).append(name)
    pace = {"shovel": 0.7, "stand": 0.4, "walk": 0.13, "scoop": 0.36, "throw": 0.16, "raise": 0.3, "stuck": 0.3, "open": 0.4, "draw": 0.09, "bend": 0.12, "cough": 0.12, "home": 0.8, "plough": 0.1, "sit": 1.1}
    out += named("STILL ON/ITS SHIFT")
    out += [thing("stoker", {**sprite("stoker.png#cold-shovel-0", 8, 6, 5, ox=0.5, oy=3 - PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}),
                             **clips("cold-shovel", **{kind: (frames, pace[kind.split("-")[1]]) for kind, frames in kinds.items()}), **light((0.55, 0.8, 1.0), 0.5, 7, 2.2), **script("stoker", "Stoker", left=left, right=right)}, x, y),
            thing("stoker-warmth", flecks(glow=True, max=120, speed=6, lifetime=0.9, shape_size=[0.6, 0.6], offset=[0, 2.3]), parent="stoker"),
            thing("stoker-dust", flecks("speck-puff", max=90, speed=4, lifetime=0.6, shape="box", shape_size=[5, 0.2], offset=[0, 0.2], direction=90, spread=160, gravity=[0, -5], size=0.34, size_end=0.1, colors=DUST), parent="stoker"),
            # Drawn in from all round: they are let go far off, and slow, and do not get there.
            thing("stoker-draw", flecks("speck-puff", max=90, speed=1.5, lifetime=0.5, shape="box", shape_size=[7, 3], offset=[4.5, 2.2], direction=90, spread=360, gravity=[0, 0], size=0.12, size_end=0.3, colors=DUST), parent="stoker"),
            # Down, it is in the ground, and behind it.
            thing("rime-0", {**nine("ice", 2, 10, -1), "sindri.physics2d.collider": {"pieces": [box(0, 0, 2, 10)]}, **script("dog", "Rime", tall=10),
                             **flecks("speck-shard", shape="box", shape_size=[2, 1], offset=[0, 4], speed=3, gravity=[0, -12], size=0.3, colors=FROST)}, right + 1, y - 5.02)]
    for i in range(9):
        out.append(thing(f"dead-coal-{i}", {**sprite("dead-coal.png#dead", 1.25, 1.25, 6), **clips("dead", dead=(["dead"], 1), lit=(["lit"], 1)), **light(WARM, 0.35, 3), **script("stoker", "DeadCoal"),
                                            **flecks(glow=True, speed=4, lifetime=0.5)}, x, -400))
    for i in range(2):
        out.append(thing(f"ash-run-{i}", {**sprite("frost-run.png", 1.75, 1.25, 5, oy=0.6), **light((0.55, 0.8, 1.0), 0.9, 2.6, 0.5), **script("dog", "FrostRun"),
                                          **flecks("speck-shard", speed=3, lifetime=0.4, offset=[0, 0.2], gravity=[0, -9], size=0.26, colors=FROST)}, x, y - 400))
    return out + the_hall(level)


def the_hall(level):
    """What the stoker has about it: heaps, belts, gratings, ladles; and the inside of its furnace."""
    (left, _), (x, y), hall = level.stoker["ends"], level.stoker["at"], level.hall
    warm_flecks = {"glow": True, "speed": 5, "lifetime": 0.7}
    out = [thing(f"heap-{i}", {**sprite("coal-pile.png#dead", 3.75, 2, -1, oy=0.75), **clips("dead", dead=(["dead"], 1), lit=(["lit-0", "lit-1"], 0.06)), **light(WARM, 0, 5), **script("stoker", "CoalHeap", number=i),
                               "sindri.physics2d.collider": {"pieces": [box(0, 1.6 - LEDGE_THICK / 2, 2.4, LEDGE_THICK, LEDGE_BIT)]}, **one_way(), **flecks("speck-puff", speed=4, lifetime=0.6, offset=[0, 1.2], size=0.3, colors=DUST)}, x, -400) for i in range(5)]
    out.append(thing("heap-blast", flecks(glow=True, max=160, speed=11, lifetime=0.7, shape="box", shape_size=[2, 0.6], direction=90, spread=200, gravity=[0, -14], size=0.4), x, y))
    out += [thing("lever", {**sprite("lever.png", 0.875, 3, 1, oy=1.4), **script("hall", "Lever")}, left + 1.9, y + 0.2),
            thing("lever-foot", sprite("lever-foot.png", 1.75, 0.75, 2), left + 1.9, y + 0.36),
            thing("shovel-hung", sprite("shovel-hung.png", 0.875, 3.5, 1, tint=[1, 1, 1, 0]), x + 3.6, y + 4.4)]
    a, b = hall["belts"]
    many = int(b - a) // 4
    out.append(thing("belts", script("hall", "Belts", left=a, right=b, many=many), (a + b) / 2, y + 0.43))
    out += [thing(f"belt-{i}", {**sprite("belt.png#go-0", 4, 0.625, 1, oy=-0.3125), **clips("still", still=(["go-0"], 1), right=([f"go-{k}" for k in range(4)], 0.0735), left=([f"go-{k}" for k in (3, 2, 1, 0)], 0.0735))}, a + 2 + i * 4, y) for i in range(many)]
    for i, (at, turn) in enumerate(hall["lift"]):
        out.append(thing(f"lift-{i}", {**sprite("white.png", 4, 10, 3, unlit=True, shader="shaders/draught.wgsl", shader_params=[4, 10, 0, 1]), **script("hall", "Lift", half_w=2, half_h=5, turn=turn),
                                       **flecks("speck-puff", shape="box", shape_size=[3.2, 0.2], offset=[0, -4.6], direction=90, spread=24, speed=4, lifetime=0.5, gravity=[0, 1], size=0.24, size_end=0.4, colors=DUST)}, at, y + 5))
        out.append(thing(f"lift-grating-{i}", sprite("grating.png", 4, 10 * PX, 2, oy=-5 * PX), at, y))
    for i, (at, up) in enumerate(hall["tip"]):
        roof = next(k for k in range(1, 40) if level.at(int(at), level.height - 1 - int(up) - k) == "#") + int(up) - up
        deep = up - 0.9 - y
        out += [thing(f"tip-chain-{i}", sprite("white.png", 0.12, roof, -1, oy=roof / 2, tint=[0.13, 0.13, 0.2, 1]), at, up),
                thing(f"tip-{i}", {**sprite("tip.png", 3, 2.25, 2, oy=-0.6), **script("hall", "Ladle", number=i, among=len(hall["tip"]), floor_y=y)}, at, up),
                thing(f"pour-{i}", {**sprite(f"ash-{int(deep)}.png#fall-0", 1.75, deep, 3, oy=deep / 2, tint=[1, 1, 1, 0]), **clips("fall", fall=([f"fall-{k}" for k in range(4)], 0.05)),
                                    **flecks("speck-puff", shape="box", shape_size=[0.8, 0.2], offset=[0, deep], direction=270, spread=10, speed=3, lifetime=0.9, gravity=[0, -16], size=0.22, colors=DUST)}, at, y),
                thing(f"pour-foot-{i}", flecks("speck-puff", max=80, shape="box", shape_size=[1.6, 0.2], offset=[0, 0.2], direction=90, spread=150, speed=5, lifetime=0.5, size=0.36, size_end=0.1, colors=DUST), at, y)]
    (a, b, foot, in_x, out_x), gift = hall["furnace"], next(i for i, g in enumerate(level.gifts) if g["kind"] == "blue")
    out.append(thing("furnace", {**flecks("speck-puff", shape="box", shape_size=[1, 0.6], offset=[1, 0.7], direction=40, spread=60, speed=4, lifetime=0.6, size=0.24, colors=DUST), **script("hall", "Furnace", left=a, right=b, floor_y=foot, in_x=in_x, out_x=out_x, beds=len(hall["embers"]), gift=f"gift-{gift}", gift_y=level.gifts[gift]["y"] + 1.1)}, a, foot))
    for i, (at, up) in enumerate(hall["embers"]):
        out.append(thing(f"embers-{i}", {**sprite("embers.png#cold", 3.5, 1.5, 3, oy=0.75), **clips("cold", cold=(["cold"], 1), **{kind: ([f"{kind}-{k}" for k in range(3)], 0.1) for kind in ("lit", "blue")}), **light(WARM, 0.2, 9),
                                         **script("hall", "Embers", number=i, last=i == len(hall["embers"]) - 1), **flecks(**warm_flecks, shape="box", shape_size=[2.6, 0.3], offset=[0, 0.4])}, at, up))
    for i, (at, up, tall, phase) in enumerate(hall["ashfall"]):
        out.append(thing(f"ashfall-{i}", {**sprite(f"ash-{int(tall)}.png#fall-0", 1.75, tall, 6, tint=[1, 1, 1, 0]), **clips("fall", fall=([f"fall-{k}" for k in range(4)], 0.05)), **script("hall", "AshFall", half_h=tall / 2, phase=phase),
                                          **flecks("speck-puff", shape="box", shape_size=[0.8, 0.2], offset=[0, tall / 2], direction=270, spread=10, speed=5, lifetime=1.4, gravity=[0, -14], size=0.24, colors=DUST)}, at, up + tall / 2))
    return out


def undercroft(level):
    """Lamps nobody lit and what goes round them, the rope of the hoist, and how far the stove is felt."""
    out = []
    for i, (x, y) in enumerate(level.moth_lamps):
        out.append(thing(f"moth-lamp-{i}", {**sprite("moth-lamp.png#dead", 1, 2.5, 2, oy=0.72), **clips("dead", dead=(["dead"], 1), lit=(["lit"], 1)), **light(WARM, 0, 7.5),
                                            **script("undercroft", "MothLamp"), **flecks(glow=True, speed=3, lifetime=0.8)}, x, y))
        roof = next(k for k in range(1, 40) if level.at(int(x), level.height - 1 - int(y) - k) == "#") + int(y) - y
        out.append(thing(f"moth-lamp-chain-{i}", sprite("white.png", 0.08, roof - 1.9, -3, oy=1.9 + (roof - 1.9) / 2, tint=[0.13, 0.13, 0.2, 1]), x, y))
    for i, (x, y) in enumerate(level.night_lamps):
        out.append(thing(f"night-lamp-{i}", {**sprite("moth-lamp.png#dead", 1, 2.5, 2, oy=0.72), **clips("dead", dead=(["dead"], 1), lit=(["lit"], 1)), **light(WARM, 0, 8),
                                             **script("hunted", "NightLamp", number=i), **flecks(glow=True, speed=3, lifetime=0.8)}, x, y))
        roof = next(k for k in range(1, 40) if level.at(int(x), level.height - 1 - int(y) - k) == "#") + int(y) - y
        out.append(thing(f"night-lamp-chain-{i}", sprite("white.png", 0.08, roof - 1.9, -3, oy=1.9 + (roof - 1.9) / 2, tint=[0.13, 0.13, 0.2, 1]), x, y))
    for i, (x, y) in enumerate(level.hung_quilts):
        # By its upper edge, so that it swings from there.
        out.append(thing(f"hung-quilt-{i}", {**sprite("quilt.png#cold-up-0", 8, 6, -2, oy=-3, tint=[0.5, 0.52, 0.7, 1]), **clips("hangs", hangs=(["cold-up-0", "cold-up-1"], 1.7)), **script("hunted", "HungOut")}, x, y))
    for i, f in enumerate(level.foes):
        if "lamp" in f:
            out.append(thing(f"moth-{i}", {**sprite("moth.png#cold-0", 0.94, 0.94, 5), **clips("cold", **{stage: ([f"{stage}-{k}" for k in (0, 1, 2, 1)], 0.05) for stage in ("cold", "warm")}),
                                           **light((0.62, 0.7, 1.0), 0.7, 2.4), **script("undercroft", "Moth", lamp=f["lamp"], wide=f["dx"], tall=f["dy"], period=f["period"], phase=f["phase"]),
                                           **flecks(glow=True, speed=3, lifetime=0.7)}, f["x"], f["y"]))
    if any(s["thaw"] for s in level.slabs):
        out.append(thing("hoist-rope", {**sprite("white.png", 0.09, 1, -1, oy=0.5, tint=[0.42, 0.34, 0.3, 1]), **script("undercroft", "HoistRope", top=60 if level.stove == 6 else 78)}))
    if level.stove == 7:
        for i, (x, y) in enumerate(((8, 55), (30, 58), (58, 58), (88, 58), (34, 32), (60, 30), (88, 32), (12, 16), (12, 36), (56, 11), (78, 11), (98, 9), (118, 9), (110, 58), (127, 62), (127, 82))):
            out.append(thing(f"warmth-of-it-{i}", {**light((1.0, 0.56, 0.28), 0, 19, 0, 5, 1.0), **script("undercroft", "Warmth", by=7)}, x, y))
    if level.stove == 6:
        for i, x in enumerate((74, 92, 110, 134, 154, 174)):
            out.append(thing(f"warmth-of-it-{i}", {**light((1.0, 0.62, 0.34), 0, 19, 0, 5, 1.0), **script("undercroft", "Warmth")}, x, 31))
        for i, (x, y) in enumerate(((58, 13), (84, 14), (16, 22), (16, 44))):
            out.append(thing(f"warmth-below-{i}", {**light((1.0, 0.62, 0.34), 0, 19, 0, 5, 1.0), **script("undercroft", "Warmth")}, x, y))
    return out


# What comes through from each: the colour of its light. What drifts in it is its weather.
THROUGH = {
    "buried": (0.62, 0.95, 0.46),     "meadow": (0.56, 0.80, 0.42), "snowfield": (0.5, 0.64, 1.0), "watch": (0.56, 0.6, 1.0), "bellwood": (0.42, 0.80, 0.74), "village": (0.72, 0.52, 0.94),
    "white": (0.8, 0.86, 1.0), "harbour": (0.5, 0.74, 0.9), "core": (1.0, 0.42, 0.2), "caves": (0.34, 0.80, 0.86), "gorge": (0.46, 0.56, 0.94), "undercroft": (0.56, 0.46, 0.80), "lake": (0.26, 0.56, 0.96), "works": (1.0, 0.56, 0.28), "frostwood": (0.44, 0.70, 0.88), "peak": (0.56, 0.44, 0.98),
}


def meetings(level):
    """The light of another place, and what blows in from there, by the way to it."""
    out = []
    behind = -12 if level.rooms and level.region not in UNDER else 7  # where there are rooms it is not to snow in them
    for i, m in enumerate(level.meets):
        light_, drifts = THROUGH[m["region"]], WEATHER[m["region"]]["colors"]
        e = way_to(level, m)
        side = e["side"]
        middle = (e["low"] + e["high"]) / 2
        wide = e["high"] - e["low"]
        at = {"left": (0, middle), "right": (level.width, middle), "top": (middle, level.height), "bottom": (middle, 0)}[side]
        way = {"left": 0, "right": 180, "top": 270, "bottom": 90}[side]
        span = [wide, 0.4] if side in ("top", "bottom") else [0.4, wide]
        out.append(thing(f"through-{i}-light", sprite("seep.png", 32, 32, -9, unlit=True, tint=[*(round(v * 0.62, 3) for v in light_), 0.38]), *at))
        out.append(thing(f"through-{i}", {**light(light_, 1.1, wide * 2.8), **flecks("speck-puff", playing=True, rate=11, max=130, lifetime=7, lifetime_spread=0.4, speed=1.5, speed_spread=0.5, direction=way, spread=50, shape="box", shape_size=span,
                                                                                       gravity=[0, -0.12 if side != "bottom" else 0.1], drag=0.1, size=0.15, size_end=0.1, layer=behind, colors=drifts)}, *at))
    return out


def on_the_mountain(level):
    """What it does in its sleep, who has come along to help, and what is to be seen from the top of it."""
    out = []
    for i, s in enumerate(level.streams):
        x, y, w, h = s["box"]
        out.append(thing(f"stream-{i}", {**sprite("white.png", w, h, 3, unlit=True, shader="shaders/stream.wgsl", shader_params=[w, h, s["way"], 0]), **script("things", "Stream", half_w=w / 2, half_h=h / 2, way=s["way"], ice=f"ice-{s['ice']}", key=f"stream_{level.number}_{i}")}, x + w / 2, y + h / 2))
        gx, gy, gw, gh = level.ice[s["ice"]][0]
        out.append(thing(f"stream-{i}-glow", light(WARM, 1.0, 5.0, 0.5), gx + gw / 2 - s["way"] * (gw / 2 + 1), gy + gh / 2))
    for i, s in enumerate(level.sighs):
        x, y, w, h = s["box"]
        out.append(thing(f"sigh-{i}", {**sprite("white.png", w, h, 3, unlit=True, shader="shaders/draught.wgsl", shader_params=[w, h, 0, 1]), **script("peak", "Sigh", half_w=w / 2, half_h=h / 2, phase=s["phase"]),
                                       **flecks("speck-puff", shape="box", shape_size=[w - 0.8, 0.2], offset=[0, 0.4 - h / 2], direction=90, spread=24, speed=4, lifetime=0.7, gravity=[0, 1], size=0.24, size_end=0.4, colors=DUST)}, x + w / 2, y + h / 2))
    for i, (low, high, speed) in enumerate(level.dreams):
        out.append(thing(f"cold-{i}", {**sprite("white.png", 76, 16, 11, oy=-8 + 1.0, unlit=True, shader="shaders/cold.wgsl", shader_params=[76, 16, 0, 0]), **script("peak", "Cold", speed=speed, to=high, **{"from": low})}, 20, -200))
    for x, y, w, h in level.storms:
        out.append(thing("storm-at", {}, x + w / 2, y + h / 2))
        out.append(thing("storm", {**sprite("white.png", 1, 1, 10, unlit=True, shader="shaders/storm.wgsl", shader_params=[0, 0, 6.5, 0]), **script("peak", "Storm", half_w=w / 2, half_h=h / 2)}, x, y))
    for i, (x, y, w, h, loud) in enumerate(level.howls):
        out.append(thing(f"howl-{i}", script("chain", "FarHowl", half_w=w / 2, half_h=h / 2, loud=loud), x + w / 2, y + h / 2))
    for i, (x, y) in enumerate(level.guides):
        out.append(thing(f"guide-{i}", {}, x, y))
    if level.guides:
        kinds = {what: [n for n in dog.NAMES if n.startswith(f"warm-{what}-")] for what in ("sit", "run", "bark")}
        out.append(thing("guide", {**sprite("dog.png#warm-sit-0", 4, 3, 12, oy=1.5 - PX, unlit=True), **clips("warm-sit", **{f"warm-{what}": (frames, 0.075 if what == "run" else 0.3) for what, frames in kinds.items()}),
                                   **light(WARM, 1.5, 6.5, 1.0), **script("peak", "Guide", stops=len(level.guides)), **flecks(glow=True, speed=3, lifetime=0.9, offset=[0, 1.2], layer=12)}, *level.guides[0]))
    if level.slug == LAST:  # as near a fire as it can be, which is not very
        out.append(thing("snowed", {**sprite("snow-small.png#stand-0", 6, 6, 4, oy=3 - PX), **script("peak", "Came", key="warmed_snowman")}, level.hearth[0] - 14.2, 115))
    for i, (x, y, w) in enumerate(level.quilted):
        out.append(thing(f"quilted-{i}", {**sprite("quilt.png#warm-flat-0", 8, 6, 4, oy=3 - PX + LEDGE_THICK / 2 - 0.5), **clips("lies", lies=([n for n in quilt.NAMES if n.startswith("warm-flat-")], 0.9)), **light(WARM, 0.8, 6, 0.6),
                                          "sindri.physics2d.collider": {"pieces": [box(0, 0, w, LEDGE_THICK, LEDGE_BIT)]}, **one_way(), **script("peak", "Came", key="warmed_quilt")}, x + w / 2, y - LEDGE_THICK / 2))
    for i, (x, y, w, h) in enumerate(level.stoked):
        out.append(thing(f"stoked-{i}", {**sprite("white.png", w, h, 3, unlit=True, shader="shaders/draught.wgsl", shader_params=[w, h, 0, 0]), **script("peak", "Stoked", half_w=w / 2, half_h=h / 2)}, x, y + h / 2))
        out.append(thing(f"stokes-{i}", {**sprite("stoker.png#warm-open-0", 8, 6, 5, ox=0.5, oy=3 - PX), **clips("blows", blows=([n for n in stoker.NAMES if n.startswith("warm-open-")], 0.4)), **light(WARM, 2.0, 11, 2.2), **script("peak", "Came", key="warmed_stoker"),
                                         **flecks(glow=True, playing=True, rate=14, max=60, speed=5, direction=80, spread=30, lifetime=1.2, offset=[3.4, 2.0])}, x - 3.6, y))
    shader = dict(unlit=True, shader="shaders/shade.wgsl", shader_params=[0, 0, 0, 0])
    for i, g in enumerate(level.gathered):
        out.append(thing(f"gathered-{i}", {**sprite(f"shade-{g['kind']}.png", 3.5, 4.125, 1, oy=4.125 / 2 - PX, **shader), **script("peak", "Gathered", keepsake=g["keepsake"], after=round(0.7 + abs(g["x"] - level.hearth[0]) * 0.3, 3))}, g["x"], g["y"], sx=g["facing"]))
    if level.vista is not None:
        out.append(thing("vista", script("peak", "Vista", **{"from": level.vista}), 130, level.vista))
        # As they lie from here: the village in the middle of them, and the road to it.
        for i, (x, y, k) in enumerate(((-3, -6.2, 1.5), (9.5, -4.4, 0.8), (13.5, -6.6, 0.9), (17, -8.4, 0.9), (6.5, -8.6, 1.1), (15.5, -4.0, 0.7), (-11, -8.8, 0.9))):
            out.append(thing(f"far-fire-{i}", sprite("halo.png", 3.4 * k, 3.4 * k, -24, unlit=True, tint=[1, 0.5, 0.16, 0]), x, y, parent="vista"))
            out.append(thing(f"far-heart-{i}", sprite("white.png", 0.26 * k, 0.32 * k, -23, unlit=True, tint=[1, 0.8, 0.42, 0]), x, y, parent="vista"))
        for i in range(23):
            t = i / 22
            out.append(thing(f"far-lamp-{i}", sprite("white.png", 0.2, 0.24, -23, unlit=True, tint=[1, 0.74, 0.36, 0]), round(-19 + 15.4 * t + np.sin(t * 8) * 0.7, 3), round(-4.6 - 1.7 * t + np.sin(t * 11) * 0.45, 3), parent="vista"))
    return out


def size_of(image):
    height, width = image.shape[:2]
    return width * PX, height * PX


SHEDS = ("pine-snapped", "pine-snapped-tall", "pine-lean", "pine-whole")  # and what is on them comes off, when the ground shakes


def scenery(level):
    out = []
    made = {}
    for i, s in enumerate(level.scenery):
        draw, layer = SCENERY[s["kind"]]
        made.setdefault(s["kind"], size_of(draw()))
        w, h = made[s["kind"]]
        layer = layer if s["layer"] is None else s["layer"]
        more = dict(sway=0.012) if s["kind"] in ("pine-dead", "tree-green", "flowers") else {}
        if s["kind"] == "trunk-great":  # further off than the rest, and all alike
            more["tint"] = [0.95, 0.95, 1, 1]
        if s["kind"] == "boiler":  # behind what goes on in front of it
            more["tint"] = [0.62, 0.62, 0.72, 1]
            out.append(thing(f"alight-{i}", {**sprite("boiler-alight.png", w, h, layer + 1, oy=h / 2 - PX, unlit=True, tint=[1, 1, 1, 0]), **light((1.0, 0.56, 0.28), 0, 8, 4, 2, 1.0), **script("works", "Alight")}, s["x"], s["y"]))
        if s["kind"] in ("lantern", "ice-lamp"):
            more["unlit"] = True
            out.append(thing(f"glow-{i}", {**sprite("halo.png", 7, 7, layer - 1 if s["kind"] == "lantern" else layer, unlit=True, tint=[1, 0.72, 0.36, 0.5]), **light(WARM, 1.2, 5.5)}, s["x"], s["y"] + 0.6))
        also = script("fall", "Since") if s["kind"] in ("wreck", "lookout-down", "beacon-down") else {}
        if s["kind"] in SHEDS:
            also = {**script("alive", "Sheds", up=h * 0.7), **flecks("speck-puff", max=70, lifetime=1.5, speed=0.8, direction=270, spread=70, shape="box", shape_size=[w * 0.7, h * 0.4], offset=[0, h * 0.2], gravity=[0, -5], drag=0.6, size=0.3, size_end=0.14, colors=DUST)}
        if s["kind"] == "window-lamp":
            out.append(thing(f"glow-{i}", {**sprite("halo.png", 9, 9, 1, unlit=True, tint=[1, 0.72, 0.36, 0.34]), **light(WARM, 1.7, 9)}, s["x"], s["y"] + 0.9))
        out.append(thing(f"scenery-{i}", {**also, **sprite(f"prop-{s['kind']}{'-bare' if level.region in BARE and s['kind'] not in NEW else ''}.png", w, h, layer, oy=h / 2 - PX, **more)}, s["x"], s["y"], sx=-1 if i % 2 and s["kind"] in ("pine-dead", "trunk-great", "tree-green") else 1))
    return out


def people(level):
    out = []
    shader = dict(unlit=True, shader="shaders/shade.wgsl", shader_params=[0, 0, 0, 0])
    for i, m in enumerate(level.memories):
        w, h = size_of(MEMORIES[m["kind"]]())
        out.append(thing(f"memory-{i}", {**sprite(f"memory-{m['kind']}.png", w, h, -1, oy=h / 2 - PX, **shader), **script("shades", "Shade", house=m["house"])}, m["x"], m["y"]))
    for i, (left, right, floor, top) in enumerate(level.leverets):
        out.append(thing(f"leveret-{i}", {**sprite("hare.png#idle-0", 1.5, 1.5, 4, oy=0.75 - PX, **shader),
                                          **clips("sit", sit=([f"idle-{k}" for k in range(4)], 0.2), run=([f"run-{k}" for k in range(8)], 0.05), jump=(["jump"], 1), hang=(["hang"], 1), cling=(["cling"], 1)),
                                          **script("shades", "Leveret", left=left, right=right, floor_y=floor, top=top)}, (left + right) / 2, floor))
    for i, s in enumerate(level.shades):
        walks = s["facing"] if s["kind"].startswith("walk") and level.slug in ("road", LAST) else 0
        for turn, kind in enumerate([s["kind"], s["then"]] if s["then"] else [s["kind"]]):
            out.append(thing(f"shade-{i}{'-then' if turn else ''}", {**sprite(f"shade-{kind}.png", 3.5, 4.125, 4, oy=4.125 / 2 - PX, **shader),
                                                                     **script("shades", "Shade", house=s["house"], walks=walks, then=(1 + turn if s["then"] else 0))}, s["x"], s["y"], sx=s["facing"]))
    return out


def lights(level):
    out = []
    for i, (x, y) in enumerate(level.lamps):
        out.append(thing(f"lamp-{i}", {**sprite("lamp.png#dead", 1.75, 4.75, 2, oy=2.375 - PX), **clips("dead", dead=(["dead"], 1), lit=(["lit"], 1)), **light(WARM, 0, 6.2, 3.6, 1.8),
                                       **script("story", "Lamp", key=f"lamp_{level.number}_{i}", fails=i in level.fails, ahead=i in level.ahead, fouled=i in level.fouled), **flecks(glow=True, speed=2.4, offset=[0, 3.6], lifetime=0.9, gravity=[0, -2])}, x, y))
        # By the top of its roof.
        if i in level.fouled + level.fails or i == level.fouls:
            out.append(thing(f"black-lamp-{i}", black("lamp", 3, lamp=f"lamp-{i}", tall=0), x, y + 4.6))
    for i, b in enumerate(level.black):
        kind, x, y = b["kind"], b["x"], b["y"]
        on = next((f"door-{k}" for k, d in enumerate(level.doors) if kind == "hand" and d["box"][0] <= x < d["box"][0] + d["box"][2] and d["box"][1] <= y < d["box"][1] + d["box"][3]), "")
        out.append(thing(f"black-{i}", black(kind, 5 if kind == "pool" else 3, tall={"pool": 1, "drips": 0.3}.get(kind, 0), wet=b["wet"], until=b["until"], on=on, dries=kind in forgotten.DRIES), x, y))
        half = b["turn"] * math.pi / 360
        out[-1]["transform_3d"]["rotation"] = [0, 0, round(math.sin(half), 6), round(math.cos(half), 6)]
    return out


def black(kind, layer, **more):
    """Some of what they leave: on the ground, by the middle of it, or hung over something, by the top."""
    w, h = {"pool": (3, 1), "drips": (2, 1.875), "lamp": (1.5, 2.125), "hand": (2.25, 3.25), "tracks": (6, 0.9375)}[kind]
    oy = {"pool": h / 2 - 2 * PX, "hand": 0, "tracks": -0.3}.get(kind, -h / 2)
    dried = {"dry": (["dry"], 1)} if kind in forgotten.DRIES else {}
    return {**sprite(f"black-{kind}.png#still-0", w, h, layer, oy=oy, unlit=True, shader="shaders/forgotten.wgsl", shader_params=[1, 0, 0, 0]),
            **clips("still", still=([f"still-{k}" for k in range(6)], 0.22), **dried), **flecks("speck-puff", glow=True, speed=2.4, lifetime=0.7, gravity=[0, 3], colors=DUST, max=30), **script("black", "Black", **more)}


def top_at(level, x):
    """How high the ground goes at X."""
    return next(level.height - row for row, line in enumerate(level.rows) if line[int(x)] in "#=")


def followed(level):
    """Whoever comes along behind the hare: where they will put their feet, and where they look over an edge."""
    def mark(name, x, y):
        # One foot nearer than the other.
        return thing(f"mark-{name}", {**sprite("footprint.png", 0.75, 0.3125, 1, oy=-0.22 - 0.3 * (name[-1] in "13579"), unlit=True, tint=[1, 1, 1, 0]), **flecks("speck-puff", speed=1.4, direction=90, spread=120, lifetime=0.6, gravity=[0, -5], size=0.16, size_end=0.06, colors=DUST, max=12)}, x, y)
    out = []
    if level.follows:
        first, last, ahead = level.follows
        at = [first + i * 1.1 for i in range(int((last - 0.9 - first) / 1.1))] + [last - 0.5, last + 0.3]
        # Nobody steps on the very edge of anything.
        at = [x for x in at if top_at(level, x - 0.5) == top_at(level, x + 0.5)]
        out += [mark(str(i), x, top_at(level, x)) for i, x in enumerate(at)] + [mark(f"ahead-{i}", x, top_at(level, x)) for i, x in enumerate((ahead - 1.1, ahead - 0.3))]
        out.append(thing("follows", script("follows", "Follows", many=len(at)), first, 0))
    if level.fouls is not None:
        out.append(thing("fouls", script("follows", "Fouls", lamp=f"lamp-{level.fouls}"), *level.lamps[level.fouls]))
    if level.peeks:
        x, y = level.peeks
        high = top_at(level, x)
        out += [mark(f"edge-{i}", x + off, high) for i, off in enumerate((0.7, 1.5))]
        out.append(thing("peeks", {**sprite("over-the-edge.png", 4, 5, -1, oy=2.5, unlit=True, tint=[0.85, 0.85, 0.92, 0]), **script("follows", "Peeks", edge=x, floor_y=y)}, x - 0.5, y, sy=0))
    return out


def bells(level):
    out = []
    for i, b in enumerate(level.chimes):
        # It turns about where it hangs from.
        out.append(thing(f"chime-cord-{i}", sprite("white.png", 0.07, 9, -3, oy=4.5, tint=[0.16, 0.13, 0.2, 1]), b["x"], b["y"]))
        out.append(thing(f"chime-{i}", {**sprite("bell.png", 1.1, 1.26, 3, oy=-0.5), **script("story", "Chime", note=b["note"])}, b["x"], b["y"]))
    for i, b in enumerate(level.bells):
        out.append(thing(f"bell-cord-{i}", sprite("white.png", 0.12, 24, -3, oy=12, tint=[0.16, 0.13, 0.2, 1]), b["x"], b["y"] + 0.2))
        out.append(thing(f"bell-{i}", {**sprite("bell.png", 2.4, 2.77, 3, oy=-0.85), **light(WARM, 0.5, 3.2, -0.6), **script("story", "Bell", note=b["note"]),
                                       **flecks("speck-puff", direction=90, spread=140, speed=3, colors=DUST, size=0.2)}, b["x"], b["y"]))
    for i, (x, y) in enumerate(level.tolls):
        out.append(thing(f"toll-cord-{i}", sprite("white.png", 0.4, 24, -3, oy=12, tint=[0.13, 0.12, 0.2, 1]), x, y + 11.5))
        out.append(thing(f"toll-{i}", {**sprite("bell-great.png", 6, 6.5, -2, oy=-3.2), **light(WARM, 0.55, 7, -3), **script("story", "Toll"),
                                       **flecks("speck-puff", shape="circle", shape_size=[3, 3], offset=[0, -2.6], direction=270, spread=70, speed=1.5, lifetime=1.6, gravity=[0, -2], size=0.2, colors=DUST, max=90)}, x, y + 11.5))
    if level.fell:
        x, y = level.fell
        out += [thing("bell-fallen", {**sprite("bell-great.png", 4.8, 5.2, 6, oy=2.3), **script("bellfell", "Fallen"),
                                      **flecks("speck-puff", shape="box", shape_size=[4.4, 0.3], offset=[0, 0.2], direction=90, spread=150, speed=3.4, lifetime=1.2, gravity=[0, -3], size=0.34, size_end=0.1, colors=DUST, max=90)}, x, y),
                thing("bell-lies", sprite("prop-fallen-bell.png", 6.2, 4.2, 1, tint=[1, 1, 1, 0]), x + 3.1, y + 2.04),
                thing("bell-kept", {**sprite("halo.png", 5, 2.4, 2, unlit=True, tint=[1, 0.62, 0.28, 0]), **light(WARM, 0.5, 5), **flecks(glow=True, max=120, speed=6, lifetime=1.2, shape="box", shape_size=[3, 0.3], gravity=[0, 2])}, x, y + 0.2)]
    for x, y in level.goes_by:
        out += colossus.going_by(x, y)
    return out


BARE = ("meadow", "undercroft", "lake")  # where no snow lies on anything
MOUTH = {1: 0.35, 2: 0.7, 3: 1.55, 5: 0.0, 6: 0.0, 7: 1.75}  # how high in each hearth its fire burns


# Who comes to the fourth of the great hearths, from the fire outward: each as a memory, and what else it is
# seen doing once it has a face, from when until when. The times are those of `vigil.decay`.
FRONT = [("child-stand", [("child-stand", 6.6, 8.4), ("child-wave", 8.3, 10.5), ("child-stand", 10.4, 12.6), ("child-shush", 12.5, 14.6)]), ("walk-stick", [("walk-stick", 7.8, 12.0), ("shush", 11.8, 14.9)]),
         ("ringer-stand", [("ringer-stand", 8.0, 10.9), ("look-up", 10.8, 12.8), ("ringer-stand", 12.7, 15.0)]), ("child-sit", [("child-sit", 8.1, 15.2)]), ("couple", [("couple", 8.3, 15.4)]),
         ("lamplighter", [("lamplighter", 8.5, 15.5)]), ("walk-hand", [("walk-hand", 8.6, 15.7)]), ("baker", [("baker", 8.8, 15.9)])]
BEHIND = [("teacher", [("teacher", 8.9, 15.0)]), ("bucket", [("bucket", 9.0, 15.2)]), ("watcher", [("watcher", 9.2, 15.4)]), ("walk-bundle", [("walk-bundle", 9.3, 15.6)])]
AWAKE = sorted({kind for _, seen in FRONT + BEHIND for kind, _, _ in seen})
HEAR_OF = 10  # how far to either side of the fire they stand, or any of it goes on


def floor_by(level, x, y):
    """How far there is to stand on, either way from a hearth."""
    def stands(i):
        row = level.height - 1 - int(y)
        return 0 <= i < level.width and level.rows[row][i] not in "#%|:^v<>" and level.rows[row + 1][i] in "#%=:"
    left = right = int(x)
    while stands(left - 1) and x - left < HEAR_OF:
        left -= 1
    while stands(right + 1) and right - x < HEAR_OF:
        right += 1
    return left, right + 1


def vigil(level, x, y):
    """The night they come to the fire: see `vigil.decay`."""
    left, right = floor_by(level, x, y)
    # All of it is switched off, but for what waits for it.
    night = lambda name, parts, at_x, at_y, **more: thing(name, parts, at_x, at_y, parent="night", **more)  # noqa: E731
    room = lambda off: left + 0.7 <= x + off <= right - 0.7  # noqa: E731
    front = [o for k in range(8) for o in (-2.0 - k * 1.55, 2.0 + k * 1.55) if room(o)][: len(FRONT)]
    back = [o for k in range(6) for o in (2.8 + k * 1.55, -2.8 - k * 1.55) if room(o)][: len(BEHIND)]
    dark = dict(unlit=True, shader="shaders/shade.wgsl", shader_params=[0, 0, 0, 0])
    out = [thing("vigil", script("vigil", "Keeping", left=left, right=right), x, y), thing("night", {}, off=True),
           night("snuffed", {**sprite("white.png", 100, 64, 13, unlit=True, shader="shaders/snuffed.wgsl", shader_params=[0, 0, 5, 9], tint=[1, 1, 1, 0]), **script("vigil", "Snuffed")}, x, y)]

    def person(name, texture, off, dim=1.0, **more):
        look = {**dark, "shader": "shaders/woken.wgsl"} if more.get("faced") else dark
        out.append(night(name, {**sprite(texture, 3.5, 4.125, 4 if dim == 1 else 3, oy=4.125 / 2 - PX, **look), **script("vigil", "Comer", dim=dim, **more)}, round(x + off, 3), y, sx=-1 if off > 0 else 1))

    for row, dim, places, first in ((FRONT, 1.0, front, 0), (BEHIND, 0.6, back, len(FRONT))):
        for i, ((kind, seen), off) in enumerate(zip(row, places)):
            rank = first + i
            begins = round(1.2 + i * 0.45 if not first else 3.4 + i * 0.4, 2)
            person(f"comer-{rank}", f"shade-{kind}.png", off, dim, rank=rank, **{"from": begins}, to=seen[0][1] + 0.3)
            last = (round(1.6 + rank * 0.13, 2), round(5.4 + (len(FRONT) + len(BEHIND) - rank) * 0.1, 2))
            for k, (what, a, b) in enumerate(seen):
                again = dict(last_from=last[0], last_to=last[1]) if k == 0 else {}
                if rank == 0:  # the first of them to come is the last to go
                    again = dict(last_from=1.6, last_to=3.3) if k == 0 else dict(last_from=3.1, last_to=7.9) if k == 1 else {}
                person(f"comer-{rank}-{k}", f"awake-{what}.png", off, dim, rank=rank, **{"from": a}, to=b, faced=True, **again)
    cold = dict(unlit=True, shader="shaders/forgotten.wgsl", shader_params=[0, 0, 0, 0])
    snow = flecks("speck-puff", glow=True, max=80, speed=5, offset=[0, 1.6], lifetime=1.0, gravity=[0, -2], colors=DUST)
    still = lambda *names: {n.rsplit("-", 1)[0]: ([n], 1) for n in names}  # noqa: E731
    moves = {"stand": (["stand-0", "stand-1", "stand-2", "stand-1"], 0.34), "draw": (["draw-0", "draw-1"], 0.2), "reach": (["reach-0", "reach-1"], 0.06), "spent": (["spent-0", "spent-1"], 0.3), **still("fall-0")}
    for i in range(5):
        kind, seen = FRONT[i + 1]
        behind = round(x + (front[i + 1] if i + 1 < len(front) else front[-1]), 3)
        out.append(night(f"forgotten-{i}", {**sprite("forgotten.png#stand-0", 6, 6, 14, oy=3, **cold), **clips("stand", **moves), **snow, **script("forgotten", "Forgotten", number=i, behind=behind)}, behind, -400))
        out.append(night(f"known-{i}", {**sprite(f"awake-{seen[0][0]}.png", 3.5, 4.125, 14, oy=4.125 / 2 - PX, **{**dark, "shader": "shaders/woken.wgsl"}), **script("forgotten", "Known")}, x, -400))
    out.append(night("hollow", {**sprite("forgotten-tall.png#loom-0", 12, 11, 14, oy=5.5, **cold), **clips("loom", loom=(["loom-0", "loom-1"], 0.8), bow=(["bow-0", "bow-1"], 0.7), **still("blow-0", "hurt-0")), **flecks("speck-puff", glow=True, max=160, speed=9, offset=[0, 3], shape_size=[2, 2], lifetime=1.6, gravity=[0, -2], colors=DUST),
                                **script("forgotten", "Hollow")}, x, -400))
    for i in range(2):
        out.append(night(f"forgotten-arm-{i}", {**sprite("forgotten-arm.png#over-0", 3, 12, 14, oy=6, **cold), **clips("over", **still("over-0", "down-0")), **flecks("speck-puff", glow=True, max=40, speed=5, offset=[0, 0.2], lifetime=0.8, gravity=[0, -6], colors=DUST),
                                              **script("forgotten", "Arm")}, x, -400))
    return out


def homes(level):
    out = []
    for f in level.fires:
        n = f["house"]
        wide = 1.5 if n == 2 else 1.1 if n == 7 else 3.0
        out.append(thing(f"fire-{n}", {**sprite("house-fire.png#lit-0", wide, wide * 40 / 48, 6 if n == 7 else -1, ox=0.75 if n == 7 else 0, oy=MOUTH[n] + wide * 20 / 48, unlit=True), **clips("lit", lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 9.5, 1.3, 1.9),
                                       **script("story", "HouseFire", house=n), **flecks(glow=True, max=90, speed=6, offset=[0, 1.2], lifetime=1.1)}, f["x"], f["y"]))
    if level.hearth and level.slug != "wick":
        x, y = level.hearth
        out.append(thing("hearth", {**sprite("hearth.png#cold", 4, 4, 2, oy=1.47), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)),
                                    **light(WARM, 0, 12, 0.5, 2.2), **script("things", "Hearth", key=f"hearth_{level.number}", last=level.slug == LAST), **flecks(glow=True, max=90, speed=9, offset=[0, 0.4], lifetime=1.3)}, x, y))
        if level.slug != LAST:
            out += vigil(level, x, y - 0.5)
    elif level.hearth:
        x, y = level.hearth
        out.append(thing("hearth", {**sprite("hearth.png#cold", 5, 5, 2, oy=1.97), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 13, 0.8, 2.4),
                                    **script("story", "GreatHearth", key=f"hearth_{level.number}"), **flecks(glow=True, max=120, speed=9, offset=[0, 0.4], lifetime=1.5)}, x, y))
    out += shut(level) + barred(level) + for_a_flame(level)
    for d in level.doors:
        x, y, a, b = d["box"]
        if d["by"] == "fires":
            out.append(thing("houses", script("story", "Houses"), x + a / 2, y + b / 2))
            for k in range(1, 4):
                out.append(thing(f"house-glow-{k}", sprite("halo.png", 2.6, 2.6, 3, unlit=True, tint=[1, 0.66, 0.3, 0]), 0, (k - 2) * 1.4, parent="houses"))
                out.append(thing(f"house-mark-{k}", sprite("map-hearth.png", 1.25, 1.25, 4, unlit=True, tint=[0.12, 0.2, 0.42, 0.7]), 0, (k - 2) * 1.4, parent="houses"))
    return out


def for_a_flame(level):
    """The ways only a flame gets in by, and what it finds to light there."""
    out = []
    for i, c in enumerate(level.cracks):
        x, y, a, b = c["box"]
        out.append(thing(f"crack-body-{i}", {"sindri.physics2d.collider": {"pieces": [box(0, 0, a, b)]}}, x + a / 2, y + b / 2))
        out.append(thing(f"crack-{i}", {**sprite(f"crack-{c['kind']}-{a}x{b}.png", a, b, 1, shader="shaders/crack.wgsl", shader_params=[0, b, 0, 0]), **light(WARM, 0, max(a, b) + 2.0), **script("cracks", "Crack", number=i, half_w=a / 2, half_h=b / 2),
                                        **flecks(glow=True, max=40, speed=0.9, lifetime=1.3, shape="box", shape_size=[0.4, b], gravity=[0, 1.6], size=0.12)}, x + a / 2, y + b / 2))
    for i, (x, y) in enumerate(level.wicks):
        if i in level.bolts:
            out.append(thing(f"wick-{i}", {**sprite("bolt.png#dead", 1, 1.375, 3), **clips("dead", dead=(["dead"], 1), lit=(["lit"], 1)), **light(WARM, 0, 6), **script("cracks", "Wick", key=f"wick_{level.number}_{i}"),
                                           **flecks(glow=True, speed=4, lifetime=0.9)}, x, y + 0.6875 - PX))
            continue
        out.append(thing(f"wick-{i}", {**sprite("wick.png#dead", 1, 1.375, 3), **clips("dead", dead=(["dead"], 1), lit=(["lit"], 1)), **light(WARM, 0, 8.5), **script("cracks", "Wick", key=f"wick_{level.number}_{i}"),
                                       **flecks(glow=True, speed=4, lifetime=0.9)}, x, y + 0.6875 - PX))
    return out


def shut(level):
    out = []
    wicks = 0
    for i, d in enumerate(level.doors):
        x, y, a, b = d["box"]
        by = 10 + int(d["by"][5:]) if d["by"].startswith("house") else 4 if d["by"] == "stove" and level.stove == 7 else gates.BY.index(d["by"]) if d["by"] in gates.BY else 0
        kind = gates.STONE if d["by"] == "seven" else gates.DOOR if b > a else gates.GRATE if a > 5 else gates.HATCH
        name, said, key = f"door-{i}", (), {}
        if d["by"] == "wick":
            by, key = 5, {"key": f"wick_{level.number}_{wicks}"}
            wicks += 1
        if d["by"] == "bowls":
            by, key = 5, {"key": f"bowls_{level.number}"}
        if d["by"] in LATER:
            by, key, kind = 5, {"key": {"escaped": "escaped_dog"}.get(d["by"], d["by"])}, gates.DOOR if b > a else gates.LID
        if d["by"] == "light":
            by, key = 5, {"key": "fed_the_light"}
        if d["by"] == "places":
            by, key = 5, {"key": "places_whole"}
        parts = 1
        if d.get("keyhole"):
            key["keyhole"] = True
            out.append(thing(f"{name}-lock", {**sprite("keyhole.png", 0.5, 0.875, 4), **light(WARM, 0, 4), **flecks(glow=True, max=30, speed=1.5, lifetime=0.6, gravity=[0, 1])}, x + a * 0.72, y + b * 0.42))
        if kind == gates.HATCH:
            parts = 2
            said = gates.SAID["damper" if d["by"] == "wick" else gates.HATCH]
            for k, (at, way) in enumerate(((x, 1), (x + a, -1))):
                out.append(thing(f"{name}-{k}", nine("gate-hatch", a / 2, b, 2, ox=a / 4), at, y + b / 2, sx=way))
        elif kind == gates.GRATE:
            parts = 2
            said = gates.SAID[gates.GRATE]
            for k, (at, way) in enumerate(((x, 1), (x + a, -1))):
                out.append(thing(f"{name}-{k}", sprite("gate-grate.png", a / 2, 0.875, 2, ox=a / 4), at, y + b - 0.44, sx=way))
        elif kind == gates.LID:  # hung by its left end, which is where it holds
            said = gates.SAID["lid"]
            out.append(thing(f"{name}-0", sprite("gate-lid.png", a, a * 24 / 64, 3, ox=a / 2, oy=a * 3 / 64), x, y + b / 2))
        elif kind == gates.DOOR:
            said = gates.SAID["gallery" if level.slug == "works" else "yard"] if d["by"] == "woken" else gates.SAID["frozen"] if by > 10 else gates.SAID["bolt"] if d["by"] == "stove" else gates.SAID["bar"] if d["by"] == "hearth" else gates.SAID["keyhole"] if d.get("keyhole") else gates.SAID[d["by"]] if d["by"] in ("bowls", "light", "places") else gates.SAID["wick"] if key else ()
            out.append(thing(f"{name}-0", nine("gate-door", a, b, 2, ox=a / 2), x, y + b / 2))
            if d["by"] == "hearth":
                out.append(thing(f"{name}-bar", sprite("gate-bar.png", 2.75, 0.75, 3), x + a / 2, y + b * 0.45))
        else:
            out.append(thing(f"{name}-0", sprite("gate-stone.png", 4, 8.5, 2), x + a / 2, y + b / 2 + 0.1))
        if kind in (gates.HATCH, gates.GRATE):  # its gauge, on the wall or the pier beside it
            at, up = x + a + 1.5, y + b - 1.1
            out.append(thing(f"{name}-pipe", sprite("white.png", 1.5, 0.2, 2, tint=[0.17, 0.12, 0.15, 1]), at - 0.75, up))
            out.append(thing(f"{name}-gauge", sprite("gauge.png", 1.125, 1.125, 3), at, up))
            out.append(thing(f"{name}-needle", sprite("white.png", 0.34, 0.1, 4, ox=0.12, unlit=True, tint=[0.12, 0.09, 0.16, 1]), at, up))
        said = dict(zip(("words", "more", "other", "other_more"), said))
        specks = flecks("speck-puff" if kind != gates.STONE else "speck-shard", max=120, lifetime=1.1, speed=2.5, gravity=[0, 2 if kind in (gates.HATCH, gates.GRATE) else -8], drag=1, shape="box", shape_size=[a, b], size=0.4, size_end=0.15, colors=FROST if kind == gates.STONE else DUST)
        out.append(thing(name, {"sindri.physics2d.collider": {"pieces": [box(0, 0, a, b, ICE_BIT)]}, **script("gates", "Gate", kind=kind, by=by, number=i, parts=parts, half_w=a / 2, half_h=b / 2, barred=d["by"] == "hearth", **key, **said), **specks}, x + a / 2, y + b / 2))
    return out


def barred(level):
    """What only a flame goes through: the body of it, and what is seen, which stays when the body lets one by."""
    out = []
    for i, b in enumerate(level.bars):
        x, y, w, h = b["box"]
        out.append(thing(f"bars-{i}", {"sindri.physics2d.collider": {"pieces": [box(0, 0, w, h, ICE_BIT)]}, **script("gates", "Bars", half_w=w / 2, half_h=h / 2, number=i, flat=w > h)}, x + w / 2, y + h / 2))
        out.append(thing(f"bars-seen-{i}", {**sprite(f"bars-{b['kind']}-{w}x{h}.png", w, h, 4, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **light(BLUE, 0, 5),
                                            **flecks(glow=True, max=60, speed=2.5, lifetime=0.6, shape="box", shape_size=[w, h], gravity=[0, 1.5], size=0.22, colors=BLUE_SPARKS)}, x + w / 2, y + h / 2))
    return out


def left_behind(level):
    out = []
    for i, k in enumerate(level.keepsakes):
        out.append(thing(f"keepsake-{i}", {**sprite(f"keepsake-{k['kind']}.png", 1.35, 1.35, 5), **light((1, 0.86, 0.6), 0.6, 2.6), **script("story", "Keepsake", kind=KEEPSAKES.index(k["kind"]))}, k["x"], k["y"] + 0.65))
    return out


def over(level, chamber):
    """That it is no more than a tile to the open over a room, so that nobody sees the feet of what stands up there."""
    x, y, w, h = chamber["box"]
    top = math.ceil(y + h)
    thin = [doors.solid(level, at, top) and not doors.solid(level, at, top + 1) and doors.room_at(level, at, top + 1) < 0 for at in range(math.floor(x), math.ceil(x + w))]
    return {"over": 0.9} if sum(thin) * 2 > len(thin) else {}


def zones(level):
    out = []
    for i, z in enumerate(level.looks):
        said = {f"{page}{k}": line for page, lines in zip("abc", z["pages"]) for k, line in enumerate(lines)}
        out.append(thing(f"look-{i}", {**sprite("look.png#glint-0", 11 * PX, 11 * PX, 8, oy=1.7, unlit=True, tint=[1, 1, 1, 0]), **clips("glint", glint=(["glint-0", "glint-1"], 0.3), up=(["up-0", "up-1"], 0.35)),
                                       **script("look", "Look", pages=len(z["pages"]), key=f"look_{level.number}_{i}", after=z["after"], until=z["until"], **said)}, *z["at"]))
    for i, v in enumerate(level.views):
        x, y, a, b = v["box"]
        out.append(thing(f"view-{i}", script("sights", "View", half_w=a / 2, half_h=b / 2, size=v["size"], up=v["up"]), x + a / 2, y + b / 2))
    dark = [0.0021, 0.0033, 0.0232, 1]
    lids = land.shallow(level) if level.chambers else []
    for i, c in enumerate(level.chambers):
        x, y, a, b = c["box"]
        cover = sprite("white.png", a, b, 44, unlit=True, tint=dark)
        if i in lids:  # it is seen what it is under
            cover = sprite(f"lid-{level.number}-{i}.png", a + 2, b + 2, 44, normal_map=f"textures/lid-{level.number}-{i}_n.png")
        out.append(thing(f"chamber-{i}", {**cover, **script("rooms", "Room", index=i, half_w=a / 2, half_h=b / 2, size=c["size"], painted=bool(c["kind"]), **({"more": True} if i in lids else {}), **over(level, c))}, x + a / 2, y + b / 2))
    if level.chambers:
        out.append(thing("walls", script("rooms", "Walls")))
        out += [thing(f"wall-{i}", sprite("white.png", 120, 120, 50 + i, unlit=True, tint=[0, 0, 0.002, 1]), 0, -900) for i in range(4)]
    if level.finale:
        # The valley, by night, once there is somewhere to see it from.
        out.append(thing("valley", script("sights", "Mountain", at_x=level.finale[0], low=0)))
        rng = np.random.default_rng(23)
        for i in range(23):
            t = i / 22
            size = 0.34 - 0.16 * t
            along, up = 5.5 + 16 * t + np.sin(t * 9) * 1.6, -11.0 + 6.4 * t**0.8 + rng.random() * 0.5
            out.append(thing(f"glint-{i}", {**sprite("eye.png", size * 7, size * 7, -24, unlit=True, tint=[1, 0.42, 0.1, 0.8])}, along, up, parent="valley"))
            out.append(thing(f"glint-heart-{i}", sprite("white.png", size * 0.8, size, -23, unlit=True, tint=[1, 0.78, 0.36, 1]), parent=f"glint-{i}"))
        out += colossus.standing("got-up", LAYER["mountain"] - 1, MOUNTAIN["watch"]["tint"], eye="up-eye", y=-900, before=2)
        out += looming(0, -400)
        out += goes_under()
        out.append(thing("finale", script("story", "Finale"), *level.finale))
    if level.slug == LAST:  # behind the last hearth, and a head taller
        out += looming(level.hearth[0] - 14.5, level.hearth[1] + 1.4, **script("alive", "AtLast"))
    if level.lip:
        out += the_lip(level.lip)
    out += clouds(level)
    # The voice comes last, so that a line begun this step is placed this step.
    out.append(thing("voice", script("voice", "Voice")))
    out += voice_lines()
    out.append(thing("reader", {**sprite("page.png", 26, 4.5, 20, unlit=True, tint=[1, 1, 1, 0]), **script("look", "Reader")}))
    out.append(thing("read-more", sprite("look.png#more", 11 * PX, 11 * PX, 21, unlit=True, tint=[1, 1, 1, 0])))
    out += [thing(f"read-{i}", {"sindri.text": {"anchor": "center", "font": TEXT, "font_size": 0.8, "line_height": 0.8, "layer": 21, "text": "", "color": [1, 0.93, 0.8, 0], "line_align": "center"}}) for i in range(3)]
    return out


def goes_under():
    """The fog the mountain goes down into, and comes up out of: `fog.decay` has what it does, and `fog.wgsl` how it looks."""
    out = [thing(f"fog-{kind}", {**sprite("white.png", 1, 1, layer, unlit=True, shader="shaders/fog.wgsl", shader_params=[0, 0, -400, kind]), **script("fog", "FogSheet", kind=kind, till=till, **{"from": start})}, 0, -400)
           for kind, (layer, start, till) in enumerate(((-28, 0.5, 4.8), (-24, 2.7, 6.0), (-12, 5.4, 60), (-13, 5.5, 9)))]
    # And what comes off the mountain before that: powder all the way down behind the slabs, and
    # what they throw up where they land, which rolls out over the valley.
    blows = {"direction": 90, "layer": -14, "shape": "box", "colors": [[0.34, 0.48, 0.86, 0.6], [0.4, 0.54, 0.92, 1], [0.3, 0.4, 0.74, 0.9], [0.2, 0.26, 0.52, 0]]}
    out.append(thing("slide-powder", flecks("speck-billow", **blows, max=700, lifetime=2, spread=360, speed=1.4, shape_size=[3.5, 3], gravity=[0, -3], size=2.2, size_end=5.5, turbulence=1.6), 0, -400))
    out.append(thing("slide-rolls", flecks("speck-billow", **{**blows, "layer": -13}, max=300, lifetime=4, spread=170, speed=5, shape_size=[36, 1.5], gravity=[0, -0.5], drag=1.1, size=4.5, size_end=10, turbulence=1.8, turbulence_scale=8), 0, -400))
    out.append(thing("slide-bits", flecks("speck-crumb", layer=-14, glow=True, max=400, lifetime=1.8, direction=270, spread=70, speed=5, shape="box", shape_size=[5, 2], gravity=[0, -13], drag=0.2, size=0.55, size_end=0.35, colors=[[0.5, 0.64, 0.92, 1], [0.42, 0.55, 0.85, 1], [0.3, 0.4, 0.7, 0]]), 0, -400))
    # Only the finest of it flies.
    out.append(thing("fog-spray", flecks("speck-puff", max=420, lifetime=1.6, lifetime_spread=0.5, speed=12, speed_spread=0.7, direction=90, spread=110, shape="box", shape_size=[18, 1], gravity=[0, -11], drag=0.5, size=0.2, size_end=0.34, layer=-12, colors=[[0.75, 0.81, 0.97, 0.9], [0.5, 0.56, 0.78, 0]])))
    return out


def looming(x, y, **who):
    """The mountain from beside it, and its eyes, wide open."""
    out = [thing("looming", {**sprite("looming.png", 27, 68, -18, unlit=True), **who, **flecks("speck-billow", max=300, lifetime=2.6, speed=2.4, direction=270, spread=80, shape="box", shape_size=[24, 40], gravity=[0, -3], drag=0.4, size=0.9, size_end=2.6, layer=-13, colors=[[0.4, 0.54, 0.92, 0.8], [0.32, 0.43, 0.76, 0.8], [0.2, 0.26, 0.52, 0]])}, x, y)]
    # As `land.looming` has them, by the pixel.
    return out + eyes.near("looming", [((along - 216) * PX, (544 - 176 - 226) * PX) for along in (138, 294)], -18, "looming")


def the_lip(lip):
    """The end of the lookout, in the pieces `land.lip` made of it, and the spyglass that stood there."""
    x, y, wide = lip["x"], lip["y"], lip["wide"]
    out = [thing("lip", {"sindri.physics2d.collider": {"pieces": [box(a + c / 2, b + d / 2, c, d) for a, b, c, d in lip["solids"]]}, **script("fall", "Lip")})]
    tall = max(lip["depths"]) + 1
    ends = [*land.LIP_CUTS[1:], wide + 0.5]
    for i, (start, end, vx, spin) in enumerate(zip(land.LIP_CUTS, ends, (1.2, 2.6, 7.5, 10.5), (0.25, -0.5, -0.9, 1.3))):
        out.append(thing(f"lip-{i}", {**sprite(f"lip-{i}.png", end - start + 1, tall, 1, normal_map=f"textures/lip-{i}_n.png"), **script("fall", "Falls", vx=vx, spin=spin, floor=72 if i < 2 else -40),
                                      **flecks("speck-puff", max=80, lifetime=1.1, shape="box", shape_size=[end - start, tall / 2], speed=3, gravity=[0, -9], size=0.4, colors=DUST)}, x + (start + end) / 2, y + 0.5 - tall / 2))
    w, h = size_of(spyglass())
    out.append(thing("lip-spyglass", {**sprite("prop-spyglass.png", w, h, 2), **script("fall", "Falls", vx=9.6, spin=-3.1), **flecks("speck-puff", colors=DUST)}, x + 7.6, y + h / 2 - PX))
    return out


def clouds(level):
    out = []
    for i, (x, y, full, clear) in enumerate(level.clouds):
        out.append(thing(f"cloud-{i}", script("fall", "Cloud", full=full, clear=clear), x, y))
        up = 1 if level.finale else -1  # the way it is come at from
        for k, (dx, dy, layer, wide, thick) in enumerate(((-3, 9, -12, 46, 0.85), (4, 3, 12, 50, 0.8), (-2, -5, 12, 54, 0.95), (3, -8, -11, 54, 1))):
            out.append(thing(f"bank-{i}-{k}", {**sprite("cloud.png", wide, wide * 14 / 44, layer, unlit=True, tint=[1, 1, 1, thick]), **script("fall", "Drifts", far=1.2 + k * 0.4, pace=0.13 + k * 0.05, lifts=up < 0, thick=thick)}, x + dx, y + dy * up))
    for i, s in enumerate(level.lands):
        w, h = size_of(SCENERY[s["kind"]][0]())
        out.append(thing(f"lands-{i}", {**sprite(f"prop-{s['kind']}.png", w, h, 2), **script("fall", "Lands", after=s["after"], spin=-3.0), **flecks("speck-puff", direction=90, spread=130, speed=4, gravity=[0, -9], size=0.3, colors=DUST)}, s["x"], s["y"] + h / 2 - PX))
    if level.lands:
        spot = level.lands[0]
        for i, (dx, after, size, spin) in enumerate(((-9.4, 0.0, 3.5, 1.1), (5.2, 0.35, 4, -1.6), (-5.8, 1.2, 3.5, 2.0))):
            out.append(thing(f"lands-with-{i}", {**sprite(f"lip-{(1, 3, 2)[i]}.png", size, 10, 2), **script("fall", "Lands", after=after, spin=spin, stays=False), **flecks("speck-puff", max=90, shape="box", shape_size=[size, 0.3], direction=90, spread=140, speed=6, gravity=[0, -11], size=0.42, colors=DUST)}, spot["x"] + dx, spot["y"] + 1.5))
    return out


def voice_lines():
    return [thing(f"voice-{i}", {"sindri.text": {"anchor": "center", "font": TEXT, "font_size": 0.82, "line_height": 0.8, "layer": 19, "text": "", "color": [1, 0.93, 0.8, 0], "line_align": "center"}}) for i in range(2)]


def soft(kind):
    return kind.split("-")[0] in ("grass", "flower", "turf")


SMALL = {"gorge": ["grass-0", "boulder"], "house": ["grass-1", "grass-2"], "snowfield": ["grass-0", "grass-1", "grass-2", "bush"], "bellwood": ["grass-1", "grass-2", "bush"], "village": ["grass-1", "grass-2"], "watch": ["boulder", "grass-1", "grass-2"],
         "frostwood": ["grass-0", "grass-1", "grass-2", "bush"], "caves": ["crystal-0", "crystal-1", "grass-1"], "works": ["valve", "grass-0", "grass-2"], "peak": ["boulder", "grass-1", "grass-2"],
         "white": ["boulder"], "harbour": ["boulder"], "core": ["boulder"], "undercroft": ["grass-1"], "meadow": ["turf", "flower-0", "flower-1", "turf", "turf"], "lake": ["crystal-0", "crystal-1", "grass-1"], "buried": ["turf", "flower-0", "flower-1", "turf"]}
DIM = {"turf": [0.52, 0.52, 0.5, 1], "flower": [0.56, 0.54, 0.6, 1]}  # nothing that grew under there is bright
SMALL_THICK = {"white": 0, "meadow": 0.85, "buried": 0.8, "undercroft": 0.06, "core": 0}


def small_things(level):
    """Grass and stones and the like, on open ground with nothing else on it."""
    rng = np.random.default_rng(5000 + level.number)
    kinds = SMALL[level.region]
    taken = [(s["x"], s["y"]) for s in level.scenery if s["kind"] != "trunk-great"] + level.lamps + level.braziers + [at for at in [level.hearth] if at] + [(g["x"], g["y"]) for g in level.gifts]
    thick = SMALL_THICK.get(level.region, 0.34)
    trees = level.region == "frostwood" and level.keys.get("trees") != "none"
    out, last, last_tree = [], -9, -9
    for r in range(1, level.height):
        for c in range(level.width):
            y = level.height - r
            if level.rows[r][c] != "#" or level.rows[r - 1][c] != " " or level.at(c - 1, r) != "#" or level.at(c + 1, r) != "#":
                continue
            if any(x <= c < x + a and z <= y < z + b for x, z, a, b in level.rooms) or any(abs(c + 0.5 - x) < 1.6 and abs(y - z) < 2 for x, z in taken):
                continue
            chance = rng.random()
            met = met_at(level, c + 0.5, y - 0.4)
            clear = all(level.at(c, r - k) in " o" for k in range(1, 6)) and not any(x <= c < x + a and z <= y < z + b for x, z, a, b in level.hollows)
            if trees and clear and chance > 0.72 and c - last_tree > 3:
                last_tree = c
                tall = 4.2 + rng.random() * 2.2
                out.append(thing(f"tree-{len(out)}", sprite("pine.png", tall * 41 / 76, tall, -2, oy=tall / 2 - 0.1, sway=0.02, tint=[0.72, 0.8, 0.9, 1]), c + 0.5, y))
            elif chance < (SMALL_THICK.get(met, 0.34) if met else thick) and (c - last > 1 or c < last):
                last = c
                grows = SMALL[met] if met else kinds
                pick = grows[int(rng.random() * len(grows))]
                out.append(thing(f"small-{len(out)}", sprite(f"small.png#{pick}", 2, 2, 5 if soft(pick) else -1, oy=0.97, sway=0.05 if soft(pick) else 0, tint=DIM.get(pick.split("-")[0], [1, 1, 1, 1])), c + 0.5, y))
    return out


# --- What is on the screen ------------------------------------------------


def edges_dark():
    return picture("vignette", "vignette", 5, 2.02, layer=60)


def hud(level):
    """As little as can be: groups are plain parents, so each can be switched off whole."""
    left = dict(anchor="top_left")
    x, y = level.corner
    out = [
        thing("hud", script("hud", "Hud", area=level.number, area_x=x, area_y=y, song=LOOK[level.region]["song"], tread=TREAD.get(level.region, 0), air=AIR.get(level.region, 0), rows=-(-level.height // CELL[1]), named=level.slug != "keeper")),
        thing("thumbs", script("hud", "Thumbs")),
        thing("opening", script("opening", "Opens")),
        *(picture(f"opening-{which}", "white", 8, 0.24, 0, y, anchor=anchor, layer=59, tint=[0.008, 0.008, 0.028, 1]) for which, anchor, y in (("top", "top", 0.13), ("foot", "bottom", -0.13))),
        *(thing(f"roar-{which}", flecks("speck-puff", max=420, speed=34, lifetime=0.8, direction=turned, spread=5, shape="box", shape_size=[10, 15], size=0.16, size_end=0.5, trail=0.05, layer=11, colors=DUST)) for which, turned in (("right", 0), ("left", 180))),
        edges_dark(),
        picture("frost-edge", "frost-edge", 5, 2.02, layer=61, tint=[1, 1, 1, 0]),
        picture("hud-dark", "white", 6, 2.4, layer=120, tint=[0.008, 0.008, 0.028, 1]),
        picture("lantern", "hud-lantern", 0.075, 0.1, 0.09, -0.2, off=True, **left),
        *(picture(f"lantern-back-{i}", "white", 0.1, 0.034, 0.19 + i % 6 * 0.108, -0.205 - i // 6 * 0.046, off=True, **left, tint=[0.03, 0.03, 0.1, 0.9]) for i in range(12)),
        *(picture(f"lantern-bar-{i}", "white", 0.092, 0.024, 0.19 + i % 6 * 0.108, -0.205 - i // 6 * 0.046, layer=100, off=True, **left) for i in range(12)),
        picture("pieces-back", "heart-empty", 0.24, 0.24, 0, 0.62, off=True),
        picture("pieces", "heart", 0.24, 0.24, 0, 0.62, layer=100, off=True),
        words("hud-note", "", 0.062, 0, 0.8, EMBER_TEXT, off=True),
        thing("area-title", {}, off=True),
    ]
    if level.slug == "keeper":
        out.append(picture("area-logo", "logo", 1.5, 1.5 * 0.1445, 0, 0.42, layer=100, parent="area-title"))
    else:
        out.append(words("area-name", level.name.upper(), min(0.12, round(1.75 / len(level.name), 3)), 0, 0.46, PALE, parent="area-title"))
    for i in range(HARDIEST):
        out.append(picture(f"cooled-{i}", "ember-out", 0.075, 0.0875, 0.09 + i * 0.075, -0.09, off=True, **left))
        out.append(picture(f"warmth-{i}", "hud-cinder", 0.075, 0.0875, 0.09 + i * 0.075, -0.09, off=True, **left))
    for name, icon, label, along in (("pause", "pause", "Pause", -0.105), ("open-map", "map", "Map", -0.255)):
        faint = plate("top_right", 98)
        faint["sindri.ui.image"]["tint"] = [0.045, 0.045, 0.16, 0.6]
        out.append(thing(name, {**faint, "sindri.ui.button": {"label": label, "autofocus": False, "disabled": False}}, along, -0.105, 0.13, 0.13))
        out.append(picture(f"{name}-icon", f"icon-{icon}", 0.09, 0.09, along, -0.105, "top_right", 99, tint=[1, 1, 1, 0.75]))
    return out + thumb_pads() + gift_panel(level) + keep_panel(level)


HARDIEST = 19  # as many bits of warmth as every heart there is could make


def gift_panel(level):
    g = "gift-panel"
    out = [thing(g, {}, off=True)]
    if not level.gifts:
        return out
    out += [
        panel("gift-back", 1.7, 1.12, layer=104, parent=g),
        words("gift-name", "", 0.13, 0, 0.16, EMBER_TEXT, layer=106, parent=g),
        words("gift-what", "", 0.066, 0, 0.035, layer=106, parent=g),
        words("gift-more", "", 0.066, 0, -0.045, layer=106, parent=g),
        words("gift-how", "", 0.066, 0, -0.175, PALE, layer=106, parent=g),
    ]
    for i, kind in enumerate(GIFTS):
        out.append(picture(f"gift-icon-{i}", f"gift-{kind}", 0.26, 0.26, 0, 0.37, layer=106, parent=g))
    return out + button("gift-ok", "GOOD", 0.4, 0.13, 0, -0.38, 0.066, parent=g, layer=106)


def keep_panel(level):
    k = "keep-panel"
    out = [thing(k, {}, off=True)]
    if not level.keepsakes:
        return out
    out += [panel("keep-back", 1.9, 1.06, layer=104, parent=k), words("keep-name", "", 0.1, 0, 0.08, EMBER_TEXT, layer=106, parent=k), words("keep-one", "", 0.058, 0, -0.05, CREAM, layer=106, parent=k),
            words("keep-two", "", 0.058, 0, -0.135, CREAM, layer=106, parent=k)]
    for s in level.keepsakes:
        out.append(picture(f"keep-icon-{KEEPSAKES.index(s['kind'])}", f"keepsake-{s['kind']}", 0.26, 0.26, 0, 0.31, layer=106, parent=k))
    return out + button("keep-ok", "LEAVE IT", 0.5, 0.13, 0, -0.35, 0.062, parent=k, layer=106)


__all__ = ["GROUND", "HEARTHS", "area_scene", "chunks"]
