"""Draws every picture in the game.

Nothing here is painted by hand and nothing is downloaded: run
`python3 tools/build.py` and the same pixels come out again.
"""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from pixels import (TILE, blank, depth_in, ellipse, line, outline, paste, picture, put, ramp, rect, rgb, save,
                    smooth_noise, stones, strip)

NIGHT = rgb("141329")
EMBER = {"w": rgb("fff3c4"), "y": rgb("ffce5c"), "o": rgb("ff8a3d"), "r": rgb("d9432f"), "d": rgb("7c2434")}
ICE = {"w": rgb("f4fdff"), "l": rgb("c4ecf7"), "m": rgb("86c9e6"), "b": rgb("4f8fc4"), "d": rgb("335f9a")}

REGIONS = {
    "frostwood": dict(
        rock=ramp("171731", "1f2142", "2a3058", "394370", "4e5c8c", "6d7dab"), snow=ramp("8fa6d4", "c3d6f1", "f2f8ff"),
        wall=ramp("151630", "1b1e3d", "22284b"), stone=11, stretch=0.8),
    "caves": dict(
        rock=ramp("0d1a2c", "12263c", "19374f", "235067", "357184", "5a9aa4"), snow=ramp("5fa9bd", "9adbe0", "dcfbf5"),
        wall=ramp("0b1626", "0f2034", "142b42"), stone=13, stretch=1.25),
    "works": dict(
        rock=ramp("1c1422", "2a1c2e", "40293a", "5b3a45", "7d5350", "a77661"), snow=ramp("8a90b8", "bcc6e2", "eef3ff"),
        wall=ramp("17111f", "20182a", "2b2035"), stone=0, stretch=1.0),
    "peak": dict(
        rock=ramp("16122e", "20193f", "2f2757", "443a76", "61559a", "8b7fc0"), snow=ramp("9c9adb", "cfcdf5", "fbf6ff"),
        wall=ramp("130f27", "1b1535", "241d45"), stone=14, stretch=0.7),
}


# --- The ground -----------------------------------------------------------


def ground(level):
    """A whole level's ground as one picture, and its normal map."""
    look = REGIONS[level.region]
    rng = np.random.default_rng(1000 + level.number)
    margin = 0
    width, height = level.width * TILE, level.height * TILE
    solid = np.array([[ch == "#" for ch in row] for row in level.rows])
    mask = np.repeat(np.repeat(solid, TILE, 0), TILE, 1)
    round_corners(mask, solid)
    padded = np.pad(mask, 40, mode="edge")
    padded[:40] = False
    depth = depth_in(padded, 34)[40:-40, 40:-40]
    if look["stone"]:
        which, edge, lean = stones(rng, width, height, look["stone"], look["stretch"])
        tone = rng.random(which.max() + 1)[which]
        seam = edge < 0.13
        bevel = np.clip(-(lean[..., 0] + lean[..., 1] * 1.6), -1, 1)
    else:
        tone, seam, bevel, lean = brickwork(rng, width, height)
    shade = 3.3 - depth * 0.115 + (tone - 0.5) * 1.1 + bevel * 0.85
    shade = np.where(seam, shade - 1.2, shade)
    shade = np.where(depth <= 1, shade + 0.6, shade)
    speckle = rng.random(mask.shape)
    shade += np.where(speckle > 0.965, 0.7, 0.0)
    index = np.clip(np.floor(shade), 0, 5).astype(int)
    image = blank(width, height)
    image[..., :3] = look["rock"][index]
    image[..., 3] = np.where(mask, 255, 0)
    normal = np.zeros((height, width, 3))
    fade = np.clip(1.2 - depth / 26, 0.0, 1.0)
    normal[..., 0] = np.clip(lean[..., 0] * 0.9, -0.6, 0.6) * fade
    normal[..., 1] = np.clip(-lean[..., 1] * 0.9, -0.6, 0.6) * fade
    snow(image, normal, level, solid, look, rng)
    spikes(image, normal, level)
    normal[..., 2] = np.sqrt(np.clip(1 - normal[..., 0] ** 2 - normal[..., 1] ** 2, 0.1, 1))
    bumps = blank(width, height)
    bumps[..., :3] = np.round(normal * 127 + 128).astype(np.uint8)
    bumps[..., 3] = 255
    del margin
    return image, bumps


def brickwork(rng, width, height):
    """Riveted plates and old brick, for the works."""
    ys, xs = np.mgrid[0:height, 0:width]
    row = ys // 8
    shifted = xs + (row % 2) * 8
    which = row * 4096 + shifted // 16
    tones = rng.random(int(which.max()) + 1)
    seam = (ys % 8 == 7) | (shifted % 16 == 15)
    bevel = np.where((ys % 8 == 0) | (shifted % 16 == 0), 0.8, 0.0)
    lean = np.zeros((height, width, 2))
    lean[..., 0] = np.where(shifted % 16 == 0, -0.5, np.where(shifted % 16 == 14, 0.5, 0))
    lean[..., 1] = np.where(ys % 8 == 0, -0.5, np.where(ys % 8 == 6, 0.5, 0))
    return tones[which], seam, bevel, lean


def round_corners(mask, solid):
    bites = [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 1)]
    rows, columns = solid.shape

    def there(r, c):
        return bool(solid[min(max(r, 0), rows - 1), min(max(c, 0), columns - 1)]) and r >= 0

    for r in range(rows):
        for c in range(columns):
            if not solid[r, c]:
                continue
            for dy in (-1, 1):
                for dx in (-1, 1):
                    if there(r + dy, c) or there(r, c + dx):
                        continue
                    for x, y in bites[: 6 if dy > 0 else 3]:
                        mask[r * TILE + (y if dy < 0 else 15 - y), c * TILE + (x if dx < 0 else 15 - x)] = False


def snow(image, normal, level, solid, look, rng):
    """What has settled on everything that faces the sky."""
    works = level.region == "works"
    thick = smooth_noise(rng, level.width * TILE, 9) * (2.6 if works else 4.2) + (1.2 if works else 2.2)
    if level.region == "caves":
        thick = thick * 0.6 + 0.6
    drip = smooth_noise(rng, level.width * TILE, 4)
    for r in range(level.height):
        for c in range(level.width):
            if not solid[r, c] or level.at(c, r - 1) in "#=" or (r and solid[r - 1, c]):
                continue
            left = c == 0 or solid[r, c - 1]
            right = c == level.width - 1 or solid[r, c + 1]
            for i in range(TILE):
                x = c * TILE + i
                edge = min(i if not left else 9, 15 - i if not right else 9)
                deep = int(thick[x] + (3 if drip[x] > 0.72 else 0) - max(0, 2 - edge))
                top = r * TILE + (1 if edge < 1 else 0)
                for k in range(-1 if edge > 1 else 0, max(deep, 1)):
                    if top + k < 0:
                        continue
                    colour = look["snow"][2 if k < deep * 0.55 else (1 if k < deep - 1 else 0)]
                    put(image, x, top + k, tuple(int(v) for v in colour))
                    normal[top + k, x] = (0, 0.45, 0)


def spikes(image, normal, level):
    """Icicles, as bright as the ground is dark: they should never surprise."""
    for r, row in enumerate(level.rows):
        for c, ch in enumerate(row):
            if ch not in "^v<>":
                continue
            tile = blank(TILE, TILE)
            for k, (at, tall) in enumerate([(3, 8), (8, 11), (13, 7)] if (c + r) % 2 else [(2, 7), (7, 9), (12, 11)]):
                for y in range(tall):
                    half = (tall - y) / tall * 2.6
                    for x in range(math.floor(at - half), math.ceil(at + half)):
                        side = x + 0.5 - at
                        colour = ICE["w"] if side < -half * 0.2 else (ICE["l"] if side < half * 0.45 else ICE["b"])
                        put(tile, x, 15 - y, colour)
            outline(tile, rgb("28427a"))
            if ch == "v":
                tile = tile[::-1]
            if ch == ">":
                tile = np.rot90(tile, -1)
            if ch == "<":
                tile = np.rot90(tile, 1)
            paste(image, tile, c * TILE, r * TILE)
            del normal, k
            normal = np.zeros((1, 1, 3))


# --- Behind the ground ----------------------------------------------------


def backing(level):
    """Dim ground behind the play: the far wall of a cave, or of the works."""
    look = REGIONS[level.region]
    rng = np.random.default_rng(2000 + level.number)
    outdoors = level.region in ("frostwood", "peak")
    if outdoors and not level.under:
        return None
    width, height = level.width * TILE // 2, level.height * TILE // 2
    if look["stone"]:
        which, edge, lean = stones(rng, width, height, 17, 1.4)
        tone = rng.random(which.max() + 1)[which]
        shade = 1.1 + (tone - 0.5) * 1.5 - (lean[..., 0] + lean[..., 1]) * 0.6 - np.where(edge < 0.1, 1.0, 0)
    else:
        ys, xs = np.mgrid[0:height, 0:width]
        row = ys // 6
        shifted = xs + (row % 2) * 6
        which = row * 4096 + shifted // 12
        tone = rng.random(int(which.max()) + 1)[which]
        shade = 0.9 + tone * 1.0 - np.where((ys % 6 == 5) | (shifted % 12 == 11), 1.0, 0)
    image = blank(width, height)
    image[..., :3] = look["wall"][np.clip(np.floor(shade), 0, 2).astype(int)]
    if outdoors:
        for x, y, w, h in level.under:
            top = level.height - y - h
            image[top * TILE // 2 : (top + h) * TILE // 2, x * TILE // 2 : (x + w) * TILE // 2, 3] = 255
        return image
    # Holes to the dark behind, so it reads as a wall and not as a curtain.
    a = smooth_noise(rng, width, 60)[None, :] + smooth_noise(rng, height, 34)[:, None]
    b = smooth_noise(rng, width, 17)[None, :] * 0.5 + smooth_noise(rng, height, 13)[:, None] * 0.5
    image[..., 3] = np.where(a * 0.7 + b * 0.5 > 0.93, 0, 255)
    return image


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def gradient(width, height, colours):
    colours = np.array([rgb(c) for c in colours])
    ys, xs = np.mgrid[0:height, 0:width]
    at = ys / height * (len(colours) - 1) + (BAYER[ys % 4, xs % 4] - 0.5) * 0.9
    image = blank(width, height)
    image[..., :3] = colours[np.clip(np.floor(at + 0.5), 0, len(colours) - 1).astype(int)]
    image[..., 3] = 255
    return image


def ridge(rng, width, height, low, high, step, colour, cap=None, rough=0.35):
    """Mountains that meet themselves at the ends: peaks of all sizes, snowed on where they are high."""
    tops = np.full(width, float(low))
    for scale, tall in ((1.0, 1.0), (0.55, 0.72), (0.3, 0.5)):
        x = rng.random() * step
        while x < width:
            peak = low + (high - low) * tall * (0.6 + rng.random() * 0.4)
            left, right = 0.75 + rng.random() * 0.5, 0.75 + rng.random() * 0.5
            for i in range(-width // 2, width // 2):
                fall = -i * left if i < 0 else i * right
                at = int(x + i) % width
                tops[at] = max(tops[at], peak - fall)
            x += step * scale * (0.7 + rng.random() * 0.9)
    tops += (smooth_noise(rng, width, 6, True) - 0.5) * 14 * rough + (smooth_noise(rng, width, 2, True) - 0.5) * 3
    tops = (height - tops).astype(int)
    image = blank(width, height)
    ragged = smooth_noise(rng, width, 4, True) * 9
    for x in range(width):
        image[tops[x] :, x] = (*rgb(colour), 255)
        if cap:
            up = height - tops[x] - low
            deep = int(max(0, up * 0.55 - 8) + ragged[x] * min(1, up / 40))
            lit = tops[(x + 4) % width] <= tops[x - 4]
            image[tops[x] : tops[x] + deep, x] = (*rgb(cap[0] if lit else cap[1]), 255)
    return image


def pine(tall, colours, rng):
    """A pine under snow: colours dark, mid, snow."""
    wide = int(tall * 0.52) | 1
    image = blank(wide + 2, tall)
    middle = wide // 2 + 1
    rect(image, middle - 1, tall - tall // 7, 2 if tall > 30 else 1, tall // 7, rgb(colours[0]))
    tiers = max(3, tall // 13)
    top = 0
    for tier in range(tiers):
        deep = int((tall * 0.92 - top) / (tiers - tier) * 1.0) + 2
        half = (tier + 1) / tiers * wide / 2
        for y in range(deep):
            across = half * (0.25 + 0.75 * y / deep) if tier else half * y / deep
            for x in range(-math.ceil(across), math.ceil(across) + 1):
                if abs(x) > across + 0.3:
                    continue
                colour = colours[1] if x < across * 0.25 else colours[0]
                if len(colours) > 2 and y < deep * 0.45 + rng.random() * 2 and abs(x) > across * 0.15 - (tier == 0) and x < across * 0.6:
                    colour = colours[2]
                put(image, middle + x, top + y, rgb(colour))
        top += deep - 3
    return image


def wood(rng, width, height, tall, gap, colours, floor):
    image = blank(width, height)
    rect(image, 0, height - floor, width, floor, rgb(colours[0]))
    x = 0
    while x < width:
        h = int(tall * (0.65 + rng.random() * 0.5))
        tree = pine(h, colours, rng)
        for at in (x, x - width):
            paste(image, tree, at, height - floor - h + 4)
        x += int(gap * (0.6 + rng.random() * 0.9))
    return image


def backdrop(region):
    """A sky and three strips, furthest first, each as wide as the last and meeting itself."""
    rng = np.random.default_rng({"frostwood": 31, "caves": 32, "works": 33, "peak": 34}[region])
    W, H = 640, 288
    if region == "frostwood":
        sky = gradient(640, 400, ["0f1233", "161b45", "20285c", "2f3a78", "4b4f93", "7a68a6", "b286ae", "dfa9ae"])
        stars(sky, rng, 260)
        crescent(sky, 408, 140, 15)
        return [sky, ridge(rng, W, H, 118, 212, 150, "5a5d9c", ("b9b6dc", "8d8dc2")),
                wood(rng, W, H, 74, 17, ["2f3a6e", "394681", "6f80b8"], 74),
                wood(rng, W, H, 118, 36, ["1b2149", "232b59", "4a5a92"], 34)]
    if region == "peak":
        sky = gradient(640, 400, ["0a0b26", "0e1032", "141641", "1d1f55", "2b2a6c", "443986", "6b4d9a", "a067a8"])
        stars(sky, rng, 420)
        aurora(sky, rng)
        return [sky, ridge(rng, W, H, 90, 200, 150, "4b4390", ("a7a0e0", "7d74c4")),
                ridge(rng, W, H, 60, 150, 110, "332c6c", ("8a80cf", "5d53a5")),
                clouds(rng, W, H)]
    if region == "caves":
        sky = gradient(640, 400, ["081120", "0a1526", "0c1a2e", "0e2137", "102840", "123049"])
        return [sky, cavern(rng, W, H, "12304a", "1a4460", 40, 86), cavern(rng, W, H, "0f2539", "2a6d84", 30, 66),
                cavern(rng, W, H, "0b1a2b", "3f9fb0", 24, 44)]
    sky = gradient(640, 400, ["120d1c", "181022", "20152a", "2b1b32", "38233a", "482d40"])
    return [sky, machines(rng, W, H, "2d1d33", "3a2640", 100), machines(rng, W, H, "231729", "3f2a3d", 74),
            machines(rng, W, H, "18101f", "4a2f3c", 46)]


def crescent(image, cx, cy, r):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if math.hypot(x - cx, y - cy) <= r and math.hypot(x - cx + r * 0.42, y - cy + r * 0.3) > r * 0.86:
                put(image, x, y, rgb("f6f0dc" if math.hypot(x - cx, y - cy) < r - 2 else "d6cfd6"))


def stars(image, rng, count):
    for _ in range(count):
        x, y = int(rng.integers(image.shape[1])), int(rng.random() ** 1.5 * image.shape[0] * 0.7)
        put(image, x, y, rgb("dfe6ff" if rng.random() > 0.7 else "7f8bc4"))


def aurora(image, rng):
    h, w = image.shape[:2]
    for band, (colour, base) in enumerate([("3de0b0", 128), ("4fb6e8", 160), ("a06be0", 196)]):
        wave = smooth_noise(rng, w, 46) * 34 + smooth_noise(rng, w, 13) * 7
        bright = smooth_noise(rng, w, 7) * 0.6 + smooth_noise(rng, w, 31) * 0.6
        for x in range(w):
            foot = int(base + wave[x])
            tall = 44 + int(bright[x] * 34)
            for k in range(tall):
                y = foot - k
                strong = (1 - k / tall) * bright[x] * (0.75 if k > 2 else 0.4)
                if 0 <= y < h and strong > BAYER[y % 4, x % 4] * 0.9:
                    image[y, x, :3] = (image[y, x, :3] * 0.62 + np.array(rgb(colour)) * 0.38).astype(np.uint8)
        del band


def clouds(rng, W, H):
    image = blank(W, H)
    for depth, colour in enumerate(["3b3479", "544a98", "7a6fbd"]):
        top = smooth_noise(rng, W, 40, True) * 16 + np.abs(np.sin(np.arange(W) / W * 2 * np.pi * (9 + depth * 4))) * 7
        for x in range(W):
            image[H - 62 + depth * 15 - int(top[x]) :, x] = (*rgb(colour), 255)
    return image


def cavern(rng, W, H, dark, light, high, tall):
    image = blank(W, H)
    for up in (True, False):
        edge = smooth_noise(rng, W, 48, True) * 26 + smooth_noise(rng, W, 11, True) * 9
        x = 0
        while x < W:
            wide, long_ = int(rng.integers(7, 20)), tall * (0.4 + rng.random() * 0.8)
            for i in range(-wide, wide + 1):
                edge[(x + i) % W] = max(edge[(x + i) % W], long_ * (1 - abs(i) / wide) ** 1.6 + 6)
            x += int(rng.integers(26, 70))
        for x in range(W):
            deep = int(high + edge[x])
            if up:
                image[: deep, x] = (*rgb(dark), 255)
            else:
                image[H - deep :, x] = (*rgb(dark), 255)
            y = deep - 1 if up else H - deep
            if edge[x] > edge[x - 1]:
                image[y - (2 if up else 0) : y + (0 if up else 3), x] = (*rgb(light), 255)
    # Crystals standing in the floor, which catch what light there is.
    for _ in range(9):
        x, y = int(rng.integers(12, W - 12)), H - high - int(rng.integers(8, 24))
        for lean in (-0.5, 0.0, 0.55):
            long_ = int(rng.integers(12, 26))
            for k in range(long_):
                half = 2.2 * min(1, (long_ - k) / 6)
                for i in range(-2, 3):
                    if abs(i) <= half:
                        put(image, x + lean * k + i, y - k + 12, rgb(light if i < 0 else dark) if i else rgb(light))
    return image


def machines(rng, W, H, dark, light, high):
    image = blank(W, H)
    rect(image, 0, H - high, W, high, rgb(dark))
    x = 4
    while x < W - 40:
        kind = int(rng.integers(4))
        if kind == 0:  # a stack
            tall = int(high * 0.5 + rng.integers(40, 100))
            wide = int(rng.integers(12, 20))
            rect(image, x, H - high - tall, wide, tall, rgb(dark))
            rect(image, x - 2, H - high - tall, wide + 4, 5, rgb(dark))
            rect(image, x + 1, H - high - tall + 6, 1, tall, rgb(light))
            for k in range(14, tall, 22):
                rect(image, x, H - high - tall + k, wide, 1, rgb(light))
            x += wide
        elif kind == 1:  # a wheel
            r = int(rng.integers(18, 34))
            cx, cy = x + r, H - high - r // 2
            for y in range(cy - r - 4, cy + r + 4):
                for px in range(cx - r - 4, cx + r + 4):
                    far = math.hypot(px + 0.5 - cx, y + 0.5 - cy)
                    turn = math.atan2(y + 0.5 - cy, px + 0.5 - cx)
                    tooth = r + (3 if math.cos(turn * 12) > 0 else 0)
                    if r * 0.72 < far < tooth or far < r * 0.2 or (far < r and abs(math.sin(turn * 2.5)) < 0.13):
                        put(image, px, y, rgb(light if r * 0.72 < far < r * 0.76 else dark))
            x += 2 * r
        elif kind == 2:  # a shed
            wide, tall = int(rng.integers(40, 70)), int(rng.integers(24, 50))
            for i in range(wide):
                rise = tall + (i % 20) // 2
                rect(image, x + i, H - high - rise, 1, rise, rgb(dark))
            for i in range(6, wide - 8, 12):
                rect(image, x + i, H - high - tall + 12, 5, 7, rgb(light))
            x += wide
        else:  # pipes
            for k in range(3):
                y = H - high - 10 - k * 9
                rect(image, x, y, 46, 4, rgb(dark))
                rect(image, x, y, 46, 1, rgb(light))
                rect(image, x + 6 + k * 14, y - 1, 3, 6 + k * 9, rgb(dark))
            x += 46
        x += int(rng.integers(4, 26))
    for k in range(3):  # and pipes overhead
        rect(image, 0, 26 + k * 17 + high // 6, W, 4 + k, rgb(dark))
        rect(image, 0, 26 + k * 17 + high // 6, W, 1, rgb(light))
    return image


# --- The hare -------------------------------------------------------------

FUR = {"light": rgb("fffaf0"), "fur": rgb("ecdcd0"), "shade": rgb("b99a9f"), "far": rgb("94788a"), "line": rgb("2b1b33"), "eye": rgb("35203a"), "nose": rgb("d9736a")}
SPARK = {True: (rgb("fff0a8"), rgb("ffb03a"), rgb("f0592b")), False: (rgb("a9b8d8"), rgb("6d7ba8"), rgb("4d5688"))}
HARE = 32


def hare(lit, body=(13.0, 17.5), head=(17.5, 12.0), stretch=(5.6, 4.4), ears=((-1, -8), (-4, -7)), legs=(), arms=(), tail=(-6, 0), eye="open", look=1):
    """One picture of the hare, from where its parts are. The ember is in its feet, its ear tips and its tail."""
    hot, warm, deep = SPARK[lit]
    image = blank(HARE, HARE)
    bx, by = body[0] + 2, body[1] + 4
    hx, hy = head[0] + 2, head[1] + 4

    def limb(x0, y0, x1, y1, near):
        line(image, x0, y0, x1, y1, FUR["fur" if near else "far"], 2)
        rect(image, round(x1) - 1, round(y1), 4 if near else 3, 2, warm if near else deep)
        put(image, round(x1) + (2 if near else 1), round(y1), hot if near else warm)

    def ear(dx, dy, near):
        x0, y0 = hx - 1.5 + (1 if near else -1), hy - 3
        line(image, x0, y0, x0 + dx, y0 + dy, FUR["fur" if near else "far"], 2)
        tip = 0.72
        line(image, x0 + dx * tip, y0 + dy * tip, x0 + dx, y0 + dy, warm if near else deep, 2)
        put(image, round(x0 + dx), round(y0 + dy), hot if near else warm)

    ear(*ears[1], False)
    for (x0, y0, x1, y1) in legs[1:] + arms[1:]:
        limb(bx + x0, by + y0, bx + x1, by + y1, False)
    tx, ty = bx + tail[0], by + tail[1]
    ellipse(image, tx, ty, 2.6, 2.4, deep)
    ellipse(image, tx, ty, 1.8, 1.7, warm)
    put(image, tx - 0.5, ty - 0.5, hot)
    ellipse(image, bx, by, stretch[0], stretch[1], FUR["shade"])
    ellipse(image, bx + 0.2, by - 0.9, stretch[0] - 0.4, stretch[1] - 0.8, FUR["fur"])
    ellipse(image, hx, hy, 4.4, 3.9, FUR["fur"])
    ellipse(image, hx + 0.3, hy - 0.8, 3.5, 2.6, FUR["light"])
    ellipse(image, hx + 2.6, hy + 1.1, 2.0, 1.6, FUR["light"])
    put(image, hx + 4, hy, FUR["nose"])
    if eye == "open":
        rect(image, int(hx + 0.8), int(hy - 1.4), 1, 3, FUR["eye"])
        rect(image, int(hx + 1.8), int(hy - 1.4), 1, 3, FUR["eye"])
        put(image, hx + 1.8, hy - 1.4, (255, 255, 255))
    elif eye == "shut":
        rect(image, int(hx + 0.6), int(hy), 3, 1, FUR["eye"])
    else:  # determined
        rect(image, int(hx + 0.8), int(hy - 0.4), 2, 2, FUR["eye"])
        put(image, hx, hy - 1.4, FUR["eye"])
        put(image, hx + 1.8, hy - 0.4, (255, 255, 255))
    ear(*ears[0], True)
    for (x0, y0, x1, y1) in legs[:1] + arms[:1]:
        limb(bx + x0, by + y0, bx + x1, by + y1, True)
    outline(image, FUR["line"])
    return image if look > 0 else image[:, ::-1]


def hare_poses(lit):
    """Name and picture, in the order of the sheet. Feet stand on the picture's bottom row but one."""
    stand = dict(legs=((1.5, 3, 1.5, 7), (-2.5, 3, -3, 7)), arms=((3.5, 1.5, 4.5, 4.0),))
    out = [
        ("idle-0", hare(lit, **stand)),
        ("idle-1", hare(lit, body=(13, 18), head=(17.5, 12.7), ears=((-1, -7), (-5, -6)), legs=((1.5, 3, 1.5, 6.5), (-2.5, 3, -3, 6.5)), arms=((3.5, 1.5, 4.5, 4.0),))),
        ("idle-2", hare(lit, eye="shut", ears=((0, -8), (-3, -8)), **stand)),
        ("idle-3", hare(lit, ears=((3, -6), (-4, -7)), **stand)),
    ]
    for i in range(8):  # a bounding run: hind legs and fore legs swing against each other
        t = i / 8 * 2 * math.pi
        s, c = math.sin(t), math.cos(t)
        lift = abs(math.sin(t)) * 1.6
        out.append((f"run-{i}", hare(
            lit, body=(13, 17.6 - lift), head=(18.2 + c * 0.4, 12.6 - lift + c * 0.5), stretch=(6.0 + c * 0.5, 4.1 - c * 0.3),
            ears=((-6 - c, -4 + s), (-7 - c, -2 + s * 1.4)),
            legs=((-2.0, 2, -2.0 + s * 5.0, 7 - max(0, c) * 2.6 + lift * 0.4), (-2.8, 2, -2.8 - s * 5.0, 7 - max(0, -c) * 2.6 + lift * 0.4)),
            arms=((3.2, 2, 4.0 - s * 4.4, 6.6 - max(0, -c) * 2.4), (3.6, 2, 4.2 + s * 4.4, 6.6 - max(0, c) * 2.4)),
            tail=(-6.4, -1 + s), eye="set")))
    air = dict(eye="set")
    out += [
        ("jump", hare(lit, body=(13, 17), head=(17.2, 10.8), stretch=(5.0, 5.0), ears=((-3, -8), (-5, -7)), legs=((0, 3, -2, 8), (-2.5, 3, -5.5, 7)), arms=((3, 0, 6, -2.5), (3, 1, 6, 0)), **air)),
        ("hang", hare(lit, body=(13, 16.5), head=(17.3, 11.2), stretch=(5.4, 4.6), ears=((-6, -6), (-8, -3)), legs=((0.5, 3, 3, 6), (-2.5, 3, -4, 6)), arms=((3.4, 0.5, 6, 1.5),))),
        ("fall", hare(lit, body=(13, 16.2), head=(17.0, 12.0), stretch=(5.2, 4.8), ears=((-3, -9), (0, -10)), legs=((1.5, 3, 3.5, 7), (-2.5, 3, -3.5, 7.5)), arms=((3, -0.5, 6.5, -3), (-3, -1, -6, -3)))),
        ("land", hare(lit, body=(13, 20), head=(17.5, 15.6), stretch=(6.6, 3.6), ears=((-5, -4), (-7, -2)), legs=((2.5, 2, 3.5, 4.5), (-3, 2, -4.5, 4.5)), arms=((4, 1, 6, 4),), eye="shut")),
        ("dash", hare(lit, body=(12.5, 15.5), head=(18.8, 14.2), stretch=(7.2, 3.5), ears=((-8, -1), (-9, 1)), legs=((-5, 1, -9, 3), (-5, 2, -8, 5)), arms=((4, 1.5, 9, 2.5),), tail=(-8, -1.5), **air)),
        ("cling", hare(lit, body=(14, 16.5), head=(16.8, 11), stretch=(4.6, 5.4), ears=((-4, -7), (-6, -5)), legs=((2, 3, 5.4, 6), (0, 4, 4.6, 8)), arms=((2.5, -1.5, 6.4, -4), (2, 0, 6, -1)), tail=(-5, 3))),
        ("proud", hare(lit, body=(13, 17), head=(17, 11), ears=((0, -8), (-3, -8)), legs=((1.5, 3, 1.5, 7.5), (-2.5, 3, -3, 7.5)), arms=((3.2, -0.5, 6.5, -5), (-3, -1, -6, -5)), eye="shut")),
        ("puff", puff()),
    ]
    return out


def puff():
    image = blank(HARE, HARE)
    for x, y, r in [(11, 21, 4), (17, 18, 5), (21, 23, 4), (15, 25, 4)]:
        ellipse(image, x, y, r, r, rgb("8d93b5"))
        ellipse(image, x - 1, y - 1, r * 0.6, r * 0.6, rgb("c8cde6"))
    return outline(image, FUR["line"])


# --- Things ---------------------------------------------------------------


def flame(image, cx, foot, tall, wide, beat, colours="drow"):
    """A flame in four colours, outside in, leaning as it burns."""
    for part, ch in enumerate({"drow": "royw"}.get(colours, colours)):
        k = 1 - part * 0.24
        for y in range(int(tall * k)):
            t = y / (tall * k)
            half = wide * k * math.sin(min(1.0, t * 1.5 + 0.35) * math.pi) ** 0.8 if t < 0.43 else wide * k * (1 - t) * 1.5
            sway = math.sin(beat + t * 4.0) * t * wide * 0.55
            for x in range(math.floor(cx - half + sway), math.ceil(cx + half + sway)):
                if abs(x + 0.5 - cx - sway) <= half:
                    put(image, x, foot - y, EMBER[ch])


def brazier():
    frames = []
    for i in range(5):
        image = blank(24, 40)
        iron, light = rgb("4a4258"), rgb("756a86")
        rect(image, 11, 30, 2, 8, iron)
        line(image, 11, 32, 6, 39, iron, 2)
        line(image, 12, 32, 17, 39, iron, 2)
        for y in range(7):
            half = 8 - y * 0.6 if y < 5 else 4
            rect(image, round(12 - half), 23 + y, round(half * 2), 1, light if y == 0 else iron)
        rect(image, 6, 22, 12, 1, rgb("2a2338"))
        if i:
            flame(image, 12, 23, 17, 6, i * math.pi / 2)
        else:
            for x in (7, 10, 13, 15):
                rect(image, x, 21, 2, 1, ICE["l"])
        frames.append(outline(image, NIGHT))
    return strip(frames)


def hearth():
    """A stone hearth as tall as three hares, cold and then lit."""
    frames = []
    rng = np.random.default_rng(77)
    tones = rng.random(80)
    for i in range(5):
        image = blank(64, 64)
        stone = ramp("3b3452", "4c4466", "61587d", "7f769b")
        for y in range(4, 64):
            half = 28 if y > 22 else (30 if 16 < y <= 22 else 14)
            for x in range(32 - half, 32 + half):
                inside = y > 32 and abs(x + 0.5 - 32) < 15 - max(0, 40 - y) * 0.9
                if inside:
                    put(image, x, y, rgb("1a1226") if not i else rgb("4a1c2a"))
                    continue
                row = y // 7
                brick = (x + row % 2 * 6) // 12
                seam = y % 7 == 6 or (x + row % 2 * 6) % 12 == 11
                shade = 0 if seam else 1 + (tones[(row * 7 + brick) % 80] > 0.45) + (y % 7 == 0)
                put(image, x, y, tuple(int(v) for v in stone[shade]))
        rect(image, 0, 15, 64, 2, rgb("dfeaff"))
        rect(image, 2, 17, 60, 1, rgb("9fb2dc"))
        rect(image, 17, 3, 30, 2, rgb("dfeaff"))
        for x0 in (22, 27, 33):
            line(image, x0, 61, x0 + 9, 58, rgb("5b3a2e"), 3)
        if i:
            for k, (x, tall) in enumerate([(26, 17), (32, 25), (38, 16)]):
                flame(image, x, 59, tall, 6 + (k == 1) * 2, i * math.pi / 2 + k * 1.7)
        frames.append(outline(image, NIGHT))
    return strip(frames)


def cinder():
    frames = []
    for i in range(6):
        image = blank(12, 14)
        flame(image, 6, 10, 9 + (i % 2), 3.6, i * math.pi / 3)
        frames.append(outline(image, rgb("5a1f2c")))
    return strip(frames)


HEART = ["..rr..rr..", ".royrrooor.", "roywyooooor", "royyoooooor", "roooooooood", "rooooooood.", ".rooooood..", "..roooord..", "...rord....", "....rd....."]


def heart(empty=False):
    colours = dict(EMBER)
    if empty:
        colours = {"r": rgb("8f93c4"), "o": rgb("34335c"), "y": rgb("34335c"), "w": rgb("34335c"), "d": rgb("6f73a6")}
    image = blank(16, 16)
    paste(image, picture(HEART, colours), 2, 3)
    return outline(image, NIGHT if empty else rgb("5a1f2c"))


def toadstool():
    image = blank(24, 16)
    rect(image, 9, 8, 6, 8, rgb("e8dccb"))
    rect(image, 13, 8, 2, 8, rgb("b7a2a8"))
    for y in range(9):
        half = math.sqrt(max(0.0, 1 - ((8 - y) / 8.5) ** 2)) * 11
        for x in range(math.floor(12 - half), math.ceil(12 + half)):
            put(image, x, y + 1, rgb("e2574c") if y < 6 else rgb("a93550"))
    for x, y, w in [(6, 4, 3), (12, 2, 3), (16, 5, 3), (10, 6, 2)]:
        rect(image, x, y, w, 2, rgb("fff3e0"))
    return outline(image, NIGHT)


def coal():
    frames = []
    for i in range(4):
        image = blank(20, 20)
        flame(image, 10, 16, 16, 8, i * math.pi / 2, "roy")
        ellipse(image, 10, 12, 5, 4.5, rgb("3a1e2c"))
        for x, y in [(7, 11), (10, 13), (12, 10), (9, 9)]:
            rect(image, x, y, 2, 1, EMBER["y" if (x + i) % 2 else "o"])
        frames.append(outline(image, rgb("5a1f2c")))
    return strip(frames)


def frostling():
    """A snowball with legs and a temper."""
    frames = []
    for i in range(4):
        image = blank(22, 20)
        bob = i % 2
        step = [2, 0, -2, 0][i]
        rect(image, 7 + step, 15, 3, 4, ICE["d"])
        rect(image, 12 - step, 15, 3, 4, ICE["d"])
        ellipse(image, 11, 10 + bob, 7.5, 6.5, ICE["m"])
        ellipse(image, 10.5, 9 + bob, 6.5, 5.2, ICE["l"])
        ellipse(image, 9.5, 7.5 + bob, 3.8, 2.6, ICE["w"])
        for x, tall in [(6, 3), (10, 5), (14, 4)]:  # an icy crown
            for k in range(tall):
                rect(image, x + k // 2, 4 + bob - k, max(1, 3 - k), 1, ICE["b" if k < 2 else "m"])
        rect(image, 12, 8 + bob, 2, 3, rgb("1d2450"))
        rect(image, 16, 8 + bob, 1, 3, rgb("1d2450"))
        line(image, 11, 6 + bob, 13, 7 + bob, rgb("1d2450"))
        rect(image, 13, 13 + bob, 3, 1, rgb("1d2450"))
        frames.append(outline(image, rgb("1d2450")))
    return strip(frames)


def wisp():
    frames = []
    for i in range(4):
        image = blank(22, 24)
        for y in range(18):
            half = 6.5 * math.sin(min(1, (y + 2) / 9) * math.pi / 2) * (1 if y < 10 else 1 - (y - 10) / 9)
            sway = math.sin(i * math.pi / 2 + y * 0.6) * max(0, y - 8) * 0.28
            for x in range(math.floor(11 - half + sway), math.ceil(11 + half + sway)):
                put(image, x, y + 3, ICE["w"] if y < 5 and x < 11 else (ICE["l"] if x < 13 + sway else ICE["m"]))
        rect(image, 8, 9, 2, 3, rgb("2b2f70"))
        rect(image, 13, 9, 2, 3, rgb("2b2f70"))
        ellipse(image, 11.5, 14.5, 1.6, 1.4, rgb("2b2f70"))
        frames.append(outline(image, rgb("33479a")))
    return strip(frames)


def ice_block():
    """A panel cut in nine, for any size of block."""
    image = blank(32, 32)
    for y in range(32):
        for x in range(32):
            edge = min(x, y, 31 - x, 31 - y)
            colour = ICE["m"]
            if edge < 2:
                colour = ICE["w"] if (x < 2 or y < 2) and x + y < 58 else ICE["b"]
            elif (x + y) % 23 in (5, 6, 7, 8) or (x + y) % 23 == 11:
                colour = ICE["l"]
            put(image, x, y, colour, 255 if edge < 1 else 235)
    for x, y in [(0, 0), (31, 0), (0, 31), (31, 31)]:
        image[y, x] = 0
    return image


def ledge(region):
    """Three tiles: a left end, a middle and a right end."""
    image = blank(48, 12)
    wood_, light, dark = {"frostwood": ("6d4a4a", "9a6c5a", "3f2a3c"), "caves": ("3f7d8c", "6fb6b8", "1f4458"),
                         "works": ("a8623f", "e09a58", "5a3034"), "peak": ("6a5fae", "9d94dc", "3b3272")}[region]
    rect(image, 0, 1, 48, 5, rgb(wood_))
    rect(image, 0, 2, 48, 1, rgb(light))
    rect(image, 0, 5, 48, 1, rgb(dark))
    for x in range(7, 48, 8):
        rect(image, x, 1, 1, 5, rgb(dark))
    for x in (2, 42):
        rect(image, x, 6, 4, 2, rgb(dark))
        rect(image, x + 1, 8, 2, 2, rgb(dark))
    rng = np.random.default_rng(5)
    drift = smooth_noise(rng, 48, 6, True)
    for x in range(48):
        rect(image, x, 0, 1, 1 + int(drift[x] * 2.6), REGIONS[region]["snow"][2])
    return outline(image, NIGHT)


def thin_ice():
    image = blank(48, 12)
    for x in range(48):
        deep = 5 + (3 if x % 7 in (2, 3) else 0) - (2 if x in (0, 47) else 0)
        for y in range(deep):
            put(image, x, y, ICE["w"] if y == 0 else (ICE["l"] if y < 3 else ICE["m"]), 240)
    for x0 in (9, 25, 40):
        line(image, x0, 1, x0 + 2, 3, ICE["b"])
        line(image, x0 + 2, 3, x0 + 1, 5, ICE["b"])
    return image


def slab():
    image = blank(48, 14)
    rect(image, 0, 1, 48, 9, rgb("5b4a63"))
    rect(image, 0, 1, 48, 2, rgb("e0a05a"))
    rect(image, 0, 9, 48, 1, rgb("33273f"))
    for x in (3, 19, 27, 43):
        rect(image, x, 5, 2, 2, rgb("e0a05a"))
    for x in (15, 31):
        rect(image, x, 3, 1, 6, rgb("33273f"))
    rect(image, 0, 0, 48, 1, rgb("f2f8ff"))
    return outline(image, NIGHT)


def small_things():
    """Grass, crystals, lamps and stumps to stand about, one 32-pixel cell each."""
    rng = np.random.default_rng(9)
    cells = []
    for k in range(3):  # frozen grass
        image = blank(32, 32)
        for _ in range(7 + k * 2):
            x = 8 + rng.random() * 16
            line(image, x, 31, x + (rng.random() - 0.5) * 8, 31 - 4 - rng.random() * 7, rgb("5f7fb8" if rng.random() > 0.4 else "a9c4ea"))
        cells.append(image)
    image = blank(32, 32)  # a snowy bush
    ellipse(image, 16, 26, 10, 7, rgb("2b3a6a"))
    ellipse(image, 13, 23, 7, 4, rgb("dbe8fb"))
    ellipse(image, 21, 24, 4, 3, rgb("aebfe6"))
    for x in (10, 18, 23):
        rect(image, x, 27, 2, 2, rgb("d9432f"))
    cells.append(outline(image, NIGHT))
    for k in range(2):  # crystals
        image = blank(32, 32)
        for lean, long_, at in [(-0.5, 12 + k * 4, 12), (0.05, 19 - k * 5, 16), (0.5, 11 + k * 3, 20)]:
            for t in range(long_):
                half = 3 * min(1, (long_ - t) / 5)
                for i in range(-3, 4):
                    if abs(i) <= half:
                        put(image, at + lean * t + i, 31 - t, rgb("3f8f98" if i == -1 else ("2b6a7c" if i < 1 else "1c4a60")))
        cells.append(outline(image, rgb("0d1f33")))
    image = blank(32, 32)  # a valve
    rect(image, 14, 14, 4, 18, rgb("7d5350"))
    rect(image, 15, 14, 1, 18, rgb("c98a5c"))
    ellipse(image, 16, 13, 8, 8, rgb("c9603c"))
    ellipse(image, 16, 13, 5.5, 5.5, NIGHT)
    rect(image, 9, 12, 14, 2, rgb("c9603c"))
    rect(image, 15, 6, 2, 14, rgb("c9603c"))
    image[6:20][:, 8:25][(image[6:20][:, 8:25, :3] == NIGHT).all(-1)] = 0
    cells.append(outline(image, NIGHT))
    image = blank(32, 32)  # a boulder, snowed on
    ellipse(image, 15, 28, 11, 7, rgb("443a76"))
    ellipse(image, 13, 26, 8, 5, rgb("61559a"))
    ellipse(image, 13, 23, 7, 2.6, rgb("fbf6ff"))
    ellipse(image, 22, 25, 3, 1.6, rgb("cfcdf5"))
    rect(image, 0, 32, 32, 1, NIGHT)
    cells.append(outline(image, NIGHT))
    return strip(cells)


def speck(kind):
    image = blank(8, 8)
    if kind == "spark":
        ellipse(image, 4, 4, 2, 2, (255, 255, 255))
    elif kind == "flake":
        for i in range(1, 7):
            put(image, i, 3, (255, 255, 255))
            put(image, 3, i, (255, 255, 255))
    elif kind == "shard":
        for y in range(7):
            rect(image, 4 - (y + 1) // 2, y, max(1, (y + 1) // 2 + 1), 1, (255, 255, 255))
    else:
        ellipse(image, 4, 4, 3.6, 3.6, (255, 255, 255))
    return image


def halo():
    """A soft round glow, dithered so it stays in the same world as the pixels."""
    image = blank(64, 64)
    for y in range(64):
        for x in range(64):
            far = math.hypot(x - 31.5, y - 31.5) / 32
            image[y, x] = (255, 255, 255, int(max(0, 1 - far) ** 2 * 200 // 24 * 24))
    return image


def panel():
    """The frame round every menu: nine-sliced."""
    image = blank(24, 24)
    rect(image, 1, 1, 22, 22, rgb("1b1a38"), 240)
    for i in range(1, 23):
        for x, y in [(i, 0), (i, 23), (0, i), (23, i)]:
            put(image, x, y, rgb("e8945a") if y == 0 else rgb("7a4660"))
    rect(image, 2, 2, 20, 1, rgb("35315f"))
    return image


def plate():
    """A button, in greys for a script to tint: nine-sliced."""
    image = blank(16, 16)
    rect(image, 1, 0, 14, 16, (150, 150, 150))
    rect(image, 0, 1, 16, 14, (150, 150, 150))
    rect(image, 1, 1, 14, 12, (215, 215, 215))
    rect(image, 1, 1, 14, 1, (255, 255, 255))
    return image


def disc(size, solid):
    """A thumb control: a ring round a paler middle."""
    image = blank(size, size)
    middle = size / 2
    for y in range(size):
        for x in range(size):
            far = math.hypot(x + 0.5 - middle, y + 0.5 - middle)
            if far <= middle:
                image[y, x] = (255, 255, 255, 230 if far > middle - 2 else solid)
    return image


def icon(kind):
    image = blank(24, 24)
    w = (255, 255, 255)
    if kind == "jump":
        for y in range(9):
            rect(image, 12 - y - 1, 4 + y, 2 * y + 2, 1, w)
        rect(image, 9, 13, 6, 7, w)
    elif kind == "dash":
        for k, x in enumerate((4, 11)):
            for y in range(13):
                reach = 6 - abs(6 - y)
                rect(image, x + reach, 5 + y, 4, 1, w)
            del k
    elif kind == "pause":
        rect(image, 7, 5, 3, 14, w)
        rect(image, 14, 5, 3, 14, w)
    elif kind == "map":
        rect(image, 4, 6, 5, 12, w)
        rect(image, 10, 7, 5, 12, w)
        rect(image, 16, 6, 5, 12, w)
    return image


GIFT_PICTURES = {
    "dash": ["......rr........", "...rrroor.......", "..rooooyor......", "rrooyyyyyorr....", "..rroyywwwyorr..", "....rryywwwwyor.", "..rroyywwwyorr..", "rrooyyyyyorr....", "..rooooyor......", "...rrroor.......", "......rr........"],
    "claws": ["..w.....w.....w.", ".ww....ww....ww.", ".wl...wwl...wwl.", ".wl...wl....wl..", "wwl..wwl...wwl..", "wl...wl....wl...", "wl...wl....wl...", "oo...oo....oo...", "oro..oro...oro..", ".oooooooooooo...", "..orroorroor....", "...oooooooo....."],
    "spark": [".......y........", ".......y........", "......yyy.......", "......ywy.......", "..yyyyywyyyyy...", "...yywwwwwyy....", "....yywwwyy.....", "....yywwwyy.....", "...yyyyyyyyy....", "...yy..o..yy....", "..y...ooo...y...", ".....orrro......", "....orr.rro....."],
    "coat": ["......oooo......", "....ooyyyyoo....", "...oyyrrrryyo...", "..ooyrddddryoo..", ".oroorrrrrrooro.", "orroorrrrrroorro", "orr.orryyrro.rro", "oo..orrrrrro..oo", "....orryyrro....", "....orrrrrro....", "....orryyrro....", "...orrrrrrrro...", "...wwwwwwwwww..."],
}


def gift(kind):
    image = blank(24, 24)
    drawn = picture(GIFT_PICTURES[kind], {**EMBER, "l": ICE["l"]})
    paste(image, drawn, (24 - drawn.shape[1]) // 2, (24 - drawn.shape[0]) // 2)
    return outline(image, NIGHT)


def cup():
    """What a gift is held over."""
    image = blank(24, 16)
    stone = ramp("3b3452", "4c4466", "61587d", "7f769b")
    for y, half, shade in [(5, 9, 3), (6, 9, 2), (7, 8, 2), (8, 7, 1), (9, 4, 1), (10, 3, 0), (11, 3, 1), (12, 3, 1), (13, 5, 2), (14, 7, 1), (15, 8, 0)]:
        rect(image, 12 - half, y, half * 2, 1, tuple(int(v) for v in stone[shade]))
    return outline(image, NIGHT)


def map_hearth():
    image = blank(16, 16)
    rect(image, 2, 6, 12, 9, rgb("7f769b"))
    rect(image, 1, 4, 14, 2, rgb("dfeaff"))
    rect(image, 5, 9, 6, 6, rgb("d9432f"))
    rect(image, 6, 11, 4, 4, rgb("ffce5c"))
    return outline(image, NIGHT)


def map_of(areas, cell):
    """The whole world at a pixel a tile, cut into squares, sixteen to a row."""
    tones = {"frostwood": ("5a6796", "cfdcf5", "232a52"), "caves": ("2f6b78", "9adbe0", "10283a"), "works": ("7d5350", "d8b08c", "2f1f33"), "peak": ("6d61ab", "f2ecff", "2a2354")}
    squares, names = [], []
    wide, tall = cell
    for area in areas:
        rock, edge, air = (rgb(c) for c in tones[area.region])
        whole = blank(-(-area.width // wide) * wide, -(-area.height // tall) * tall)
        down = whole.shape[0] - area.height
        for r, line in enumerate(area.rows):
            for c, ch in enumerate(line):
                solid = ch == "#"
                near = any(area.at(c + dx, r + dy) != "#" for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                colour = (edge if near else rock) if solid else ICE["m"] if ch == "=" else edge if ch in "-~" else rgb("3a6fc0") if ch == "w" else air
                put(whole, c, r + down, colour)
        for r in range(whole.shape[0] // tall):
            for c in range(whole.shape[1] // wide):
                top = whole.shape[0] - (r + 1) * tall
                squares.append(whole[top : top + tall, c * wide : (c + 1) * wide])
                names.append(f"{area.slug}-{c}-{r}")
    while len(squares) % 16:
        squares.append(blank(wide, tall))
        names.append(f"none-{len(names)}")
    return np.concatenate([np.concatenate(squares[i : i + 16], axis=1) for i in range(0, len(squares), 16)]), names


def logo(font):
    """The name, warm at the foot and snowed on at the head."""
    text = "TINDERFOOT"
    face = ImageFont.truetype(str(font), 50)
    face.set_variation_by_axes([700])
    left, top, right, bottom = face.getbbox(text)
    width, height = right - left + 16, bottom - top + 18
    stencil = Image.new("L", (width, height), 0)
    ImageDraw.Draw(stencil).text((8 - left, 9 - top), text, font=face, fill=255)
    mask = np.array(stencil) > 127
    image = blank(width, height)
    bands = [rgb(c) for c in ("fff0b8", "ffd968", "ffb545", "ff8a3d", "ef5f33", "c93a3a")]
    ys = np.arange(height)[:, None] + (BAYER[np.arange(height) % 4][:, np.arange(width) % 4] - 0.5) * 6
    index = np.clip((ys - 9) / (height - 18) * 6, 0, 5).astype(int)
    image[..., :3] = np.array(bands)[index]
    image[..., 3] = np.where(mask, 255, 0)
    drift = smooth_noise(np.random.default_rng(4), width, 5)
    for x in range(width):
        for y in range(1, height):
            if mask[y, x] and not mask[y - 1, x] and y < height * 0.4:
                rect(image, x, y - 2, 1, 4 + int(drift[x] * 4), rgb("f4f9ff"))
                put(image, x, y + 1 + int(drift[x] * 4), rgb("b9cdf0"))
    outline(image, rgb("5a1f2c"))
    shadow = blank(width, height)
    for d in (1, 2, 3):
        moved = np.roll(image[..., 3] > 0, d, axis=0)
        shadow[moved] = (*NIGHT, 255)
    seen = image[..., 3] > 0
    shadow[seen] = image[seen]
    return outline(shadow, NIGHT)


def everything(levels, fonts):
    """Every texture by name, and the grid of the ones that are sheets."""
    out, sheets = {}, {}

    def sheet(name, image, names):
        out[name] = image
        sheets[name] = names

    for level in levels:
        out[f"ground-{level.number}"], out[f"ground-{level.number}_n"] = ground(level)
        behind = backing(level)
        if behind is not None:
            out[f"backing-{level.number}"] = behind
    for region in REGIONS:
        for name, image in zip(("sky", "far", "mid", "near"), backdrop(region)):
            out[f"{region}-{name}"] = image
        out[f"ledge-{region}"] = ledge(region)
    poses = [hare_poses(True), hare_poses(False)]
    out["hare"] = np.concatenate([strip([p[1] for p in row]) for row in poses])
    sheets["hare"] = [p[0] for p in poses[0]] + [f"spent-{p[0]}" for p in poses[1]]
    flames = ["cold", "lit-0", "lit-1", "lit-2", "lit-3"]
    sheet("brazier", brazier(), flames)
    sheet("hearth", hearth(), flames)
    sheet("cinder", cinder(), [f"burn-{i}" for i in range(6)])
    sheet("coal", coal(), [f"burn-{i}" for i in range(4)])
    sheet("frostling", frostling(), [f"walk-{i}" for i in range(4)])
    sheet("wisp", wisp(), [f"drift-{i}" for i in range(4)])
    sheet("small", small_things(), ["grass-0", "grass-1", "grass-2", "bush", "crystal-0", "crystal-1", "valve", "boulder"])
    out.update({"heart": heart(), "heart-empty": heart(True), "toadstool": toadstool(), "ice": ice_block(),
                "thin-ice": thin_ice(), "slab": slab(), "halo": halo(), "panel": panel(),
                "logo": logo(fonts / "PixelifySans.ttf")})
    rng = np.random.default_rng(12)
    out["pine"] = pine(76, ["1c2550", "2c3a70", "d3e2f8"], rng)
    out["white"] = np.full((4, 4, 4), 255, dtype=np.uint8)
    for kind in ("spark", "flake", "shard", "puff"):
        out[f"speck-{kind}"] = speck(kind)
    out["plate"] = plate()
    out["disc"], out["knob"] = disc(48, 110), disc(20, 190)
    sheet("gifts", strip([gift(kind) for kind in GIFT_PICTURES]), list(GIFT_PICTURES))
    for kind in GIFT_PICTURES:
        out[f"gift-{kind}"] = gift(kind)
    out["cup"], out["map-hearth"] = cup(), map_hearth()
    out["map"], sheets["map"] = map_of(levels, (16, 12))
    ember = out["cinder"][:, :12].copy()
    grey = ember[..., :3].mean(axis=-1, keepdims=True) * 0.3
    ember[..., :3] = np.round(grey + np.array([22, 24, 52])).astype(np.uint8)
    out["ember-out"] = ember
    for kind in ("jump", "dash", "pause", "map"):
        out[f"icon-{kind}"] = icon(kind)
    return out, sheets


__all__ = ["everything", "save", "REGIONS", "HARE"]
