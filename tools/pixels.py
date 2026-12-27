"""Small tools for drawing pixel art with numbers."""

import math

import numpy as np
from PIL import Image

TILE = 16


def rgb(text):
    return tuple(int(text[i : i + 2], 16) for i in (0, 2, 4))


def ramp(*colours):
    return np.array([rgb(c) for c in colours], dtype=np.uint8)


def blank(width, height):
    return np.zeros((height, width, 4), dtype=np.uint8)


def put(image, x, y, colour, alpha=255):
    x, y = int(x), int(y)
    if 0 <= x < image.shape[1] and 0 <= y < image.shape[0]:
        image[y, x] = (*colour[:3], alpha)


def rect(image, x, y, w, h, colour, alpha=255):
    image[max(y, 0) : max(y + h, 0), max(x, 0) : max(x + w, 0)] = (*colour[:3], alpha)


def line(image, x0, y0, x1, y1, colour, width=1):
    steps = max(int(max(abs(x1 - x0), abs(y1 - y0)) * 2), 1)
    for i in range(steps + 1):
        t = i / steps
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for a in range(width):
            for b in range(width):
                put(image, math.floor(x + 0.5) + a - (width - 1) // 2, math.floor(y + 0.5) + b - (width - 1) // 2, colour)


def ellipse(image, cx, cy, rx, ry, colour):
    for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
        for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                put(image, x, y, colour)


def outline(image, colour):
    """A one-pixel line round everything drawn."""
    solid = image[..., 3] > 0
    near = np.zeros_like(solid)
    near[1:] |= solid[:-1]
    near[:-1] |= solid[1:]
    near[:, 1:] |= solid[:, :-1]
    near[:, :-1] |= solid[:, 1:]
    image[near & ~solid] = (*colour, 255)
    return image


def picture(rows, colours):
    """Pixels typed out as text, one character each."""
    image = blank(max(len(r) for r in rows), len(rows))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in colours:
                image[y, x] = (*colours[ch], 255)
    return image


def paste(image, other, x, y):
    x, y = int(x), int(y)
    h, w = other.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, image.shape[1]), min(y + h, image.shape[0])
    if x0 >= x1 or y0 >= y1:
        return
    part = other[y0 - y : y1 - y, x0 - x : x1 - x]
    seen = part[..., 3] > 0
    image[y0:y1, x0:x1][seen] = part[seen]


def strip(frames):
    return np.concatenate(frames, axis=1)


def folded(image, rows):
    """A sheet too wide for some phones, with each of its rows laid out as two."""
    height, width = image.shape[0] // rows, image.shape[1] // 2
    return np.concatenate([image[r * height:(r + 1) * height, k * width:(k + 1) * width] for r in range(rows) for k in range(2)])


def save(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image).save(path, optimize=True)


def smooth_noise(rng, length, step, periodic=False):
    """Values from 0 to 1 that wander, one for each pixel."""
    knots = length // step + 2
    values = rng.random(knots)
    if periodic:
        values[length // step :] = values[: knots - length // step]
    x = np.arange(length) / step
    i = x.astype(int)
    t = x - i
    t = t * t * (3 - 2 * t)
    return values[i] * (1 - t) + values[i + 1] * t


def depth_in(mask, most):
    """How many pixels each solid pixel is from the nearest that is not, up to `most`."""
    depth = np.zeros(mask.shape, dtype=np.int16)
    left = mask.copy()
    for ring in range(most):
        depth[left] = ring + 1
        shrunk = left.copy()
        shrunk[1:] &= left[:-1]
        shrunk[:-1] &= left[1:]
        shrunk[:, 1:] &= left[:, :-1]
        shrunk[:, :-1] &= left[:, 1:]
        if ring % 2:  # every other ring takes corners too, so it grows round
            shrunk[1:, 1:] &= left[:-1, :-1]
            shrunk[1:, :-1] &= left[:-1, 1:]
            shrunk[:-1, 1:] &= left[1:, :-1]
            shrunk[:-1, :-1] &= left[1:, 1:]
        left = shrunk
    return depth


def stones(rng, width, height, size, stretch=1.0):
    """Which stone each pixel is in, and how near it is to that stone's edge."""
    columns, rows = width // size + 3, int(height / (size * stretch)) + 3
    jitter = rng.random((rows, columns, 2)) * 0.8 + 0.1
    ys, xs = np.mgrid[0:height, 0:width]
    gx, gy = xs / size, ys / (size * stretch)
    cx, cy = gx.astype(int), gy.astype(int)
    best = np.full((height, width), 9.0)
    second = np.full((height, width), 9.0)
    which = np.zeros((height, width), dtype=np.int32)
    lean = np.zeros((height, width, 2))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            c, r = np.clip(cx + dx, 0, columns - 1), np.clip(cy + dy, 0, rows - 1)
            px, py = cx + dx + jitter[r, c, 0] - gx, cy + dy + jitter[r, c, 1] - gy
            far = np.abs(px) * 0.55 + np.abs(py) * 0.55 + np.sqrt(px * px + py * py) * 0.45
            nearer = far < best
            second = np.where(nearer, best, np.minimum(second, far))
            which = np.where(nearer, r * columns + c, which)
            lean[nearer] = np.stack([-px, -py], axis=-1)[nearer]
            best = np.minimum(best, far)
    return which, second - best, lean
