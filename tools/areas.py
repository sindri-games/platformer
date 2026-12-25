"""Turns the story's areas into scenes: `scenes.py` makes what they share with
the first world, and this the rest."""

import numpy as np

from levels import KEEPSAKES
from pixels import TILE
from scenes import (CREAM, DUST, EMBER_TEXT, FROST, GROUND, ICE_BIT, PALE, PX, TEXT, WARM, box, braziers, button, camera, clips, flecks, hare, hints, light, nine, panel, picture, plate, scene, script,
                    sprite, thing, thumb_pads, ways_out, words, workings)
from scenes import bindings
from story_art import CHUNK
from story_props import MEMORIES, SCENERY

LOOK = {  # what falls on everything, the colour behind it all, and which song
    "house": dict(ambient=[0.36, 0.40, 0.70], background=[0.02, 0.02, 0.07, 1], song=5),
    "snowfield": dict(ambient=[0.50, 0.56, 0.90], background=[0.03, 0.04, 0.13, 1], song=6),
    "bellwood": dict(ambient=[0.42, 0.56, 0.68], background=[0.03, 0.07, 0.10, 1], song=7),
    "village": dict(ambient=[0.46, 0.43, 0.78], background=[0.03, 0.03, 0.11, 1], song=8),
    "watch": dict(ambient=[0.52, 0.52, 0.88], background=[0.02, 0.02, 0.10, 1], song=10),
}
SKY = {"house": "snowfield"}  # the house stands in the snowfield
# Where the mountain is from each place, how big, how low, and how it moves.
MOUNTAIN = {
    "keeper": dict(at_x=330, wide=15, low=-1.6),
    "road": dict(at_x=440, wide=30, low=0.2),
    "bells": dict(at_x=1000, wide=44, low=1.5, walks=-96, tint=[0.20, 0.42, 0.40, 1]),
    "wick": dict(at_x=400, wide=38, low=1.0, tint=[0.86, 0.78, 1, 1]),
    "watch": dict(at_x=236, wide=46, low=1.6, tint=[0.92, 0.88, 1, 1]),
}
FALLING = [[1, 1, 1, 0], [1, 1, 1, 0.8], [1, 1, 1, 0.8], [1, 1, 1, 0]]
WEATHER = {
    "snowfield": dict(rate=34, max=400, lifetime=11, lifetime_spread=0.3, speed=0.9, direction=250, spread=30, shape="box", shape_size=[46, 22], gravity=[0, -0.06], size=0.14, size_end=0.12, colors=FALLING, offset=[3, 4]),
    "bellwood": dict(rate=9, max=120, lifetime=11, speed=0.3, shape="box", shape_size=[44, 24], gravity=[0, -0.03], size=0.12, size_end=0.1, colors=[[0.8, 1, 1, 0], [0.8, 1, 1, 0.55], [0.8, 1, 1, 0]]),
    "village": dict(rate=20, max=300, lifetime=12, speed=0.5, direction=265, spread=40, shape="box", shape_size=[46, 24], gravity=[0, -0.05], size=0.13, size_end=0.12, colors=FALLING, offset=[0, 4]),
    "watch": dict(rate=60, max=400, lifetime=5, lifetime_spread=0.3, speed=5, speed_spread=0.4, direction=196, spread=12, shape="box", shape_size=[56, 30], gravity=[0, -0.25], size=0.14, size_end=0.12, colors=FALLING, offset=[10, 3]),
}
SONGS = {"house": 5, "snowfield": 6, "bellwood": 7, "village": 8, "watch": 10}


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
    return any(ch in "#%^v<>" for row in level.rows[r * CHUNK : (r + 1) * CHUNK] for ch in row[c * CHUNK : (c + 1) * CHUNK])


def room_in(level, c, r):
    top = level.height - r * CHUNK
    return any(x < (c + 1) * CHUNK and x + w > c * CHUNK and y < top and y + h + 0.2 > top - CHUNK for x, y, w, h in level.rooms + level.hollows)


def world(region):
    look = LOOK[region]
    return [
        thing("environment", {"sindri.environment": {"background": look["background"], "shadows": {"enabled": False, "map_size": 1024, "distance": 48, "bias": 0.002}, "lighting_2d": {"enabled": True, "ambient": look["ambient"]}}}),
        thing("physics", {"sindri.physics2d.world": {"gravity": [0, -30], "layers": ["ground", "hare", "hazard", "ice", "ledge"]}, **bindings()}),
    ]


def sky(region, x=0.0, y=0.0, fore=True, falling=12):
    region = SKY.get(region, region)
    out = [thing("sky", sprite(f"{region}-sky.png", 40, 25, -40, unlit=True), x, y)]
    for layer, strip in zip((-30, -28, -26), ("far", "mid", "near")):
        out.append(thing(strip, {}, x, y))
        for i in (-1, 0, 1):
            out.append(thing(f"{strip}-{i + 1}", sprite(f"{region}-{strip}.png", 80.02, 28, layer, ox=i * 80, unlit=True), parent=strip))
    if fore and region != "watch":
        out.append(thing("fore", {}, x, y))
        for i in (-1, 0, 1):
            out.append(thing(f"fore-{i + 1}", sprite(f"{region}-fore.png", 80.02, 6, 11, ox=i * 80, oy=0.8, unlit=True), parent="fore"))
    out.append(thing("weather", flecks("speck-puff", playing=True, drag=0, layer=falling, glow=True, **WEATHER[region]), x, y))
    return out


def mountain(slug, x=0.0, y=0.0, still=False):
    how = MOUNTAIN[slug]
    wide = how["wide"]
    k = wide / 736
    parts = sprite("mountain.png", wide, 432 * k, -29, unlit=True, tint=how.get("tint", [1, 1, 1, 1]))
    if slug == "watch":
        parts.update(flecks("speck-puff", rate=0, max=400, lifetime=3.2, speed=2.2, direction=270, spread=70, shape="box", shape_size=[24, 9], gravity=[0, -2.4], drag=0.4, size=0.26, size_end=0.42, layer=-27, colors=[[0.85, 0.9, 1, 0.9], [0.7, 0.76, 0.95, 0]]))
    if not still:
        parts.update(script("story", "Mountain", at_x=how["at_x"], low=how["low"], walks=how.get("walks", 0)))
    tint = how.get("tint", [1, 1, 1, 1])
    mist = [a * b for a, b in zip((0.2747, 0.3325, 0.5520, 1), tint)]  # the colour of its foot, which goes on down
    out = [thing("mountain", parts, x, y), thing("mountain-foot", sprite("white.png", wide * 0.96, 16, -29, unlit=True, tint=mist), 0, -216 * k - 8 + 0.1, parent="mountain")]
    if slug == "watch":
        for i, along in enumerate((438, 464)):
            out.append(thing(f"eye-{i}", sprite("eye.png", 2.6, 1.3, -28, unlit=True, tint=[1, 1, 1, 0]), (along - 368) * k, (232 - 216) * k, parent="mountain"))
    return out


# --- An area --------------------------------------------------------------


def hanging(x, y, texture, w, h, layer, oy, who, **more):
    return {**sprite(texture, w, h, layer, oy=oy), **script("story", who, **more), **flecks("speck-puff", speed=2, lifetime=0.7, gravity=[0, -3], size=0.2, colors=DUST)}


def area_scene(level, areas):
    region, w, h, n = level.region, level.width, level.height, level.number
    in_front = not level.rooms and region != "watch"
    outdoors = h + (0 if region == "bellwood" else 24)
    out = [*hare(level), camera([w, outdoors])]
    out[-1]["components"]["sindri.camera"]["vertical_size"] = 13
    out += [*world(region), *sky(region, fore=in_front, falling=-12 if level.rooms else 12)]  # it does not snow indoors
    out.append(thing("depths", script("story", "Depths", middle_y=next(iter(level.braziers), (0, h / 2))[1] + 2.0, fore=in_front)))
    out += mountain(level.slug)
    out.append(thing("eye", script("story", "Eye")))
    if level.rooms or level.hollows:
        out += cut(level, "rooms", -10, lambda c, r: room_in(level, c, r))
    out += cut(level, "ground", 0, lambda c, r: solid_in(level, c, r), normal_map="textures/{}_n.png")
    out.append(thing("ground", {"sindri.physics2d.collider": {"pieces": [box(x + a / 2, y + b / 2, a, b) for x, y, a, b in level.solids]}}))
    out += workings(level, "frostwood")
    out += scenery(level) + people(level) + lights(level) + bells(level) + homes(level) + left_behind(level)
    out += braziers(level)
    out += ways_out(level, areas)
    out += zones(level)
    out += hints([dict(s, when="") for s in level.signs])
    out += small_things(level) + story_hud(level)
    return scene(level.name, out)


def size_of(image):
    height, width = image.shape[:2]
    return width * PX, height * PX


def scenery(level):
    out = []
    made = {}
    for i, s in enumerate(level.scenery):
        draw, layer = SCENERY[s["kind"]]
        made.setdefault(s["kind"], size_of(draw()))
        w, h = made[s["kind"]]
        layer = layer if s["layer"] is None else s["layer"]
        more = dict(sway=0.012) if s["kind"] == "pine-dead" else {}
        if s["kind"] == "trunk-great":  # further off than the rest, and all alike
            more["tint"] = [0.95, 0.95, 1, 1]
        out.append(thing(f"scenery-{i}", sprite(f"prop-{s['kind']}.png", w, h, layer, oy=h / 2 - PX, **more), s["x"], s["y"], sx=-1 if i % 2 and s["kind"] in ("pine-dead", "trunk-great") else 1))
    return out


def people(level):
    out = []
    shader = dict(unlit=True, shader="shaders/shade.wgsl", shader_params=[0, 0, 0, 0])
    for i, m in enumerate(level.memories):
        w, h = size_of(MEMORIES[m["kind"]]())
        out.append(thing(f"memory-{i}", {**sprite(f"memory-{m['kind']}.png", w, h, -1, oy=h / 2 - PX, **shader), **script("shades", "Shade", house=m["house"])}, m["x"], m["y"]))
    for i, s in enumerate(level.shades):
        walks = s["facing"] if s["kind"].startswith("walk") and level.slug == "road" else 0
        out.append(thing(f"shade-{i}", {**sprite(f"shade-{s['kind']}.png", 3.5, 4.125, 4, oy=4.125 / 2 - PX, **shader), **script("shades", "Shade", house=s["house"], walks=walks)}, s["x"], s["y"], sx=s["facing"]))
    return out


def lights(level):
    out = []
    for i, (x, y) in enumerate(level.lamps):
        out.append(thing(f"lamp-{i}", {**sprite("lamp.png#dead", 1.75, 4.75, 2, oy=2.375 - PX), **clips("dead", dead=(["dead"], 1), lit=(["lit"], 1)), **light(WARM, 0, 6.2, 3.6, 1.8),
                                       **script("story", "Lamp", key=f"story_lamp_{level.number}_{i}"), **flecks(glow=True, speed=2.4, offset=[0, 3.6], lifetime=0.9, gravity=[0, -2])}, x, y))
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
    return out


MOUTH = {1: 0.35, 2: 0.7, 3: 1.55}  # how high in each hearth its fire burns


def homes(level):
    out = []
    for f in level.fires:
        n = f["house"]
        wide = 3.0 if n != 2 else 1.5
        out.append(thing(f"fire-{n}", {**sprite("house-fire.png#lit-0", wide, wide * 40 / 48, -1, oy=MOUTH[n] + wide * 20 / 48, unlit=True), **clips("lit", lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 9.5, 1.3, 1.9),
                                       **script("story", "HouseFire", house=n), **flecks(glow=True, max=90, speed=6, offset=[0, 1.2], lifetime=1.1)}, f["x"], f["y"]))
    if level.hearth:
        x, y = level.hearth
        out.append(thing("hearth", {**sprite("hearth.png#cold", 5, 5, 2, oy=1.97), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 0, 13, 0.8, 2.4),
                                    **script("story", "GreatHearth"), **flecks(glow=True, max=120, speed=9, offset=[0, 0.4], lifetime=1.5)}, x, y))
    for i, d in enumerate(level.doors):
        x, y, a, b = d["box"]
        out.append(thing(f"door-{i}", {**nine("ice", a, b, 2), "sindri.physics2d.collider": {"pieces": [box(0, 0, a, b, ICE_BIT)]}, **script("story", "Thaw", by_hearth=d["by"] == "hearth"),
                                       **flecks("speck-shard", max=90, lifetime=0.9, speed=2.5, gravity=[0, -12], drag=1, shape="box", shape_size=[a, b], size=0.35, size_end=0.15, colors=FROST)}, x + a / 2, y + b / 2))
    return out


def left_behind(level):
    out = []
    for i, k in enumerate(level.keepsakes):
        out.append(thing(f"keepsake-{i}", {**sprite(f"keepsake-{k['kind']}.png", 1.35, 1.35, 5), **light((1, 0.86, 0.6), 0.6, 2.6), **script("story", "Keepsake", kind=KEEPSAKES.index(k["kind"]))}, k["x"], k["y"] + 0.65))
    return out


def zones(level):
    out = []
    for i, z in enumerate(level.lines):
        x, y, a, b = z["box"]
        first, _, second = z["text"].partition("/")
        out.append(thing(f"line-{i}", script("story", "Says", words=first, more=second, key=f"story_line_{level.number}_{i}", half_w=a / 2, half_h=b / 2), x + a / 2, y + b / 2))
    for i, v in enumerate(level.views):
        x, y, a, b = v["box"]
        out.append(thing(f"view-{i}", script("story", "View", half_w=a / 2, half_h=b / 2, size=v["size"], up=v["up"]), x + a / 2, y + b / 2))
    if level.finale:
        # The valley, by night, once there is somewhere to see it from.
        out.append(thing("valley", script("story", "Mountain", at_x=level.finale[0], low=0)))
        rng = np.random.default_rng(23)
        for i in range(23):
            t = i / 22
            size = 0.34 - 0.16 * t
            along, up = 5.5 + 16 * t + np.sin(t * 9) * 1.6, -11.0 + 6.4 * t**0.8 + rng.random() * 0.5
            out.append(thing(f"glint-{i}", {**sprite("eye.png", size * 7, size * 7, -24, unlit=True, tint=[1, 0.42, 0.1, 0.8])}, along, up, parent="valley"))
            out.append(thing(f"glint-heart-{i}", sprite("white.png", size * 0.8, size, -23, unlit=True, tint=[1, 0.78, 0.36, 1]), parent=f"glint-{i}"))
        out.append(thing("finale", script("story", "Finale"), *level.finale))
    # The voice comes last, so that a line begun this step is placed this step.
    out.append(thing("voice", script("story", "Voice")))
    out += voice_lines()
    return out


def voice_lines():
    return [thing(f"voice-{i}", {"sindri.text": {"anchor": "center", "font": TEXT, "font_size": 0.82, "line_height": 0.8, "layer": 14, "text": "", "color": [1, 0.93, 0.8, 0], "line_align": "center"}}) for i in range(2)]


def small_things(level):
    """Dead grass and stones, where there is snow under the sky and nothing else."""
    rng = np.random.default_rng(5000 + level.number)
    kinds = {"house": ["grass-1", "grass-2"], "snowfield": ["grass-0", "grass-1", "grass-2", "bush"], "bellwood": ["grass-1", "grass-2", "bush"], "village": ["grass-1", "grass-2"], "watch": ["boulder", "grass-1", "grass-2"]}[level.region]
    taken = [(s["x"], s["y"]) for s in level.scenery if s["kind"] != "trunk-great"] + level.lamps + level.braziers
    out, last = [], -9
    for r in range(1, level.height):
        for c in range(level.width):
            y = level.height - r
            if level.rows[r][c] != "#" or level.rows[r - 1][c] != " " or level.at(c - 1, r) != "#" or level.at(c + 1, r) != "#":
                continue
            if any(x <= c < x + a and z <= y < z + b for x, z, a, b in level.rooms) or any(abs(c + 0.5 - x) < 1.6 and abs(y - z) < 2 for x, z in taken):
                continue
            if rng.random() < 0.34 and (c - last > 1 or c < last):
                last = c
                pick = kinds[int(rng.random() * len(kinds))]
                out.append(thing(f"small-{len(out)}", sprite(f"small.png#{pick}", 2, 2, 5 if pick.startswith("grass") else -1, oy=0.97, sway=0.05 if pick.startswith("grass") else 0), c + 0.5, y))
    return out


# --- What is on the screen ------------------------------------------------


def edges_dark():
    return picture("vignette", "vignette", 5, 2.02, layer=60)


def story_hud(level):
    left = dict(anchor="top_left")
    out = [
        thing("hud", script("story", "StoryHud", area=level.number, song=SONGS[level.region], named=level.slug != "keeper")),
        thing("thumbs", script("hud", "Thumbs")),
        edges_dark(),
        picture("hud-dark", "white", 6, 2.4, layer=120, tint=[0.008, 0.008, 0.028, 1]),
        thing("story-title", {}, off=True),
    ]
    if level.slug == "keeper":
        out.append(picture("story-logo", "logo", 1.5, 1.5 * 0.1445, 0, 0.42, layer=100, parent="story-title"))
        out.append(words("story-under", "THE LAST EMBER", 0.07, 0, 0.26, PALE, parent="story-title"))
    else:
        out.append(words("story-name", level.name.upper(), 0.12, 0, 0.46, PALE, parent="story-title"))
    for i in range(3):
        out.append(picture(f"cooled-{i}", "ember-out", 0.075, 0.0875, 0.09 + i * 0.075, -0.09, off=True, **left))
        out.append(picture(f"warmth-{i}", "hud-cinder", 0.075, 0.0875, 0.09 + i * 0.075, -0.09, off=True, **left))
    faint = plate("top_right", 98)
    faint["sindri.ui.image"]["tint"] = [0.045, 0.045, 0.16, 0.6]
    out.append(thing("pause", {**faint, "sindri.ui.button": {"label": "Pause", "autofocus": False, "disabled": False}}, -0.105, -0.105, 0.13, 0.13))
    out.append(picture("pause-icon", "icon-pause", 0.09, 0.09, -0.105, -0.105, "top_right", 99, tint=[1, 1, 1, 0.75]))
    out += thumb_pads()
    k = "keep-panel"
    out.append(thing(k, {}, off=True))
    if level.keepsakes:
        out += [panel("keep-back", 1.9, 1.06, layer=104, parent=k), words("keep-name", "", 0.1, 0, 0.08, EMBER_TEXT, layer=106, parent=k), words("keep-one", "", 0.058, 0, -0.05, layer=106, parent=k),
                words("keep-two", "", 0.058, 0, -0.135, layer=106, parent=k)]
        for s in level.keepsakes:
            out.append(picture(f"keep-icon-{KEEPSAKES.index(s['kind'])}", f"keepsake-{s['kind']}", 0.26, 0.26, 0, 0.31, layer=106, parent=k))
        out += button("keep-ok", "LEAVE IT", 0.5, 0.13, 0, -0.35, 0.062, parent=k, layer=106)
    else:  # the words are looked for whether or not there is anything to read here
        out += [words(f"keep-{name}", "", 0.058, parent=k) for name in ("name", "one", "two")]
    return out


# --- Its title, and its end -----------------------------------------------


def page(name, slug, region, who, *parts, fore=True):
    """The road at night, and whoever is on it."""
    x, y = 10, 6.5
    out = [camera(), *world(region), *sky(region, x, y + 1.2, fore=fore), *mountain(slug, x + 7.5, y + 1.6, still=True)]
    out[0]["transform_3d"]["position"][:2] = [x, y]
    out[0]["components"]["sindri.camera"]["vertical_size"] = 13
    for e in out:
        if e["id"] == "fore":
            e["transform_3d"]["position"][:2] = [x, 0.0]
    out += [thing("snow", sprite("white.png", 60, 4, 0, tint=[0.62, 0.72, 0.95, 1]), x, 0.0), thing("menu", script("story", who)), edges_dark()]
    for part in parts:
        out += part if isinstance(part, list) else [part]
    return scene(name, out)


def little_hare(x, pose="idle-0"):
    size = 30 * PX
    return thing("page-hare", {**sprite(f"hare.png#{pose}", size, size, 6), **clips("idle", idle=(["idle-0", "idle-1", "idle-0", "idle-3", "idle-0", "idle-2"], 0.42)), **light(WARM, 1.3, 6.5)}, x, 2.0 + size / 2 - 0.1)


def lamp_at(x, lit):
    return thing(f"page-lamp-{x}", {**sprite(f"lamp.png#{'lit' if lit else 'dead'}", 1.75, 4.75, 2, oy=2.375 - PX), **(light(WARM, 1.3, 7, 3.6, 1.8) if lit else {})}, x, 2.0)


def all_scenes(levels):
    story = page(
        "The last ember", "road", "snowfield", "StoryTitle",
        picture("logo", "logo", 1.5, 1.5 * 0.1445, 0, 0.62),
        words("under", "THE LAST EMBER: CHAPTER ONE", 0.075, 0, 0.4, EMBER_TEXT),
        button("begin", "BEGIN", 0.66, 0.16, 0, 0.1, 0.085, first=True),
        button("again", "START OVER", 0.94, 0.12, 0, -0.085, 0.058),
        button("back", "BACK", 0.5, 0.12, 0, -0.235, 0.058),
        lamp_at(3.0, False), lamp_at(17.5, False), little_hare(5.6))
    end = page(
        "The first chapter ends", "road", "snowfield", "ChapterEnd",
        words("heading", "THE FIRST CHAPTER ENDS HERE", 0.12, 0, 0.5, EMBER_TEXT),
        words("tale-0", "IT COMES TO WHAT IS WARM. THEY KNEW THAT.", 0.06, 0, 0.3, CREAM),
        words("tale-1", "NOW IT KNOWS WHERE YOU ARE.", 0.06, 0, 0.21, CREAM),
        words("tally", "", 0.058, 0, 0.06, PALE),
        button("title", "THE END, FOR NOW", 0.8, 0.14, 0, -0.14, 0.066, first=True),
        lamp_at(3.0, True), lamp_at(17.5, True), little_hare(5.6, "idle-2"))
    return {"story": story, "chapter-end": end, **{level.slug: area_scene(level, levels) for level in levels if level.story}}


__all__ = ["GROUND", "TILE", "all_scenes", "chunks"]
