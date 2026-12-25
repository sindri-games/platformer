#!/usr/bin/env python3
"""Builds everything in `assets/` that is made rather than written: every
picture, every scene, and what the solver reads.

    python3 tools/build.py            # write it all
    python3 tools/build.py --check    # fail if what is there is not what this makes
"""

import argparse
import concurrent.futures
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import art
import levels
import scenes
import story_art
import story_props
import story_scenes

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
BORDERS = {"panel": [6, 6, 6, 6], "ice": [6, 6, 6, 6], "thin-ice": [6, 0, 6, 0], "slab": [8, 0, 8, 0], "plate": [4, 4, 4, 4],
           **{f"ledge-{r}": [8, 0, 8, 0] for r in art.REGIONS}}


def sheet(name, names, image):
    height, width = image.shape[:2]
    rows = 2 if name == "hare" else len(names) // 16 if name == "map" else 1
    out = {"format_version": 1, "size": [width, height], "anchor": "center",
           "grid": {"columns": len(names) // rows, "rows": rows, "names": names}}
    if name in BORDERS:
        out["borders"] = {"": BORDERS[name]}
    return out


def story_area(level):
    """One area's ground and houses, and the sky over it."""
    return story_art.ground(level), story_art.rooms(level), {} if level.region == "house" else story_art.backdrop(level.region)


def story_pictures(all_levels):
    """The story's ground and houses, cut up small enough for any phone, and its skies."""
    out = {"mountain": story_art.colossus(), "eye": story_art.eye(), "vignette": story_art.vignette()}
    side = story_art.CHUNK * story_art.TILE
    areas = [level for level in all_levels if level.story]
    with concurrent.futures.ProcessPoolExecutor() as hands:
        drawn = list(hands.map(story_area, areas))
    for level, ((ground, bumps), rooms, sky) in zip(areas, drawn):
        whole = {f"ground-{level.number}": ground, f"rooms-{level.number}": rooms}
        for name, image in whole.items():
            if image is None:
                continue
            for c, r in story_scenes.chunks(level):
                cut = np.s_[r * side : (r + 1) * side, c * side : (c + 1) * side]
                if not image[cut][..., 3].any():
                    continue
                out[f"{name}-{c}-{r}"] = image[cut]
                if name.startswith("ground"):
                    out[f"{name}-{c}-{r}_n"] = bumps[cut]
        for layer, image in sky.items():
            if image is not None:
                out[f"{level.region}-{layer}"] = image
    return out, {}


def make():
    all_levels = levels.every()
    first = [level for level in all_levels if not level.story]
    pictures, sheets = art.everything(first, ASSETS / "fonts")
    for made in (story_pictures(all_levels), story_props.everything()):
        pictures.update(made[0])
        for name, (image, names) in made[1].items():
            pictures[name], sheets[name] = image, names
    pictures["hud-cinder"] = pictures["cinder"][:, :12]
    for name in BORDERS:
        sheets[name] = [name]
    words = {}
    for name, names in sheets.items():
        words[f"assets/textures/{name}.sheet"] = json.dumps(sheet(name, names, pictures[name]), indent=1) + "\n"
    for name, document in {**scenes.all_scenes(all_levels), **story_scenes.all_scenes(all_levels)}.items():
        words[f"assets/{name}.scene"] = json.dumps(document, indent=1) + "\n"
    for level in all_levels:
        words[f"tests/routes/{level.slug}.json"] = json.dumps(levels.for_the_solver(level)) + "\n"
    return {f"assets/textures/{name}.png": image for name, image in pictures.items()}, words


def same_picture(path, image):
    """The same but for a few pixels: arithmetic rounds a little differently from one machine to the next."""
    if not path.exists():
        return False
    there = np.asarray(Image.open(path).convert("RGBA"))
    return there.shape == image.shape and (there != image).any(axis=-1).mean() < 0.002


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    pictures, words = make()
    made = set(pictures) | set(words)
    there = {str(p.relative_to(ROOT)) for folder, kinds in ((ASSETS, ("*.scene", "textures/*")), (ROOT / "tests/routes", ("*.json",)))
             for kind in kinds for p in folder.glob(kind)}
    stale = sorted(there - made)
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
