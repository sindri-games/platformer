"""Turns a level, or a menu, into a scene the engine loads."""

from art import HARE, REGIONS
from levels import AREAS, FIRST, GIFTS, LEDGE_THICK, arrival

PX = 1 / 16
GROUND, HARE_BIT, ICE_BIT, LEDGE_BIT = 1, 2, 8, 16
TITLE, TEXT = "fonts/PixelifySans.ttf", "fonts/Jersey10.ttf"
CREAM, EMBER_TEXT, PALE = [1.0, 0.95, 0.84, 1], [1.0, 0.72, 0.36, 1], [0.72, 0.77, 0.95, 1]
INK = [0.08, 0.075, 0.16, 1]

CELL = (16, 12)  # a square of the map, in tiles; `hud.decay` marks the same ones

LIGHT = {  # what falls on everything, the weather, and which song
    "frostwood": dict(ambient=[0.70, 0.74, 0.98], background=[0.06, 0.07, 0.2, 1], song=1),
    "caves": dict(ambient=[0.46, 0.58, 0.74], background=[0.03, 0.06, 0.12, 1], song=2),
    "works": dict(ambient=[0.66, 0.58, 0.70], background=[0.07, 0.05, 0.11, 1], song=3),
    "peak": dict(ambient=[0.66, 0.64, 0.98], background=[0.04, 0.04, 0.15, 1], song=4),
}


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
    base = {"playing": False, "texture": f"textures/{texture}.png", "rate": 0, "max": 60, "lifetime": 0.5, "lifetime_spread": 0.4,
            "speed": 3, "speed_spread": 0.6, "direction": 90, "spread": 360, "shape": "circle", "shape_size": [0.3, 0.3],
            "gravity": [0, -4], "drag": 1.5, "size": 0.25, "size_end": 0.05, "space": "world", "layer": 9,
            "colors": [[1, 0.93, 0.6, 1], [1, 0.5, 0.2, 1], [0.7, 0.2, 0.2, 0]]}
    return {"sindri.particles": {**base, **more}}


FROST = [[1, 1, 1, 1], [0.7, 0.9, 1, 0.9], [0.4, 0.65, 0.9, 0]]
DUST = [[0.93, 0.96, 1, 0.9], [0.75, 0.84, 1, 0]]
WARM = (1.0, 0.68, 0.36)


def one_way():
    return {"sindri.physics2d.one_way": {"normal": [0, 1], "angle": 0.7853982}}


def scene(name, entities):
    return {"format_version": 10, "metadata": {"name": name}, "entities": entities}


def bindings():
    axis = lambda n, p: {"axis": {"negative": n, "positive": p}}  # noqa: E731
    return {"sindri.input.actions": {"actions": [
        {"name": "run", "kind": "axis", "bindings": [axis("key.ArrowLeft", "key.ArrowRight"), axis("key.A", "key.D"), "gamepad.axis.left_x", axis("gamepad.dpad_left", "gamepad.dpad_right")]},
        {"name": "look", "kind": "axis", "bindings": [axis("key.ArrowDown", "key.ArrowUp"), axis("key.S", "key.W"), axis("gamepad.dpad_down", "gamepad.dpad_up"), "gamepad.axis.left_y"]},
        {"name": "jump", "kind": "button", "bindings": ["key.Space", "key.Z", "key.K", "gamepad.south"]},
        {"name": "dash", "kind": "button", "bindings": ["key.X", "key.J", "key.ShiftLeft", "key.ShiftRight", "gamepad.west", "gamepad.right_bumper"]},
        {"name": "back", "kind": "button", "bindings": ["key.Escape", "key.P", "gamepad.start"]},
        {"name": "map", "kind": "button", "bindings": ["key.M", "key.Tab", "gamepad.select"]},
    ]}}


# --- Levels ---------------------------------------------------------------


def sky(region, middle_y, drift=False):
    unlit = dict(unlit=True)
    out = [thing("sky", sprite(f"{region}-sky.png", 40, 25, -40, **unlit))]
    for layer, strip in zip((-30, -28, -26), ("far", "mid", "near")):
        out.append(thing(strip, {}, y=middle_y))
        for i in (-1, 0, 1):
            out.append(thing(f"{strip}-{i + 1}", sprite(f"{region}-{strip}.png", 40.01, 18, layer, ox=i * 40, oy=1.2, **unlit), parent=strip))
    weather = {
        "frostwood": flecks("speck-puff", playing=True, rate=44, max=400, lifetime=8, lifetime_spread=0.3, speed=1.2, direction=250, spread=30, shape="box", shape_size=[34, 16], gravity=[0, -0.12], drag=0, size=0.15, size_end=0.13, layer=12, glow=True, colors=[[1, 1, 1, 0], [1, 1, 1, 0.85], [1, 1, 1, 0.85], [1, 1, 1, 0]], offset=[3, 4]),
        "caves": flecks("speck-spark", playing=True, rate=7, max=60, lifetime=7, speed=0.25, shape="box", shape_size=[28, 14], gravity=[0, 0.03], drag=0, size=0.14, size_end=0.1, layer=8, glow=True, colors=[[0.4, 0.95, 0.95, 0], [0.5, 1, 0.95, 0.5], [0.4, 0.9, 1, 0]]),
        "works": flecks("speck-spark", playing=True, rate=9, max=80, lifetime=6, speed=0.5, direction=90, spread=50, shape="box", shape_size=[28, 14], gravity=[0, 0.1], drag=0, size=0.13, size_end=0.05, layer=8, glow=True, colors=[[1, 0.6, 0.3, 0], [1, 0.6, 0.3, 0.7], [0.8, 0.3, 0.2, 0]]),
        "peak": flecks("speck-puff", playing=True, rate=70, max=400, lifetime=4, lifetime_spread=0.3, speed=6, speed_spread=0.4, direction=200, spread=14, shape="box", shape_size=[36, 18], gravity=[0, -0.4], drag=0, size=0.15, size_end=0.13, layer=12, glow=True, colors=[[1, 1, 1, 0], [1, 1, 1, 0.8], [1, 1, 1, 0]], offset=[9, 3]),
    }[region]
    out.append(thing("weather", weather))
    if drift:
        return out
    out.append(thing("backdrop", script("view", "Backdrop", middle_y=middle_y)))
    return out


def world(region):
    look = LIGHT[region]
    return [
        thing("environment", {"sindri.environment": {"background": look["background"], "shadows": {"enabled": False, "map_size": 1024, "distance": 48, "bias": 0.002}, "lighting_2d": {"enabled": True, "ambient": look["ambient"]}}}),
        thing("physics", {"sindri.physics2d.world": {"gravity": [0, -30], "layers": ["ground", "hare", "hazard", "ice", "ledge"]}, **bindings()}),
    ]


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
    x, y = level.start or (level.braziers[0] if level.story else level.hearth)
    run = [f"run-{i}" for i in range(8)]
    poses = {"idle": (["idle-0", "idle-1", "idle-0", "idle-1", "idle-0", "idle-3", "idle-0", "idle-2"], 0.42), "run": (run, 0.045)}
    for one in ("jump", "hang", "fall", "land", "dash", "cling", "proud"):
        poses[one] = ([one], 0.1)
    for key, (frames, pace) in list(poses.items()):
        poses[f"spent-{key}"] = ([f"spent-{f}" for f in frames], pace)
    size = HARE * PX
    out = [
        thing("hare", {
            "sindri.physics2d.collider": {"pieces": [{"shape": {"shape": "box", "half_extents": [0.3, 0.42]}, "offset": [0, 0], "rotation": 0, "sensor": False,
                                                      "layers": {"memberships": HARE_BIT, "filter": GROUND | ICE_BIT | LEDGE_BIT}, "friction": 0, "restitution": 0}]},
            "sindri.physics2d.character": {"skin": 0.01, "max_iterations": 8, "up": [0, 1], "max_slope_angle": 0.7853982, "snap_distance": 0.12, "step_height": 0, "carry_platforms": True},
            **script("hare", "Hare", **({"story": True} if level.story else {}))}, x, y),
        thing("hare-picture", {**sprite("hare.png#idle-0", size, size, 6, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("idle", **poses),
                               **flecks("speck-puff", lifetime=0.4, speed=2.2, direction=90, spread=150, shape="box", offset=[0, -0.9], shape_size=[0.5, 0.05], gravity=[0, -3], drag=3, size=0.2, size_end=0.36, layer=5, colors=DUST),
                               **script("hare-picture", "HarePicture")}, 0, 0.48, parent="hare"),
        thing("hare-light", light(WARM, 1.15, 5.2, 0.1, 1.5), parent="hare"),
        thing("hare-sparks", flecks(speed=5, glow=True), parent="hare"),
        thing("hare-smoke", flecks("speck-puff", lifetime=0.6, speed=1.0, gravity=[0, 2], size=0.2, size_end=0.5, colors=[[0.7, 0.72, 0.85, 0.7], [0.5, 0.52, 0.7, 0]], layer=5), parent="hare"),
        thing("lookout", script("view", "Lookout"), x, y),
    ]
    for i in range(6):
        out.append(thing(f"ghost-{i}", {**sprite("hare.png#dash", size, size, 4, unlit=True, tint=[1, 0.6, 0.2, 0]), **script("hare-picture", "Ghost")}, x, y))
    return out


def nine(texture, w, h, layer, **more):
    return sprite(f"{texture}.png", w, h, layer, draw="sliced", border_scale=PX, **more)


def workings(level, region):
    """What there is to stand on, slip off and fall into, but for the ground itself."""
    out = []
    out.append(thing("edges", {"sindri.physics2d.collider": {"pieces": [box(x + a / 2, y + b / 2, a, b) for x, y, a, b in level.edges]}}))
    if level.hazards:
        pieces = [box(x + a / 2, y + b / 2, a, b, 4) for x, y, a, b in level.hazards]
        for piece in pieces:
            piece["layers"]["filter"] = 0
            piece["sensor"] = True
        out.append(thing("hazards", {"sindri.physics2d.collider": {"pieces": pieces}}))
    for i, (x, y, a, b) in enumerate(water_bodies(level)):
        out.append(thing(f"water-{i}", sprite("white.png", a, b, 7, shader="shaders/water.wgsl", shader_params=[a, b, 0, 0]), x + a / 2, y + b / 2))
    for i, (x, y, a) in enumerate(level.ledges):
        out.append(thing(f"ledge-{i}", {**nine(f"ledge-{region}", a, 0.75, 1, oy=LEDGE_THICK / 2 + 1.5 * PX - 0.375), "sindri.tags": {"tags": ["ledge"]},
                                        "sindri.physics2d.collider": {"pieces": [box(0, 0, a, LEDGE_THICK, LEDGE_BIT)]}, **one_way()}, x + a / 2, y - LEDGE_THICK / 2))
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
    for i, s in enumerate(level.slabs):
        out.append(thing(f"slab-{i}", {**nine("slab", s["w"], 14 * PX, 1, oy=LEDGE_THICK / 2 + PX - 7 * PX), "sindri.tags": {"tags": ["ledge"]},
                                       "sindri.physics2d.collider": {"pieces": [box(0, 0, s["w"], LEDGE_THICK, LEDGE_BIT)]}, **one_way(),
                                       "sindri.physics2d.rigid_body": {"kind": "kinematic_velocity", "pose": {"position": [0, 0], "rotation": 0}, "linear_velocity": [0, 0], "angular_velocity": 0, "gravity_scale": 0, "linear_damping": 0, "angular_damping": 0, "lock_rotation": True, "continuous_collision": False},
                                       **script("things", "Slab", to_x=s["dx"], to_y=s["dy"], period=s["period"], phase=s["phase"])}, s["x"] + s["w"] / 2, s["y"] - LEDGE_THICK / 2))
    return out


def braziers(level):
    out = []
    for i, (x, y) in enumerate(level.braziers):
        out.append(thing(f"brazier-{i}", {**sprite("brazier.png#cold", 1.5, 2.5, 3, oy=0.72), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)),
                                          **light(WARM, 0, 7, 1.0, 1.8), **script("things", "Brazier", key=f"{'story_' if level.story else ''}brazier_{level.number}_{i}"), **flecks(glow=True, speed=5, offset=[0, 0.9], lifetime=0.8)}, x, y))
    return out


def ways_out(level, areas):
    out, w, h = [], level.width, level.height
    for i, e in enumerate(level.exits):
        there = areas[AREAS.index(e["to"])]
        x, y, vx, vy = arrival(there, e["back"])
        side = ["left", "right", "top", "bottom"].index(e["side"])
        out.append(thing(f"exit-{i}", script("things", "Exit", side=side, line=[0, w, h, 0][side], low=e["low"], high=e["high"], to=there.number, to_x=x, to_y=y, to_vx=vx, to_vy=vy)))
    return out


def hints(signs):
    out = []
    for i, s in enumerate(signs):
        out.append(thing(f"hint-{i}", {"sindri.text": {"anchor": "center", "font": TEXT, "font_size": 0.56, "line_height": 0.52, "layer": 13, "text": s["text"], "color": [1, 0.95, 0.84, 1], "visible": 0, "line_align": "center", "bounds": [14, 1.2],
                                                       "outline": {"color": [0.08, 0.07, 0.16, 1], "width": 0.05}},
                                       **script("view", "Hint", action=s["action"], words=s["text"], when=s["when"])}, s["x"], s["y"]))
    return out


def level_scene(level, areas):
    region = level.region
    w, h = level.width, level.height
    # The hare is first, so that everything else sees where it is this step.
    out = [*hare(level), camera([w, h + 5 if region in ("frostwood", "peak") else h]), *world(region), *sky(region, 7.0 if h < 40 else h / 2)]
    if region in ("caves", "works") or level.under:
        out.append(thing("backing", sprite(f"backing-{level.number}.png", w, h, -10), w / 2, h / 2))
    out.append(thing("ground", {**sprite(f"ground-{level.number}.png", w, h, 0, ox=w / 2, oy=h / 2, normal_map=f"textures/ground-{level.number}_n.png"),
                                "sindri.physics2d.collider": {"pieces": [box(x + a / 2, y + b / 2, a, b) for x, y, a, b in level.solids]}}))
    out += workings(level, region)
    for i, (x, y) in enumerate(level.springs):
        out.append(thing(f"spring-{i}", {**sprite("toadstool.png", 1.5, 1, 3, oy=0.47), **script("things", "Spring"), **flecks("speck-puff", direction=90, spread=120, speed=4, offset=[0, 0.7], colors=DUST, size=0.2)}, x, y))
    for i, (x, y) in enumerate(level.coals):
        out.append(thing(f"coal-{i}", {**sprite("coal.png#burn-0", 1.5, 1.5, 4, unlit=True), **clips("burn", burn=([f"burn-{k}" for k in range(4)], 0.11)), **light(WARM, 1.1, 3.4), **script("things", "Coal"), **flecks(glow=True, speed=4)}, x, y))
    for i, f in enumerate(level.foes):
        kind = "frostling" if f["walks"] else "wisp"
        frames = [f"walk-{k}" for k in range(4)] if f["walks"] else [f"drift-{k}" for k in range(4)]
        size, lift = ((22 * PX, 20 * PX), 0.22) if f["walks"] else ((22 * PX, 24 * PX), 0.0)
        extra = {} if f["walks"] else light((0.55, 0.8, 1.0), 0.6, 2.6)
        out.append(thing(f"{kind}-{i}", {**sprite(f"{kind}.png#{frames[0]}", *size, 4, oy=lift), **clips("go", go=(frames, 0.13)), **extra,
                                         **script("things", "Foe", to_x=f["dx"], to_y=f["dy"], period=round(f["period"], 5), phase=f["phase"], walks=f["walks"]),
                                         **flecks("speck-shard", speed=5, gravity=[0, -12], size=0.34, colors=FROST)}, f["x"], f["y"]))
    for i, (x, y, a, b) in enumerate(level.draughts):
        out.append(thing(f"draught-{i}", {**sprite("white.png", a, b, 3, unlit=True, shader="shaders/draught.wgsl", shader_params=[a, b, 0, 0]), **script("things", "Draught", half_w=a / 2, half_h=b / 2)}, x + a / 2, y + b / 2))
    for i, (x, y) in enumerate(level.cinders):
        out.append(thing(f"cinder-{i}", {**sprite("cinder.png#burn-0", 0.75, 0.875, 3, unlit=True), **clips("burn", burn=([f"burn-{(k + i) % 6}" for k in range(6)], 0.09)), "sindri.tags": {"tags": ["cinder"]}, **script("things", "Cinder")}, x, y))
    out.append(thing("cinder-burst", flecks(glow=True, speed=2.6, lifetime=0.4, size=0.2)))
    for i, (x, y) in enumerate(level.hearts):
        out.append(thing(f"heart-{i}", {**sprite("heart.png", 1, 1, 4, unlit=True), **light((1, 0.5, 0.3), 0.9, 3), **script("things", "Heart", key=f"heart_{level.number}_{i}"), **flecks(glow=True, speed=5, lifetime=0.8)}, x, y))
    out += braziers(level)
    signs = [dict(s, when="") for s in level.signs]
    if level.hearth:
        x, y = level.hearth
        last = level.slug == FIRST[-1]
        out.append(thing("hearth", {**sprite("hearth.png#cold", 4, 4, 2, oy=1.47), **clips("cold", cold=(["cold"], 1), lit=([f"lit-{k}" for k in range(4)], 0.1)),
                                    **light(WARM, 0, 12, 0.5, 2.2), **script("things", "Hearth", key=f"hearth_{level.number}", last=last), **flecks(glow=True, max=90, speed=9, offset=[0, 0.4], lifetime=1.3)}, x, y))
        if not last:
            signs.append(dict(x=x, y=y + 4.1, action="travel", text="TRAVEL", when=f"hearth_{level.number}"))
    for i, g in enumerate(level.gifts):
        kind = GIFTS.index(g["kind"])
        out.append(thing(f"gift-cup-{i}", sprite("cup.png", 1.5, 1, 2), g["x"], g["y"]))
        out.append(thing(f"gift-{i}", {**sprite(f"gifts.png#{g['kind']}", 1.5, 1.5, 5, unlit=True), **light(WARM, 1.6, 5), **script("things", "Gift", kind=kind),
                                       **flecks(glow=True, max=90, speed=8, lifetime=1.1)}, g["x"], g["y"] + 1.1))
    for i, (x, y, a, b) in enumerate(level.bitter):
        out.append(thing(f"bitter-{i}", {**sprite("white.png", a, b, 8, unlit=True, shader="shaders/bitter.wgsl", shader_params=[a, b, 0, 0]), **script("things", "Bitter", half_w=a / 2, half_h=b / 2)}, x + a / 2, y + b / 2))
    out += ways_out(level, areas)
    if float(level.keys.get("cold", 0)):
        wakes = float(level.keys["cold_from"])
        out.append(thing("cold", {**sprite("white.png", 60, 16, 11, oy=-8 + 1.0, unlit=True, shader="shaders/cold.wgsl", shader_params=[60, 16, 0, 0]), **script("cold", "Cold", speed=float(level.keys["cold"]), **{"from": wakes})}, 20, wakes - 9))
    out += hints(signs)
    out += furniture(level) + hud(level)
    return scene(level.name, out)


def water_bodies(level):
    from levels import groups

    out = []
    for cells in groups(level, "w"):
        cs, rs = [c for c, _ in cells], [r for _, r in cells]
        x, a, b = min(cs), max(cs) - min(cs) + 1, max(rs) - min(rs) + 1
        out.append((x, level.height - max(rs) - 1, a, b))
    return out


def furniture(level):
    """Trees, grass and the like on open ground, in places nothing else is."""
    import numpy as np

    rng = np.random.default_rng(3000 + level.number)
    small = {"frostwood": ["grass-0", "grass-1", "grass-2", "bush"], "caves": ["crystal-0", "crystal-1", "grass-1"],
             "works": ["valve", "grass-0", "grass-2"], "peak": ["boulder", "grass-1", "grass-2"]}[level.region]
    out, last, last_tree = [], -9, -9
    for r in range(1, level.height):
        for c in range(level.width):
            if level.rows[r][c] != "#" or level.rows[r - 1][c] != " " or level.at(c - 1, r) != "#" or level.at(c + 1, r) != "#":
                continue
            y = level.height - r
            chance = rng.random()
            clear = all(level.at(c, r - k) in " o" for k in range(1, 5))
            busy = any(abs(c + 0.5 - at[0]) < 3 and abs(y - at[1]) < 2 for at in [level.hearth, *((g["x"], g["y"]) for g in level.gifts)] if at)
            if busy:
                continue
            if level.region == "frostwood" and clear and not any(x <= c < x + a and z <= y < z + b for x, z, a, b in level.under) and chance > 0.72 and c - last_tree > 3:
                last_tree = c
                tall = 4.2 + rng.random() * 1.6
                out.append(thing(f"tree-{len(out)}", sprite("pine.png", tall * 41 / 76, tall, -2, oy=tall / 2 - 0.1, sway=0.02, tint=[0.72, 0.76, 0.9, 1]), c + 0.5, y))
            elif chance < 0.3 and (c - last > 1 or c < last):
                last = c
                pick = small[int(rng.random() * len(small))]
                out.append(thing(f"small-{len(out)}", sprite(f"small.png#{pick}", 2, 2, 5 if pick.startswith("grass") else -1, oy=0.97, sway=0.05 if pick.startswith("grass") else 0), c + 0.5, y))
    return out


# --- What is on the screen ------------------------------------------------


def words(id_, text, size, x=0.0, y=0.0, colour=CREAM, anchor="center", layer=100, parent=None, align="center", bold=False, off=False):
    font, scale = (TITLE, 1.0) if size >= 0.09 else (TEXT, 1.22)
    return thing(id_, {"sindri.ui.text": {"anchor": anchor, "font": font, "font_size": round(size * scale, 4), "line_height": round(size * 1.25, 4), "layer": layer, "text": text, "color": colour, "bold": bold, "line_align": align,
                                          "outline": {"color": INK, "width": round(size * 0.09, 4)}}}, x, y, parent=parent, off=off)


def picture(id_, texture, w, h, x=0.0, y=0.0, anchor="center", layer=99, parent=None, off=False, **more):
    return thing(id_, {"sindri.ui.image": {"texture": f"textures/{texture}.png", "anchor": anchor, "layer": layer, "tint": [1, 1, 1, 1], **more}}, x, y, w, h, parent=parent, off=off)


def panel(id_, w, h, x=0.0, y=0.0, layer=90, parent=None, off=False):
    return picture(id_, "panel", w, h, x, y, layer=layer, parent=parent, off=off, draw="sliced", border_scale=0.008)


def plate(anchor, layer):
    return {"sindri.ui.image": {"texture": "textures/plate.png", "anchor": anchor, "layer": layer, "draw": "sliced", "border_scale": 0.006, "tint": [0.045, 0.045, 0.16, 0.96]}}


def button(id_, label, w, h, x=0.0, y=0.0, size=0.075, first=False, parent=None, layer=95, name=None):
    return [
        thing(id_, {**plate("center", layer),
                    "sindri.ui.button": {"label": name or label, "autofocus": first, "disabled": False}, **script("shell", "Button")}, x, y, w, h, parent=parent),
        words(f"{id_}-label", label, size, x, y, layer=layer + 2, parent=parent),
    ]


def thumb_pads():
    out = []
    out += [
        picture("stick-ring", "disc", 0.42, 0.42, -1.3, -0.56, layer=96, off=True, tint=[0.8, 0.85, 1, 0.45]),
        picture("stick-knob", "knob", 0.18, 0.18, -1.3, -0.56, layer=97, off=True, tint=[1, 0.95, 0.85, 0.8]),
    ]
    for name, icon, x, y, size in (("pad-jump", "jump", -0.27, 0.27, 0.38), ("pad-dash", "dash", -0.67, 0.38, 0.32)):
        out.append(thing(name, {"sindri.ui.image": {"texture": "textures/disc.png", "anchor": "bottom_right", "layer": 96, "tint": [1, 0.55, 0.3, 0.55]},
                                "sindri.ui.button": {"label": icon.title(), "autofocus": False, "disabled": False}}, x, y, size, size, off=True))
        out.append(picture(f"{name}-icon", f"icon-{icon}", size * 0.5, size * 0.5, x, y, "bottom_right", 97, off=True))
    return out


def hud(level):
    """Everything over an area. Groups are plain parents, so each can be switched off whole."""
    left = dict(anchor="top_left")
    x, y = level.corner
    out = [
        thing("hud", script("hud", "Hud", area=level.number, area_x=x, area_y=y, song=LIGHT[level.region]["song"], rows=-(-level.height // CELL[1]))),
        thing("thumbs", script("hud", "Thumbs")),
        picture("cinder-track", "white", 0.3, 0.03, 0.205, -0.17, **left, tint=[0.03, 0.03, 0.1, 0.9]),
        picture("cinder-bar", "white", 0.29, 0.02, 0.205, -0.17, **left, tint=[1, 0.42, 0.1, 1]),
        words("hud-title", level.name.upper(), 0.15, 0, -0.52, off=True),
        words("hud-note", "", 0.062, 0, 0.8, EMBER_TEXT, off=True),
        picture("hud-dark", "white", 6, 2.4, layer=120, tint=[0.012, 0.012, 0.04, 1]),
    ]
    for i in range(10):
        out.append(picture(f"cooled-{i}", "ember-out", 0.075, 0.0875, 0.09 + i * 0.075, -0.09, off=True, **left))
        out.append(picture(f"warmth-{i}", "hud-cinder", 0.075, 0.0875, 0.09 + i * 0.075, -0.09, off=True, **left))
    for name, icon, label, along in (("pause", "pause", "Pause", -0.105), ("open-map", "map", "Map", -0.255)):
        out.append(thing(name, {**plate("top_right", 98), "sindri.ui.button": {"label": label, "autofocus": False, "disabled": False}}, along, -0.105, 0.13, 0.13))
        out.append(picture(f"{name}-icon", f"icon-{icon}", 0.09, 0.09, along, -0.105, "top_right", 99))
    out += thumb_pads()
    if not level.gifts:
        out.append(thing("gift-panel", {}, off=True))
    else:
        g = "gift-panel"
        out += [
            thing(g, {}, off=True),
            panel("gift-back", 1.7, 1.12, layer=104, parent=g),
            words("gift-name", "", 0.13, 0, 0.16, EMBER_TEXT, layer=106, parent=g),
            words("gift-what", "", 0.066, 0, 0.035, layer=106, parent=g),
            words("gift-more", "", 0.066, 0, -0.045, layer=106, parent=g),
            words("gift-how", "", 0.066, 0, -0.175, PALE, layer=106, parent=g),
        ]
        for i, kind in enumerate(GIFTS):
            out.append(picture(f"gift-icon-{i}", f"gift-{kind}", 0.26, 0.26, 0, 0.37, layer=106, parent=g))
        out += button("gift-ok", "GOOD", 0.4, 0.13, 0, -0.38, 0.066, parent=g, layer=106)
    return out


# --- Menus ----------------------------------------------------------------


def menu(name, region, *parts, who):
    # A hushed place to stand: the same sky, and nothing moving but the snow.
    out = [camera(), *world(region), *sky(region, 5.0, drift=True)]
    for e in out:
        if e["id"] in ("sky", "far", "mid", "near", "weather"):
            e["transform_3d"]["position"][:2] = [10, 5.625 if e["id"] in ("sky", "weather") else 5.0]
    out.append(thing("menu", script("shell", who)))
    for part in parts:
        out += part if isinstance(part, list) else [part]
    return scene(name, out)


def title():
    size = HARE * PX * 1.6
    return menu(
        "Tinderfoot", "frostwood",
        picture("logo", "logo", 1.62, 1.62 * 0.1445, 0, 0.5),
        words("tagline", "ONE WARM HARE. SIX COLD HEARTHS.", 0.062, 0, 0.27, PALE),
        button("play", "PLAY", 0.66, 0.16, 0, 0.02, 0.09, first=True),
        button("story", "NEW: THE LAST EMBER", 0.98, 0.13, 0, -0.17, 0.066),
        button("settings", "SETTINGS", 0.66, 0.13, 0, -0.325, 0.066),
        button("new", "NEW GAME", 0.9, 0.13, 0, -0.48, 0.066),
        button("quit", "QUIT", 0.66, 0.13, 0, -0.635, 0.066),
        thing("title-snow", {**sprite("white.png", 60, 3, 0, tint=[0.5, 0.6, 0.85, 1])}, 10, 0.05),
        thing("title-hare", {**sprite("hare.png#idle-0", size, size, 6), **clips("idle", idle=(["idle-0", "idle-1", "idle-0", "idle-3", "idle-0", "idle-2"], 0.42)), **light(WARM, 1.2, 6)}, 4.6, 1.55 + size / 2 - 0.12),
        thing("title-fire", {**sprite("brazier.png#lit-0", 2.4, 4, 5), **clips("lit", lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 1.6, 8, 1.0, 1.8),
                             **flecks(glow=True, playing=True, rate=7, speed=1.4, direction=90, spread=30, gravity=[0, 0.8], offset=[0, 1.0], lifetime=1.6, size=0.16)}, 15.6, 1.55 + 1.9),
        who="Title")


TILE_ON_MAP = 0.0066
MAP_LEFT, MAP_BOTTOM = -0.72, -0.82


def map_cells(area):
    """The squares of an area's map: (column, row), rows from the bottom."""
    columns, rows = -(-area.width // CELL[0]), -(-area.height // CELL[1])
    return [(c, r) for r in range(rows) for c in range(columns)]


def map_menu(areas):
    """What has been seen of the world: a square for every sixteen tiles by twelve."""
    t = TILE_ON_MAP
    low = min(a.corner[1] for a in areas)
    left, bottom = MAP_LEFT, MAP_BOTTOM - low * t
    mark = lambda **k: script("map", "Mark", **k)  # noqa: E731
    parts = [thing("map", script("map", "Map", tile=t, left=left, bottom=bottom)), words("heading", "", 0.09, 0.35, 0.93, EMBER_TEXT), words("map-time", "", 0.055, -1.22, 0.72, PALE)]
    parts.append(picture("map-back", "white", 6, 2.4, layer=80, tint=[0.012, 0.012, 0.045, 0.9]))

    def on_map(id_, texture, area, x, y, w, h, layer, seen, **more):
        out = picture(id_, "white", w, h, left + (area.corner[0] + x) * t, bottom + (area.corner[1] + y) * t, layer=layer)
        out["components"]["sindri.ui.image"]["texture"] = f"textures/{texture}"
        out["components"]["sindri.ui.image"]["tint"] = [1, 1, 1, 0]
        out["components"].update(mark(seen=seen, **more))
        parts.append(out)

    def square(area, x, y):
        return f"seen_{area.number}_{int(x // CELL[0])}_{int(min(y // CELL[1], -(-area.height // CELL[1]) - 1))}"

    for area in areas:
        for c, r in map_cells(area):
            on_map(f"cell-{area.number}-{c}-{r}", f"map.png#{area.slug}-{c}-{r}", area, (c + 0.5) * CELL[0], (r + 0.5) * CELL[1], CELL[0] * t, CELL[1] * t, 91, f"seen_{area.number}_{c}_{r}")
        for i, (x, y) in enumerate(area.hearts):
            on_map(f"map-heart-{area.number}-{i}", "heart.png", area, x, y, 0.055, 0.055, 94, square(area, x, y), gone=f"heart_{area.number}_{i}")
        if area.hearth:
            x, y = area.hearth
            on_map(f"map-hearth-{area.number}", "map-hearth.png", area, x, y + 1.5, 0.062, 0.062, 95, square(area, x, y), lit=f"hearth_{area.number}")
    parts.append(picture("map-hare", "hud-cinder", 0.075, 0.0875, layer=97))
    for i, area in enumerate(areas):
        n, y = area.number, 0.56 - i * 0.15
        x, z = area.hearth or (0, 0)
        row = button(f"go-{n}", area.name.upper(), 0.86, 0.125, -1.22, y, 0.056)
        row[0]["components"]["sindri.ui.button"]["disabled"] = True
        # A thing has one script; where to go is a second thing's to know.
        row[0]["components"].update(script("map", "TravelTo", x=x, y=round(y_of(area), 3)))
        row[1]["id"] = row[1]["name"] = f"go-label-{n}"
        row[1]["transform_3d"]["position"][1] = round(y + 0.022, 5)
        parts.append(row)
        parts.append(picture(f"lit-{n}", "map-hearth", 0.075, 0.075, -1.58, y, layer=97))
        for h in range(3):
            parts.append(picture(f"empty-{n}-{h}", "heart-empty", 0.05, 0.05, -1.22 + (h - 1) * 0.062, y - 0.032, layer=97))
            parts.append(picture(f"have-{n}-{h}", "heart", 0.05, 0.05, -1.22 + (h - 1) * 0.062, y - 0.032, layer=97))
    for i, kind in enumerate(GIFTS):
        parts.append(picture(f"can-{i}", f"gift-{kind}", 0.13, 0.13, -1.52 + i * 0.2, -0.54, layer=96))
        parts.append(words(f"can-label-{i}", kind.upper(), 0.04, -1.52 + i * 0.2, -0.61, PALE, layer=97))
    parts.append(button("back", "BACK", 0.5, 0.13, -1.22, -0.8, 0.066, first=True))
    out = menu("Map", "frostwood", *parts, who="Map")
    out["entities"] = [e for e in out["entities"] if e["id"] != "menu"]
    return out


def y_of(area):
    return area.hearth[1] - 0.06 if area.hearth else 0.0


def slider(name, label, y):
    return [
        words(f"{name}-label", label, 0.062, -0.42, y, layer=97),
        thing(f"{name}-track", {"sindri.ui.shape": {"kind": "rect", "fill": [0.06, 0.06, 0.15, 1], "stroke": [0.48, 0.32, 0.45, 1], "stroke_width": 0.008, "anchor": "center", "layer": 95}}, 0.27, y, 0.62, 0.075),
        picture(f"{name}-bar", "white", 0.6, 0.055, 0.27, y, layer=96, tint=[0.93, 0.42, 0.22, 1]),
        thing(name, {"sindri.ui.shape": {"kind": "rect", "fill": [0, 0, 0, 0.004], "stroke": [0, 0, 0, 0], "stroke_width": 0, "anchor": "center", "layer": 98},
                     "sindri.ui.slider": {"label": label.title(), "min": 0, "max": 1, "step": 0.1, "value": 0.7, "orientation": "horizontal", "autofocus": name == "music", "disabled": False}}, 0.27, y, 0.62, 0.12),
    ]


def settings():
    return menu("Settings", "frostwood", panel("back-panel", 1.5, 1.1), words("heading", "SETTINGS", 0.12, 0, 0.38, EMBER_TEXT),
                slider("music", "MUSIC", 0.18), slider("effects", "SOUNDS", 0.03), button("motion", "SCREEN SHAKE: ON", 0.94, 0.13, 0, -0.15, 0.062),
                button("back", "BACK", 0.5, 0.13, 0, -0.36, 0.066), who="Settings")


def pause():
    return menu("Pause", "frostwood", panel("back-panel", 1.1, 1.3), words("heading", "A MOMENT'S REST", 0.09, 0, 0.47, EMBER_TEXT),
                button("resume", "BACK TO IT", 0.8, 0.15, 0, 0.24, 0.075, first=True), button("map", "MAP", 0.8, 0.13, 0, 0.05, 0.062),
                button("settings", "SETTINGS", 0.8, 0.13, 0, -0.12, 0.062), button("leave", "SAVE AND LEAVE", 0.8, 0.13, 0, -0.29, 0.062), who="Pause")


def ending():
    size = HARE * PX * 1.6
    return menu("Every hearth", "peak",
                words("heading", "EVERY HEARTH IS LIT", 0.15, 0, 0.5, EMBER_TEXT),
                [words(f"tale-{i}", line, 0.062, 0, 0.28 - i * 0.08, CREAM) for i, line in enumerate((
                    "SMOKE OVER THE FROSTWOOD, LIGHT IN THE HOLLOW,", "AND THE OLD WORKS WARM AGAIN.", "THE HARE SLEEPS WITH ITS FEET TO THE FIRE."))],
                words("tally", "", 0.062, 0, -0.02, PALE),
                words("tally-hurts", "", 0.062, 0, -0.1, PALE),
                button("title", "THE END", 0.6, 0.14, 0, -0.3, 0.07, first=True),
                thing("end-snow", sprite("white.png", 60, 3, 0, tint=[0.86, 0.88, 1, 1]), 10, 0.05),
                thing("end-hearth", {**sprite("hearth.png#lit-0", 4, 4, 3), **clips("lit", lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 2.4, 11, 0, 2)}, 15.4, 3.5),
                thing("end-hare", {**sprite("hare.png#idle-2", size, size, 6), **light(WARM, 0.8, 4)}, 12.6, 1.55 + size / 2 - 0.12), who="Ending")


def all_scenes(levels):
    """The first world's; the story's are `story_scenes.py`'s to make."""
    first = [level for level in levels if not level.story]
    return {"title": title(), "map": map_menu(first), "settings": settings(), "pause": pause(), "ending": ending(),
            **{level.slug: level_scene(level, levels) for level in first}}


__all__ = ["all_scenes", "REGIONS"]
