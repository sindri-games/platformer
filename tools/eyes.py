"""The mountain's eyes: a well in the rock, a lake frozen over at the bottom of it, and lids of stone."""

import math

import numpy as np

from art import BAYER
from pixels import blank, rgb
from scenes import PX, clips, sprite, thing

LIDS = 6  # from shut to wide open
WELL = (96, 64)
HALF = 31  # half of how wide an eye is, by the pixel
FAR = (22, 12)


def opening(xs, much, half, high, low, lean):
    """The upper lid and the lower one, over where `xs` is, for an eye so far open. It is higher towards the nose."""
    across = np.clip(np.abs(xs) / half, 0, 1)
    tilt = -lean * xs
    # The heavy one comes down over the outer corner first.
    bottom = low * (1 - across**2) + tilt
    top = bottom - much * (high * (1 - across**2.4) ** 0.8 + low * (1 - across**2))
    return top, bottom, across < 1


def lids():
    """What there is in front of the eye, for the left one of the two: the other is the same, turned round."""
    w, h = WELL
    frames = []
    ys, xs = np.mgrid[0:h, 0:w]
    dither = BAYER[ys % 4, xs % 4]
    x, y = xs - w / 2 + 0.5, ys - h / 2 + 0.5
    rough = np.sin(xs * 0.9) * 0.5 + np.sin(xs * 0.37 + 1.3) * 0.8
    for i in range(LIDS):
        much = i / (LIDS - 1)
        image = blank(w, h)
        top, bottom, within = opening(x, much, HALF, 17, 7, 0.13)
        top = np.where(within, top + rough * 0.5, top)
        gap = within & (y > top) & (y < bottom)
        # As dark as the hollow it is in, and gone into it at the edge.
        far = np.hypot(x / 46, y / 30)
        image[..., :3] = rgb("0b1128")
        image[..., 3] = np.where(far + dither * 0.22 < 1.0, 255, 0)
        # Rock over it, in folds, and the light there is on the edge of each.
        for fold, (up, colour) in enumerate(((0, "4c5c93"), (1, "2f3b6d"), (2, "202a55"), (3, "18204a"))):
            image[within & (np.floor(top - y) == up) & (y <= top), :3] = rgb(colour)
        crease = top - 7 - 5 * much
        image[within & (np.abs(y - crease) < 0.8) & (np.abs(x) < HALF - 6), :3] = rgb("1c2550")
        # Snow lies on the lid, where the light is.
        snow = within & (y <= top - 1) & (y > top - 2.6 - rough) & (x < 4)
        image[snow, :3] = rgb("93a3d6")
        image[snow & (y > top - 2.2), :3] = rgb("6b7bb4")
        under = within & (y >= bottom) & (y < bottom + 1.4)
        image[under, :3] = rgb("2b3767")
        image[gap, 3] = 0
        frames.append(image)
    return np.hstack(frames)


def ball():
    """What an eye is set in: dark, and darker under the lid."""
    w, h = WELL
    ys, xs = np.mgrid[0:h, 0:w]
    x, y = xs - w / 2 + 0.5, ys - h / 2 + 0.5
    image = blank(w, h)
    tones = np.array([rgb(c) for c in ("0a1026", "101a3c", "182a58", "234076")])
    deep = np.clip((y + 16) / 24, 0, 1) * 2.6 + (1 - np.abs(x) / HALF) * 0.9
    image[..., :3] = tones[np.clip(np.floor(deep + BAYER[ys % 4, xs % 4]), 0, 3).astype(int)]
    image[..., 3] = np.where(np.hypot(x / (HALF + 1), y / 22) < 1, 255, 0)
    return image


def iris():
    """A lake with the frost right through it: rings, cracks, and in the middle where it never froze."""
    size, r = 44, 20
    rng = np.random.default_rng(91)
    ys, xs = np.mgrid[0:size, 0:size]
    x, y = xs - size / 2 + 0.5, ys - size / 2 + 0.5
    far, turn = np.hypot(x, y), np.arctan2(y, x)
    dither = BAYER[ys % 4, xs % 4]
    tones = np.array([rgb(c) for c in ("1f3f78", "3a6fae", "66a6d8", "9bd3ee", "d3f1fb")])
    grain = sum(np.sin(turn * n + p) for n, p in ((13, 0.4), (21, 2.0), (34, 1.1))) / 3
    # Lighter below, where what comes in over the brow gets to.
    bright = 3.3 - (far / r) ** 2.2 * 2.6 + grain * 0.75 + y / r * 0.9
    image = blank(size, size)
    image[..., :3] = tones[np.clip(np.floor(bright + dither * 0.8), 0, 4).astype(int)]
    for _ in range(9):
        at, out = rng.random() * math.tau, 8.0
        while out < r - 1.5:
            image[int(size / 2 + math.sin(at) * out), int(size / 2 + math.cos(at) * out), :3] = rgb("e9fbff")
            at += rng.normal() * 0.09
            out += 0.7
    image[far > r - 2.2, :3] = rgb("16305f")
    image[far < 8.6, :3] = rgb("132a55")
    image[far < 7.6, :3] = rgb("050a1c")
    image[..., 3] = np.where(far < r, 255, 0)
    # The moon, in it.
    for dx, dy, wide, high in ((-9, -8, 4, 3), (-8, -9, 2, 5), (6, 7, 2, 1)):
        image[size // 2 + dy : size // 2 + dy + high, size // 2 + dx : size // 2 + dx + wide, :3] = (255, 255, 255)
    return image


def far_eyes():
    """The same from miles off: a slit of cold light, and what it falls on."""
    w, h = FAR
    ys, xs = np.mgrid[0:h, 0:w]
    x, y = xs - w / 2 + 0.5, ys - h / 2 + 0.5
    top, bottom, within = opening(x, 1.0, 7.5, 3.2, 1.7, 0.22)
    image = blank(w, h)
    gap = within & (y > top) & (y < bottom + 0.2)
    off = np.hypot(np.maximum(np.abs(x) - 5, 0) / 1.5, np.maximum(np.abs(y + 0.22 * x) - 1.5, 0))
    image[..., :3] = rgb("6fa3dc")
    image[..., 3] = np.floor(np.clip(1 - off / 3.6, 0, 1) ** 1.5 * 5 + BAYER[ys % 4, xs % 4] * 0.9) / 5 * 90
    image[gap] = (*rgb("8fcaec")[:3], 255)
    image[gap & (np.hypot(x, (y + 0.2) * 1.4) < 3.6)] = (*rgb("dff6ff")[:3], 255)
    return image


def pictures():
    return {"eye-ball": ball(), "eye-iris": iris(), "eye-far": far_eyes()}, {"eye-lids": (lids(), [f"lid-{i}" for i in range(LIDS)])}


def near(name, spots, layer, parent):
    """Two of them, by the middle of each: the left one, and the other. `gaze.decay` opens them, and has them look."""
    w, h = WELL
    out = []
    for i, (x, y) in enumerate(spots):
        lid = thing(f"{name}-eye-{i}", {**sprite("eye-lids.png#lid-0", w * PX, h * PX, layer + 4, unlit=True), **clips("lid-0", **{f"lid-{k}": ([f"lid-{k}"], 1) for k in range(LIDS)})}, x, y, parent=parent)
        lid["transform_3d"]["scale"] = [1 - 2 * i, 1, 1]
        out += [thing(f"{name}-ball-{i}", sprite("eye-ball.png", w * PX, h * PX, layer + 1, unlit=True), x, y, parent=parent),
                thing(f"{name}-iris-{i}", sprite("eye-iris.png", 44 * PX, 44 * PX, layer + 2, unlit=True), x, y, parent=parent),
                thing(f"{name}-spark-{i}", sprite("white.png", 3 * PX, 4 * PX, layer + 3, unlit=True, tint=[1, 0.62, 0.2, 0]), x, y, parent=parent),
                lid]
    return out
