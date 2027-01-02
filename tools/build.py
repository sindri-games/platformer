#!/usr/bin/env python3
"""Builds everything in `assets/` that is made rather than written: every
picture, every scene, and what the solver reads.

    python3 tools/build.py            # write it all
    python3 tools/build.py --check    # fail if what is there is not what this makes
    python3 tools/build.py --area road     # only one area's ground and sky: quicker, to look at while drawing

What is in `art/` was drawn by hand, and goes over what is drawn here: see art/README.md.
"""

import argparse
import concurrent.futures
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import alive
import areas
import art
import buried
import cellars
import dark
import clapper
import colossus
import digger
import dog
import giant
import endings
import eyes
import flume
import forgotten
import gorge
import harbour
import husk
import hand
import land
import levels
import pages
import props
import school
import snowman
import under
import wearer

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
BORDERS = {"panel": [26, 26, 26, 26], "menu-button": [16, 10, 16, 10], "ice": [6, 6, 6, 6], "old-ice": [6, 6, 6, 6], "thin-ice": [6, 0, 6, 0], "slab": [8, 0, 8, 0], "plate": [4, 4, 4, 4], "gate-hatch": [6, 6, 6, 6], "gate-door": [3, 11, 3, 11],
           **{f"ledge-{r}": [8, 0, 8, 0] for r in art.LEDGES}}


def grid(name, names):
    """How many frames across, and down."""
    rows = dark.DOWN[name] if name in dark.DOWN else 3 if name in ("hare", "dog", "snowman", "palm") else 4 if name == "wearer" else 6 if name in ("quilt", "stoker", "school-coat", "school-reach") else len(names) // 16 if name == "map" else len(names) // 8 if name == "workshop" else 1
    return len(names) // rows, rows


def sheet(name, names, image):
    height, width = image.shape[:2]
    columns, rows = grid(name, names)
    out = {"format_version": 1, "size": [width, height], "anchor": "center",
           "grid": {"columns": columns, "rows": rows, "names": names}}
    if name in BORDERS:
        out["borders"] = {"": BORDERS[name]}
    return out


def one_area(level):
    """An area's ground and houses, and the sky over it."""
    return land.ground(level), land.rooms(level), {} if level.region == "house" else land.backdrop(level.sky) if level.sky in land.SKIES else hand.new_sky(level.sky)


def area_pictures(hands, all_levels, only=None):
    """Every area's ground and houses, cut up small enough for any phone, and the skies."""
    out = {"mountain": land.colossus(), "eye": land.eye(), "vignette": land.vignette(), "frost-edge": land.frost_edge(), "looming": land.looming(), "cloud": land.cloud()}
    out.update({"heave": land.heave(level) for level in all_levels if any(s.get("heaves") for s in level.slabs)})
    side = land.CHUNK * land.TILE
    all_levels = [level for level in all_levels if only in (None, level.slug)]
    lips = [hands.submit(land.lip, level) for level in all_levels if level.lip] + [hands.submit(land.lids, level) for level in all_levels if land.shallow(level)]
    drawn = list(hands.map(one_area, all_levels))
    for made in lips:
        out.update(made.result())
    for level, ((ground, bumps), rooms, sky) in zip(all_levels, drawn):
        if level.flume:
            out.update(flume.goes(ground, level))
        whole = {f"ground-{level.number}": ground, f"rooms-{level.number}": rooms}
        for name, image in whole.items():
            if image is None:
                continue
            for c, r in areas.chunks(level):
                cut = np.s_[r * side : (r + 1) * side, c * side : (c + 1) * side]
                if not image[cut][..., 3].any():
                    continue
                out[f"{name}-{c}-{r}"] = image[cut]
                if name.startswith("ground"):
                    out[f"{name}-{c}-{r}_n"] = bumps[cut]
        for layer, image in sky.items():
            if image is not None:
                out[f"{level.sky}-{layer}"] = image
    return out, {}


def make(only=None):
    all_levels = levels.every()
    hand.check_ground({level.ground for level in all_levels})
    with concurrent.futures.ProcessPoolExecutor() as hands:
        everything = hands.submit(art.everything, all_levels, ASSETS / "fonts")
        of_areas = area_pictures(hands, all_levels, only)
        pictures, sheets = everything.result()
    for made in (of_areas, alive.pictures(), eyes.pictures(), forgotten.pictures(), snowman.pictures(), wearer.pictures(), digger.pictures(), colossus.pictures(), under.pictures(all_levels), pages.workshop_pictures(), cellars.pictures(all_levels), giant.pictures(), gorge.pictures(all_levels), husk.pictures(), flume.pictures(), harbour.pictures(all_levels), buried.pictures(all_levels), school.pictures(), clapper.pictures(), endings.pictures(), hand.awake(areas.AWAKE), props.everything({s["kind"] for level in all_levels if level.region in areas.BARE for s in level.scenery})):
        pictures.update(made[0])
        for name, (image, names) in made[1].items():
            pictures[name], sheets[name] = image, names
    for name, image in husk.miller({**pictures, "forgotten": hand.pictures()["forgotten"].image}).items():
        pictures[name], sheets[name] = image, husk.names(name)
    for name in BORDERS:
        sheets[name] = [name]
    documents = {**pages.all_pages(all_levels), **{level.slug: areas.area_scene(level, all_levels) for level in all_levels}}
    grids = {name: grid(name, names) for name, names in sheets.items()}
    pictures["hud-cinder"] = pictures["cinder"][:, :12]
    taken = hand.take(pictures, sheets, grids, documents, BORDERS, partly=only is not None)
    if "cinder" in taken and "hud-cinder" not in taken:
        pictures["hud-cinder"] = pictures["cinder"][:, : pictures["cinder"].shape[1] // grids["cinder"][0]]
    pictures[husk.WARM] = husk.warmed(pictures["dog-torn"], pictures["dog"])
    if wide := [f"{name} is {w}x{h}, and nothing may be over {hand.MOST} either way" for name, (h, w) in ((n, i.shape[:2]) for n, i in pictures.items()) if max(h, w) > hand.MOST]:
        sys.exit("\n".join(wide))
    words = {}
    if only is None:
        words["art/LIST.md"] = hand.listing(pictures, grids, sheets, documents, BORDERS, taken, all_levels)
    for name, names in sheets.items():
        words[f"assets/textures/{name}.sheet"] = json.dumps(sheet(name, names, pictures[name]), indent=1) + "\n"
    for name, document in documents.items():
        words[f"assets/{name}.scene"] = json.dumps(document, indent=1) + "\n"
    for level in all_levels:
        words[f"tests/routes/{level.slug}.json"] = json.dumps(levels.for_the_solver(level)) + "\n"
    paths = {f"assets/textures/{name}.png": image for name, image in pictures.items()}
    # What it is on a desktop, for `[desktop]` in sindri.toml.
    paths["icon.png"] = art.desktop_icon(pictures["hare"][:32, :32])
    paths["site/home/icon.png"] = paths["icon.png"]
    # What the browser's loading screen shows, `loading/screen.html`: asleep in a
    # cold hearth, as the game begins.
    for name, of in (("hearth", "prop-hearth-old-bare"), ("fire", "house-fire"), ("hare", "hare"), ("cold-hare", "cold-hare")):
        paths[f"loading/{name}.png"] = pictures[of][:32] if of == "hare" else pictures[of]
        paths[f"site/home/art/{name}.png"] = paths[f"loading/{name}.png"]
    # And the page about it, `site/home/`: the lamp road, and who stood there.
    for name in ("logo", "lamp", *(f"snowfield-{layer}" for layer in ("sky", "far", "mid", "near")), *(f"shade-{who}" for who in ("lamplighter", "walk-hand", "child-wave", "couple", "watcher"))):
        if name in pictures:  # not all of them are, with only one area
            paths[f"site/home/art/{name}.png"] = pictures[name]
    return paths, words


def same_picture(path, image):
    """The same but for a few pixels: arithmetic rounds a little differently from one machine to the next."""
    if not path.exists():
        return False
    there = np.asarray(Image.open(path).convert("RGBA"))
    return there.shape == image.shape and (there != image).any(axis=-1).mean() < 0.002


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--area", choices=levels.AREAS, help="only this one's ground and sky; run it whole before committing")
    asked = parser.parse_args()
    check = asked.check
    try:
        pictures, words = make(asked.area)
    except hand.Misfit as wrong:
        sys.exit(f"What is in art/ does not fit:\n{wrong}")
    made = set(pictures) | set(words)
    there = {str(p.relative_to(ROOT)) for folder, kinds in ((ASSETS, ("*.scene", "textures/*")), (ROOT / "tests/routes", ("*.json",)))
             for kind in kinds for p in folder.glob(kind)}
    stale = sorted(there - made) if asked.area is None else []
    if check:
        wrong = [name for name, image in pictures.items() if not same_picture(ROOT / name, image)]
        wrong += [name for name, text in words.items() if not (ROOT / name).exists() or (ROOT / name).read_text() != text]
        for name in wrong + stale:
            print(f"{name} is not what tools/build.py makes")
        sys.exit(1 if wrong or stale else 0)
    for name, image in pictures.items():
        if not same_picture(ROOT / name, image) or not (np.asarray(Image.open(ROOT / name).convert("RGBA")) == image).all():
            art.save(image, ROOT / name)
    for name, text in words.items():
        (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / name).write_text(text)
    for name in stale:
        (ROOT / name).unlink()
    print(f"{len(pictures)} pictures, {len(words)} files of words")


if __name__ == "__main__":
    main()
