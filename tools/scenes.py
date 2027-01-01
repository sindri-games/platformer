"""The parts every scene is put together from: `areas.py` makes the areas of
them, and `pages.py` the title, the map and the rest."""

import specks
from art import BLOWS, HARE
from land import met_at
from levels import AREAS, BEACON, LEDGE_THICK, arrival, floes, groups

PX = 1 / 16
GROUND, HARE_BIT, ICE_BIT, LEDGE_BIT, SHEER_BIT = 1, 2, 8, 16, 32
TITLE, TEXT = "fonts/PixelifySans.ttf", "fonts/Jersey10.ttf"
CREAM, EMBER_TEXT, PALE = [1.0, 0.95, 0.84, 1], [1.0, 0.72, 0.36, 1], [0.72, 0.77, 0.95, 1]
INK = [0.08, 0.075, 0.16, 1]


def place(x=0.0, y=0.0, z=0.0, sx=1.0, sy=1.0):
    r = lambda v: round(float(v), 5)  # noqa: E731
    return {"position": [r(x), r(y), r(z)], "rotation": [0, 0, 0, 1], "scale": [r(sx), r(sy), 1]}


def thing(id_, components, x=0.0, y=0.0, sx=1.0, sy=1.0, parent=None, off=False, name=None):
    out = {"id": id_, "name": name or id_, "transform_3d": place(x, y, 0, sx, sy), "components": components}
    if parent:
        out["parent"] = parent
    if off:
        out["disabled"] = True
    return out


def sprite(texture, w, h, layer, ox=0.0, oy=0.0, **more):
    return {"sindri.sprite": {"texture": f"textures/{texture}", "size": [round(w, 5), round(h, 5)], "offset": [round(ox, 5), round(oy, 5)], "layer": layer, "tint": [1, 1, 1, 1], **more}}


def script(source, name, **properties):
    return {"sindri.script": {"source": f"scripts/{source}.decay", "script": name, "properties": properties}}


def clips(playing, **named):
    return {"sindri.animation.sprite": {"clips": {k: {"frames": v[0], "seconds_per_frame": v[1], "looping": True} for k, v in named.items()}, "playing": playing, "speed": 1}}


def box(x, y, w, h, bit=GROUND):
    return {"shape": {"shape": "box", "half_extents": [round(w / 2, 5), round(h / 2, 5)]}, "offset": [round(x, 5), round(y, 5)],
            "rotation": 0, "sensor": False, "layers": {"memberships": bit, "filter": HARE_BIT}, "friction": 0, "restitution": 0}


def light(colour, intensity, radius, oy=0.0, height=1.6, falloff=1.4, flicker=0.0):
    return {"sindri.light2d": {"color": [*colour, 1], "intensity": intensity, "radius": radius, "falloff": falloff, "height": height, "offset": [0, oy], "flicker": flicker, "shadows": False}}


def flecks(texture="speck-spark", **more):
    """Something thrown. `more` is how it goes; what it is made of is the same for all of a kind.

    Sizes are of the thing itself, whatever room its picture leaves round it."""
    base = {"playing": False, "texture": f"textures/{texture}.png", "rate": 0, "max": 60, "lifetime": 0.5, "lifetime_spread": 0.4,
            "speed": 3, "speed_spread": 0.6, "direction": 90, "spread": 360, "shape": "circle", "shape_size": [0.3, 0.3],
            "gravity": [0, -4], "drag": 1.5, "size": 0.25, "size_end": 0.05, "space": "world", "layer": 9,
            "colors": [[1, 0.93, 0.6, 1], [1, 0.5, 0.2, 1], [0.7, 0.2, 0.2, 0]]}
    how = {**base, **more}
    light_on_dark = min(how["colors"][0][:3]) > 0.55
    falls = how["gravity"][1] <= -5
    if texture == "speck-billow":  # a great cloud of powder, the right way up
        return {"sindri.particles": {**CLOUDY, **base, "glow": True, "drag": 0.8, "turbulence_scale": 5, **more}}
    if texture == "speck-crumb":
        return {"sindri.particles": {**CRUMBLY, **base, **more}}
    if texture == "speck-spark":  # light: it brightens what is behind it, and wavers in its own heat
        how = {"blend": "add", "size_spread": 0.5, "trail": 0.04, "turbulence": 0.7, "turbulence_scale": 1.3, "turbulence_speed": 0.5, **how}
        room = 2.0
    elif texture == "speck-shard":  # hard: it turns over, and comes to rest
        how = {"frames": SHARDS, "frame_order": "random", "random_rotation": True, "spin": 260, "size_spread": 0.45, **LANDS, "bounce": 0.35, **how}
        how["lifetime"] = max(how["lifetime"], 1.1) if falls else how["lifetime"]
        room = 1.3
    elif texture == "speck-puff" and how["size"] >= 0.18 and light_on_dark:  # powder: a cloud, which hangs
        how = {**CLOUDY, "turbulence_scale": 1.6, **how, "texture": "textures/speck-cloud.png"}
        how["gravity"] = [how["gravity"][0], how["gravity"][1] * 0.25]
        how["drag"] = max(how["drag"], 2.2)
        how["lifetime"] *= 1.5
        how["size_end"] = max(how["size_end"], how["size"] * 1.35)
        room = 2.4
    elif texture == "speck-puff" and falls:  # earth, moss, soot: crumbs
        how = {**CRUMBLY, **LANDS, "bounce": 0.2, **how, "texture": "textures/speck-crumb.png"}
        how["lifetime"] = max(how["lifetime"], 1.0)
        room = 1.2
    else:
        how = {"size_spread": 0.5, "turbulence": 0.3, "turbulence_scale": 3, **how}
        room = 1
    how["size"], how["size_end"] = round(how["size"] * room, 3), round(how["size_end"] * room, 3)
    how["lifetime"] = round(how["lifetime"], 3)
    return {"sindri.particles": how}


CLOUD, SHARDS = specks.SHEETS["cloud"][1], specks.SHEETS["shard"][1]
CLOUDY = {"frames": CLOUD, "size_spread": 0.45, "turbulence": 0.6}
CRUMBLY = {"frames": SHARDS, "frame_order": "random", "random_rotation": True, "spin": 200, "size_spread": 0.5}
# What they come to rest on: ground and ledges, not ice, which is what mostly broke.
LANDS = {"landing": "bounce", "land_on": GROUND | LEDGE_BIT}


FROST = [[1, 1, 1, 1], [0.7, 0.9, 1, 0.9], [0.4, 0.65, 0.9, 0]]
DUST = [[0.93, 0.96, 1, 0.9], [0.75, 0.84, 1, 0]]
LOAM = [[0.52, 0.37, 0.24, 1], [0.36, 0.25, 0.18, 1], [0.24, 0.17, 0.14, 0]]
WARM = (1.0, 0.68, 0.36)
BLUE = (0.35, 0.72, 1.0)
BLUE_SPARKS = [[0.95, 1, 1, 1], [0.35, 0.8, 1, 1], [0.12, 0.3, 0.9, 0]]


def one_way():
    return {"sindri.physics2d.one_way": {"normal": [0, 1], "angle": 0.7853982}}


def scene(name, entities):
    return {"format_version": 10, "metadata": {"name": name}, "entities": entities}


def bindings():
    axis = lambda n, p: {"axis": {"negative": n, "positive": p}}  # noqa: E731
    # A stick is measured down, so it is taken away from what goes up.
    return {"sindri.input.actions": {"actions": [
        {"name": "run", "kind": "axis", "bindings": [axis("key.ArrowLeft", "key.ArrowRight"), axis("key.A", "key.D"), "gamepad.axis.left_x", axis("gamepad.dpad_left", "gamepad.dpad_right")]},
        {"name": "look", "kind": "axis", "bindings": [axis("key.ArrowDown", "key.ArrowUp"), axis("key.S", "key.W"), axis("gamepad.dpad_down", "gamepad.dpad_up"), axis("gamepad.axis.left_y", "gamepad.dpad_up")]},
        {"name": "jump", "kind": "button", "bindings": ["key.Space", "key.Z", "key.K", "gamepad.south"]},
        {"name": "dash", "kind": "button", "bindings": ["key.X", "key.J", "key.ShiftLeft", "key.ShiftRight", "gamepad.right_trigger"]},
        {"name": "flare", "kind": "button", "bindings": ["key.C", "key.L", "gamepad.west"]},
        {"name": "lantern", "kind": "button", "bindings": ["key.V", "key.I", "gamepad.east", "gamepad.left_trigger"]},
        {"name": "hook", "kind": "button", "bindings": ["key.E", "key.U", "gamepad.right_bumper"]},
        {"name": "back", "kind": "button", "bindings": ["key.Escape", "key.P", "gamepad.start"]},
        {"name": "map", "kind": "button", "bindings": ["key.M", "key.Tab", "gamepad.select"]},
    ]}}


# --- Levels ---------------------------------------------------------------


def camera(bounds=None):
    behaviour = {"follow": {"target": "lookout", "offset": [0, 0, 0], "dead_zone": [0, 0], "smoothing": 1000, "max_speed": 0},
                 "shake": {"trauma": 0, "strength": 0.3, "decay": 2.6, "frequency": 57, "phase": 0}}
    if bounds:
        behaviour["confine"] = {"min": [0, 0], "max": bounds, "contain_view": True}
    parts = {"sindri.camera": {"projection": "orthographic", "vertical_size": 11.25, "near": 0.1, "far": 100, "fit": "height"}}
    if bounds:
        parts["sindri.camera.behavior"] = behaviour
    out = thing("camera", parts, name="Camera")
    out["transform_3d"]["position"] = [10, 5.625, 10]
    return out


def hare(level):
    # Where it stands if nothing says otherwise: only a scene opened by itself.
    x, y = level.start or level.hearth or next(iter(level.braziers), (level.width / 2, level.height - 1.0))
    run = [f"run-{i}" for i in range(8)]
    poses = {"idle": (["idle-0", "idle-1", "idle-0", "idle-1", "idle-0", "idle-3", "idle-0", "idle-2"], 0.42), "run": (run, 0.045)}
    for one in ("jump", "hang", "fall", "land", "dash", "cling", "proud", "flare"):
        poses[one] = ([one], 0.1)
    poses["doze"] = (["doze-0", "doze-1"], 1.2)
    for key, (frames, pace) in list(poses.items()):
        for how in ("spent", "blue"):
            poses[f"{how}-{key}"] = ([f"{how}-{f}" for f in frames], pace)
    size = HARE * PX
    out = [
        thing("hare", {
            "sindri.physics2d.collider": {"pieces": [{"shape": {"shape": "box", "half_extents": [0.3, 0.42]}, "offset": [0, 0], "rotation": 0, "sensor": False,
                                                      "layers": {"memberships": HARE_BIT, "filter": GROUND | ICE_BIT | LEDGE_BIT | SHEER_BIT}, "friction": 0, "restitution": 0}]},
            "sindri.physics2d.character": {"skin": 0.01, "max_iterations": 8, "up": [0, 1], "max_slope_angle": 0.7853982, "snap_distance": 0.12, "step_height": 0, "carry_platforms": True},
            **script("hare", "Hare")}, x, y),
        thing("hare-picture", {**sprite("hare.png#idle-0", size, size, 6, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("idle", **poses),
                               **flecks("speck-puff", lifetime=0.4, speed=2.2, direction=90, spread=165, shape="box", offset=[0, -0.86], shape_size=[0.5, 0.05], gravity=[0, -1], drag=3, size=0.26, size_end=0.5, layer=5, colors=DUST),
                               **script("hare-picture", "HarePicture")}, 0, 0.48, parent="hare"),
        # What it kicks up behind it, whichever way that is, and which comes down again.
        *(thing(f"hare-kicks-{way}", flecks("speck-puff", max=60, lifetime=0.9, speed=3.8, direction=direction, spread=50, shape="box", offset=[0, -0.36], shape_size=[0.35, 0.04], gravity=[0, -13], drag=0.4, size=0.17, size_end=0.1, layer=5,
                                            colors=[[0.86, 0.92, 1, 1], [0.78, 0.87, 1, 1], [0.7, 0.8, 1, 0]]), parent="hare") for way, direction in (("left", 128), ("right", 52))),
        thing("hare-light", light(WARM, 1.15, 5.2, 0.1, 1.5), parent="hare"),
        thing("hare-sparks", flecks(speed=5, glow=True), parent="hare"),
        thing("hare-smoke", flecks("speck-puff", lifetime=0.6, speed=1.0, gravity=[0, 2], size=0.2, size_end=0.5, colors=[[0.7, 0.72, 0.85, 0.7], [0.5, 0.52, 0.7, 0]], layer=5), parent="hare"),
        thing("flare", {**sprite("flare.png#burn-0", 2.5, 2.5, 7, unlit=True, tint=[1, 1, 1, 0]), **clips("burn-0", **{f"burn-{i}": ([f"burn-{i}"], 1) for i in range(4)}), **light(WARM, 0, 6.5), **script("hare-picture", "Flare")}, x, y),
        # Where something is hit: `blow.decay`.
        thing("blow", {**sprite("blow.png#big-0", 5, 5, 10, unlit=True, tint=[1, 1, 1, 0]), **clips("big-0", **{f"{kind}-{i}": ([f"{kind}-{i}"], 1) for kind in BLOWS for i in range(5)}), **light(WARM, 0, 8), **script("blow", "Blows")}, x, y),
        thing("blow-bits", flecks(glow=True, max=160, speed=11, speed_spread=0.7, lifetime=0.42, drag=3.5, gravity=[0, -9], size=0.3, shape_size=[0.2, 0.2], layer=10), x, y),
        thing("blow-shards", flecks("speck-shard", max=80, speed=8, speed_spread=0.7, lifetime=0.5, drag=2.5, gravity=[0, -14], size=0.3, shape_size=[0.2, 0.2], layer=10, colors=FROST), x, y),
        # And where something is let out of the cold: the same, and over the roofs of what is dug out under it.
        thing("let-out", {**sprite("white.png", 72, 48, 46, unlit=True, shader="shaders/letout.wgsl", shader_params=[0, 1, 1, 40]), **light(WARM, 0, 12),
                          **flecks(glow=True, max=200, speed=7, speed_spread=0.9, lifetime=2.6, lifetime_spread=0.5, drag=1.6, gravity=[0, -0.5], size=0.24, shape_size=[1.2, 1.2], layer=47), **script("blow", "LetsOut")}, x, -900),
        thing("let-out-ice", flecks("speck-shard", max=200, speed=13, speed_spread=0.8, lifetime=1.1, lifetime_spread=0.5, drag=1.2, gravity=[0, -22], size=0.5, size_end=0.2, shape_size=[1.1, 1.1], layer=47, colors=FROST), x, y),
        thing("blue-flame", {**sprite("blue-flame.png#burn-0", 3, 1.75, 7, unlit=True, tint=[1, 1, 1, 0]), **clips("burn", burn=([f"burn-{i}" for i in range(3)], 0.035)), **light(BLUE, 0, 8),
                             **flecks(glow=True, speed=2.5, lifetime=0.5, gravity=[0, 1.5], shape_size=[0.4, 0.4], size=0.24, layer=6, colors=BLUE_SPARKS), **script("hare-picture", "BlueFlame")}, x, y),
        # And under the ground: `buried.decay`.
        thing("mole", {**sprite("mole.png#dig-0", 1.75, 1.25, 3, unlit=True, tint=[1, 1, 1, 0]), **clips("dig", dig=(["dig-0", "dig-1"], 0.07)), **light(WARM, 0, 5),
                       **flecks("speck-puff", max=120, speed=4.5, speed_spread=0.7, lifetime=0.55, gravity=[0, -13], drag=0.6, shape_size=[0.35, 0.35], size=0.24, size_end=0.14, layer=6, colors=LOAM), **script("buried", "Mole")}, x, -400),
        thing("thrown", {**sprite("thrown.png#burn-0", 1.25, 0.75, 7, ox=-0.25, unlit=True, tint=[1, 1, 1, 0]), **clips("burn", burn=([f"burn-{i}" for i in range(3)], 0.04)), **light(WARM, 0, 6),
                         **flecks(glow=True, speed=2.2, lifetime=0.45, gravity=[0, -2], shape_size=[0.12, 0.12], size=0.2, layer=6), **script("throw", "Thrown")}, x, y),
        thing("great-flare", {**sprite("white.png", 10, 10, 7, unlit=True, tint=[1, 1, 1, 0], shader="shaders/great.wgsl", shader_params=[1, 3.4, 0, 0]), **light(WARM, 0, 13), **flecks(glow=True, max=80, speed=11, lifetime=0.8, drag=2.5, gravity=[0, 2], size=0.26), **script("throw", "GreatFlare")}, x, y),
        thing("lookout", script("view", "Lookout"), x, y),
        # The lamplighter's hook, when it has found one: `hook.decay`.
        thing("hook-line", {**sprite("hook-pole.png", 1, 3 * PX, 5, unlit=True, tint=[1, 1, 1, 0]), **script("hook", "HookLine")}, 0, -400),
        thing("hook-claw", sprite("hook-claw.png", 12 * PX, 14 * PX, 6, oy=-2 * PX, unlit=True, tint=[1, 1, 1, 0]), 0, -400),
    ]
    cold = {key: v for key, v in poses.items() if not key.startswith(("spent-", "blue-"))}
    out += [
        # What is left of it, when its fire has gone, and the fire: `flame.decay`. Over the dark that a flame sees by.
        thing("cold-hare", {**sprite("cold-hare.png#idle-0", size, size, 17, tint=[1, 1, 1, 0], unlit=True, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("idle", **cold), **light((0.55, 0.8, 1.0), 0, 4.5),
                            **flecks("speck-shard", max=80, speed=2.4, lifetime=0.6, shape_size=[0.6, 0.6], offset=[0, -0.4], gravity=[0, -7], size=0.22, layer=18, colors=FROST), **script("flame", "ColdHare", area=level.number)}, x, -400),
        thing("spirit", {**sprite("spirit.png#burn-0", 1.5, 1.75, 18, oy=0.2, unlit=True, tint=[1, 1, 1, 0]), **clips("burn", burn=([f"burn-{i}" for i in range(4)], 0.1)),
                         **flecks(glow=True, speed=1.4, lifetime=0.7, direction=90, spread=80, gravity=[0, 2.5], shape_size=[0.25, 0.3], size=0.2, layer=17), **script("flame", "Spirit", area=level.number, tall=level.height)}, x, y),
        thing("tracks", script("flame", "Tracks", area=level.number)),
        thing("ash", {**sprite("white.png", 1, 1, 15, unlit=True, shader="shaders/ash.wgsl", shader_params=[0, 0, 5, 0]), **script("flame", "Ash")}, x, y),
    ]
    out += [thing(f"print-{i}", sprite("print.png", 0.5, 0.5, 16, unlit=True, tint=[1, 1, 1, 0]), x, -400) for i in range(36)]
    for i in range(6):
        out.append(thing(f"ghost-{i}", {**sprite("hare.png#dash", size, size, 4, unlit=True, tint=[1, 0.6, 0.2, 0]), **script("hare-picture", "Ghost")}, x, y))
    return out


def nine(texture, w, h, layer, **more):
    return sprite(f"{texture}.png", w, h, layer, draw="sliced", border_scale=PX, **more)


OLD = [[0.8, 0.92, 1, 1], [0.2, 0.42, 0.85, 0]]
LEDGE = {"caves": "caves", "undercroft": "caves", "lake": "caves", "works": "works", "peak": "peak", "meadow": "meadow", "buried": "buried", "core": "core", "harbour": "harbour", "white": "white"}


def ledge_of(level, x, y, usual):
    """What a ledge there is made of, which by a way out may be what they are made of beyond it."""
    met = met_at(level, x, y - 0.2)
    return LEDGE.get(met, "frostwood") if met else usual


def workings(level, region):
    """What there is to stand on, slip off and fall into, but for the ground itself."""
    out = []
    out.append(thing("edges", {"sindri.physics2d.collider": {"pieces": [box(x + a / 2, y + b / 2, a, b, SHEER_BIT) for x, y, a, b in level.sheer + level.edges]}}))
    if level.hazards:
        pieces = [box(x + a / 2, y + b / 2, a, b, 4) for x, y, a, b in level.hazards]
        for piece in pieces:
            piece["layers"]["filter"] = 0
            piece["sensor"] = True
        out.append(thing("hazards", {"sindri.physics2d.collider": {"pieces": pieces}}))
    for i, (x, y, a, b) in enumerate(water_bodies(level)):
        out.append(thing(f"water-{i}", sprite("white.png", a, b, 7, shader="shaders/water.wgsl", shader_params=[a, b, 0, 0]), x + a / 2, y + b / 2))
    for i, (x, y, a) in enumerate(level.ledges):
        out.append(thing(f"ledge-{i}", {**nine(f"ledge-{ledge_of(level, x + a / 2, y, region)}", a, 0.75, 1, oy=LEDGE_THICK / 2 + 1.5 * PX - 0.375), "sindri.tags": {"tags": ["ledge"]},
                                        "sindri.physics2d.collider": {"pieces": [box(0, 0, a, LEDGE_THICK, LEDGE_BIT)]}, **one_way()}, x + a / 2, y - LEDGE_THICK / 2))
    for i, (x, y, w, after) in enumerate(floes(level)):
        out.append(thing(f"floe-{i}", {**sprite("floe.png", w, 1, 8, oy=LEDGE_THICK / 2 - 0.5), "sindri.physics2d.collider": {"pieces": [box(0, 0, w, LEDGE_THICK, LEDGE_BIT)]}, **one_way(), **script("harbour", "Floe", after=after, period=BEACON["period"], holds=BEACON["holds"]),
                                       **flecks("speck-shard", max=16, lifetime=0.7, speed=1.6, gravity=[0, -7], shape="box", shape_size=[w, 0.3], size=0.2, size_end=0.06)}, x + w / 2, y - LEDGE_THICK / 2))
    for i, (x, y, a) in enumerate(level.thin):
        out.append(thing(f"thin-{i}", {**nine("thin-ice", a, 0.75, 1, oy=LEDGE_THICK / 2 - 0.375), "sindri.tags": {"tags": ["ledge"]},
                                       "sindri.physics2d.collider": {"pieces": [box(0, 0, a, LEDGE_THICK, LEDGE_BIT)]}, **one_way(), **script("things", "ThinIce"),
                                       **flecks("speck-shard", lifetime=0.6, speed=2.5, gravity=[0, -14], drag=0, shape="box", shape_size=[a, 0.3], size=0.3, size_end=0.15, colors=FROST)},
                         x + a / 2, y - LEDGE_THICK / 2))
    for i, boxes in enumerate(level.ice):
        if len(boxes) != 1:
            raise ValueError(f"level {level.number}: ice block {i} is not a rectangle")
        x, y, a, b = boxes[0]
        out.append(thing(f"ice-{i}", {**nine("ice", a, b, 2), "sindri.physics2d.collider": {"pieces": [box(0, 0, a, b, ICE_BIT)]}, **script("things", "IceBody"),
                                      **flecks("speck-shard", max=80, lifetime=0.7, speed=6, gravity=[0, -14], drag=1, shape="box", shape_size=[a, b], size=0.4, size_end=0.15, colors=FROST)},
                         x + a / 2, y + b / 2))
    for i, o in enumerate(level.old):
        x, y, a, b = o["box"]
        out.append(thing(f"old-{i}", {**nine("old-ice", a, b, 5, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), "sindri.physics2d.collider": {"pieces": [box(0, 0, a, b, SHEER_BIT)]},
                                      **light((0.3, 0.55, 1.0), 0.55, max(a, b) + 2.5), **script("things", "OldIce", key=f"old_{level.number}_{i}", half_w=a / 2, half_h=b / 2, heart=o["heart"]),
                                      **flecks("speck-shard", max=120, lifetime=0.9, speed=9, gravity=[0, -14], drag=1, shape="box", shape_size=[a, b], size=0.5, size_end=0.15, colors=OLD)}, x + a / 2, y + b / 2))
    if level.old:
        out.append(thing("old-steam", flecks("speck-puff", lifetime=0.9, speed=1.6, direction=90, spread=70, shape="box", shape_size=[0.5, 0.8], gravity=[0, 2.5], drag=2, size=0.24, size_end=0.6, layer=7, colors=[[0.86, 0.92, 1, 0.8], [0.6, 0.7, 0.95, 0]])))
    for i, s in enumerate(level.slabs):
        out.append(thing(f"slab-{i}", {**(sprite("heave.png", s["w"], 14, -1, oy=LEDGE_THICK / 2 - 6) if s.get("heaves") else nine("slab", s["w"], 14 * PX, 1, oy=LEDGE_THICK / 2 + PX - 7 * PX)), "sindri.tags": {"tags": ["ledge"]},
                                       "sindri.physics2d.collider": {"pieces": [box(0, 0, s["w"], LEDGE_THICK, LEDGE_BIT)]}, **one_way(),
                                       "sindri.physics2d.rigid_body": {"kind": "kinematic_velocity", "pose": {"position": [0, 0], "rotation": 0}, "linear_velocity": [0, 0], "angular_velocity": 0, "gravity_scale": 0, "linear_damping": 0, "angular_damping": 0, "lock_rotation": True, "continuous_collision": False},
                                       **script("things", "Slab", to_x=s["dx"], to_y=s["dy"], period=s["period"], phase=s["phase"], thaw=level.stove if s["thaw"] else 0)}, s["x"] + s["w"] / 2, s["y"] - LEDGE_THICK / 2))
    return out


def braziers(level):
    out = []
    for i, (x, y) in enumerate(level.braziers):
        out.append(thing(f"brazier-{i}", {**sprite("brazier.png#cold", 1.5, 2.5, 3, oy=0.72), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)),
                                          **light(WARM, 0, 7, 1.0, 1.8), **script("things", "Brazier", key=f"brazier_{level.number}_{i}"), **flecks(glow=True, speed=5, offset=[0, 0.9], lifetime=0.8)}, x, y))
    return out


def ways_out(level, areas):
    out, w, h = [], level.width, level.height
    for i, e in enumerate(level.exits):
        there = areas[AREAS.index(e["to"])]
        x, y, vx, vy = arrival(there, e["back"])
        side = ["left", "right", "top", "bottom"].index(e["side"])
        out.append(thing(f"exit-{i}", script("things", "Exit", side=side, line=[0, w, h, 0][side], low=e["low"], high=1000 if level.open_above(e) else e["high"], to=there.number, to_x=x, to_y=y, to_vx=vx, to_vy=vy)))
    return out


def hints(signs):
    out = []
    for i, s in enumerate(signs):
        out.append(thing(f"hint-{i}", {"sindri.text": {"anchor": "center", "font": TEXT, "font_size": 0.56, "line_height": 0.52, "layer": 13, "text": s["text"], "color": [1, 0.95, 0.84, 1], "visible": 0, "line_align": "center", "bounds": [14, 1.2],
                                                       "outline": {"color": [0.08, 0.07, 0.16, 1], "width": 0.05}},
                                       **script("view", "Hint", action=s["action"], words=s["text"], when=s["when"])}, s["x"], s["y"]))
    return out


def water_bodies(level):
    out = []
    for cells in groups(level, "w"):
        cs, rs = [c for c, _ in cells], [r for _, r in cells]
        x, a, b = min(cs), max(cs) - min(cs) + 1, max(rs) - min(rs) + 1
        out.append((x, level.height - max(rs) - 1, a, b))
    return out


# --- What is on the screen ------------------------------------------------


def words(id_, text, size, x=0.0, y=0.0, colour=CREAM, anchor="center", layer=100, parent=None, align="center", bold=False, off=False):
    font, scale = (TITLE, 1.0) if size >= 0.09 else (TEXT, 1.22)
    return thing(id_, {"sindri.ui.text": {"anchor": anchor, "font": font, "font_size": round(size * scale, 4), "line_height": round(size * 1.25, 4), "layer": layer, "text": text, "color": colour, "bold": bold, "line_align": align,
                                          "outline": {"color": INK, "width": round(size * 0.09, 4)}}}, x, y, parent=parent, off=off)


def named(name):
    """Who it is that has got up, in two lines: `foe_left` in hud.decay."""
    over, name = name.split("/")
    return [words("foe-over", over, 0.08, 0, 0.62, PALE, off=True), words("foe-name", name, 0.25, 0, 0.44, PALE, off=True)]


def picture(id_, texture, w, h, x=0.0, y=0.0, anchor="center", layer=99, parent=None, off=False, **more):
    return thing(id_, {"sindri.ui.image": {"texture": f"textures/{texture}.png", "anchor": anchor, "layer": layer, "tint": [1, 1, 1, 1], **more}}, x, y, w, h, parent=parent, off=off)


def panel(id_, w, h, x=0.0, y=0.0, layer=90, parent=None, off=False):
    return picture(id_, "panel", w, h, x, y, layer=layer, parent=parent, off=off, draw="sliced", border_scale=0.005)


def plate(anchor, layer):
    return {"sindri.ui.image": {"texture": "textures/plate.png", "anchor": anchor, "layer": layer, "draw": "sliced", "border_scale": 0.006, "tint": [0.045, 0.045, 0.16, 0.96]}}


def button(id_, label, w, h, x=0.0, y=0.0, size=0.075, first=False, parent=None, layer=95, name=None):
    frame = picture(id_, "menu-button", w, h, x, y, layer=layer, parent=parent, draw="sliced",
                    border_scale=min(0.006, h / 24), tint=[0.22, 0.36, 0.62, 1])
    frame["components"].update({
        "sindri.ui.button": {"label": name or label, "autofocus": first, "disabled": False}, **script("shell", "Button")})
    return [
        frame,
        words(f"{id_}-label", label, size, x, y, layer=layer + 2, parent=parent),
    ]


def thumb_pads():
    out = []
    out += [
        picture("stick-ring", "disc", 0.42, 0.42, -1.3, -0.56, layer=96, off=True, tint=[0.8, 0.85, 1, 0.45]),
        picture("stick-knob", "knob", 0.18, 0.18, -1.3, -0.56, layer=97, off=True, tint=[1, 0.95, 0.85, 0.8]),
    ]
    for name, icon, x, y, size in (("pad-jump", "jump", -0.27, 0.27, 0.38), ("pad-dash", "dash", -0.67, 0.38, 0.32), ("pad-flare", "flare", -0.33, 0.67, 0.3), ("pad-lantern", "lantern", -0.7, 0.74, 0.26), ("pad-hook", "hook", -1.02, 0.22, 0.28)):
        out.append(thing(name, {"sindri.ui.image": {"texture": "textures/disc.png", "anchor": "bottom_right", "layer": 96, "tint": [1, 0.55, 0.3, 0.55]},
                                "sindri.ui.button": {"label": icon.title(), "autofocus": False, "disabled": False}}, x, y, size, size, off=True))
        out.append(picture(f"{name}-icon", f"icon-{icon}", size * 0.5, size * 0.5, x, y, "bottom_right", 97, off=True))
    return out


def slider(name, label, y):
    return [
        words(f"{name}-label", label, 0.062, -0.32, y, layer=97),
        thing(f"{name}-track", {"sindri.ui.shape": {"kind": "rect", "fill": [0.06, 0.06, 0.15, 1], "stroke": [0.48, 0.32, 0.45, 1], "stroke_width": 0.008, "anchor": "center", "layer": 95}}, 0.17, y, 0.54, 0.075),
        picture(f"{name}-bar", "white", 0.52, 0.055, 0.17, y, layer=96, tint=[0.93, 0.42, 0.22, 1]),
        thing(name, {"sindri.ui.shape": {"kind": "rect", "fill": [0, 0, 0, 0.004], "stroke": [0, 0, 0, 0], "stroke_width": 0, "anchor": "center", "layer": 98},
                     "sindri.ui.slider": {"label": label.title(), "min": 0, "max": 1, "step": 0.1, "value": 0.7, "orientation": "horizontal", "autofocus": name == "music", "disabled": False}}, 0.17, y, 0.54, 0.12),
    ]
