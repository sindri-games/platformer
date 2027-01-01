"""The scenes that are not areas: the title, the map, settings, the pause
screen and the end. All but the map are the road at night, and whoever is on it."""

import art
from alive import at_rest
from areas import LOOK, edges_dark, mountain, sky, world
from levels import CELL, GIFTS, HEARTHS, KEEPSAKES, LAST
from scenes import CREAM, EMBER_TEXT, PALE, PX, TEXT, WARM, bindings, button, camera, clips, light, panel, picture, scene, script, slider, sprite, thing, words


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


# Name, area, which of its braziers (or where, and the area and brazier rested
# at before); then how many gifts, hearts, hearths and warmed there are by then,
# in the order `workshop.decay` has them.
STARTS = (
    ("THE LAMP ROAD", "road", 0, 0, 1, 0, 0),
    ("THE GREAT BELL", "bells", (106.0, 46, "road", 0), 0, 1, 0, 0),
    ("SOMETHING GOES BY", "bells", (150.5, 24, "bells", 0), 0, 1, 0, 0),
    ("THE LOOKOUT", "watch", 1, 0, 6, 1, 0),
    ("THE MILLER'S DOG", "mill", 0, 1, 6, 1, 0),
    ("THE QUILT", "undercroft", 2, 1, 6, 1, 1),
    ("THE SNOWMAN", "road", 1, 1, 6, 1, 3),
    ("THE SCHOOLBELL", "school", 0, 2, 9, 1, 4),
    ("THE BRIDGE", "gorge", (52.0, 28, "gorge", 0), 3, 9, 1, 4),
    ("THE LONG DRIP", "drip", 1, 4, 12, 2, 4),
    ("THE NIGHT THEY COME", "hollow", 0, 5, 12, 3, 4),
    ("THE COLD WORKS", "works", 0, 5, 15, 4, 4),
    ("THE STOKER", "works", 1, 6, 15, 4, 4),
    ("THE TOP OF THE GORGE", "gorge", 1, 8, 21, 6, 8),
    ("THE BURIED WOOD", "buried", 0, 8, 21, 6, 8),
    ("THE DIGGER", "buried", (152.0, 4, "buried", 5), 8, 21, 6, 8),
    ("THE GIANT", "drip", (24.0, 84, "drip", 0), 8, 24, 6, 8),
    ("THE CORE", "core", (93.5, 84, "core", 0), 9, 30, 7, 8),
    ("THE HARBOUR", "harbour", (291.5, 171, "harbour", 0), 9, 30, 7, 8),
    ("THE LIGHT AT THE HARBOUR", "harbour", (29.5, 96, "harbour", 0), 9, 30, 7, 8),
    ("UNDER THE MOUNTAIN", "under", 0, 9, 30, 7, 8),
    ("THE WHITE", "under", (116.0, 8, "under", 0), 9, 30, 7, 8),
    ("THE LAST CLIMB", "peak", 0, 9, 30, 7, 8),
    ("NEAR THE LAST HEARTH", "peak", 3, 9, 30, 7, 8),
)


def workshop(levels):
    """Behind the title, for whoever makes the game: see `workshop.decay`."""
    by = {a.slug: a for a in levels}
    assert len(STARTS) <= 24, "the third column is what the hare can do"
    out = [panel("back-panel", 2.7, 1.8), words("heading", "THE WORKSHOP", 0.09, 0, 0.78, EMBER_TEXT), words("workshop-note", "START FROM ANYWHERE. IT BEGINS A NEW SAVE.", 0.045, 0, 0.67, PALE)]
    for i, (name, slug, at, gifts, hearts, hearths, warmed) in enumerate(STARTS):
        area = rest = by[slug]
        if isinstance(at, tuple):
            x, y, rest_in, fire = at
            rest = by[rest_in]
        else:
            fire = at
            x, y = area.braziers[at]
        there = rest.braziers[fire]
        b = button(f"start-{i}", name, 0.76, 0.092, -0.82 + 0.8 * (i // 12), 0.53 - 0.107 * (i % 12), 0.042, first=i == 0)
        ground = lambda y: round(int(y) + 0.43, 2)  # noqa: E731
        b[0]["components"].update(script("workshop", "StartFrom", area=area.number, x=x, y=ground(y), rest_area=rest.number, rest_x=there[0], rest_y=ground(there[1]),
                                         gifts=gifts, hearts=hearts, hearths=hearths, warmed=warmed, woken=gifts > 0, whole=name == "THE WHITE", answered=name == "SOMETHING GOES BY"))
        out.append(b)
    for i, kind in enumerate(GIFTS):
        out.append(button(f"gift-{i}", kind.upper(), 0.36, 0.12, 0.61 + 0.4 * (i % 2), 0.5 - 0.145 * (i // 2), 0.045))
    out += [button("safe", "NOTHING HURTS: OFF", 0.76, 0.12, 0.81, -0.225, 0.05), button("back", "BACK", 0.76, 0.12, 0.81, -0.515, 0.06)]
    return page("Workshop", "Bench", *out, source="workshop", starts=len(STARTS))


def ending(levels):
    """It has lain down by the fire. It fills the sky, and it is asleep."""
    fire = thing("end-hearth", {**sprite("hearth.png#lit-0", 4, 4, 3), **clips("lit", lit=([f"lit-{k}" for k in range(4)], 0.1)), **light(WARM, 2.4, 11, 0, 2)}, 13.4, 3.92)
    return page("Every hearth", "Ending", words("heading", "EVERY HEARTH IS LIT", 0.13, 0, 0.86, EMBER_TEXT),
                [words(f"tale-{i}", line, 0.058, 0, 0.715 - i * 0.072, CREAM) for i, line in enumerate((
                    "IT NEVER HATED THE FIRES. IT WAS COLD.", "IT HAD COME ALL THAT WAY TO SIT BY ONE.", "NOW IT SLEEPS, WITH ITS BACK TO THE WIND,", "AND THE HARE SLEEPS IN THE LEE OF IT."))],
                words("tally", "", 0.05, 0, 0.4, PALE), words("tally-hurts", "", 0.05, 0, 0.34, PALE),
                button("title", "THE END", 0.6, 0.14, 0, -0.86, 0.07, first=True),
                at_rest(7.6, 1.9, 0.4, "Sleeps", size=0.4, layer=-8), fire, little_hare(10.7, asleep=True), lamp_at(1.2, True), lamp_at(18.8, True), hills=False,
                hearts_in_all=sum(len(a.hearts) for a in levels), keepsakes_in_all=len(KEEPSAKES))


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
    return {"title": title(), "map": map_page(levels), "settings": settings(), "pause": pause(), "ending": ending(levels), "workshop": workshop(levels)}


__all__ = ["LAST", "LOOK", "all_pages", "bindings"]
