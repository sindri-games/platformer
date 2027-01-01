"""How it ends, of which there are three. Before any of them, Hearthwick's hall
once more: they all come to the fire, as they did the night they blew it out,
and this time they do not. Then the page after it, which is either the same
night, or the morning. What happens when is in `assets/scripts/ending.decay`."""

import numpy as np

import people
from alive import at_rest
from areas import BEHIND, FRONT, edges_dark, world
from pixels import blank, rgb, smooth_noise
from scenes import CREAM, EMBER_TEXT, PALE, PX, WARM, camera, clips, flecks, light, picture, scene, script, sprite, thing, words

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16

# What each of them does once it has a face, from when until when: 99 is for as
# long as it is there. The child puts a finger to its lips, and waves later on.
SEEN = {"child-stand": [("child-stand", 5.6, 8.3), ("child-shush", 8.1, 12.0), ("child-wave", 11.8, 14.6), ("child-stand", 14.4, 17.3), ("child-wave", 17.1, 99)],
        "walk-stick": [("walk-stick", 6.0, 8.8), ("shush", 8.6, 11.7), ("walk-stick", 11.5, 99)],
        "ringer-stand": [("ringer-stand", 6.2, 99)]}
LITTLE = 54  # as tall as a child is at most, in pixels


def sides(near, step, many):
    """That many places, by turns to the left and the right of the fire."""
    return [round(side * (near + k * step), 2) for k in range(many) for side in (-1, 1)][:many]


def household():
    """Those from under the mountain, the small ones first."""
    tall = [int((people.everybody()[place][2][..., 3] > 90).any(axis=1).sum()) for place in people.PLACES]
    return sorted(range(len(tall)), key=lambda i: (tall[i] > LITTLE, i * 5 % 21)), tall


def round_the_fire():
    """Everybody who comes, as what stands at either side of the fire, with the floor at nought."""
    out = []
    dark = dict(unlit=True, shader="shaders/shade.wgsl", shader_params=[0, 0, 0, 0])

    def guest(name, parts, x, y=0.0, **how):
        out.append(thing(name, {**parts, **script("ending", "Guest", **how)}, x, y, sx=-1 if x > 0 else 1))

    for row, dim, places, first in ((FRONT, 1.0, sides(2.6, 1.75, len(FRONT)), 0), (BEHIND, 0.6, sides(3.5, 1.75, len(BEHIND)), len(FRONT))):
        for i, ((kind, _), x) in enumerate(zip(row, places)):
            rank = first + i
            seen = SEEN.get(kind, [(kind, round(6.2 + rank * 0.12, 2), 99)])
            size = (3.5, 4.125, 5 if dim == 1 else 3)
            guest(f"guest-{rank}", {**sprite(f"shade-{kind}.png", *size, oy=4.125 / 2 - PX, **dark)}, x, rank=rank, dim=dim, **{"from": round(1.0 + rank * 0.26, 2)}, to=seen[0][1] + 0.3)
            for k, (what, a, b) in enumerate(seen):
                guest(f"guest-{rank}-{k}", {**sprite(f"awake-{what}.png", *size, oy=4.125 / 2 - PX, **{**dark, "shader": "shaders/woken.wgsl"})}, x, rank=rank, dim=dim, **{"from": a}, to=b, faced=True)
    order, tall = household()
    # Nearer and further off when the others are there as well.
    alone, among = sides(2.8, 1.75, 11) + sides(3.7, 1.75, 10), sides(9.5, 1.45, 8) + sides(3.1, 1.6, 13)
    for n, i in enumerate(order):
        front = n < 11
        out.append(thing(f"home-{i}", {**sprite(f"palm.png#known-{i}", 58 * PX, 68 * PX, 4 if front else 2, oy=34 * PX - PX, tint=[1, 1, 1, 0]), **script("ending", "ComesHome", order=n, alone=alone[n], among=among[n])}, 0, 0.0))
    return out


def last_night():
    """The hall: the fire in the middle of it, the hare, and the dog."""
    size = 30 * PX
    out = [camera(), *world("house")]
    out[0]["transform_3d"]["position"][:2] = [0, 5]
    out[0]["components"]["sindri.camera"]["vertical_size"] = 12
    for part, layer in (("back", -9), ("front", 8)):
        w, h = (44, 18) if part == "back" else (48, 22)
        out.append(thing(f"hall-{part}", sprite(f"room-wick-hall-{part}.png", w, h, layer), 0, 9))
    for i, x in enumerate((-14, 14)):
        out.append(thing(f"table-{i}", sprite("prop-long-table.png", 132 * PX, 26 * PX, -2, oy=13 * PX - PX), x, 0))
        out.append(thing(f"banners-{i}", sprite("prop-banners.png", 6, 76 * PX, -2, oy=-38 * PX), x * 11 / 14, 17.5))
    # The morning, in the windows, when there is one.
    for i, (x, y, wide) in enumerate(((0, 11.25, 10.6), (-16.75, 10.5, 7), (16.75, 10.5, 7))):
        out.append(thing(f"morning-{i}", {**sprite("halo.png", wide, wide, -8, unlit=True, tint=[1, 0.8, 0.52, 0]), **light((1.0, 0.84, 0.62), 0, wide * 1.9, 0, 3.0)}, x, y))
    out += [thing("fire", {**sprite("hearth.png#lit-0", 5, 5, 1, oy=1.97), **clips("lit", lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 2.2, 13, 0.8, 2.4), **flecks(glow=True, max=160, speed=9, offset=[0, 0.4], lifetime=1.5)}, 0, 0.5),
            thing("night", sprite("white.png", 100, 64, 13, unlit=True, shader="shaders/snuffed.wgsl", shader_params=[1.9, 0.9, 4, 9], tint=[1, 1, 1, 0]), 0, 0),
            thing("round-hare", {**sprite("hare.png#idle-0", size, size, 6), **clips("idle", idle=(["idle-0", "idle-1", "idle-0", "idle-3", "idle-0", "idle-2"], 0.42), proud=(["proud"], 1), puff=(["puff"], 1), doze=(["doze-0", "doze-1"], 1.6)), **light(WARM, 1.1, 5)}, 1.9, size / 2 - 0.1, sx=-1),
            thing("round-dog", {**sprite("dog.png#warm-sleep-0", 4, 3, 6, oy=1.5 - PX), **clips("sleep", sleep=(["warm-sleep-0", "warm-sleep-1"], 1.3), look=(["warm-look-0", "warm-look-1"], 0.9))}, -5.3, 0),
            thing("menu", script("ending", "LastNight")), edges_dark(),
            picture("over-all", "white", 6, 2.4, layer=120, tint=[0.008, 0.008, 0.028, 1])]
    return scene("The last night", out + round_the_fire())


# --- The morning ----------------------------------------------------------


def morning():
    """The sky over the snowfield at last, and no moon in it. The sun is just under the hills."""
    wide, tall = 640, 400
    image = blank(wide, tall)
    ys, xs = np.mgrid[0:tall, 0:wide]
    dither = BAYER[ys % 4, xs % 4] - 0.5
    steps = [rgb(c) for c in ("4a66a8", "5c78b6", "7289c2", "8c98cb", "a8a6cf", "c6b2cc", "e0bcc0", "f2c6b0", "fbd3a2", "ffe2a4", "fff0bc")]
    low = np.hypot((xs - 420) / 2.2, ys - 232)
    at = np.clip((ys - 60) / 170, 0, 1) ** 1.1 * 6.6 + np.clip(1 - low / 130, 0, 1) ** 1.2 * 4.4
    image[..., :3] = np.array(steps)[np.clip(at + dither * 0.9, 0, len(steps) - 1).astype(int)][..., :3]
    image[..., 3] = 255
    # Long thin clouds, lit from underneath.
    rng = np.random.default_rng(7)
    for cx, cy, half, thick in ((90, 70, 130, 9), (470, 92, 120, 8), (200, 128, 110, 7), (390, 150, 170, 7), (560, 176, 110, 6), (120, 186, 120, 6), (330, 208, 110, 5)):
        rough = smooth_noise(rng, wide, 26) * 0.6 + smooth_noise(rng, wide, 7) * 0.4
        high = thick * np.clip(1 - np.abs((np.arange(wide) - cx) / half) ** 2, 0, 1) * (0.35 + rough)
        up = cy - ys
        there = (up >= -high * 0.35) & (up < high) & (high > 1)
        image[there, :3] = np.array(rgb("c9b4d2"))[:3]
        image[there & (up < high * 0.3), :3] = np.array(rgb("ffd0b4"))[:3]
    return image


def pictures():
    return {"morning-sky": morning()}, {}


# How the hills, the snow and what lies on them look by day: the night's colours, times this and with that added.
DAY = {"far": ([0.75, 0.62, 0.5, 1], [0.36, 0.31, 0.36, 0]), "mid": ([0.9, 0.78, 0.6, 1], [0.2, 0.17, 0.2, 0]), "near": ([1.12, 0.98, 0.8, 1], [0.1, 0.085, 0.13, 0])}


def by_day(entities):
    """The same place, in the morning: nothing falls, and it is light."""
    for e in entities:
        parts = e["components"]
        name = e["id"].split("-")[0]
        look = parts.get("sindri.sprite")
        if e["id"] == "sky":
            look["texture"] = "textures/morning-sky.png"
        elif e["id"] == "environment":
            parts["sindri.environment"]["lighting_2d"]["ambient"] = [1.0, 0.92, 0.9]
        elif look and name in DAY | {"resting": 0}:
            times, more = DAY.get(name, DAY["near"])
            look["color_transform"] = {"multiply": times, "offset": more}
    return [e for e in entities if e["id"] != "weather"]


def standing_by(homes):
    """Who stands about in the snow afterwards: those from under the mountain, and by the morning all the others too.

    Nobody stands in front of its face but the children, who do not reach up to it."""
    order, _ = household()
    out = []
    # The first three are children.
    at = [4.4, 9.6, 2.9, 16.2, 0.1, 17.5, -1.2, 21.2, -2.5, 22.5] if homes < 3 else [4.4, 9.6, 2.9, 15.7, 0.3, 18.2, -2.3, 20.8, -4.9, 23.4]
    for n, x in enumerate(at):
        out.append(thing(f"stands-{n}", sprite(f"palm.png#known-{order[n]}", 58 * PX, 68 * PX, 4, oy=34 * PX - PX, unlit=True), x, 2.0, sx=1 if x < 13.4 else -1))
    if homes == 3:
        warm = dict(unlit=True, shader="shaders/woken.wgsl", shader_params=[13.4, 24, 1, 1])
        row = [5.9, 17.0, 19.5, 8.3, -1.0, 15.9, 22.1, -3.6, 1.6, 20.1, -5.8, 18.1]
        for n, ((kind, _), x) in enumerate(zip(FRONT + BEHIND, row)):
            what = "child-wave" if kind == "child-stand" else kind
            near = kind.startswith("child")
            out.append(thing(f"stands-too-{n}", sprite(f"awake-{what}.png", 3.5, 4.125, 4 if near else 1, oy=4.125 / 2 - PX, **warm), x, 2.0 if near else 2.12, sx=1 if x < 13.4 else -1))
    return out


TALES = {1: ("EVERY HEARTH IS LIT", "IT IS ASLEEP, AND IT GOES ON SNOWING.", "SOMETHING UNDER IT IS STILL AWAKE."),
         2: ("SOMEBODY IS HOME", "IT IS ASLEEP, AND IT GOES ON SNOWING.", "THERE IS SMOKE FROM SOME OF THE CHIMNEYS."),
         3: ("EVERYBODY IS HOME", "IT HAS STOPPED SNOWING.", "SOMEBODY HAS PUT THE KETTLE ON.")}


def after(homes, page, hearts, keepsakes, little_hare, lamp_at, button):
    """The page at the very end, one for each of the three."""
    heading, *tale = TALES[homes]
    fire = thing("end-hearth", {**sprite("hearth.png#lit-0", 4, 4, 3), **clips("lit", lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 2.4, 11, 0, 2)}, 13.4, 3.92)
    ink = dict(colour=CREAM)
    out = page(heading.capitalize(), "Ending", words("heading", heading, 0.13, 0, 0.86, EMBER_TEXT),
               [words(f"tale-{i}", line, 0.062, 0, 0.7 - i * 0.082, **ink) for i, line in enumerate(tale)],
               words("tally", "", 0.05, 0, 0.5, PALE), words("tally-hurts", "", 0.05, 0, 0.44, PALE),
               button("title", "THE END", 0.6, 0.14, 0, -0.86, 0.07, first=True),
               at_rest(7.6, 1.9, 0.4, "Sleeps", size=0.4, layer=-8), fire, little_hare(10.7 if homes < 2 else 11.3, asleep=homes < 3), lamp_at(1.2, True), lamp_at(18.8, True),
               standing_by(homes) if homes > 1 else [], hills=False, source="ending", hearts_in_all=hearts, keepsakes_in_all=keepsakes)
    if homes == 3:
        out["entities"] = by_day(out["entities"])
    return out

