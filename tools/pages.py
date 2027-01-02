"""The scenes that are not areas: the title, the map, settings, the pause
screen and the end. All but the map are the road at night, and whoever is on it."""

from pathlib import Path

import numpy as np
from PIL import Image

import art
from areas import LOOK, edges_dark, mountain, sky, world
from endings import after, last_night
from levels import CELL, GIFTS, HEARTHS, KEEPSAKES, LAST
from scenes import CREAM, EMBER_TEXT, PALE, PX, TEXT, WARM, bindings, button, camera, clips, light, panel, picture, scene, script, slider, sprite, thing, words

ROOT = Path(__file__).resolve().parent.parent


def page(name, who, *parts, region="snowfield", near=7.5, big=1.0, source="shell", hills=True, **properties):
    x, y = 10, 6.5
    out = [camera(), *world(region), *sky(region, x, y + 1.2), *(mountain("road", x + near, y + 1.6, still=True) if hills else [])]
    out[0]["transform_3d"]["position"][:2] = [x, y]
    out[0]["components"]["sindri.camera"]["vertical_size"] = 13
    for e in out:
        if e["id"] == "mountain":
            e["transform_3d"]["scale"] = [big, big, 1]
    out += [thing("snow", sprite("white.png", 60, 4, 0, tint=[0.62, 0.72, 0.95, 1]), x, 0.0), thing("menu", script(source, who, **properties)), edges_dark()]
    for part in parts:
        out += part if isinstance(part, list) else [part]
    return scene(name, out)


def little_hare(x, pose="idle-0", asleep=False):
    size = 30 * PX
    if asleep:
        return thing("page-hare", {**sprite("hare.png#doze-0", size, size, 6), **clips("doze", doze=(["doze-0", "doze-1"], 1.6)), **light(WARM, 1.3, 6.5)}, x, 2.0 + size / 2 - 0.1)
    return thing("page-hare", {**sprite(f"hare.png#{pose}", size, size, 6), **clips("idle", idle=(["idle-0", "idle-1", "idle-0", "idle-3", "idle-0", "idle-2"], 0.42)), **light(WARM, 1.3, 6.5)}, x, 2.0 + size / 2 - 0.1)


def lamp_at(x, lit):
    return thing(f"page-lamp-{x}", {**sprite(f"lamp.png#{'lit' if lit else 'dead'}", 1.75, 4.75, 2, oy=2.375 - PX), **(light(WARM, 1.3, 7, 3.6, 1.8) if lit else {})}, x, 2.0)


def shaded(id_, text, size, y, parent):
    """Words over anything, however pale it is."""
    shade = words(f"{id_}-shade", text, size, 0.007, y - 0.008, [0.03, 0.03, 0.1, 0.85], layer=99, parent=parent)
    shade["components"]["sindri.ui.text"]["outline"]["color"] = [0.03, 0.03, 0.1, 0.85]
    return [shade, words(id_, text, size, 0, y, parent=parent)]


def title():
    # One continuous view. The hare stands on the rise at pixel (530, 267).
    unit = 13 / 360
    hare = little_hare(10 + (530 - 432) * unit)
    hare["transform_3d"]["position"][1] = (360 - 267 + 18) * unit
    hare["components"] = {**sprite("hare.png#idle-0", 48 * unit, 48 * unit, 6, unlit=True),
                          "sindri.animation.sprite": hare["components"]["sindri.animation.sprite"]}
    out = page("Tinderfoot", "Title", picture("logo", "logo", 1.62, 1.62 * 50 / 307, 0, 0.52),
               thing("tagline", {}), shaded("tagline-all", "ONE WARM HARE. A WINTER THAT GOT UP.", 0.068, 0.265, "tagline"),
               thing("tagline-tall", {}, off=True), shaded("tagline-one", "ONE WARM HARE.", 0.074, 0.32, "tagline-tall"),
               shaded("tagline-two", "A WINTER THAT GOT UP.", 0.074, 0.23, "tagline-tall"),
               button("play", "PLAY", 0.96, 0.18, 0, 0.015, 0.09, first=True),
               button("settings", "SETTINGS", 0.96, 0.155, 0, -0.20, 0.066),
               button("new", "NEW GAME", 0.96, 0.155, 0, -0.40, 0.066),
               button("quit", "QUIT", 0.96, 0.155, 0, -0.60, 0.066),
               lamp_at(3.0, False), lamp_at(17.5, False), hare)
    for entity in out["entities"]:
        name = entity["id"]
        if name == "snow":
            entity["components"] = sprite("title-valley.png", 864 * unit, 13, 0, unlit=True)
            entity["transform_3d"]["position"][1] = 6.5
        elif name in ("far", "mid", "near", "mountain", "mountain-foot", "page-lamp-3.0", "page-lamp-17.5"):
            entity["disabled"] = True
        elif name == "weather":
            entity["components"]["sindri.particles"].update(rate=19, speed=0.52, size=0.10, size_end=0.07)
    return out


def settings():
    return page("Settings", "Settings", panel("back-panel", 1.5, 1.1), words("heading", "SETTINGS", 0.12, 0, 0.38, EMBER_TEXT),
                slider("music", "MUSIC", 0.18), slider("effects", "SOUNDS", 0.03), button("motion", "SCREEN SHAKE: ON", 0.94, 0.13, 0, -0.15, 0.062),
                button("back", "BACK", 0.5, 0.13, 0, -0.36, 0.066))


def pause():
    return page("Pause", "Pause", panel("back-panel", 1.1, 1.3), words("heading", "A MOMENT'S REST", 0.09, 0, 0.47, EMBER_TEXT),
                button("resume", "BACK TO IT", 0.8, 0.15, 0, 0.24, 0.075, first=True), button("map", "MAP", 0.8, 0.13, 0, 0.05, 0.062),
                button("settings", "SETTINGS", 0.8, 0.13, 0, -0.12, 0.062), button("leave", "SAVE AND LEAVE", 0.8, 0.13, 0, -0.29, 0.062))


# Where the workshop can start from: a page for each kind of place, and on it in
# the order they are come to. Name, area, and which of its braziers, or (where, and the area
# and brazier rested at before). Then how many gifts, hearts, hearths and warmed
# there are by then, in the order `workshop.decay` has them; and what else is so.
PAGES = {
    "above": ("UP IN THE SNOW", (
        ("KEEPER'S HOUSE", "keeper", (14.5, 5, "keeper", 0), 0, 0, 0, 0, {}),
        ("LAMP ROAD", "road", 0, 0, 1, 0, 0, {}),
        ("BELL WOOD", "bells", 0, 0, 1, 0, 0, {}),
        ("HEARTHWICK", "wick", 0, 1, 3, 0, 0, {}),
        ("STILL WATER", "still", 0, 1, 4, 1, 0, {}),
        ("ICEBOUND MILL", "mill", 1, 1, 6, 1, 0, {"calm": True}),
        ("THE LONG WATCH", "watch", 0, 1, 6, 1, 0, {"calm": True}),
        ("WHERE IT LAY", "lay", 0, 1, 6, 1, 0, {"woken": True}),
        ("FIRST FROST", "frost", (8.5, 20, "lay", 2), 1, 6, 1, 0, {"woken": True}),
        ("THE CROSSING", "crossing", 0, 1, 6, 1, 0, {"woken": True}),
        ("SCHOOLHOUSE", "school", 0, 2, 9, 1, 4, {"woken": True}),
        ("THE LAST HEARTH", "peak", 0, 9, 30, 7, 8, {"woken": True}),
    )),
    "below": ("DOWN BELOW", (
        ("UNDERCROFT", "undercroft", 0, 1, 6, 1, 1, {"woken": True}),
        ("THE GORGE", "gorge", 0, 3, 9, 1, 4, {"woken": True}),
        ("LONG DRIP", "drip", 1, 4, 12, 2, 4, {"woken": True}),
        ("GLASS HOLLOW", "hollow", 0, 5, 12, 2, 4, {"woken": True}),
        ("COLD WORKS", "works", 0, 5, 15, 4, 4, {"woken": True}),
        ("LAKE BED", "lakebed", (92.5, 7, "still", 1), 8, 21, 6, 8, {"woken": True}),
        ("BURIED WOOD", "buried", 0, 8, 21, 6, 8, {"woken": True}),
        ("THE CORE", "core", (93.5, 84, "core", 0), 9, 30, 7, 8, {"woken": True}),
        ("THE HARBOUR", "harbour", (291.5, 171, "harbour", 0), 9, 30, 7, 8, {"woken": True}),
        ("UNDER THE MOUNTAIN", "under", 0, 9, 30, 7, 8, {"woken": True}),
    )),
    # Each of them right where it begins.
    "bosses": ("BOSSES", (
        ("WHAT WAS IN THE DOG", "mill", 0, 1, 6, 1, 0, {}),
        ("THE MILLER'S DOG", "mill", (26.0, 5, "mill", 0), 1, 6, 1, 0, {"woken": True}),
        ("THE QUILT", "undercroft", (86.0, 26, "undercroft", 2), 1, 6, 1, 1, {"woken": True}),
        ("THE SNOWMAN", "road", (210.0, 24, "road", 1), 1, 6, 1, 3, {"woken": True, "along": True}),
        ("THE SCHOOLBELL", "school", (64.0, 32, "school", 0), 2, 9, 1, 4, {"woken": True, "let_down": True}),
        ("THE BRIDGE", "gorge", (40.0, 28, "gorge", 0), 3, 9, 1, 4, {"woken": True}),
        ("THE NIGHT THEY COME", "hollow", (10.0, 31, "hollow", 0), 5, 12, 3, 4, {"woken": True}),
        ("THE STOKER", "works", (64.0, 4, "works", 1), 6, 15, 4, 5, {"woken": True}),
        ("THE DIGGER", "buried", (161.0, 4, "buried", 5), 8, 21, 6, 8, {"woken": True}),
        ("THE GIANT", "drip", (38.0, 77, "drip", 0), 8, 24, 6, 8, {"woken": True}),
        ("THE LIGHT", "harbour", (25.0, 108, "harbour", 1), 9, 30, 7, 8, {"woken": True}),
        ("THE WHITE", "under", (125.4, 8, "under", 0), 9, 30, 7, 8, {"woken": True, "whole": True}),
    )),
    "moments": ("MOMENTS", (
        ("THE GREAT BELL", "bells", (106.0, 46, "road", 0), 1, 1, 0, 0, {}),
        ("SOMETHING GOES BY", "bells", (156.5, 24, "bells", 2), 1, 1, 0, 0, {"answered": True}),
        ("THE LOOKOUT", "watch", (88.0, 96, "watch", 1), 1, 6, 1, 0, {"calm": True}),
        ("THE TOP OF THE GORGE", "gorge", 1, 8, 21, 6, 8, {"woken": True}),
        ("THE LAST FIRE", "peak", 3, 9, 30, 7, 8, {"woken": True}),
        ("SOME COME HOME", "peak", 3, 9, 30, 7, 8, {"woken": True, "home": 1}),
        ("ALL COME HOME", "peak", 3, 9, 30, 7, 8, {"woken": True, "home": 2}),
    )),
}
CARD = (0.645, 0.44)  # four across, and three rows of them
DIM = [0.75, 0.75, 0.8, 1]


def card(id_, label, x, y, drawn, size=CARD, text=0.043, first=False, name=None):
    """A picture of it, and what it is called under that: `Card` in `workshop.decay` lights up the one that is about to be chosen."""
    w, h = size
    parts = button(id_, label, w, h, x, y, text, first=first, name=name)
    parts[0]["components"].update(script("workshop", "Card", picture=f"{id_}-picture"))
    parts[1]["transform_3d"]["position"][1] = round(y - h / 2 + 0.052, 4)
    high = h - 0.115
    wide, tall = (high * 16 / 9, high) if "#" not in drawn or drawn.startswith("workshop") else (0.2, 0.2)
    parts.append(thing(f"{id_}-picture", {"sindri.ui.image": {"texture": f"textures/{drawn}", "anchor": "center", "layer": 97, "tint": DIM}}, x, round(y + 0.0375, 4), round(wide, 4), round(tall, 4)))
    return parts


def in_rows(i, across=4, size=CARD, top=0.43):
    x = (i % across - (across - 1) / 2) * (size[0] + 0.018)
    return round(x, 4), round(top - (i // across) * (size[1] + 0.018), 4)


def begins_at(by, slug, at, gifts, hearts, hearths, warmed, more):
    area = rest = by[slug]
    if isinstance(at, tuple):
        x, y, rest_in, fire = at
        rest = by[rest_in]
    else:
        fire = at
        x, y = area.braziers[at]
    there = rest.braziers[fire]
    ground = lambda y: round(int(y) + 0.43, 2)  # noqa: E731
    return script("workshop", "StartFrom", area=area.number, x=x, y=ground(y), rest_area=rest.number, rest_x=there[0], rest_y=ground(there[1]),
                  gifts=gifts, hearts=hearts, hearths=hearths, warmed=warmed, **{"woken": False, "calm": False, "along": False, "let_down": False, "whole": False, "answered": False, "home": 0, **more})


def workshop(levels):
    """Behind the title, for whoever makes the game: see `workshop.decay`. What it shows of them is in `art/workshop`, by `tools/workshop.py`."""
    by = {a.slug: a for a in levels}

    def one(which, heading, note, *parts, starts=0, first=0):
        out = [panel("back-panel", 2.8, 1.96), words("heading", heading, 0.09, 0, 0.84, EMBER_TEXT), words("workshop-note", note, 0.045, 0, 0.73, PALE)]
        return page("Workshop", "Bench", *out, *parts, button("back", "BACK", 0.6, 0.115, 0, -0.87, 0.055), source="workshop", which=which, starts=starts)

    big = (0.88, 0.6)
    doors = [("above", "UP IN THE SNOW", "workshop.png#above-1"), ("below", "DOWN BELOW", "workshop.png#below-6"), ("bosses", "BOSSES", "workshop.png#bosses-3"),
             ("moments", "MOMENTS", "workshop.png#moments-6"), ("gifts", "POWERS", "gifts.png#dash"), ("safe", "NOTHING HURTS: OFF", "gifts.png#coat")]
    out = {"workshop": one("first", "THE WORKSHOP", "WHERE TO?", *(card(f"to-{n}" if n != "safe" else n, label, *in_rows(i, 3, big, 0.33), drawn, big, 0.06, i == 0) for i, (n, label, drawn) in enumerate(doors)))}
    for which, (heading, starts) in PAGES.items():
        parts = []
        for i, (name, *how) in enumerate(starts):
            parts.append(card(f"start-{i}", name, *in_rows(i), f"workshop.png#{which}-{i}", first=i == 0))
            parts.append(thing(f"from-{i}", begins_at(by, *how)))
        out[f"workshop-{which}"] = one(which, heading, "EACH OF THEM BEGINS A NEW SAVE.", *parts, starts=len(starts))
    gifts = [card(f"gift-{i}", kind.upper(), *in_rows(i), f"gift-{kind}.png" if kind in ("blue", "throw", "great", "hook", "burrow") else f"gifts.png#{kind}", first=i == 0) for i, kind in enumerate(GIFTS)]
    for part in gifts:
        part[2]["transform_3d"]["scale"][:2] = [0.24, 0.24]
        x, y = part[0]["transform_3d"]["position"][:2]
        part.append(thing(part[0]["id"] + "-off", {"sindri.ui.shape": {"kind": "rect", "fill": [0.03, 0.04, 0.12, 0.72], "stroke": [0, 0, 0, 0], "stroke_width": 0, "anchor": "center", "layer": 98}}, x, round(y + 0.0375, 4), 0.58, 0.32))
    more = [button(n, label, *CARD, *in_rows(9 + i), 0.055) for i, (n, label) in enumerate((("all", "ALL OF IT"), ("none", "NONE OF IT"), ("safe", "NOTHING HURTS: OFF")))]
    out["workshop-gifts"] = one("gifts", "POWERS", "WHAT IS LIT UP, THE HARE CAN DO.", *gifts, *more)
    return out


def workshop_pictures():
    """Every picture of `PAGES` there is, on one sheet; and where there is none yet, the night."""
    wide, tall = 240, 135
    names = [f"{which}-{i}" for which, (_, starts) in PAGES.items() for i in range(len(starts))]
    names += [f"none-{i}" for i in range(-len(names) % 8)]
    sheet = np.zeros((tall * (len(names) // 8), wide * 8, 4), np.uint8)
    for i, name in enumerate(names):
        path = ROOT / "art/workshop" / f"{name}.png"
        one = np.asarray(Image.open(path).convert("RGBA")) if path.exists() else np.full((tall, wide, 4), (14, 18, 44, 255), np.uint8)
        y, x = i // 8 * tall, i % 8 * wide
        sheet[y : y + tall, x : x + wide] = one
    return {}, {"workshop": (sheet, names)}


def endings(levels):
    """One for each way it can end, and the hall before all of them."""
    of = lambda homes: after(homes, page, sum(len(a.hearts) for a in levels), len(KEEPSAKES), little_hare, lamp_at, button)  # noqa: E731
    return {"last-night": last_night(), "ending": of(1), "ending-some": of(2), "ending-all": of(3)}


# --- The map --------------------------------------------------------------

T = 0.1  # how big a tile is on the map


def map_page(areas):
    """What has been seen of the world: a square for every sixteen tiles by twelve, to be looked over by moving the camera."""
    mark = lambda **k: script("map", "Mark", **k)  # noqa: E731
    out = [camera(), *world("watch")]
    out[0]["components"]["sindri.camera"]["vertical_size"] = 13
    out.append(thing("map-light", {}))

    def on_map(id_, texture, area, x, y, w, h, layer, seen, **more):
        out.append(thing(id_, {**sprite(texture, w, h, layer, unlit=True, tint=[1, 1, 1, 0]), **mark(seen=seen, **more)}, (area.corner[0] + x) * T, (area.corner[1] + y) * T))

    def square(area, x, y):
        for i, chamber in enumerate(area.chambers):
            x0, y0, x1, y1 = art.tiles_of(chamber)
            if x0 <= x < x1 and y0 <= y < y1:
                return f"room_{area.number}_{i}"
        cell = int(x // CELL[0]), int(min(y // CELL[1], -(-area.height // CELL[1]) - 1))
        return f"seen_{area.number}_{cell[0]}_{cell[1]}"

    for area in areas:
        for c, r in art.map_cells(area, CELL):
            on_map(f"cell-{area.number}-{c}-{r}", f"map.png#{area.slug}-{c}-{r}", area, (c + 0.5) * CELL[0], (r + 0.5) * CELL[1], CELL[0] * T, CELL[1] * T, 1, f"seen_{area.number}_{c}_{r}")
        for i, chamber in enumerate(area.chambers):
            x0, y0, x1, y1 = art.tiles_of(chamber)
            on_map(f"map-room-{area.number}-{i}", f"map-room-{area.number}-{i}.png", area, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0 + 2) * T, (y1 - y0 + 2) * T, 2, f"room_{area.number}_{i}")
        for i, (x, y) in enumerate(area.hearts):
            on_map(f"map-heart-{area.number}-{i}", "heart.png", area, x, y, 0.42, 0.42, 5, square(area, x, y), gone=f"heart_{area.number}_{i}")
        if area.hearth:
            x, y = area.hearth
            on_map(f"map-hearth-{area.number}", "map-hearth.png", area, x, y + 1.5, 0.6, 0.6, 6, square(area, x, y), lit=f"hearth_{area.number}")
        out.append(thing(f"map-name-{area.number}", {"sindri.text": {"anchor": "center", "font": TEXT, "font_size": 0.5, "line_height": 0.5, "layer": 8, "text": area.name.upper(), "color": [1, 0.95, 0.84, 1], "line_align": "center",
                                                                     "outline": {"color": [0.03, 0.03, 0.1, 1], "width": 0.05}}, **script("map", "Name", seen=f"named_{area.number}")},
                         (area.corner[0] + area.width / 2) * T, (area.corner[1] + area.height) * T + (0.35 if area.slug != "undercroft" else -area.height * T - 0.7)))
        for i in range(len(area.hearts)):
            out.append(thing(f"pip-{area.number}-{i}", {**sprite("heart.png", 0.27, 0.27, 8, unlit=True), **script("map", "Pip", seen=f"named_{area.number}", found=f"heart_{area.number}_{i}", along=i - (len(area.hearts) - 1) / 2)}, *(out[-1 - i]["transform_3d"]["position"][:2])))
        for e in area.exits:
            there = areas[[a.slug for a in areas].index(e["to"])]
            if e["far"] and area.number < there.number:  # a way in the dark
                a, b = middle_of(area, e), middle_of(there, e["back"])
                steps = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 9)
                for i in range(1, steps):
                    k = i / steps
                    out.append(thing(f"far-{area.number}-{there.number}-{i}", {**sprite("white.png", 0.14, 0.14, 2, unlit=True, tint=[1, 1, 1, 0]), **mark(seen=f"named_{there.number}")}, (a[0] + (b[0] - a[0]) * k) * T, (a[1] + (b[1] - a[1]) * k) * T))
    out.append(thing("map-cold", sprite("cold-hare.png#idle-0", 1.5, 1.5, 8, unlit=True)))
    out.append(thing("map-hare", sprite("hud-cinder.png", 0.7, 0.82, 9, unlit=True)))
    out.append(thing("map-mountain", sprite("mountain.png", 9.2, 5.4, -1, unlit=True, tint=[1, 1, 1, 0])))
    out += [thing("map", script("map", "Map", tile=T, hearts_in_all=sum(len(a.hearts) for a in areas), areas=len(areas))), edges_dark(),
            words("heading", "", 0.085, 0, 0.9, EMBER_TEXT), words("map-time", "", 0.052, 0, 0.81, PALE), picture("map-pieces-back", "heart-empty", 0.13, 0.13, 0, 0.7), picture("map-pieces", "heart", 0.13, 0.13, 0, 0.7, layer=100), words("map-how", "", 0.05, 0, -0.93, PALE)]
    for i, slug in enumerate(HEARTHS):
        area = next(a for a in areas if a.slug == slug)
        n, y = area.number, 0.56 - i * 0.15
        row = button(f"go-{n}", area.name.upper(), 0.86, 0.125, 0.52, y, 0.056)
        next(v for k, v in row[0]["components"].items() if k.startswith("sindri.ui") and "anchor" in v)["anchor"] = "left"
        row[0]["components"].update(script("map", "TravelTo", x=area.hearth[0], y=round(area.hearth[1] - 0.06, 3)))
        out += [row[0], words(f"go-label-{n}", area.name.upper(), 0.056, layer=97, parent=f"go-{n}")]
    for i, kind in enumerate(GIFTS):
        out.append(picture(f"can-{i}", f"gift-{kind}", 0.13, 0.13, 0.14 + i * 0.17, 0.16, "bottom_left", layer=96))
        out.append(words(f"can-label-{i}", kind.upper(), 0.04, 0, -0.085, PALE, layer=97, parent=f"can-{i}"))
    for name, label, at in (("back", "BACK", -0.24), ("zoom", "ALL OF IT", -0.69)):
        b = button(name, label, 0.42, 0.13, at, 0.12, 0.062, first=name == "back")
        next(v for k, v in b[0]["components"].items() if k.startswith("sindri.ui") and "anchor" in v)["anchor"] = "bottom_right"
        # In the middle of its plate, rather than by a corner of its own.
        out += [b[0], words(f"{name}-label", label, 0.062, layer=97, parent=name)]
    return scene("Map", out)


def middle_of(area, way):
    x, y = area.corner
    along = (way["low"] + way["high"]) / 2
    return {"left": (x, y + along), "right": (x + area.width, y + along), "top": (x + along, y + area.height), "bottom": (x + along, y)}[way["side"]]


def all_pages(levels):
    return {"title": title(), "map": map_page(levels), "settings": settings(), "pause": pause(), **endings(levels), **workshop(levels)}


__all__ = ["LAST", "LOOK", "all_pages", "bindings"]
