"""Draws what the areas are made of: their ground, their houses, the sky over
them, and the mountain.

Everything is drawn in its own daylight colours. The dark is the light's to
make: an area's ambient light is low and blue, and only fire is warm.
"""

import math
from dataclasses import replace
from functools import cache

import numpy as np
from PIL import Image, ImageDraw

import doors
import hand
from art import BAYER, EMBER, ICE, aurora, cavern, machines, pine, spikes, stars
from pixels import TILE, blank, depth_in, ellipse, outline, paste, put, ramp, rgb, smooth_noise, stones

CHUNK = 64  # tiles to a picture: a phone's graphics take nothing over 2048 pixels for granted

SNOW = ramp("4d5f97", "7389c0", "9db4de", "cbdcf4", "f1f7ff")
WOOD = ramp("241a24", "3a2a30", "553d3b", "735447", "926d55", "b48c68")
PLATE = ramp("15131f", "231f30", "363043", "4e4553", "6f605f", "9a8272")  # what the works are floored with
LINE = rgb("15132a")

LOOKS = {
    "house": dict(rock=ramp("0f1330", "1a2147", "26315f", "35447a", "485a93", "6074ae"), stone=13, seed=41),
    "snowfield": dict(rock=ramp("0f1330", "1a2147", "26315f", "35447a", "485a93", "6074ae"), stone=15, seed=42),
    "bellwood": dict(rock=ramp("0c1926", "14283b", "1e3a4e", "2c5165", "3d6b7c", "578690"), stone=12, seed=43),
    "village": dict(rock=ramp("14112f", "1f1c43", "2e2b5c", "403f77", "565694", "7171b2"), stone=14, seed=44),
    "gorge": dict(rock=ramp("0c0f26", "141a3a", "1e2850", "2d3b6a", "415486", "5a71a4"), stone=17, seed=53, deep=0.6),
    "watch": dict(rock=ramp("131133", "1f1d4a", "302e66", "444484", "5c5ca2", "7a7bc0"), stone=16, seed=45),
    "frostwood": dict(rock=ramp("0d1530", "162245", "21335c", "314a76", "456490", "5f82ab"), stone=13, seed=46),
    "caves": dict(rock=ramp("081626", "0e2338", "15354b", "214f64", "326f80", "50949c"), stone=15, seed=47, lies=ramp("214f64", "3a7f8c", "6fb3b6", "a9dcd6", "e2f8f0"), deep=0.5),
    "works": dict(rock=ramp("17101f", "24182b", "362436", "4d3441", "694a4b", "8b665a"), stone=12, seed=48, lies=ramp("4d3441", "6d4e4e", "94705f", "bd9a80", "e0c6a8"), deep=0.34),
    "peak": dict(rock=ramp("130f2c", "1e1842", "2e2660", "433a80", "5f55a2", "857ac4"), stone=17, seed=49),
    "meadow": dict(rock=ramp("0d1418", "161f22", "232d2c", "343d36", "4a5142", "646650"), stone=16, seed=51, lies=ramp("16281f", "243d2a", "3a5631", "5a6f38", "87904a")),
    "buried": dict(rock=ramp("0b1c1c", "12302a", "1b4438", "275c48", "38785a", "549a6c"), stone=16, seed=54, lies=ramp("1f4a30", "2f6b3a", "4c9145", "7fbf55", "c2ea83"), deep=0.75, runs=ramp("16231f", "273a2c", "44573a", "6b7a4a", "9aa365", "d3d69a")),
    "lake": dict(rock=ramp("07142a", "0d2140", "14335a", "1f4b76", "2f6a92", "4b8fb0"), stone=17, seed=52, glass=True, deep=0.7),
    "core": dict(rock=ramp("120a12", "1f1118", "33191d", "4e2620", "6e3826", "93512e"), stone=18, seed=55, lies=ramp("33191d", "54281f", "7d3d25", "b0602e", "e79a4a"), deep=0.3),
    "white": dict(rock=ramp("2c3753", "3a4664", "4a5777", "5d6b8c", "7381a2", "8d9ab8"), stone=22, seed=62, lies=ramp("8b9ab8", "a9b6cf", "c8d3e6", "e6edf8", "ffffff"), deep=0.5),
    "harbour": dict(rock=ramp("141a2c", "20293f", "303c56", "465470", "62728c", "8b9bb0"), stone=20, seed=61, lies=ramp("5d6f96", "8aa0c4", "b8cce4", "dfeaf6", "ffffff"), deep=0.4),
    "undercroft": dict(rock=ramp("0f0e1e", "1a182f", "282442", "3a3459", "514870", "6d6289"), stone=13, seed=50, lies=ramp("2c2647", "3d3560", "544a78", "6f6394", "9186b4"), deep=0.3),
}


# --- The ground -----------------------------------------------------------


def ground(level):
    """A whole area's ground, and its normal map: deep snow over stone, and old timber."""
    look = LOOKS[level.region]
    kit = hand.pieces(level.ground)
    rng = np.random.default_rng(look["seed"])
    W, H = level.width * TILE, level.height * TILE
    big = lambda a: np.repeat(np.repeat(a, TILE, 0), TILE, 1)  # noqa: E731
    earth_t = np.array([[ch in "#|" for ch in row] for row in level.rows])
    timber_t = np.array([[ch == "%" for ch in row] for row in level.rows])
    earth, timber = big(earth_t), big(timber_t)
    loose = big(np.array([[ch == ":" for ch in row] for row in level.rows]))
    any_solid = earth | timber | loose
    soften(earth, earth_t | timber_t)
    ys, xs = np.mgrid[0:H, 0:W]
    dither = BAYER[ys % 4, xs % 4] - 0.5

    # Over a way up and out the rock goes on; anywhere else it ends at the sky.
    goes_on = np.zeros(W, dtype=bool)
    for e in level.exits:
        if e["side"] == "top":
            goes_on[max(0, int(e["low"]) - 24) * TILE : (int(e["high"]) + 24) * TILE] = True
    goes_on |= np.array([ch in "#%|" for ch in level.rows[0]]).repeat(TILE)
    padded = np.pad(any_solid, 40, mode="edge")
    padded[:40] &= np.pad(goes_on, 40, mode="edge")
    depth = depth_in(padded, 34)[40:-40, 40:-40]
    which, edge, lean = stones(rng, W, H, look["stone"], 0.85)
    tone = rng.random(which.max() + 1)[which]
    bevel = np.clip(-(lean[..., 0] + lean[..., 1] * 1.6), -1, 1)
    shade = 3.0 - depth * 0.12 + (tone - 0.5) * 1.0 + bevel * 0.7 - np.where(edge < 0.12, 0.9, 0)
    image = blank(W, H)
    image[..., :3] = look["rock"][np.clip(np.floor(shade + dither * 0.5), 0, 5).astype(int)]
    # Deep down there is nothing to see, which is also quick to load.
    deep_down = earth & (depth >= 24 + (which % 5))
    image[deep_down, :3] = look["rock"][0]
    image[..., 3] = np.where(earth, 255, 0)

    # Snow lies on everything open to the sky, thick, and blue where it is deep.
    below = np.full((H, W), 999, dtype=np.int32)  # pixels under the nearest open top
    run = np.full(W, 999, dtype=np.int32)
    for y in range(H):
        open_above = ~any_solid[y - 1] if y else ~goes_on
        run = np.where(any_solid[y], np.where(open_above, 0, np.minimum(run + 1, 999)), 999)
        below[y] = run
    indoors = np.zeros((H, W), dtype=bool)
    for x, y, w, h in level.rooms + [r for r in level.hollows if in_a_bole(level, *r[:2])]:
        indoors[(level.height - y - h) * TILE : (level.height - y) * TILE + 2, x * TILE : (x + w) * TILE] = True
    lies = look.get("lies", SNOW)
    thick = 11 + smooth_noise(rng, W, 26) * 13 + smooth_noise(rng, W, 7) * 5
    thick = np.broadcast_to(thick * look.get("deep", 1), (H, W)).copy()
    top_indoors = np.zeros((H, W), dtype=bool)
    for y in range(H):  # whether the top this pixel hangs from is under a roof
        top_indoors[y] = np.where(below[y] == 0, indoors[y] | (indoors[y - 1] if y else False), top_indoors[y - 1] if y else False)
    if level.region == "undercroft":  # it does not snow on what is under a village
        top_indoors = np.ones_like(top_indoors)
    thick = np.where(top_indoors, thick * 0.45, thick)
    snowy = earth & (below < thick)
    at = 4.6 - below / np.maximum(thick, 1) * 4.2 + dither * 1.2
    image[snowy, :3] = lies[np.clip(np.floor(at), 0, 4).astype(int)][snowy]
    # Where something stood, the snow is ice, and what was under it is cracked.
    stood = np.zeros((H, W), dtype=bool)
    for x0, x1, y in level.prints:
        there = np.zeros((H, W), dtype=bool)
        there[(level.height - y) * TILE : (level.height - y) * TILE + 20, x0 * TILE : x1 * TILE] = True
        there &= earth & (below < 11 + smooth_noise(rng, W, 19) * 7)
        crack = np.abs(np.sin((xs - (x0 + x1) / 2 * TILE) * 0.075 + np.sin(ys * 0.5 + xs * 0.11) * 0.9)) < 0.09
        pressed = ramp("2c5288", "4478ad", "6ea6cf", "a5d2ea", "dff4fd")
        image[there, :3] = pressed[np.clip(np.floor(4.3 - below / 14 * 3.6 + dither * 1.1 - crack * 1.4), 0, 4).astype(int)][there]
        snowy |= there
        stood |= there
    # A last glint along the edge.
    glint = earth & (below == 1) & (np.broadcast_to(smooth_noise(rng, W, 9), (H, W)) > 0.45)
    image[glint, :3] = (255, 255, 255) if lies is SNOW else tuple(int(v) for v in lies[4])

    # Timber: boards, longer than they are high, nailed at the ends.
    board = ys // 8
    off = (board * 37) % 64
    along = (xs + off) % 64
    plank = board * 997 + (xs + off) // 64
    tones = rng.random(int(plank.max()) + 1)
    grain = np.sin(xs * 0.19 + tones[plank] * 40 + np.sin(ys * 1.7) * 1.4) * 0.35
    wood = 2.4 + (tones[plank] - 0.5) * 1.3 + grain * 0.8 + np.where(ys % 8 == 0, 0.9, 0) - np.where((ys % 8 == 7) | (along == 63), 1.7, 0)
    wood -= np.clip(depth - 12, 0, 20) * 0.09
    image[timber, :3] = (PLATE if level.region == "works" else WOOD)[np.clip(np.floor(wood + dither * 0.6), 0, 5).astype(int)][timber]
    nails = timber & ((along == 2) | (along == 60)) & (ys % 8 == 3)
    image[nails, :3] = rgb("1a1420")
    image[timber, 3] = 255
    cap = 5 + smooth_noise(rng, W, 11) * 7
    capped = timber & (below < np.broadcast_to(cap, (H, W))) & ~top_indoors
    image[capped, :3] = SNOW[np.clip(np.floor(4.6 - below / 9 * 3 + dither), 0, 4).astype(int)][capped]
    dusted = timber & (below == 0) & top_indoors & (np.broadcast_to(smooth_noise(rng, W, 13), (H, W)) > 0.55)
    image[dusted, :3] = SNOW[2]
    if look.get("glass"):  # not timber here, but old ice, to be seen through
        crack = np.abs(np.sin(xs * 0.021 + np.sin(ys * 0.13) * 1.3 + np.sin(xs * 0.0071) * 4)) < 0.035
        pane = 1.2 + np.sin((xs + ys * 2) * 0.05) * 0.8 + dither + np.where(ys % TILE < 2, 0.6, 0)
        ice = ramp("3f7fae", "5ea2cb", "8fcbe4", "c8eef8")
        image[timber, :3] = ice[np.clip(np.floor(pane), 0, 2).astype(int)][timber]
        image[timber & crack, :3] = ice[3]
        image[timber, 3] = np.where(crack | (below < 3), 230, 128)[timber]
        image[timber & (below < 3), :3] = SNOW[4]
    if not any(name.startswith("top") for name in kit):
        overhang(image, any_solid, top_indoors, thick, rng, lies)

    normal = np.zeros((H, W, 3))
    fade = np.clip(1.2 - depth / 26, 0.0, 1.0)
    normal[..., 0] = np.where(timber, np.where(along == 0, -0.4, 0), np.clip(lean[..., 0] * 0.8, -0.55, 0.55) * fade)
    normal[..., 1] = np.where(timber, np.where(ys % 8 == 0, 0.5, np.where(ys % 8 == 6, -0.4, 0)), np.clip(-lean[..., 1] * 0.8, -0.55, 0.55) * fade)
    normal[snowy] = (0, 0.35, 0)
    normal = np.round(normal * 6) / 6
    normal[deep_down] = 0
    normal[~any_solid] = 0
    if kit:  # what was drawn by hand goes over it, but not over where something stood
        if not any(name.startswith("top") for name in kit):  # nor over snow it has none of its own for
            stood |= snowy | capped
        was, leant = image[stood], normal[stood]
        hand.lay(image, normal, kit, look["seed"], earth, timber, earth_t | timber_t, depth, below, thick, np.broadcast_to(cap, (H, W)), top_indoors, dither, bool(look.get("glass")))
        image[stood], normal[stood] = was, leant
    if level.region in ("meadow", "buried"):
        roots(image, any_solid, rng)
    if level.region == "buried":
        thorns(image, normal, level)
    elif not hand.icicles(image, kit, level.rows):
        spikes(image, normal, level)
    if level.region == "core":
        seams(image, normal, any_solid, depth, np.random.default_rng(look["seed"] + 200))
    bark(image, normal, level, any_solid & ~snowy & ~capped, depth, dither)
    frozen_fall(image, normal, big(np.array([[ch == "|" for ch in row] for row in level.rows])) & earth, any_solid, look.get("runs"))
    normal[..., 2] = np.sqrt(np.clip(1 - normal[..., 0] ** 2 - normal[..., 1] ** 2, 0.1, 1))
    bumps = blank(W, H)
    bumps[..., :3] = np.round(normal * 127 + 128).astype(np.uint8)
    bumps[..., 3] = 255
    for m in level.meets:
        turn((image, bumps), ground, level, m)
    return image, bumps


def frozen_fall(image, normal, there, solid, runs=None):
    """Water that came down over a cliff and stayed: flutes of ice, thick at the face of it and gone a few feet in. Or, where
    nothing freezes, wet clay that RUNS."""
    if not there.any():
        return
    H, W = there.shape
    ys, xs = np.mgrid[0:H, 0:W]
    rng = np.random.default_rng(815)
    deep = depth_in(np.pad(solid, 40, mode="edge"), 40)[40:-40, 40:-40]
    wave = np.sin(ys * 0.021 + smooth_noise(rng, W, 40)[None, :] * 9) * 2.5
    across = (xs + wave).astype(int) % W
    flute = smooth_noise(rng, W, 9, True)[across] * 0.75 + smooth_noise(rng, W, 4, True)[across] * 0.45
    bulge = smooth_noise(rng, H, 38)[(ys + across * 7) % H] * 0.6 + smooth_noise(rng, H, 13)[(ys + across * 23) % H] * 0.35
    reach = 20 + smooth_noise(rng, H, 30)[:, None] * 24
    dither = BAYER[ys % 4, xs % 4] - 0.5
    ice = ramp("142a4a", "234872", "3f73a0", "6ea6c8", "a8d4e6", "e2f5fb") if runs is None else runs
    lit = 5.2 - deep / reach * 4.6 + (flute - 0.6) * 3.4 + (bulge - 0.48) * 1.8 + dither
    cold = there & (deep + dither * 14 < reach)
    image[cold, :3] = ice[np.clip(np.floor(lit), 0, 5).astype(int)][cold]
    normal[cold] = np.stack([np.clip((np.roll(flute, 1, 1) - flute) * 3, -0.5, 0.5), np.zeros((H, W)), np.zeros((H, W))], axis=2)[cold]


def thorns(image, normal, level):
    """What it has instead of icicles: brambles, as pale at the tips as those are."""
    rng = np.random.default_rng(LOOKS[level.region]["seed"] + 7)
    H = image.shape[0]
    for r, row in enumerate(level.rows):
        for c, ch in enumerate(row):
            if ch != "^":
                continue
            x0, foot = c * TILE, (r + 1) * TILE - 1
            tile = np.zeros((26, 28, 4), dtype=np.uint8)
            for k in range(2):  # a loop of it, from one place in the ground to another
                a, wide, tall = rng.random() * 8 + 4, 9 + rng.random() * 7, 5 + rng.random() * 6
                for step in range(26):
                    t = step / 25
                    x, y = a + wide * t, 25 - math.sin(math.pi * t) * tall
                    ellipse(tile, x, y, 1.3, 1.3, rgb("5a2f4a" if k else "6e3a4c"))
                    if step % 5 == 2:
                        side = -1 if step % 2 else 0.4
                        for j in range(5):
                            put(tile, x + side * j * 0.4, y - j, rgb("fff0d8" if j > 2 else "e0a08a"))
            for k in range(2):
                x, tall = 7 + k * 8 + rng.random() * 5, 8 + rng.random() * 6
                for j in range(int(tall)):
                    half = 2.0 * (1 - j / tall)
                    for i in range(-round(half), round(half) + 1):
                        put(tile, x + i + j * 0.12, 25 - j, rgb("fff0d8" if j > tall - 4 else "e0a08a" if i < 0 else "8a4a58"))
            tile = outline(tile, rgb("1c0f1c"))
            for y, x in np.argwhere(tile[..., 3] > 0):
                yy, xx = foot - 25 + y, x0 - 6 + x
                if 0 <= yy < H and 0 <= xx < image.shape[1]:
                    image[yy, xx], normal[yy, xx] = tile[y, x], 0


def blots(rng, wide, tall, step, rows=None):
    """Values from 0 to 1 that wander both ways. Of these ROWS only, if that is all that is wanted."""
    knots = rng.random((tall // step + 2, wide // step + 2))
    along = np.array([np.interp(np.arange(wide) / step, np.arange(knots.shape[1]), row) for row in knots])
    y = (np.arange(tall) if rows is None else np.asarray(rows)) / step
    low, t = y.astype(int), (y % 1)[:, None]
    t = t * t * (3 - 2 * t)
    return along[low] * (1 - t) + along[low + 1] * t


AROUND = 11  # how far round a way out it can be seen that there is another place beyond, in tiles


def way_to(level, meets):
    """The way there; and where there are several side by side, as between the posts of a bridge, all of them as one."""
    ways = [e for e in level.exits if e["to"] == meets["to"]]
    # A cellar that goes on over there is not where the two countries meet, if there is another way.
    edge = {"left": 0, "right": level.width}
    under = lambda e: e["side"] in edge and any(c["box"][0] <= edge[e["side"]] <= c["box"][0] + c["box"][2] and c["box"][1] <= e["low"] + 1 < c["box"][1] + c["box"][3] for c in level.chambers)  # noqa: E731
    ways = [e for e in ways if not under(e)] or ways
    ways = [e for e in ways if e["side"] == ways[0]["side"]]
    return {**ways[0], "low": min(e["low"] for e in ways), "high": max(e["high"] for e in ways)}


def between_box(level, meets):
    """The tiles on this side of a border that are between two places: (x, y, w, h)."""
    way, reach = way_to(level, meets), meets["reach"]
    if way["side"] in ("left", "right"):
        low, high = max(way["low"] - AROUND, 0), min(way["high"] + AROUND, level.height)
        return (0 if way["side"] == "left" else level.width - reach, low, reach, high - low)
    low, high = max(way["low"] - AROUND, 0), min(way["high"] + AROUND, level.width)
    return (low, 0 if way["side"] == "bottom" else level.height - reach, high - low, reach)


SPAN = 40 * TILE  # the pattern goes this far each way from the foot of a way through


def fades(patch, off, reach):
    """Of the other place's kind: less and less of it on the way in, and none at the end."""
    gone = off / reach
    return patch * 2.6 > gone * 0.8 + np.clip((gone - 0.7) / 0.3, 0, 1) * 1.2


def reaching(wide):
    """How far each way for a way through that is so wide."""
    return max(SPAN, wide + (AROUND + 1) * TILE)


@cache
def pattern(one, other, up, wide, reaches):
    """What the two halves of a border are both cut from: the first of many in which one goes over into the other by turns.

    Left to itself it is as likely as not to be all of one kind just where the hare goes, and then there is no between.
    """
    span = reaching(wide)
    ways = (-6, wide + 6) if up else (-4,)  # where it is looked at: the rock on both sides of a shaft, or the ground

    def drawn(go, rows=None):
        rng = np.random.default_rng([go, *(ord(c) for c in one + other)])
        return sum(blots(rng, span * 2, span * 2, step, rows) * much for step, much in ((48, 0.6), (18, 0.26), (6, 0.14))) - 0.5

    best = None
    for go in range(60):
        worst = 0
        for line in drawn(go, [way + span for way in ways]):
            for sign, reach in zip((1, -1), reaches):
                off = np.arange(reach)
                along = fades(line[span - 1 - off if sign > 0 else span + off] * sign, off, reach)
                worst = max(worst, abs(along.mean() - 0.3) + 0.1 * (np.count_nonzero(along[1:] != along[:-1]) < 3))
        if best is None or worst < best[0]:
            best = (worst, go)
        if worst < 0.07:
            break
    return drawn(best[1])


def between(level, meets):
    """Where the ground there is of the other place's kind: a mask over the pixels of `between_box`.

    The two halves of a border are one stretch of country. It is all of one kind at one end and all of the other at the far
    end, half and half where the areas join, and both sides are cut from the same pattern, so that a patch goes on across.
    """
    way = way_to(level, meets)
    side, wide = way["side"], (way["high"] - way["low"]) * TILE
    a, b, w, h = (n * TILE for n in between_box(level, meets))
    ys, xs = np.mgrid[0:h, 0:w]
    ys = h - 1 - ys  # up is up here
    # How far from the border, and how far along it from the foot of the way out.
    if side in ("left", "right"):
        off, along = (xs if side == "left" else w - 1 - xs), ys + b - way["low"] * TILE
    else:
        off, along = (ys if side == "bottom" else h - 1 - ys), xs + a - way["low"] * TILE
    first = side in ("right", "top")  # of the two, the one to the west or underneath
    here, there = (level.slug, meets["reach"] * TILE), (meets["to"], meets["back"] * TILE)
    one, other = (here, there) if first else (there, here)
    span = reaching(wide)
    drawn = pattern(one[0], other[0], side in ("top", "bottom"), wide, (one[1], other[1]))
    patch = drawn[np.clip(along + span, 0, span * 2 - 1), np.clip(span + (-1 - off if first else off), 0, span * 2 - 1)]
    patch = patch * (1 if first else -1) + (BAYER[ys % 4, xs % 4] - 0.5) * 0.05
    past = np.maximum(np.maximum(-along, along - wide), 0) / TILE
    return fades(patch - np.clip((past - 5) / (AROUND - 5), 0, 1) * 0.5, off, meets["reach"] * TILE)


BETWEEN = {}


def met_at(level, x, y):
    """The kind of place the ground at X, Y is of, if that is not the area's own."""
    for i, m in enumerate(level.meets):
        a, b, w, h = between_box(level, m)
        if a <= x < a + w and b <= y < b + h:
            key = (level.slug, i)
            if key not in BETWEEN:
                BETWEEN[key] = between(level, m)
            if BETWEEN[key][int((b + h - y) * TILE) - 1, int((x - a) * TILE)]:
                return m["region"]
    return None


def turn(images, draw, level, meets):
    """Lays what is of the other place's kind the way it is laid there: rock, snow, whatever hangs off it."""
    a, b, w, h = between_box(level, meets)
    # The same shapes, drawn as they would be there. A little more than is wanted, so that nothing ends at the cut.
    spare = 6
    left, right = max(a - spare, 0), min(a + w + spare, level.width)
    top, bottom = max(level.height - b - h - spare, 0), min(level.height - b + spare, level.height)
    foot = level.height - bottom

    def moved(boxes):
        cut = [(max(x, left), max(y, foot), min(x + wide, right), min(y + high, level.height - top)) for x, y, wide, high in boxes]
        return [(x0 - left, y0 - foot, x1 - x0, y1 - y0) for x0, y0, x1, y1 in cut if x1 > x0 and y1 > y0]

    rows = [row[left:right] for row in level.rows[top:bottom]]
    others = draw(replace(level, region=meets["region"], keys={"name": level.name, "region": meets["region"], "ground": meets["ground"]}, rows=rows, rooms=moved(level.rooms), hollows=moved(level.hollows), boles=[], exits=[], meets=[], hazards=[]))
    over = between(level, meets)
    up = level.height - b - h  # the box's top row
    for image, other in zip(images, others):
        image[up * TILE : (up + h) * TILE, a * TILE : (a + w) * TILE][over] = other[(up - top) * TILE : (up - top + h) * TILE, (a - left) * TILE : (a - left + w) * TILE][over]


def soften(mask, solid):
    """Rounds the corners of earth, wide at the top as snow lies."""
    rows, columns = solid.shape
    there = lambda r, c: r >= 0 and bool(solid[min(r, rows - 1), min(max(c, 0), columns - 1)])  # noqa: E731
    for r in range(rows):
        for c in range(columns):
            if not solid[r, c] or there(r - 1, c) or r == 0:
                continue
            for side in (-1, 1):
                if there(r, c + side):
                    continue
                for y, wide in enumerate((8, 6, 4, 3, 2, 2, 1, 1)):
                    for x in range(wide):
                        mask[r * TILE + y, c * TILE + (x if side < 0 else 15 - x)] = False


def roots(image, solid, rng):
    """What the ground is held together by, let down over every edge of it."""
    H, W = solid.shape
    tops = solid.copy()
    tops[1:] &= ~solid[:-1]
    for side in (-1, 1):
        for y, x in np.argwhere(tops & ~np.roll(solid, -side, axis=1)):
            if y < TILE or not 12 < x < W - 12:
                continue
            for _ in range(9):
                at, down = x - side * rng.random() * 9, y + 5 + rng.random() * 8
                colour = rgb(("3a3230", "55463a", "2a4030")[int(rng.random() * 3)])
                for k in range(int(12 + rng.random() * 40)):
                    at += side * (0.24 if k < 9 else 0) + (rng.random() - 0.5) * 0.9
                    put(image, int(at), int(down + k), colour)


def overhang(image, solid, indoors, thick, rng, lies):
    """Snow leaning a little out over every drop, with ice hanging off it."""
    H, W = solid.shape
    tops = solid.copy()
    tops[1:] &= ~solid[:-1]
    for side in (-1, 1):
        beyond = np.roll(solid, -side, axis=1)
        ends = np.argwhere(tops & ~beyond & ~indoors)
        for y, x in ends:
            if not 6 < x < W - 6 or thick[y, x] < 8:
                continue
            for k in range(1, 5):
                for d in range(k - 1, 6 - k + int(rng.random() * 2)):
                    put(image, x + side * k - side * 3, y + d + 1, tuple(int(v) for v in lies[3 if d < 2 else 2]))


# --- Inside ---------------------------------------------------------------

BARK = ramp("0c1119", "141d2b", "1e2c3c", "2b3f50", "3d5767", "587784")
HEARTWOOD = ramp("120d18", "1b1420", "261b28", "332430", "43303a")


def in_a_bole(level, x, y):
    return any(a <= x < a + c and b <= y < b + d for a, b, c, d in level.boles)


def bark(image, normal, level, there, depth, dither):
    """The ground of a tree that is big enough to go into: ridges, going up."""
    H, W = there.shape
    for i, (x, y, w, h) in enumerate(level.boles):
        rng = np.random.default_rng(LOOKS[level.region]["seed"] + 300 + i)
        ys, xs = np.mgrid[(level.height - y - h) * TILE : (level.height - y) * TILE, x * TILE : (x + w) * TILE]
        cut = np.s_[ys[0, 0] : ys[-1, 0] + 1, xs[0, 0] : xs[0, -1] + 1]
        ridges, plates = smooth_noise(rng, 2048, 5), smooth_noise(rng, 2048, 13)
        # They lean this way and that, and part round where a bough was.
        at = xs + np.sin(ys * 0.021 + xs * 0.012) * 9 + np.sin(ys * 0.0071 + 2) * 14
        rough = (at * 2.1 + np.sin(ys * 0.11) * 1.5).astype(int) % 2048
        tone = 0.5 + ridges[rough] * 2.5 + plates[at.astype(int) % 2048] * 1.7
        lit = np.abs((xs - xs[0, 0]) / (w * TILE) - 0.3)
        tone += 0.3 - lit * 1.7 + dither[cut] * 0.35
        for k in range(h // 9):
            cx, cy = rng.integers(20, w * TILE - 20) + x * TILE, ys[0, 0] + (k + 0.5) * 9 * TILE + rng.integers(-30, 30)
            far = np.hypot((at - cx) / 9, (ys - cy) / 14)
            tone = np.where(far < 1, 0.6 + (far > 0.55) * 1.6, np.where(far < 1.35, 3.6 + dither[cut], tone))
        tone = np.where(depth[cut] <= 1, 0.4, np.where(depth[cut] <= 3, tone + 0.9, tone))
        mask = there[cut]
        image[cut][mask, :3] = BARK[np.clip(np.floor(tone), 0, 5).astype(int)][mask]
        image[cut][mask, 3] = 255
        slope = np.gradient(plates)[at.astype(int) % 2048]
        normal[cut][mask] = np.stack([np.clip(-slope * 4, -0.5, 0.5), np.zeros_like(slope), np.zeros_like(slope)], -1)[mask]


def heartwood(level, x, y, w, h):
    """What is behind whoever is inside one."""
    rng = np.random.default_rng(LOOKS[level.region]["seed"] + 400)
    ys, xs = np.mgrid[(level.height - y - h) * TILE : (level.height - y) * TILE, x * TILE : (x + w) * TILE]
    grain, wide = smooth_noise(rng, 2048, 4), smooth_noise(rng, 2048, 19)
    at = xs + np.sin(ys * 0.017 + xs * 0.03) * 6
    # Round, being the inside of something round.
    x0, x1 = next((a * TILE, (a + b) * TILE) for a, _, b, _ in level.boles if a <= x < a + b)
    round_ = 1 - np.abs((xs - (x0 + x1) / 2) / (x1 - x0) * 2) ** 2
    tone = 0.1 + grain[(at * 1.7).astype(int) % 2048] * 1.6 + wide[at.astype(int) % 2048] * 1.5 + round_ * 1.3 + (BAYER[ys % 4, xs % 4] - 0.5) * 0.4
    # Hollowed out by hand: short cuts, one under the other.
    cuts = np.random.default_rng(x * 7 + y)
    for _ in range(w * h // 5):
        cx, cy, long_ = cuts.integers(0, w * TILE), cuts.integers(0, h * TILE), cuts.integers(4, 11)
        tone[cy : cy + 1, cx : cx + long_] -= 1.3
        tone[cy + 1 : cy + 2, cx : cx + long_] += 0.7
    return HEARTWOOD[np.clip(np.floor(tone), 0, 4).astype(int)]


PAPERS = [("4b3a4a", "5c4757", "392c3b"), ("3d4560", "4a5474", "2f364d"), ("51433b", "635248", "3e332f"), ("3c4a4c", "495b5c", "2e393c"), ("463d5c", "54496e", "363049")]


def hollows(level):
    """The rock behind what is hollow, and the dice as they lie after it."""
    rng = np.random.default_rng(LOOKS[level.region]["seed"] + 100)
    W, H = level.width * TILE, level.height * TILE
    image = blank(W, H)
    inside = {(a, b) for x, y, w, h in level.hollows for a in range(x, x + w) for b in range(y, y + h)}
    # Behind the next room there is a wall as well, if it is of the kind that is not looked into.
    inside |= {(a, b) for c in level.chambers for x, y, w, h in [c["box"]] for a in range(math.floor(x), math.ceil(x + w)) for b in range(math.floor(y), math.ceil(y + h))}
    barred = {(a, b) for bars in level.bars for x, y, w, h in [bars["box"]] for a in range(x, x + w) for b in range(y, y + h)}
    for x, y, w, h in level.hollows:
        pw, ph = w * TILE, h * TILE
        ys, xs = np.mgrid[0:ph, 0:pw]
        which, edge, _ = stones(rng, pw, ph, 14, 0.8)
        tone = rng.random(which.max() + 1)[which]
        rock = LOOKS[level.region]["rock"]
        there = image[(level.height - y - h) * TILE : (level.height - y) * TILE, x * TILE : x * TILE + pw]
        there[..., :3] = rock[np.clip((tone * 2.2 - (edge < 0.12) * 1.2 + BAYER[ys % 4, xs % 4] * 0.5).astype(int), 0, 1)]
        there[..., 3] = 255
        if back := hand.pieces(level.ground).get("back"):
            # Laid by the world, and not by the hole: two that meet are one wall.
            down, along = ys + (level.height - y - h) * TILE, xs + x * TILE
            there[...] = back.image[down % back.image.shape[0], along % back.image.shape[1]]
        if in_a_bole(level, x, y):
            there[..., :3], there[..., 3] = heartwood(level, x, y, w, h), 255
        # Where it opens on the night it has been broken off, not cut.
        for side, step in ((-1, x - 1), (1, x + w)):
            if not 0 <= step < level.width:
                continue
            torn = np.random.default_rng(x * 100 + y + side)
            bite = 2 + smooth_noise(torn, ph, 24) * 20 + smooth_noise(torn, ph, 7) * 9
            edge = x if side < 0 else x + w - 1
            shut = np.array([level.rows[level.height - y - h + r][step] in "#%|:" or (step, y + h - 1 - r) in inside or (edge, y + h - 1 - r) in barred for r in range(h)]).repeat(TILE)
            far = xs if side < 0 else pw - 1 - xs
            there[(far < bite[:, None]) & ~shut[:, None], 3] = 0
        # And so it has where there is nothing under it.
        under = level.rows[level.height - y] if y else ""
        torn = np.random.default_rng(x * 100 + y)
        bite = 2 + smooth_noise(torn, pw, 24) * 14 + smooth_noise(torn, pw, 7) * 7
        free = np.array([y > 0 and under[a] not in "#%|=-~^" and (a, y - 1) not in inside and not any(c <= a < c + e and d <= y - 1 < d + f for c, d, e, f in level.rooms) for a in range(x, x + w)]).repeat(TILE)
        there[((ph - 1 - ys) < bite[None, :]) & free[None, :], 3] = 0
    seen = image[..., 3].copy()
    for m in level.meets:
        turn((image,), hollows, level, m)
    image[..., 3] = seen
    return image, rng


def rooms(level):
    """The far walls of the houses, papered, boarded and stained. Nothing where there is no house."""
    if not level.rooms + level.hollows:
        return None
    image, rng = hollows(level)
    for i, (x, y, w, h) in enumerate(level.rooms):
        pw, ph = w * TILE, h * TILE
        room = blank(pw, ph)
        ys, xs = np.mgrid[0:ph, 0:pw]
        plain, light, dark = (np.array(rgb(c)) for c in PAPERS[i % len(PAPERS)])
        stripe = (xs // 6) % 4 == 0
        sprig = ((xs + (ys // 14) % 2 * 9) % 18 < 2) & (ys % 14 < 3)
        room[..., :3] = np.where(stripe[..., None], dark, plain)
        room[sprig, :3] = light
        damp = smooth_noise(rng, pw, 40)[None, :] + smooth_noise(rng, ph, 30)[:, None] + smooth_noise(rng, pw, 9)[None, :] * 0.4
        room[damp > 1.45, :3] = (room[damp > 1.45, :3] * 0.72).astype(np.uint8)
        # Where the paper has gone, the laths show.
        bare = damp < 0.62
        lath = np.where((ys % 5 == 4)[..., None], np.array(rgb("1c1620")), np.array(rgb("4a3734")))
        room[bare, :3] = lath[bare]
        # Boards to a third of the way up, and a rail over them.
        rail = ph - min(44, ph // 3)
        boards = ys > rail
        room[boards, :3] = np.where((xs % 11 == 10)[..., None], np.array(rgb("231a24")), np.array(rgb("493638")))[boards]
        room[(ys >= rail - 2) & (ys <= rail), :3] = rgb("6d5148")
        room[ys == rail + 1, :3] = rgb("1f1722")
        if h >= 18:  # a hall, or a tower: stone, and ribs up to the roof
            which, edge, _ = stones(rng, pw, ph, 15, 0.6)
            tone = rng.random(which.max() + 1)[which]
            stone = ramp("1f1b33", "2a2542", "362f52", "433b62")
            room[..., :3] = stone[np.clip((tone * 3.2 - (edge < 0.1) * 1.4 + 0.4).astype(int), 0, 3)]
        for bx in range(0, pw, 128 if w > 14 else 80):
            room[:, bx : bx + 7, :3] = rgb("3a2a2f")
            room[:, bx : bx + 1, :3] = rgb("6d5148")
            room[:, bx + 6 : bx + 7, :3] = rgb("1a141d")
        room[:8, :, :3] = rgb("3a2a2f")
        room[7, :, :3] = rgb("1a141d")
        if level.region != "works":  # those are in the rock
            windows(room, rng, w, h)
        # Darker to the corners, dithered.
        away = np.minimum(np.minimum(xs, pw - 1 - xs) / 26, np.minimum(ys, ph - 1 - ys) / 20)
        gloom = np.clip(1 - away, 0, 1) > BAYER[ys % 4, xs % 4] * 1.1 + 0.15
        room[gloom, :3] = (room[gloom, :3] * 0.62).astype(np.uint8)
        if min(w, h) <= 3:  # only a way through from one to another
            room[..., :3] = np.where((ys % 8 == 7)[..., None], np.array(rgb("120d18")), np.array(rgb("231a24")))
        room[..., 3] = 255
        # Not past the roof.
        for c in range(w):
            for r in range(level.height - y - h, level.height - y):
                if level.rows[r][x + c] == "%":
                    room[: (r - (level.height - y - h)) * TILE, c * TILE : (c + 1) * TILE, 3] = 0
                    break
        top = (level.height - y - h) * TILE
        there = image[top : top + ph, x * TILE : x * TILE + pw]
        there[room[..., 3] > 0] = room[room[..., 3] > 0]
    return image


def windows(room, rng, w, h):
    """Windows, with the snow pressed up against them."""
    ph, pw = room.shape[:2]
    if h < 7 or w < 20:
        return
    for x in range(64 + int(rng.integers(20)), pw - 60, 176):
        y = max(12, ph // 2 - 44)
        for j in range(36):
            for i in range(26):
                frame = i in (0, 1, 24, 25, 12, 13) or j in (0, 1, 34, 35, 17)
                pane = SNOW[1 if (i * 3 + j) % 23 < 4 else 0]
                full = j > 8 + 5 * math.sin(i * 0.4 + x)
                put(room, x + i, y + j, rgb("2a1f27") if frame else tuple(int(v) for v in (pane if full else rgb("1a2450"))))


# --- The sky, and what stands under it -------------------------------------

SKIES = (*LOOKS, "torn")  # what there is a sky drawn for
W, H = 1280, 448  # a strip, eighty tiles by twenty-eight, that meets itself


def wash(width, height, colours):
    """A sky: colours down it, dithered into each other."""
    colours = np.array([rgb(c) for c in colours], dtype=float)
    ys, xs = np.mgrid[0:height, 0:width]
    at = ys / height * (len(colours) - 1)
    low = np.clip(at.astype(int), 0, len(colours) - 2)
    step = np.floor((at - low) * 5 + BAYER[ys % 4, xs % 4]) / 5
    image = blank(width, height)
    image[..., :3] = colours[low] * (1 - step[..., None]) + colours[low + 1] * step[..., None]
    image[..., 3] = 255
    return image


def moon(image, cx, cy, r, halo=3.4):
    ys, xs = np.mgrid[0 : image.shape[0], 0 : image.shape[1]]
    far = np.hypot(xs - cx, ys - cy)
    glow = np.clip(1 - (far - r) / (r * halo), 0, 1) ** 2 * 0.55
    glow = np.floor(glow * 9 + BAYER[ys % 4, xs % 4]) / 9
    image[..., :3] = image[..., :3] * (1 - glow[..., None]) + np.array(rgb("d9dcf5")) * glow[..., None]
    disc = far <= r
    image[disc, :3] = rgb("eef0fb")
    for dx, dy, k in ((-0.3, -0.2, 0.26), (0.25, 0.3, 0.2), (0.35, -0.35, 0.13), (-0.1, 0.5, 0.15), (-0.55, 0.25, 0.1)):
        image[(np.hypot(xs - cx - dx * r, ys - cy - dy * r) < k * r) & disc, :3] = rgb("cfd3ea")


def heights(rng, base, amp, step, rough=0.25):
    line = smooth_noise(rng, W, step, True) * amp + smooth_noise(rng, W, step // 3 or 1, True) * amp * rough
    return base + line


def fall(tops, top, foot, reach):
    """Ground from a line down, fading from one colour into the mist's."""
    image = blank(W, H)
    ys, xs = np.mgrid[0:H, 0:W]
    first = (H - tops).astype(int)
    down = ys - first[None, :]
    at = np.clip(np.floor(np.clip(down / reach, 0, 1) * 7 + BAYER[ys % 4, xs % 4]) / 7, 0, 1)
    colour = np.array(rgb(top)) * (1 - at[..., None]) + np.array(rgb(foot)) * at[..., None]
    image[..., :3] = colour
    image[..., 3] = np.where(down >= 0, 255, 0)
    return image


def rim(image, tops, colour, deep=2):
    for x in range(W):
        y = H - int(tops[x])
        image[max(y, 0) : y + deep, x, :3] = rgb(colour)


def bare_tree(rng, tall, colour, lean=0.0, wide=1.1):
    """A dead tree, all its boughs reaching up."""
    image = Image.new("RGBA", (int(tall * wide) + 8, tall + 2))
    d = ImageDraw.Draw(image)
    colour = (*rgb(colour), 255)

    def bough(x, y, angle, long_, wide):
        if long_ < 3:
            return
        bend = angle + (rng.random() - 0.5) * 0.35
        x1, y1 = x + math.cos(bend) * long_, y - math.sin(bend) * long_
        d.line([x, y, x1, y1], fill=colour, width=max(1, int(wide)))
        for _ in range(2 if wide > 1.2 or rng.random() > 0.4 else 1):
            bough(x1, y1, bend + (rng.random() - 0.5) * 1.5, long_ * (0.62 + rng.random() * 0.2), wide * 0.62)

    bough(image.width / 2, tall + 1, math.pi / 2 + lean, tall * 0.33, max(2, tall / 16))
    return np.array(image)


def firs(rng, image, tops, tall, gap, colours):
    x = 0.0
    while x < W:
        h = int(tall * (0.55 + rng.random() * 0.6))
        tree = pine(h, colours, rng)
        y = H - int(tops[int(x + tree.shape[1] / 2) % W]) - h + 5
        for at in (x, x - W):
            paste(image, tree, at, y)
        x += gap * (0.5 + rng.random() * 1.1)


def trunks(rng, colour, light, gap, wide, foot, haze):
    """Tall trunks from the ground to past the top, paler to the foot where the mist is."""
    image = blank(W, H)
    ys = np.arange(H)
    x = 0.0
    while x < W:
        w = wide * (0.6 + rng.random() * 0.8)
        sway = rng.random() * 9
        for y in range(H):
            half = w * (0.5 + 0.22 * (y / H) ** 6 * 3)
            mid = x + math.sin(y / 90 + sway) * w * 0.35
            for i in range(int(mid - half), int(mid + half)):
                image[y, i % W] = (*rgb(light if i < mid - half + max(1, w * 0.16) else colour), 255)
        for _ in range(int(2 + rng.random() * 3)):  # stubs of boughs
            y0, side = int(rng.random() * H * 0.7), 1 if rng.random() > 0.5 else -1
            long_ = w * (1.2 + rng.random() * 2.6)
            for k in range(int(long_)):
                t = k / long_
                for j in range(max(1, int(w * 0.26 * (1 - t)))):
                    y = int(y0 - t * long_ * 0.35 + j)
                    if 0 <= y < H:
                        image[y, int(x + side * (w * 0.4 + k)) % W] = (*rgb(colour), 255)
        x += gap * (0.5 + rng.random())
    mist = np.clip((ys / H - 0.35) / 0.65, 0, 1)[:, None]
    mist = np.floor(mist * 8 + BAYER[ys[:, None] % 4, np.arange(W)[None, :] % 4]) / 8
    seen = image[..., 3] > 0
    blend = image[..., :3] * (1 - mist[..., None]) + np.array(rgb(haze)) * mist[..., None]
    image[seen, :3] = blend[seen].astype(np.uint8)
    image[H - foot :, :] = (*rgb(haze), 255)
    return image


def basalt(rng, tones, gap, wide, low, high, glow=None):
    """Columns that stand and columns that hang, five-sided, as rock goes when it has been slow to cool."""
    image = blank(W, H)
    dark, mid, light = (rgb(c) for c in tones)
    ys = np.arange(H)
    step = smooth_noise(rng, W, 180, True), smooth_noise(rng, W, 140, True)
    x = 0
    while x < W:
        across = int(wide * (0.75 + rng.random() * 0.5))
        up = int(low * (0.35 + step[0][x % W] * 1.1) + rng.integers(-14, 15))
        down = int(high * (0.2 + step[1][x % W] * 1.2) + rng.integers(-14, 15))
        a, b = across * 0.3, across * 0.78  # where it turns
        for i in range(across):
            at = (x + i) % W
            tone = light if i < 1 else mid if i < a else dark if i > b else tuple(int((p + q) / 2) for p, q in zip(dark, mid))
            foot, roof = H - up + int(abs(i - across / 2) * 0.25), down - int(abs(i - across / 2) * 0.3)
            for there in ((ys >= foot), (ys < roof)):
                image[there, at] = (*tone, 255)
            if 0 <= foot < H - 2:
                image[foot : foot + 2, at] = (*light, 255)
            for joint in range(int(rng.integers(0, 60)) if i == 0 else 0, H, 60):
                if joint >= foot or joint < roof:
                    image[joint, at] = (*dark, 255)
        x += across + (int(rng.integers(0, gap)) if rng.random() < 0.3 else 0)
    if glow:  # it is not out, further in
        seam = np.abs(np.sin(np.arange(W) * 2 * np.pi / W * 9 + smooth_noise(rng, W, 32, True) * 7))[None, :] < 0.03 + 0.03 * smooth_noise(rng, H, 40)[:, None]
        image[seam & (image[..., 3] > 0), :3] = rgb(glow)
    return image


def seams(image, normal, solid, depth, rng):
    """Where it cracked, and what is seen in there."""
    tall, wide = solid.shape
    ys, xs = np.mgrid[0:tall, 0:wide]
    bend = smooth_noise(rng, wide, 23)[None, :] * 5 + smooth_noise(rng, tall, 17)[:, None] * 5
    line_ = np.abs(np.sin(xs * 0.031 + bend + ys * 0.011))
    other = np.abs(np.sin(ys * 0.037 + bend * 1.3 - xs * 0.017))
    where = smooth_noise(rng, wide, 90)[None, :] + smooth_noise(rng, tall, 70)[:, None]
    much = np.clip((where - 0.95) * 2.2, 0, 1) * np.clip((depth - 2) / 5, 0, 1) * np.clip(1.5 - depth / 22, 0, 1)
    near = np.minimum(line_, other)
    for width, colour in ((0.075, "6b2414"), (0.04, "c4501c"), (0.018, "ffb648")):
        hot = solid & (near < width * much)
        image[hot, :3] = rgb(colour)
        normal[hot] = 0


def roofs(rng, image, tops, colour, light, gap, chimneys):
    """A village a long way off, in snow to its window sills. Where its chimneys end is added to `chimneys`."""
    x = 20.0
    while x < W - 60:
        wide, tall, wall = int(rng.integers(26, 52)), int(rng.integers(12, 24)), int(rng.integers(9, 14))
        # It stands at the lowest its hill comes under it; the hill is drawn over.
        eaves = H - int(min(tops[(int(x) + i) % W] for i in range(wide))) - wall
        image[eaves : eaves + wall + 24, int(x) + 3 : int(x) + wide - 3] = (*rgb(colour), 255)
        for i in range(wide):
            up = tall * (1 - abs(i / wide - 0.5) * 2)
            image[int(eaves - up - 1) : eaves + 1, int(x) + i] = (*rgb(colour), 255)
            image[int(eaves - up - 1) : int(eaves - up + 2), int(x) + i, :3] = rgb(light)
        cx = int(x + wide * (0.2 + rng.random() * 0.6))
        image[eaves - tall - 8 : eaves - 1, cx : cx + 5] = (*rgb(colour), 255)
        image[eaves - tall - 9 : eaves - tall - 7, cx - 1 : cx + 6] = (*rgb(light), 255)
        chimneys.append((cx + 2, eaves - tall - 10))
        for at in range(int(x) + 8, int(x) + wide - 9, 11):
            image[eaves + 3 : eaves + 7, at : at + 4, :3] = pane(colour, light)
        x += wide + rng.random() * gap


def pane(colour, light):
    """A window with nobody behind it."""
    return (np.array(rgb(colour)) * 0.55 + np.array(rgb(light)) * 0.45).astype(np.uint8)


def alight(image, colour, light):
    """Only the windows of what `roofs` drew, with somebody behind them."""
    out = blank(W, H)
    seen = (image[..., :3] == pane(colour, light)).all(axis=-1) & (image[..., 3] > 0)
    out[seen] = (*rgb("ffb64a"), 255)
    out[seen & ~np.roll(seen, -2, axis=0)] = (*rgb("ff8432"), 255)
    glow = sum(np.roll(np.roll(seen, dy, axis=0), dx, axis=1) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (3, 3), (-3, 3), (3, -3), (-3, -3)))
    ys, xs = np.mgrid[0:H, 0:W]
    out[(glow > 0) & ~seen & (BAYER[ys % 4, xs % 4] < 0.5)] = (*rgb("ff9a3c"), 90)
    return out


def smoke_over(chimneys, high):
    """Smoke from each of them, going up as it does when there is no wind."""
    rng = np.random.default_rng(83)
    out = blank(W, H)
    for cx, foot in chimneys:
        tall, bend = high * (0.7 + rng.random() * 0.6), rng.random() * 6
        for k in range(int(tall)):
            t = k / tall
            half, mid = 1.2 + 7 * t**1.3, cx + math.sin(t * 5 + bend) * 7 * t + 14 * t * t
            for x in range(int(mid - half), int(mid + half) + 1):
                y = foot - k
                if 0 <= y < H and BAYER[y % 4, x % 4] < 1.05 - t - abs(x - mid) / half * 0.35:
                    out[y, x % W] = (*rgb("b9aed6"), 150)
    return out


def bank_up(image, hill, tops, light=None):
    """The hill again, over the foot of everything that stands on it."""
    ys = np.arange(H)[:, None]
    under = ys >= (H - tops).astype(int)[None, :]
    image[under] = hill[under]
    if light:
        rim(image, tops, light, 2)


def trodden(image, x, y, wide, dark, floor, light, turn=0.0):
    """One of its prints, from a long way off: a hollow, lit on the far side, with what was in it pushed out."""
    tall = wide * 0.2
    for j in range(int(y - tall * 1.6), int(y + tall * 1.6)):
        for i in range(int(x - wide * 0.7), int(x + wide * 0.7)):
            a, b = (i - x) / (wide / 2), (j - y - (i - x) * turn) / tall
            # Longer than it is wide, and three toes to it, or something like toes.
            edge = 1 + 0.07 * math.cos(math.atan2(b, a) * 3 + 0.6)
            far = math.hypot(a, b) / edge
            if far > 1.16 or not 0 <= j < H or not image[j, i % W, 3]:
                continue
            speck = BAYER[j % 4, i % 4]
            if far > 1:
                if b < 0.2 or speck > 0.4:
                    image[j, i % W, :3] = rgb(light)
            else:
                image[j, i % W, :3] = rgb(dark if b < -0.25 + speck * 0.4 else floor)


def flattened(rng, image, spots, many, colours, light):
    """Trees laid down round a print, all pointing away from it."""
    d = Image.fromarray(image)
    pen = ImageDraw.Draw(d)
    for x, y, wide in spots:
        for _ in range(many):
            way = rng.random() * math.tau
            r = wide * (0.56 + rng.random() * 0.34)
            long_ = wide * (0.1 + rng.random() * 0.1)
            a, b = x + math.cos(way) * r, y + math.sin(way) * r * 0.36
            c, e = a + math.cos(way) * long_, b + math.sin(way) * long_ * 0.4
            pen.line([a, b, c, e], fill=(*rgb(colours), 255), width=max(2, int(wide / 40)))
            pen.line([a, b - 1, c, e - 1], fill=(*rgb(light), 255), width=1)
    image[:] = np.array(d)


def splinters(rng, image, tops, spans, tall, gap, colour, light):
    """What is left of a wood along where it went through."""
    for start, end in spans:
        x = float(start)
        while x < end:
            high, wide = int(tall * (0.14 + rng.random() ** 2 * 0.42)), max(2, int(tall / 26))
            lean = (rng.random() - 0.5) * 0.5
            foot = H - int(tops[int(x) % W]) + 4
            for k in range(high):
                at = int(x + lean * k)
                w = wide - (k > high * 0.6)
                for j in range(w):
                    put(image, (at + j) % W, foot - k, rgb(light if j == 0 else colour))
            for j in range(wide + 1):
                for k in range(int(rng.random() * tall * 0.09) + 1):
                    put(image, (int(x + lean * high) + j) % W, foot - high - k, rgb(light))
            x += gap * (0.4 + rng.random())


def backdrop(region):
    """A sky, and three strips under it, furthest first."""
    rng = np.random.default_rng(LOOKS.get(region, LOOKS["frostwood"])["seed"] + 200)
    more = {}
    if region in ("house", "snowfield"):
        sky = wash(640, 400, ["070a20", "0c1130", "141b46", "202a5e", "35427c", "56649b", "8390ba", "a9b3d0"])
        stars(sky, rng, 320)
        moon(sky, 470, 118, 27)
        a, b, c = heights(rng, 176, 60, 160), heights(rng, 128, 34, 128), heights(rng, 74, 30, 160, 0.1)
        far = fall(a, "5b6aa0", "8f9cc4", 90)
        rim(far, a, "aab6d8", 3)
        mid = fall(b, "3c4a7c", "6f7eac", 90)
        firs(rng, mid, b, 34, 26, ["2c386a", "354376", "8b9bc8"])
        bank_up(mid, fall(b, "3c4a7c", "6f7eac", 90), b)
        near = fall(c, "26315d", "4b5a8a", 80)
        rim(near, c, "5d6da0", 2)
        for x in range(60, W, 190):  # poles that once carried a line to the village
            y = H - int(c[x])
            near[y - 74 : y + 4, x : x + 3] = (*rgb("141b3b"), 255)
            near[y - 68 : y - 66, x - 8 : x + 11] = (*rgb("141b3b"), 255)
        for x in (150, 520, 905, 1130):
            tree = bare_tree(rng, 78, "141b3b")
            paste(near, tree, x, H - int(c[x + 30]) - 74)
        bank_up(near, fall(c, "26315d", "4b5a8a", 80), c, "5d6da0")
    elif region == "bellwood":
        sky = wash(640, 400, ["0a1a26", "0f2533", "173443", "234856", "356070", "517d88", "7199a0", "8fb2b4"])
        moon(sky, 230, 96, 20, 6)
        far = trunks(rng, "5a838c", "7aa2a8", 26, 7, 60, "8fb2b4")
        mid = trunks(rng, "35596a", "537d88", 62, 14, 50, "6f969c")
        near = trunks(rng, "183340", "2f5563", 170, 30, 40, "44707a")
    elif region == "village":
        sky = wash(640, 400, ["0a0820", "110e30", "1b1746", "2a245e", "403879", "5f5395", "8674ac", "a994bd"])
        stars(sky, rng, 420)
        moon(sky, 180, 90, 17)
        a, b, c = heights(rng, 190, 80, 256), heights(rng, 140, 26, 160), heights(rng, 86, 24, 160, 0.1)
        far = fall(a, "574f8d", "8c7fb4", 110)
        rim(far, a, "a79bca", 3)
        mid = fall(b, "3b3570", "6a609a", 90)
        smoking = [], []
        roofs(rng, mid, b, "2c2759", "8d82bd", 40, smoking[0])
        bank_up(mid, fall(b, "3b3570", "6a609a", 90), b, "5d5490")
        near = fall(c, "262152", "473f7c", 80)
        roofs(rng, near, c, "17133a", "5f569a", 190, smoking[1])
        for x in (300, 760, 1100):
            paste(near, bare_tree(rng, 70, "17133a"), x, H - int(c[x + 30]) - 66)
        bank_up(near, fall(c, "262152", "473f7c", 80), c, "4a427c")
        more = {"mid-lit": alight(mid, "2c2759", "8d82bd"), "near-lit": alight(near, "17133a", "5f569a"), "mid-smoke": smoke_over(smoking[0], 70), "near-smoke": smoke_over(smoking[1], 120)}
    elif region == "frostwood":
        # Under the watch, and behind the mountain: the north, with its lights.
        sky = wash(640, 400, ["050c1e", "081329", "0d1f3a", "143150", "1f4a68", "34697f", "57898f", "86aaa4"])
        stars(sky, rng, 380)
        aurora(sky, rng)
        a, b, c = heights(rng, 178, 70, 160), heights(rng, 128, 30, 128), heights(rng, 66, 24, 160, 0.1)
        far = fall(a, "3b6484", "7fa3ab", 100)
        rim(far, a, "93b9bf", 3)
        mid = fall(b, "24476a", "557f90", 90)
        firs(rng, mid, b, 66, 17, ["1b3757", "234566", "7ea3b4"])
        bank_up(mid, fall(b, "24476a", "557f90", 90), b)
        near = fall(c, "122844", "2f5470", 80)
        firs(rng, near, c, 128, 58, ["0c1c33", "12263f", "476c86"])
        bank_up(near, fall(c, "122844", "2f5470", 80), c, "2c5069")
    elif region == "harbour":
        # Open water, and a long way over it. The cliffs that way are only a line.
        sky = wash(640, 400, ["080d1f", "0c142b", "121e3a", "1a2b4c", "26405f", "38586f", "53747f", "7d958d"])
        stars(sky, rng, 700)
        layers = []
        for top, foot, light, base, amp, step in (("2f4c66", "4b6c80", "5d8296", 96, 26, 90), ("1f3650", "355269", "46687e", 66, 5, 40), ("13233a", "20364e", "34516a", 34, 7, 32)):
            tops = heights(rng, base, amp, step)
            layers.append(fall(tops, top, foot, 60))
            rim(layers[-1], tops, light)
        far, mid, near = layers
    elif region == "white":
        # Paper, very nearly. Somebody has been over it with a wet sleeve.
        sky = wash(640, 400, ["3f4b69", "4a5776", "576585", "667494", "7583a3", "8391b0", "909ebb", "9caac5"])
        layers = []
        for base, amp, step, tone in ((190, 60, 160, "93a1be"), (130, 40, 128, "8795b4"), (60, 26, 160, "a3b0ca")):
            tops = heights(rng, base, amp, step)
            strip = blank(W, H)
            there = smooth_noise(rng, W, 70, True)
            for x in range(W):
                if there[x] > 0.5:  # only the line of it, and not all of that
                    y = H - int(tops[x])
                    strip[y : y + 2, x] = (*rgb(tone), 255)
            layers.append(strip)
        far, mid, near = layers
    elif region == "core":
        # What is left of it: a red dark, and columns that ran like wax and stopped.
        sky = wash(640, 400, ["12070d", "1c0a10", "2c0f12", "431714", "602216", "833318", "a84a1d", "c96a28"])
        far = basalt(rng, ("6a2a18", "7f361c", "a04c22"), 40, 17, 210, 120)
        mid = basalt(rng, ("35141a", "4b1f1c", "6e3020"), 120, 27, 170, 90, "d8702a")
        near = basalt(rng, ("160a12", "221018", "3c1a1c"), 420, 44, 110, 50)
    elif region == "torn":
        # The same north, the night something walked through it. Made to be seen
        # from First Frost: what is where is by how far each strip goes along there.
        sky = wash(640, 400, ["050c1e", "081329", "0d1f3a", "143150", "1f4a68", "34697f", "57898f", "86aaa4"])
        stars(sky, rng, 380)
        aurora(sky, rng)
        x = np.arange(W)
        gone = lambda at, half: np.clip(1 - np.abs(x - at) / half, 0, 1)  # noqa: E731
        a, b, c = heights(rng, 214, 62, 160), heights(rng, 122, 26, 128), heights(rng, 58, 18, 160, 0.1)
        # It did not go over the ridge.
        notch = np.clip(gone(742, 112) * 1.7, 0, 1) ** 0.7
        a = a * (1 - notch) + (128 + smooth_noise(rng, W, 13) * 9) * notch
        a += (smooth_noise(rng, W, 34, True) - 0.5) * 40 + (smooth_noise(rng, W, 11, True) - 0.5) * 12
        far = fall(a, "34597a", "7fa3ab", 150)
        ys, xs = np.mgrid[0:H, 0:W]
        down = ys - (H - a)[None, :]
        fold = smooth_noise(rng, W, 32, True)[(xs + ys // 2) % W] + smooth_noise(rng, W, 11, True)[(xs + ys // 3) % W] * 0.5
        faces = (down > 0) & (fold + BAYER[ys % 4, xs % 4] * 0.2 > 0.86 + down / 260)
        far[faces, :3] = rgb("8fb4c2")
        rim(far, a, "b9d8da", 3)
        for side in (-1, 1):  # the broken faces of it, and what is still coming down off them
            for k in range(104):
                at = 742 + side * (18 + k * 0.92)
                for j in range(int(10 + k * 0.35)):
                    put(far, int(at + (rng.random() - 0.5) * 5), H - int(a[int(at) % W]) + j + 2, rgb("2b4c6b" if (j + k) % 3 else "50798f"))
        b = b + (0.5 - 0.5 * np.cos(np.pi * gone(780, 420))) * 78
        mid = fall(b, "2c5276", "5f8a99", 96)
        way = (640, 960)
        inside = lambda at, spare=0: way[0] - spare < at < way[1] + spare  # noqa: E731
        wood = blank(W, H)
        firs(rng, wood, b, 66, 15, ["1b3757", "234566", "7ea3b4"])
        clear = np.array([inside(at + (rng.random() - 0.5) * 26) for at in range(W)])
        wood[:, clear] = 0
        seen = wood[..., 3] > 0
        mid[seen] = wood[seen]
        splinters(rng, mid, b, [(way[0] - 20, way[1] + 20)], 60, 9, "1b3757", "6f98ab")
        bank_up(mid, fall(b, "2c5276", "5f8a99", 96), b, "5f8ba0")
        tracks = [(752, 262, 34), (800, 278, 54), (742, 302, 84), (850, 340, 128)]
        flattened(rng, mid, tracks, 46, "1b3757", "7ea3b4")
        for i, (px, py, wide) in enumerate(tracks):
            trodden(mid, px, py, wide, "1a3a5c", "3a6788", "93bccb", 0.03 * (-1) ** i)
        near = fall(c + gone(1240, 300) ** 0.7 * 74, "15304f", "355b77", 90)
        c = c + gone(1240, 300) ** 0.7 * 74
        wood = blank(W, H)
        firs(rng, wood, c, 128, 62, ["0c1c33", "12263f", "476c86"])
        keep = np.array([(at < 560) or 1000 < at < 1050 for at in range(W)])
        wood[:, ~keep] = 0
        seen = wood[..., 3] > 0
        near[seen] = wood[seen]
        splinters(rng, near, c, [(570, 1010), (1050, 1130)], 150, 34, "0c1c33", "476c86")
        bank_up(near, fall(c, "15304f", "355b77", 90), c, "3f6a84")
        # It was going to come down here. It did not.
        flattened(rng, near, [(1252, 350, 210)], 60, "0c1c33", "476c86")
        trodden(near, 1252, 350, 210, "0e2440", "234a68", "7fa9bc", 0.02)
    elif region == "meadow":
        # Where it slept: a bed pressed into the hills, the same night over it,
        # snow on the rim all round, and what came up in the dark underneath.
        sky = wash(640, 400, ["070d1c", "0a1526", "102334", "1a3842", "2b5150", "456d5c", "688a68", "8aa474"])
        stars(sky, rng, 260)
        moon(sky, 470, 96, 15, 5)
        a, b, c = heights(rng, 226, 64, 160), heights(rng, 168, 44, 128), heights(rng, 104, 34, 160, 0.2)
        far = fall(a, "1d3344", "3d5f57", 120)
        # Snow on the shoulders of it, coming down in the folds as far as the warmth lets it.
        ys, xs = np.mgrid[0:H, 0:W]
        down = ys - (H - a)[None, :]
        reach = 3 + smooth_noise(rng, W, 32, True)[(xs + ys // 2) % W] * 22 + smooth_noise(rng, W, 11, True)[(xs - ys // 3) % W] * 12 - 8
        snow = (down >= 0) & (down + BAYER[ys % 4, xs % 4] * 5 < reach)
        far[snow, :3] = rgb("7f9bb0")
        far[snow & (down < reach * 0.4), :3] = rgb("a9bfd0")
        firs(rng, far, a, 24, 34, ["15273a", "1d3344", "6f8a9e"])
        mid = fall(b, "142a2f", "35563f", 100)
        splinters(rng, mid, b, [(40, 420), (620, 1180)], 64, 30, "10232a", "3b5a4c")
        bank_up(mid, fall(b, "142a2f", "35563f", 100), b, "3f5f3f")
        near = fall(c, "0a181c", "1f3a2c", 90)
        for x, lean in ((70, 0.5), (330, 0.7), (560, -0.6), (840, 0.45), (1080, -0.75)):
            tree = bare_tree(rng, 96, "0c191d", lean)
            shaggy(rng, tree, ("1d3a2c", "2f5237"))
            paste(near, tree, x, H - int(c[(x + 40) % W]) - 88)
        bank_up(near, fall(c, "0a181c", "1f3a2c", 90), c, "33502f")
    elif region == "buried":
        # Not sky: the light has nowhere to come from, and is green all the way through.
        sky = wash(640, 400, ["0a2a20", "10392a", "184a34", "245f40", "35774c", "4d905a", "6ca96a", "8cbd78"])
        far = trunks(rng, "3f7a55", "64a06c", 40, 12, 70, "7db376")
        mid = trunks(rng, "235440", "468a5a", 110, 26, 56, "5c9a63")
        near = trunks(rng, "0f3127", "2a6a48", 260, 44, 44, "2f7049")
        shaggy(rng, mid, ("3f8a50", "5fae5a"))
        shaggy(rng, near, ("1f5a3c", "3f8a4a"))
    elif region == "lake":
        sky = wash(640, 400, ["030a18", "051022", "08182f", "0c2340", "123252", "1a4566"])
        far, mid, near = (cavern(rng, W, H, *shade, high, tall) for shade, high, tall in ((("0c2340", "1f4f78"), 74, 120), (("081a32", "2a6a94"), 52, 104), (("051022", "3f8fb8"), 30, 84)))
    elif region in ("caves", "undercroft"):
        deep = region == "undercroft"
        sky = wash(640, 400, ["0b0a16", "0e0d1b", "131124", "19162e", "1f1b38"] if deep else ["04101c", "061725", "0a2233", "0f3142", "154250"])
        shades = (("1c1930", "2c2745"), ("16142a", "393152"), ("0f0e1e", "4a4063")) if deep else (("0f2c40", "1d4f62"), ("0b2032", "2a7082"), ("071522", "3f9fa8"))
        far, mid, near = (cavern(rng, W, H, *shades[i], high, tall) for i, (high, tall) in enumerate(((74, 120), (52, 104), (30, 84))))
    elif region == "gorge":
        # Along the crack: its two sides, one behind the other, and at the end of it a strip of the night.
        sky = wash(640, 400, ["0a0d2c", "10153c", "1a2150", "283264", "3a4678", "4b578a"])
        stars(sky, rng, 900)
        moon(sky, 338, 96, 15, 5.0)
        far = sides(rng, 677, (150, 74), ("1a2148", "2a3465", "3d4b80"), "7183b8")
        mid = sides(rng, 735, (292, 190), ("111737", "1c2450", "2a3566"), "5568a2")
        near = sides(rng, 840, (470, 380), ("090c22", "0f1431", "182046"), "36467c")
        for image, x, wide, tone, light in ((far, 677, 190, "232c57", "4c5b90"), (mid, 735, 330, "151b3e", "36437a")):
            for k in range(5):
                strung(rng, image, x, wide, 50 + k * 84 + int(rng.random() * 30), tone, light)
    elif region == "works":
        sky = wash(640, 400, ["0f0a18", "160f20", "20152a", "301d30", "472a35", "66393a", "7d4a3c"])
        far, mid, near = machines(rng, W, H, "3a2434", "573541", 150), machines(rng, W, H, "281a2a", "4a2e3b", 104), machines(rng, W, H, "170f1d", "51333c", 58)
    elif region == "peak":
        sky = wash(640, 400, ["05051a", "0a0a2a", "12103f", "1e1a57", "30286f", "4a3b88", "6d569f", "987bb4"])
        stars(sky, rng, 700)
        aurora(sky, rng)
        a, b, c = heights(rng, 120, 80, 160), heights(rng, 74, 36, 128), heights(rng, 40, 22, 80)
        far = fall(a, "4a4491", "8a80bd", 120)
        rim(far, a, "aca4da", 3)
        mid = fall(b, "332d70", "746aa9", 80)
        near = clouds(rng, c)
    else:
        sky = wash(640, 400, ["06071c", "0b0d2c", "121541", "1c2058", "2c3270", "454b89", "6a6ca2", "9490ba"])
        stars(sky, rng, 700)
        moon(sky, 330, 84, 13)
        a, b, c = heights(rng, 150, 96, 160), heights(rng, 92, 40, 128), heights(rng, 40, 22, 80)
        far = fall(a, "4c5190", "8587b4", 130)
        rim(far, a, "a9acd6", 3)
        mid = fall(b, "343970", "7d7fae", 80)
        near = clouds(rng, c)
    return {"sky": sky, "far": far, "mid": mid, "near": near, **more}


def sides(rng, middle, half, tones, edge):
    """Both walls of a crack, from top to bottom, standing `half` as far apart at the top as at the foot."""
    image = blank(W, H)
    ys, xs = np.mgrid[0:H, 0:W]
    down = np.arange(H) / H
    apart = half[0] * (1 - down) + half[1] * down
    lines = [apart + (smooth_noise(rng, H, 74) - 0.5) * 70 + (smooth_noise(rng, H, 17) - 0.5) * 20 for _ in range(2)]
    left, right = (middle - lines[0]).astype(int)[:, None], (middle + lines[1]).astype(int)[:, None]
    wall = (xs < left) | (xs > right)
    into = np.where(xs < left, left - xs, xs - right)
    # It stands in columns, broken off at all heights, and catches what light there is on the side it comes from.
    face = smooth_noise(rng, W, 26, True)[xs] + (smooth_noise(rng, H, 40)[ys] - 0.5) * 0.7 + (smooth_noise(rng, W, 7, True)[xs] - 0.5) * 0.3
    tone = 1.5 + face * 1.5 - into / 90 - ys / H * 0.6 + (BAYER[ys % 4, xs % 4] - 0.5) * 0.7
    image[..., :3] = np.array([rgb(c) for c in tones])[np.clip(tone, 0, 2).astype(int)]
    image[wall & (into <= 2 + (BAYER[ys % 4, xs % 4] > 0.6)), :3] = rgb(edge)
    image[..., 3] = np.where(wall, 255, 0)
    return image


def strung(rng, image, middle, wide, y, tone, light):
    """A bit of bridge between the two of them, where nobody would put one."""
    a, b = middle - wide, middle + wide
    drop, sag = (rng.random() - 0.5) * 120, 14 + rng.random() * 34
    missing = rng.random(64) < 0.3
    for x in range(a, b):
        t = (x - a) / (b - a)
        at = int(y + (t - 0.5) * drop + sag * 4 * t * (1 - t))
        for up, colour in ((-9, tone), (0, tone)):
            if 0 <= at + up < H:
                image[at + up, x % W] = (*rgb(colour), 255)
        if x % 9 < 6 and not missing[(x - a) // 9 % 64] and 0 <= at and at + 3 < H:
            image[at : at + 3, x % W] = (*rgb(tone), 255)
            image[at, x % W] = (*rgb(light), 255)
        if x % 27 == 0:
            image[max(0, at - 9) : max(0, at), x % W] = (*rgb(tone), 255)


def clouds(rng, tops):
    image = blank(W, H)
    ys, xs = np.mgrid[0:H, 0:W]
    for k, colour in enumerate(("5d639c", "7a7db0", "9a9ac4")):
        line = heights(rng, 176 - k * 40, 26, 64, 0.8) + tops * 0.2
        down = ys - (H - line)[None, :]
        seen = (down > 0) & (np.clip(down / 9, 0, 1) > BAYER[ys % 4, xs % 4])
        image[seen] = (*rgb(colour), 255)
    return image


def shaggy(rng, image, mosses):
    """Moss on the upper side of every bough, and hanging in threads from under it."""
    tall, wide = image.shape[:2]
    wood = image[..., 3] > 0
    tops = np.argwhere(wood & ~np.roll(wood, 1, axis=0))
    for y, x in tops:
        if rng.random() < 0.6:
            image[max(y - 1, 0) : y + 1, x] = (*rgb(mosses[int(rng.random() * len(mosses))]), 255)
    unders = np.argwhere(wood & ~np.roll(wood, -1, axis=0))
    for y, x in unders:
        if rng.random() < 0.13:
            for k in range(1, 3 + int(rng.random() * 11)):
                if y + k < tall and not wood[y + k, x]:
                    image[y + k, x] = (*rgb(mosses[0]), 255)


def green_tree(rng, tall):
    """One that was lain on, and grew anyway: bent over, bare for the most part, and what is green on it is not leaves."""
    image = bare_tree(rng, tall, "2b2a33", 0.3, 2.2)
    wood = image[..., 3] > 0
    lit = wood & ~np.roll(wood, 1, axis=1)
    image[lit, :3] = rgb("4d4a50")
    shaggy(rng, image, ("35532f", "4f6d38", "71833f"))
    high, wide = image.shape[:2]
    ys, xs = np.mgrid[0:high, 0:wide]
    ends = np.argwhere(wood & (ys < high * 0.62))
    leaves = ramp("1b3329", "2a4a30", "3f6236", "61793b", "8b9549")
    for _ in range(11):
        y, x = ends[int(rng.random() * len(ends))]
        r = tall * (0.045 + rng.random() * 0.05)
        far = np.hypot((xs - x) * 0.62, ys - y) + (BAYER[ys % 4, xs % 4] - 0.5) * 3
        shade = np.clip(2.4 - (ys - y) / r * 1.7 + (BAYER[ys % 4, xs % 4] - 0.5) * 1.6, 0, 4).astype(int)
        there = far < r
        image[there, :3] = leaves[shade][there]
        image[there, 3] = 255
    return image


# --- The mountain ---------------------------------------------------------


HEAVE = (4, 13)  # wide and tall, in tiles: the most of it is in the ground


def heave(level):
    """A piece of the mountain's back that comes up as it breathes, of the same stuff as the ground there."""
    wide, tall = HEAVE
    rows = [" " * (wide + 8)] * 4 + ["    " + "#" * wide + "    "] * (tall + 4)
    ground_, _ = ground(replace(level, slug="heave", rows=rows, keys={"name": level.name, "region": level.region}, hazards=[], exits=[], meets=[], rooms=[], hollows=[], boles=[]))
    return ground_[3 * TILE : (4 + tall) * TILE, 4 * TILE : (4 + wide) * TILE]


def colossus():
    """A mountain, if it is not looked at for long: a back, shoulders, a bowed head, and dead trees on the crown of it."""
    wide, tall = 736, 432
    rng = np.random.default_rng(77)
    x = np.arange(wide)
    bump = lambda at, high, half: high * np.exp(-(((x - at) / half) ** 2))  # noqa: E731
    line = np.maximum(bump(300, 236, 190) + bump(170, 40, 60) + bump(560, 60, 90), bump(452, 278, 70))
    line = np.maximum(line, bump(250, 262, 92)) * np.clip(np.minimum(x, wide - 1 - x) / 60, 0, 1)
    line += ((smooth_noise(rng, wide, 22) - 0.5) * 20 + (smooth_noise(rng, wide, 7) - 0.5) * 8) * np.clip(line / 80, 0, 1)
    image = blank(wide, tall)
    for at, lean, high in ((422, 0.42, 150), (478, -0.38, 140)):
        tree = bare_tree(rng, high, "56628f", lean)
        paste(image, tree, at - tree.shape[1] // 2, tall - int(line[at]) - high + 10)
    ys, xs = np.mgrid[0:tall, 0:wide]
    up = tall - ys
    solid = up <= line[None, :]
    dither = BAYER[ys % 4, xs % 4]
    # Folds run down from the ridge, lit from the moon's side.
    fold = smooth_noise(rng, wide * 2, 26)[(xs + up // 3) % (wide * 2)] + smooth_noise(rng, wide * 2, 9)[(xs + up // 2) % (wide * 2)] * 0.45
    deep = line[None, :] - up
    tones = ramp("525e93", "5d699f", "6d79ad")
    body = tones[np.clip(np.floor(fold * 1.7 + dither * 0.9), 0, 2).astype(int)]
    image[solid, :3] = body[solid]
    white = solid & (deep < fold * 34 - 6) & (up > 110)
    image[white, :3] = rgb("aab6da")
    image[white & (deep < 4), :3] = rgb("cdd7f0")
    mist = np.clip(1 - up / 210, 0, 1)
    mist = np.floor(mist * 8 + dither) / 8
    faded = image[..., :3] * (1 - mist[..., None]) + np.array(rgb("8f9cc4")) * mist[..., None]
    image[solid, :3] = faded[solid].astype(np.uint8)
    image[solid, 3] = 255
    return image


def looming():
    """The same mountain from beside it: a bowed head and as much neck as goes by, with the dead trees on it."""
    wide, tall, crown = 432, 1088, 176
    rng = np.random.default_rng(78)
    ys, xs = np.mgrid[0:tall, 0:wide]
    down = ys - crown
    half = 196 * np.clip(np.maximum(down[:, 0], 0) / 250, 0, 1) ** 0.44
    left = wide / 2 - half + (smooth_noise(rng, tall, 40) - 0.5) * 34 + (smooth_noise(rng, tall, 9) - 0.5) * 12
    right = wide / 2 + half + (smooth_noise(rng, tall, 46) - 0.5) * 34 + (smooth_noise(rng, tall, 9) - 0.5) * 12
    solid = (down >= 0) & (xs > left[:, None]) & (xs < right[:, None])
    image = blank(wide, tall)
    for at, lean, high in ((150, 0.44, 200), (278, -0.4, 188)):
        tree = bare_tree(rng, high, "262d58", lean)
        paste(image, tree, at - tree.shape[1] // 2, crown + 30 - high)
    dither = BAYER[ys % 4, xs % 4]
    fold = smooth_noise(rng, wide * 4, 30)[(xs + down // 3) % (wide * 4)] + smooth_noise(rng, wide * 4, 9)[(xs + down // 2) % (wide * 4)] * 0.5
    crag = smooth_noise(rng, tall * 2, 34)[(ys + xs // 4) % (tall * 2)] * 0.55
    lit = (xs - left[:, None]) / np.maximum(right - left, 1)[:, None]
    tones = ramp("1c2148", "252b58", "30386a", "3e487f", "4e5a94")
    image[solid, :3] = tones[np.clip(np.floor((fold + crag) * 1.7 + (1 - lit) * 1.3 + dither * 0.9 - 0.4), 0, 4).astype(int)][solid]
    deep = np.where(solid, np.cumsum(solid, axis=0), 0)
    white = solid & (deep < 10 + fold * 38)
    # And in patches down one side of every fold.
    slope = fold + crag * 1.6 + smooth_noise(rng, tall, 60)[:, None] * 0.7
    white |= solid & (down > 60) & (slope + dither * 0.16 > 1.72)
    image[white, :3] = rgb("8d9ace")
    image[white & (deep < 5), :3] = rgb("c6d1ef")
    pit = np.minimum(*(np.hypot((xs - at) / 62, (down - 226) / 30) for at in (138, 294)))
    image[solid & (pit < 1 - dither * 0.35), :3] = tones[0]
    image[solid, 3] = 255
    # What grows on it was grown before it got up, and is as tall as a house.
    for _ in range(210):
        x, y = int(rng.random() * wide), int(crown + 70 + rng.random() ** 0.8 * (tall - crown - 150))
        high = int(20 + rng.random() * 22)
        if not solid[y, max(0, x - 8)] or not solid[y, min(wide - 1, x + 8)] or solid[y - high, x] and min(np.hypot((x - at) / 84, (y - high / 2 - crown - 222) / 62) for at in (138, 294)) < 1:
            continue
        for k in range(high):
            reach = 0.8 + k * 0.24 + (k % 7) * 0.5
            for j in range(-int(reach), int(reach) + 1):
                put(image, x + j, y - high + k, rgb("b3c0e6") if j < -reach + 2 and k % 7 > 3 else rgb("141a3a" if j > 0 else "1b2249"))
    out = np.clip((tall - ys) / 120, 0, 1)
    image[..., 3] = np.where(out + dither * 0.3 > 0.55, image[..., 3], 0)
    return image


def cloud():
    """A bank of it, to fall through."""
    wide, tall = 704, 224
    rng = np.random.default_rng(79)
    ys, xs = np.mgrid[0:tall, 0:wide]
    much = np.zeros((tall, wide))
    for _ in range(170):
        x, y = rng.random() * wide, tall / 2 + rng.normal() * tall * 0.17
        r = (26 + rng.random() * 46) * (1 - abs(x / wide - 0.5) * 0.9)
        much = np.maximum(much, 1 - np.hypot((xs - x) / 1.7, ys - y) / r + (tall / 2 - y) / tall * 0.2)
    dither = BAYER[ys % 4, xs % 4]
    tones = ramp("6f7db4", "8794c4", "a3aed6", "c0c9e8")
    image = blank(wide, tall)
    image[..., :3] = tones[np.clip(np.floor(1.2 + (tall / 2 - ys) / tall * 3.4 + much * 1.6 + dither), 0, 3).astype(int)]
    side = np.clip(np.minimum(np.minimum(xs, wide - 1 - xs) / 60, np.minimum(ys, tall - 1 - ys) / 20), 0, 1)
    image[..., 3] = (np.floor(np.clip(much * 2.6, 0, 1) * side * 4 + dither) / 4 * 235).clip(0, 235).astype(np.uint8)
    return image


LIP_CUTS = (-2, 2.5, 5, 7.5)  # where it comes apart, in tiles from where it starts


def lip(level):
    """The ground that is to come down, in the pieces it does it in: exactly as it was drawn, but for the breaks."""
    x, y, wide, depths = (level.lip[k] for k in ("x", "y", "wide", "depths"))
    rows = [list(row) for row in level.rows]
    for i, deep in enumerate(depths):
        for k in range(deep):
            rows[level.height - y + k][x + i] = "#"
    image, bumps = ground(replace(level, rows=["".join(row) for row in rows]))
    tall = (max(depths) + 1) * TILE
    top = (level.height - y - 1) * TILE + TILE // 2
    out = {}
    rng = np.random.default_rng(80)
    jag = [(smooth_noise(rng, tall, 14) - 0.5) * 18 for _ in LIP_CUTS]
    under = (smooth_noise(rng, level.width * TILE, 9) * 10).astype(int)
    for i, start in enumerate(LIP_CUTS):
        end = LIP_CUTS[i + 1] if i + 1 < len(LIP_CUTS) else wide + 0.5
        a, b = int((x + start - 0.5) * TILE), int((x + end + 0.5) * TILE)
        piece, bump = image[top : top + tall, a:b].copy(), bumps[top : top + tall, a:b].copy()
        ys, xs = np.mgrid[0:tall, a:b]
        keep = xs >= (x + start) * TILE + (jag[i][:, None] if i else 0)
        if i + 1 < len(LIP_CUTS):
            keep &= xs < (x + end) * TILE + jag[i + 1][:, None]
        # What is under it hangs in rags, and not in steps.
        column = np.clip(xs // TILE - x, 0, wide - 1)
        keep &= ys + TILE // 2 - TILE < np.array(depths)[column] * TILE - under[xs]
        piece[..., 3] = np.where(keep, piece[..., 3], 0)
        out[f"lip-{i}"], out[f"lip-{i}_n"] = piece, bump
    return out


def shallow(level):
    """The rooms so near the top of the ground that it is seen what they are dug in, and those that one comes into from outside, by number."""
    in_one = lambda x, y: any(a <= x < a + w and b <= y < b + h for a, b, w, h in (c["box"] for c in level.chambers))  # noqa: E731
    out = []
    outside = {room for a, b, *_ in doors.ways(level) if min(a, b) < 0 for room in (a, b)}
    for i, c in enumerate(level.chambers):
        x, y, w, h = c["box"]
        top = level.height - 1 - round(y + h)
        thin = [any(level.rows[top - up][at] not in "#%|" and not in_one(at, y + h + up) for up in range(3)) for at in range(math.floor(x), math.ceil(x + w))]
        if i in outside or sum(thin) * 2 > len(thin) or in_a_bole(level, x, y):
            out.append(i)
    return out


def lids(level):
    """The ground as it would be if they were not there, with a tile of it round each."""
    out = {}
    for i in shallow(level):
        x, y, w, h = (round(v) for v in level.chambers[i]["box"])
        rows = [list(row) for row in level.rows]
        for up in range(y, y + h):
            rows[level.height - 1 - up][x : x + w] = "%#"[not in_a_bole(level, x, y)] * w
        image, bumps = ground(replace(level, rows=["".join(row) for row in rows]))
        for r, row in enumerate(rows):  # whoever is by the way in is not behind it
            for at in (x - 1, x + w):
                if 0 <= at < level.width and row[at] not in "#%|":
                    image[r * TILE : (r + 1) * TILE, at * TILE : (at + 1) * TILE] = 0
        for up in range(y - 1, y + h + 1):  # and what is round it may be the wall of another
            for at in range(max(x - 1, 0), min(x + w + 1, level.width)):
                if doors.room_at(level, at, up) not in (-1, i):
                    r = level.height - 1 - up
                    image[r * TILE : (r + 1) * TILE, at * TILE : (at + 1) * TILE] = 0
        # One at the edge of the map has its last tile once more.
        image, bumps = (np.pad(p, ((0, 0), (TILE, TILE), (0, 0)), mode="edge") for p in (image, bumps))
        cut = np.s_[(level.height - y - h - 1) * TILE : (level.height - y + 1) * TILE, x * TILE : (x + w + 2) * TILE]
        out[f"lid-{level.number}-{i}"], out[f"lid-{level.number}-{i}_n"] = image[cut], bumps[cut]
    return out


def eye():
    """One of its eyes: a long pale slit, with a glow round it."""
    image = blank(48, 24)
    ys, xs = np.mgrid[0:24, 0:48]
    far = np.hypot((xs - 23.5) / 20, (ys - 11.5) / 9)
    image[..., :3] = (214, 236, 255)
    glow = np.clip(1 - far, 0, 1) ** 1.6 * 0.6
    image[..., 3] = (np.floor(glow * 8 + BAYER[ys % 4, xs % 4]) / 8 * 255).astype(np.uint8)
    core = np.hypot((xs - 23.5) / 9, (ys - 11.5) / 2.8) < 1
    image[core] = (255, 255, 255, 255)
    return image


def vignette():
    """The dark at the edges of what can be seen."""
    image = blank(320, 180)
    ys, xs = np.mgrid[0:180, 0:320]
    far = np.hypot((xs - 159.5) / 205, (ys - 89.5) / 128)
    dark = np.clip((far - 0.55) / 0.6, 0, 1) ** 1.5 * 0.85
    image[..., :3] = rgb("04040f")
    image[..., 3] = (np.floor(dark * 24 + BAYER[ys % 4, xs % 4]) / 24 * 255).astype(np.uint8)
    return image


def frost_edge():
    """The cold coming in from the edges, when there is next to nothing left to keep it out."""
    w, h = 320, 180
    rng = np.random.default_rng(12)
    image = blank(w, h)
    ys, xs = np.mgrid[0:h, 0:w]
    far = np.hypot((xs - 159.5) / 188, (ys - 89.5) / 112)
    haze = np.clip((far - 0.72) / 0.6, 0, 1) ** 1.4 * 0.8
    image[..., :3] = rgb("a9d2ff")
    image[..., 3] = (np.floor(haze * 16 + BAYER[ys % 4, xs % 4]) / 16 * 255).clip(0, 255).astype(np.uint8)

    def fern(x, y, way, long_, deep):
        for k in range(int(long_)):
            x, y, way = x + math.cos(way), y + math.sin(way), way + (rng.random() - 0.5) * 0.16
            if not (0 <= x < w and 0 <= y < h):
                return
            image[int(y), int(x)] = (*rgb("f2f9ff" if deep == 0 else "cfe6ff"), int(235 - 150 * k / long_))
            if deep < 2 and k % 5 == 3:
                for side in (-1, 1):
                    fern(x, y, way + side * 1.0, (long_ - k) * 0.42, deep + 1)

    for k in range(64):
        turn = 2 * math.pi * (k + rng.random()) / 64
        x, y = np.clip(159.5 + 260 * math.cos(turn), 0, w - 1), np.clip(89.5 + 150 * math.sin(turn), 0, h - 1)
        corner = min(1.0, math.hypot((x - 159.5) / 160, (y - 89.5) / 90) - 0.55)
        fern(x, y, math.atan2(89.5 - y, 159.5 - x) + (rng.random() - 0.5) * 0.9, 14 + 46 * corner * rng.random() + 14 * corner, 0)
    return image


__all__ = ["EMBER", "ICE", "ellipse", "outline"]
