"""Takes in what was drawn by hand, from `art/`, over what the scripts draw.

`art/README.md` is how to use it. A picture there always wins over the drawn
one of the same name. It is checked to fit where it is to go, and everywhere it
is seen is made to fit it: what stands keeps its feet where they were, and what
hangs keeps its top.
"""

import difflib
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

from pixels import TILE, blank, paste

ART = Path(__file__).resolve().parent.parent / "art"
MOST = 2048  # a phone's graphics take nothing over this for granted
SKY = {"sky": (640, 400), "far": (1280, 448), "mid": (1280, 448), "near": (1280, 448)}

# Laid one over the other, so that one does not fit without the rest.
TOGETHER = [
    ("village-mid", "village-mid-lit", "village-mid-smoke"), ("village-near", "village-near-lit", "village-near-smoke"),
    ("prop-boiler", "boiler-alight"), ("mill-house", "mill-alight"), ("mill-wheel", "wheel-ice"), ("kiln", "kiln-glow"),
]
# What other things are placed on by the pixel, or are put where they are by their size.
EXACT = {
    "hare": "the hare: everything about how it moves is timed to it", "cold-hare": "the hare, when it has gone out: pose for pose the same", "mountain": "its eyes open at 438,200 and 464,200", "mountain-body": "its neck is at 49,180 and its hips at 64,231, 293,231, 145,213 and 369,213", "mountain-head": "its neck is at 155,110, and its eyes open at 53,126 and 121,126", "mountain-thigh": "its hip is at 40,38 and its knee at 56,221", "mountain-shin": "its knee is at 66,24", "mountain-leg": "it stands on the lowest pixel of it", "looming": "its eyes open at 138,402 and 294,402",
    "resting": "its eyes open at 218,288 and 366,288", "eye": "", "eye-lids": "six frames, from shut to open, of the left one: the other is it turned round", "eye-ball": "behind the lids", "eye-iris": "it goes about behind the lids, and the hare is put in the middle of it", "eye-far": "the left one: the other is it turned round", "vignette": "", "cloud": "", "map": "one cell of each area to a frame",
    "prop-spyglass": "it falls, and lands", "prop-spyglass-down": "it falls, and lands", "lip": "cut out of the ground of The Watch", "white": "used for plain colour: not to be replaced",
}
NOTES = {
    "shade-": "greys only: a shader makes it light", "awake-miller": "greys only: a shader lights him by the dog", "memory-": "greys only: a shader makes it light", "speck-": "tinted by what lets it go",
    "prop-hearth-old": "the fire is put in its mouth", "prop-stove": "the fire is put in its mouth", "prop-oven": "the fire is put in its mouth",
    "old-ice": "what is in it is seen through it, so all but the edge lets some of that by", "line-wire": "stretched along its length", "line-cord": "stretched along its length; it is the piece that burns through",
    "icon-": "white: it is tinted", "halo": "white: it is tinted", "small": "each stands on the ground by itself",
}


class Misfit(Exception):
    """Something in `art/` that cannot be used as it is. Says all of it at once."""


@dataclass
class Picture:
    image: np.ndarray
    more: dict = field(default_factory=dict)


def load(folder):
    """Every PNG in a folder, by name, each with what the JSON beside it says."""
    out = {}
    for path in sorted(folder.glob("*.png")) if folder.exists() else []:
        beside = path.with_suffix(".json")
        out[path.stem] = Picture(np.array(Image.open(path).convert("RGBA")), json.loads(beside.read_text()) if beside.exists() else {})
    return out


def pictures():
    return load(ART / "pictures")


def rooms():
    """Whole rooms, a back and a front of each: see `cellars.py`."""
    return {name: np.array(picture.image) for name, picture in load(ART / "rooms").items()}


def awake(kinds):
    """The people as they are when they look back, which is only once: see `vigil.decay`."""
    there = load(ART / "awake")
    return {f"awake-{kind}": there[f"shade-{kind}"].image for kind in kinds}, {}


def kinds():
    """New kinds of scenery, as `props.SCENERY` has them: how each is drawn, and its layer."""
    return {name: ((lambda image=one.image: image.copy()), int(one.more.get("layer", -2))) for name, one in load(ART / "scenery").items()}


def pieces(name):
    """What a kind of ground is laid from, if there is any."""
    return load(ART / "ground" / name)


# --- Whether it fits ------------------------------------------------------


def how(name, uses, borders):
    """What a picture has to keep: its `size`, its `shape`, or only its `frames`."""
    if name in EXACT or name in borders or "nine" in uses or name.startswith(("ground-", "rooms-", "lip-", "lid-")):
        return "size"
    if far_off(name):
        return "size"
    return "frames" if "sprite" in uses and "ui" not in uses else "shape"


def seen_in(documents):
    """How every texture is used, and in which scenes."""
    uses, places = {}, {}
    for scene, document in documents.items():
        for entity in document["entities"]:
            parts = entity["components"]
            for part, use in (("sindri.sprite", "sprite"), ("sindri.ui.image", "ui"), ("sindri.particles", "flecks")):
                if texture := parts.get(part, {}).get("texture"):
                    name = named(texture)
                    uses.setdefault(name, set()).add("nine" if parts[part].get("draw") == "sliced" else use)
                    places.setdefault(name, set()).add(scene)
    return uses, places


def named(texture):
    return texture.split("/", 1)[1].split("#")[0].removesuffix(".png")


def far_off(name):
    """Whether it is a sky, or a strip under one, or lies over one."""
    return name.rsplit("-", 1)[-1] in SKY or name.startswith("village-")


def frames(image, grid):
    columns, rows = grid
    h, w = image.shape[0] // rows, image.shape[1] // columns
    return [image[r * h : (r + 1) * h, c * w : (c + 1) * w] for r in range(rows) for c in range(columns)]


def gap(image, top=False):
    """Empty rows under what is drawn, or over it."""
    rows = np.flatnonzero(image[..., 3].any(axis=1))
    return image.shape[0] if not len(rows) else int(rows[0]) if top else image.shape[0] - 1 - int(rows[-1])


def misfits(name, made, drawn, grid, keeps, stands):
    """Everything about one picture that would show."""
    (h, w), (dh, dw) = made.shape[:2], drawn.shape[:2]
    columns, rows = grid
    if keeps == "size" and (w, h) != (dw, dh):
        return [f"is {w}x{h}, and has to be {dw}x{dh}"]
    if keeps == "shape" and w * dh != h * dw:
        return [f"is {w}x{h}, and has to be the shape of {dw}x{dh}, as it is stretched to fit"]
    if w % columns or h % rows:
        return [f"is {w}x{h}, which does not come apart into {columns} by {rows} frames"]
    out = []
    if max(w, h) > MOST:
        out.append(f"is {w}x{h}, and nothing may be over {MOST} either way")
    if (drawn[..., 3] == 0).any() and not (made[..., 3] == 0).any():
        out.append("has nothing clear in it, so it would be seen as a box: save it with a transparent background")
    ours, theirs = frames(made, grid), frames(drawn, grid)
    empty = [i for i, (a, b) in enumerate(zip(ours, theirs)) if b[..., 3].any() and not a[..., 3].any()]
    if empty and not name.endswith(("-lit", "-smoke")):
        out.append(f"has nothing in frame {', '.join(str(i) for i in empty)}, counting from 0")
    elif stands and min(map(gap, ours)) > min(map(gap, theirs)) + 2:
        out.append(f"has {min(map(gap, ours))} empty rows under it, so it would float: what stands there stands on its bottom edge")
    if name.rsplit("-", 1)[-1] in ("far", "mid", "near"):
        out += meets(made)
    if name.startswith("ground-") and not name.endswith("_n") and ((made[..., 3] > 0) != (drawn[..., 3] > 0)).mean() > 0.03:
        out.append("does not show the ground that is there: draw over the one in assets/textures, or better, use art/ground")
    return out


def meets(image):
    """A strip goes round, so its ends have to meet."""
    apart = ((image[:, 0, 3] > 0) != (image[:, -1, 3] > 0)).mean()
    return [] if apart < 0.03 else ["does not meet itself: its left edge has to carry on from its right"]


# --- Taking it in ---------------------------------------------------------


def take(drawn, sheets, grids, documents, borders, partly=False):
    """Puts every hand-made picture over the drawn one, and refits the scenes. Says which they were.

    `partly` is for when not everything has been drawn: a name that is not known is then let be.
    """
    made, wrong = pictures(), []
    uses, _ = seen_in(documents)
    # The menu artwork has no procedural stand-in. Keep the slices and
    # the position of the hare in the valley tied to these dimensions.
    for name, (w, h) in {"title-valley": (864, 360), "menu-button": (36, 24), "panel": (56, 56)}.items():
        if name not in uses:
            continue
        if name not in made or made[name].image.shape[:2] != (h, w):
            wrong.append(f"art/pictures/{name}.png: expected a {w}x{h} picture")
        else:
            drawn[name] = made[name].image
    offsets = {}
    for document in documents.values():
        for entity in document["entities"]:
            if one := entity["components"].get("sindri.sprite"):
                offsets.setdefault(named(one["texture"]), []).append(one["offset"][1])
    taken = {}
    for name, one in made.items():
        where = f"art/pictures/{name}.png"
        base = name.removesuffix("_n")
        if base == "white":
            wrong.append(f"{where}: {EXACT['white']}")
        elif name != base and (base in made or base in drawn):
            under = made[base].image if base in made else drawn[base]
            if one.image.shape != under.shape:
                wrong.append(f"{where}: is a normal map, and has to be the size of {base}.png, {under.shape[1]}x{under.shape[0]}")
            taken[name] = one
        elif name in drawn:
            grid = grids.get(name, (1, 1))
            stands = any(o > 0 for o in offsets.get(name, ()))
            wrong += [f"{where}: {what}" for what in misfits(name, one.image, drawn[name], grid, how(name, uses.get(name, set()), borders), stands)]
            for key, at in one.more.items():
                size = one.image.shape[1] // grid[0], one.image.shape[0] // grid[1]
                if key not in ("light", "sparks"):
                    wrong.append(f"{where}: its .json may say `light` and `sparks`, and not `{key}`")
                elif len(at) != 2 or not (0 <= at[0] <= size[0] and 0 <= at[1] <= size[1]):
                    wrong.append(f"{where}: its `{key}` is not in the picture: {at}")
            taken[name] = one
        elif not partly:
            near = difflib.get_close_matches(name, drawn, 3)
            wrong.append(f"{where}: there is no picture of that name" + (f"; there is {', '.join(near)}" if near else "") + ". What is new goes in art/scenery")
    for path in sorted((ART / "pictures").glob("*.json")):
        if path.stem not in made:
            wrong.append(f"art/pictures/{path.name}: has no picture beside it")
    for together in TOGETHER:
        here = [name for name in together if name in made]
        if not here or partly and not all(name in drawn for name in together):
            continue
        for name in together:
            if name not in made:
                wrong.append(f"art/pictures/{here[0]}.png: {name}.png is laid over or under it, and has to come with it. If the drawn one still fits, copy it from assets/textures")
            elif made[name].image.shape != made[here[0]].image.shape:
                wrong.append(f"art/pictures/{name}.png: has to be the size of {here[0]}.png")
    if wrong:
        raise Misfit("\n".join(wrong))
    for document in documents.values():
        for entity in document["entities"]:
            refit(entity, taken, drawn, grids)
    for name, one in taken.items():
        drawn[name] = one.image
        if f"{name}_n" in drawn and f"{name}_n" not in taken:  # the bumps of what was there are not its own
            flat = blank(one.image.shape[1], one.image.shape[0])
            flat[:] = (128, 128, 255, 255)
            drawn[f"{name}_n"] = flat
    return set(taken)


def refit(entity, taken, drawn, grids):
    """Makes one entity's sprite, light and sparks fit the picture it now has."""
    parts = entity["components"]
    sprite = parts.get("sindri.sprite")
    if not sprite or named(sprite["texture"]) not in taken or sprite.get("draw") == "sliced":
        return
    name = named(sprite["texture"])
    if f"{name}_n" in taken:
        sprite["normal_map"] = f"textures/{name}_n.png"
    one, (columns, rows) = taken[name], grids.get(name, (1, 1))
    old, new = drawn[name].shape, one.image.shape
    (w, h), (ox, oy) = sprite["size"], sprite["offset"]
    r = lambda v: round(float(v), 5)  # noqa: E731
    if old != new:
        wide, tall = w * new[1] / old[1], h * new[0] / old[0]
        up = oy + (tall - h) / 2 * ((oy > 0) - (oy < 0))
        sprite["size"], sprite["offset"] = [r(wide), r(tall)], [ox, r(up)]
        still = oy - h / 2 * ((oy > 0) - (oy < 0))  # the edge that stays where it was
        for part in ("sindri.light2d", "sindri.particles"):
            if part in parts:
                x, y = parts[part].get("offset", [0, 0])
                parts[part]["offset"] = [r(x * wide / w), r(still + (y - still) * tall / h)]
        w, h, oy = wide, tall, up
    for key, part in (("light", "sindri.light2d"), ("sparks", "sindri.particles")):
        if key in one.more and part in parts:
            x, y = one.more[key]
            fw, fh = new[1] / columns, new[0] / rows
            parts[part]["offset"] = [r(ox + (x / fw - 0.5) * w), r(oy + (0.5 - y / fh) * h)]


def check_kinds(scenery):
    """New scenery, before anything is made of it."""
    wrong = []
    for name, one in load(ART / "scenery").items():
        where = f"art/scenery/{name}.png"
        if name in scenery:
            wrong.append(f"{where}: there is a {name} already. To replace it, call it art/pictures/prop-{name}.png")
        if not (one.image[..., 3] == 0).any():
            wrong.append(f"{where}: has nothing clear in it, so it would be seen as a box: save it with a transparent background")
        elif gap(one.image) > 2:
            wrong.append(f"{where}: has {gap(one.image)} empty rows under it, so it would float: what stands there stands on its bottom edge")
        if max(one.image.shape[:2]) > MOST:
            wrong.append(f"{where}: nothing may be over {MOST} either way")
        wrong += [f"{where}: its .json may say `layer`, and not `{key}`" for key in one.more if key != "layer"]
    if wrong:
        raise Misfit("\n".join(wrong))


def new_sky(name):
    """A sky nobody drew but by hand: all four of it have to be there."""
    made, out, wrong = pictures(), {}, []
    for layer, (w, h) in SKY.items():
        one = made.get(f"{name}-{layer}")
        where = f"art/pictures/{name}-{layer}.png"
        if one is None:
            wrong.append(f"{where}: is not there, and `sky: {name}` in levels/ needs it")
        elif one.image.shape[:2] != (h, w):
            wrong.append(f"{where}: is {one.image.shape[1]}x{one.image.shape[0]}, and has to be {w}x{h}")
        else:
            out[layer] = one.image
    if wrong:
        raise Misfit("\n".join(wrong))
    return out


# --- Ground ---------------------------------------------------------------

ONE = {"rock", "deep", "wall", "under", "end", "timber", "back"}  # and as many `top-…`, `indoor-…`, `detail-…` and `icicle-…` as are wanted


def check_ground(grounds):
    wrong = []
    folders = [f for f in sorted((ART / "ground").iterdir()) if f.is_dir()] if (ART / "ground").exists() else []
    for folder in folders:
        where = f"art/ground/{folder.name}"
        kit = load(folder)
        if folder.name not in grounds:
            wrong.append(f"{where}: no area has that ground. It is an area's `region`, or its `ground` if it says one")
        for name, one in kit.items():
            kind = name.removesuffix("_n").split("-")[0]
            if name.removesuffix("_n") not in ONE and kind not in ("top", "indoor", "detail", "icicle"):
                wrong.append(f"{where}/{name}.png: is not one of {', '.join(sorted(ONE))}, top-…, indoor-…, detail-… or icicle-…")
            if name.endswith("_n") and (name != "rock_n" or "rock" not in kit or kit["rock"].image.shape != one.image.shape):
                wrong.append(f"{where}/{name}.png: only rock.png has a normal map, and it is the same size")
            elif name in ("rock", "deep", "back") and (one.image[..., 3] < 255).any():
                wrong.append(f"{where}/{name}.png: can be seen through, and has to fill the ground")
            elif kind == "icicle" and one.image.shape[:2] != (TILE, TILE):
                wrong.append(f"{where}/{name}.png: is {one.image.shape[1]}x{one.image.shape[0]}, and has to be {TILE}x{TILE}: one, pointing up")
        for kind in ("top", "indoor"):
            tops = {name: one for name, one in kit.items() if name.split("-")[0] == kind}
            if len({(one.image.shape, one.more.get("surface", 0)) for one in tops.values()}) > 1:
                wrong.append(f"{where}: every {kind}-….png has to be one size, and have one `surface`, as they are laid side by side")
                continue
            ends = [gap(one.image[:, [c]]) for one in tops.values() for c in (0, -1)]
            if ends and max(ends) - min(ends) > 2:
                wrong.append(f"{where}: the {kind}-….png do not meet: they have to be as deep as each other at both ends, and are {min(ends)} to {max(ends)} from the bottom")
    if wrong:
        raise Misfit("\n".join(wrong))


def over(image, piece, rows, columns, where):
    """Lays pixels of a piece, by row and column of it, wherever `where` says."""
    ys, xs = np.nonzero(where)
    r, c = rows[ys, xs], columns[ys, xs]
    inside = (r >= 0) & (r < piece.shape[0]) & (c >= 0) & (c < piece.shape[1])
    ys, xs, got = ys[inside], xs[inside], piece[r[inside], c[inside]]
    seen = got[:, 3] > 0
    image[ys[seen], xs[seen], :3] = got[seen, :3]
    image[ys[seen], xs[seen], 3] = np.maximum(image[ys[seen], xs[seen], 3], got[seen, 3])


def runs(solid, axis, back):
    """How many solid pixels each is in from the open one way along: 0 at the edge, and very far in what is open."""
    lined = np.moveaxis(solid, axis, 0)
    lined = lined[::-1] if back else lined
    out = np.full(lined.shape, 9999, dtype=np.int32)
    last = np.full(lined.shape[1], 9999, dtype=np.int32)  # the edge of an area is not an edge of the ground
    for i, here in enumerate(lined):
        last = np.where(here, np.minimum(last + 1, 9999), -1)
        out[i] = np.where(here, last, 9999)
    return np.moveaxis(out[::-1] if back else out, 0, axis)


def hung(wall):
    """An underside, from the face of a wall: turned, so that its edge is below, and out of the light."""
    under = np.rot90(wall, -1).copy()
    under[..., :3] = (under[..., :3] * 0.72).astype(np.uint8)
    return under


def corners(image, tiles):
    """It is darker in the corner where a top runs in under a wall, and nothing grows there."""
    rows, columns = tiles.shape
    for r in range(1, rows):
        for c in range(columns):
            if not tiles[r, c] or tiles[r - 1, c]:
                continue
            for wall, back in ((c + 1, True), (c - 1, False)):
                if not (0 <= wall < columns and tiles[r - 1, wall]):
                    continue
                for i, keep in enumerate((0.45, 0.55, 0.68, 0.8, 0.9)):
                    x = (c + 1) * TILE - 1 - i if back else c * TILE + i
                    image[r * TILE : r * TILE + 12 - i, x, :3] = (image[r * TILE : r * TILE + 12 - i, x, :3] * keep).astype(np.uint8)


def lay(image, normal, kit, seed, earth, timber, tiles, depth, below, thick, cap, indoors, dither, glass=False):
    """Lays an area's ground from pieces, over what was drawn of it. What there is no piece for stays drawn.

    With `glass`, its timber is the ice of a lake: a picture from the surface down, with nothing lying on it.
    """
    H, W = earth.shape
    ys, xs = np.mgrid[0:H, 0:W]
    rng = np.random.default_rng(seed + 300)
    solid = earth | timber
    tile = lambda piece, where: over(image, piece, ys % piece.shape[0], xs % piece.shape[1], where)  # noqa: E731
    if "rock" in kit:
        rock = kit["rock"].image
        tile(rock, earth)
        normal[earth] = 0
        if "rock_n" in kit:
            bumps = (kit["rock_n"].image[..., :3].astype(float) - 128) / 127
            normal[earth] = bumps[ys[earth] % rock.shape[0], xs[earth] % rock.shape[1]] * np.clip(1.2 - depth[earth] / 26, 0, 1)[:, None]
    details = [one for name, one in kit.items() if name.startswith("detail")]
    if details:
        for y in range(0, H - 1, TILE * 6):
            for x in range(0, W - 1, TILE * 10):
                one = details[int(rng.integers(len(details)))]
                at, up, luck = x + int(rng.integers(TILE * 10)), y + int(rng.integers(TILE * 6)), rng.random()
                h, w = one.image.shape[:2]
                spot = np.s_[up : up + h, at : at + w]
                if luck < one.more.get("often", 0.5) and up + h <= H and at + w <= W and earth[spot].all() and 8 < depth[spot].min() and depth[spot].min() < 24:
                    paste(image, one.image, at, up)
    if "rock" in kit or "deep" in kit:
        gone = earth & (np.clip((depth - 12) / 22, 0, 1) > dither + 0.5)
        if "deep" in kit:
            tile(kit["deep"].image, gone)
        else:  # the darkest of the rock, and darker
            shades = kit["rock"].image[..., :3].reshape(-1, 3)
            image[gone, :3] = (shades[np.argsort(shades.sum(axis=1), kind="stable")[len(shades) // 50]] * 0.6).astype(np.uint8)
        normal[gone] = 0
    if "timber" in kit:
        image[timber, 3] = 0
        pane = kit["timber"].image
        over(image, pane, (below if glass else ys) % pane.shape[0], xs % pane.shape[1], timber)
        normal[timber] = 0
    if "wall" in kit:
        wall = kit["wall"].image
        for back, face in ((True, wall), (False, wall[:, ::-1])):
            into = runs(solid, 1, back)
            over(image, face, ys % wall.shape[0], wall.shape[1] - 1 - into if back else into, earth & (into < wall.shape[1]))
    if "under" in kit or "wall" in kit:
        under = kit["under"].image if "under" in kit else hung(kit["wall"].image)
        over(image, under, under.shape[0] - 1 - runs(solid, 0, True), xs % under.shape[1], earth)
    for kind, where in (("top", ~indoors), ("indoor", indoors)):
        tops = [one for name, one in kit.items() if name.split("-")[0] == kind]
        thin = kind == "indoor" and not tops
        tops = tops or [one for name, one in kit.items() if name.split("-")[0] == "top"]
        if not tops:
            continue
        surface = int(tops[0].more.get("surface", 0))
        h, w = tops[0].image.shape[:2]
        luck = rng.integers(len(tops), size=997)
        row = np.where(solid, ys - below, 0)
        which = luck[(xs // w * 31 + row // TILE * 17) % 997]
        deep = np.where(timber, cap * 0.45, thick) if thin else np.where(timber & (kind == "top"), cap, h - surface)
        past = earth & timber[np.where(solid, ys - below, 0) % H, xs]  # the floor of a house ends with the house
        for i, one in enumerate(tops):
            here = where & (earth if glass else solid) & (below < deep) & (which == i) & ~past
            over(image, one.image, surface + below, xs % w, here)
            normal[here & (below < h - surface)] = (0, 0.35, 0)
            if surface and not thin:  # and what sticks up out of it
                lifted = np.zeros((H, W), dtype=np.int32)
                run = np.full(W, 9999)
                for y in range(H - 2, -1, -1):
                    run = np.where(solid[y], 9999, np.where((earth if glass else solid)[y + 1] & where[y + 1], 1, np.minimum(run + 1, 9999)))
                    lifted[y] = run
                over(image, one.image, surface - lifted, xs % w, ~solid & (lifted <= surface) & (luck[(xs // w * 31 + (ys + lifted) // TILE * 17) % 997] == i))
    corners(image, tiles)
    if "end" in kit:
        one = kit["end"]
        surface, out = int(one.more.get("surface", 0)), int(one.more.get("over", 8))
        h, w = one.image.shape[:2]
        rows, columns = tiles.shape
        for r in range(1, rows):
            for c in range(columns):
                if not earth[r * TILE + TILE // 2, c * TILE + TILE // 2] or tiles[r - 1, c] or indoors[r * TILE + 8, c * TILE + 8]:
                    continue
                if c + 1 < columns and not tiles[r, c + 1]:
                    paste(image, one.image, (c + 1) * TILE + out - w, r * TILE - surface)
                if c and not tiles[r, c - 1]:
                    paste(image, one.image[:, ::-1], c * TILE - out, r * TILE - surface)


def icicles(image, kit, rows):
    """What must never be stood on, each turned to grow from what it is on. False if there are none by hand."""
    ours = [one.image for name, one in kit.items() if name.split("-")[0] == "icicle"]
    for r, row in enumerate(rows) if ours else ():
        for c, ch in enumerate(row):
            if ch in "^<v>":  # as far round as that is from up
                paste(image, np.rot90(ours[(c * 7 + r * 13) % len(ours)], "^<v>".index(ch)), c * TILE, r * TILE)
    return bool(ours)


# --- The list -------------------------------------------------------------


def listing(pictures_, grids, sheets, documents, borders, taken, levels):
    """Every picture there is, for whoever is to draw another."""
    uses, places = seen_in(documents)
    names = {level.slug: level.name for level in levels}
    new = set(kinds())

    def where(name):
        at = places.get(name, set())
        areas = [names[level.slug] for level in levels if level.slug in at]
        pages = sorted(at - set(names))
        if len(areas) == len(levels):
            return "every area"
        return ", ".join(areas[:4] + [f"{len(areas) - 4} more"] * (len(areas) > 4) + [f"the {p} page" for p in pages[:3]])

    def note(name):
        out = [EXACT[name]] if EXACT.get(name) else []
        out += [text for start, text in NOTES.items() if name == start or start.endswith("-") and name.startswith(start)]
        out += [f"comes with {', '.join(n for n in group if n != name)}" for group in TOGETHER if name in group]
        return "; ".join(out)

    skies = [n for n in pictures_ if far_off(n)]
    made = [n for n in pictures_ if n.startswith(("ground-", "rooms-", "lip-", "lid-")) or n.endswith("_n")]
    rest = [n for n in pictures_ if n not in skies and n not in made and n != "white"]
    groups = [("The sky and what is far off", skies), ("What moves, and what does something", [n for n in rest if n in sheets and n not in borders]),
              ("What stands about", [n for n in rest if n.startswith("prop-")]), ("On the screen", [n for n in rest if uses.get(n) and uses[n] <= {"ui"}])]
    groups.append(("Everything else", [n for n in rest if not any(n in g for _, g in groups)]))
    lines = ["# Every picture in the game", "", "Written by `python3 tools/build.py`: do not change it here. `art/README.md` is how to replace one.", "",
             "**Keeps** is what one drawn by hand has to have the same of: its *size*, its *shape* (the same proportions), or only its *frames*, and then it can be as large as it likes.", ""]
    for title, group in groups:
        lines += [f"## {title}", "", "| Picture | One frame | Frames | Keeps | Seen in | |", "|---|---|---|---|---|---|"]
        for name in sorted(group):
            columns, rows = grids.get(name, (1, 1))
            h, w = pictures_[name].shape[:2]
            by = "**by hand** " if name in taken or name.removeprefix("prop-") in new else ""
            say = f"{columns} × {rows}: {short(sheets[name])}" if name in sheets and name not in borders else "1"
            lines.append(f"| {name} | {w // columns}×{h // rows} | {say} | {how(name, uses.get(name, set()), borders)} | {where(name)} | {by}{note(name)} |")
        lines.append("")
    lines += ["## The ground", "", "Laid by `tools/land.py` for each area, from the pieces in `art/ground` if it has any.", "", "| Area | Ground | From pieces | Size in tiles |", "|---|---|---|---|"]
    for level in levels:
        kit = sorted(pieces(level.ground))
        lines.append(f"| {level.name} | {level.ground} | {', '.join(kit) or 'none: all drawn'} | {level.width}×{level.height} |")
    return "\n".join(lines) + "\n"


def short(names):
    """`run-0 to run-7` for a run of them."""
    out = []
    for name in names:
        head, _, tail = name.rpartition("-")
        if out and tail.isdigit() and out[-1][0] == head and out[-1][2] + 1 == int(tail):
            out[-1][2] += 1
        else:
            out.append([head, int(tail), int(tail)] if head and tail.isdigit() else [name, None, None])
    if len(out) > 24:
        return f"{len(names)} of them, named in assets/textures"
    return ", ".join(name if a is None else f"{name}-{a}" if a == b else f"{name}-{a} to {b}" for name, a, b in out)
