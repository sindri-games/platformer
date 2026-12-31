"""The pictures of everything that is thrown: greys, tinted by what lets it go."""

import numpy as np

LIGHT, MIDDLE, SHADE = 255, 224, 188


def grey(shape):
    """A picture of shades, where nought is nothing."""
    out = np.zeros((*shape.shape, 4), dtype=np.uint8)
    out[..., :3] = shape[..., None]
    out[..., 3] = np.where(shape > 0, 255, 0)
    return out


def side_by_side(cells):
    return np.concatenate(cells, axis=1)


STAGES = 7


def mottle(size, rng, steps=(3, 6, 12)):
    """Smooth noise from nought to one, coarse and fine together."""
    out = np.zeros((size, size))
    at = (np.arange(size) + 0.5) / size
    for much, n in enumerate(steps):
        grid = rng.random((n + 1, n + 1))
        i = np.minimum((at * n).astype(int), n - 1)
        f = at * n - i
        f = f * f * (3 - 2 * f)
        across = grid[:, i] * (1 - f) + grid[:, i + 1] * f
        out += (across[i] * (1 - f[:, None]) + across[i + 1] * f[:, None]) / 2 ** much
    return (out - out.min()) / (out.max() - out.min())


def cloud(size, stages=STAGES):
    """Powder thrown up, from a lump to wisps. It is lit from above and dark
    underneath, so it is not to be turned over; and it is worn thin as it goes."""
    rng = np.random.default_rng(23)
    lumps = [(a + rng.uniform(-0.3, 0.3), rng.uniform(0.7, 1), rng.uniform(0.7, 1.15)) for a in np.arange(9) * 2 * np.pi / 9] + [(0, 0, 1.7), (1, 0.4, 1.2), (4, 0.4, 1.2)]
    wear, rough = mottle(size, rng, (4, 8, 16)), mottle(size, rng, (6, 12, 24))
    ys, xs = np.mgrid[0:size, 0:size] + 0.5 - size / 2
    cells = []
    for stage in range(stages):
        t = stage / (stages - 1)
        high = np.zeros((size, size))
        for angle, away, big in lumps:
            reach = size * (0.17 + 0.1 * t ** 0.6) * away
            r = size * (0.125 + 0.03 * t) * big
            turned = angle + t * 0.5
            high += np.exp(-((xs - np.cos(turned) * reach) ** 2 + (ys - np.sin(turned) * reach * 0.8) ** 2) / (r * r))
        high = np.minimum(high, 1.6)
        down, across = np.gradient(high * 0.35 + rough * 0.55)
        lit = (down * 0.9 + across * 0.4) * size / 14 - ys / size * 0.9
        tone = np.select([lit > 0.5, lit > 0.2, lit > -0.15, lit > -0.45], [255, 236, 214, 190], 164)
        # No edge to it: what is thin is seen through, in steps, and it all gets thin.
        thick = np.clip((high - 0.12) / 1.5 + (rough - 0.55) * 0.9, 0, 1) ** 1.3 * np.clip((1 - np.hypot(xs, ys) / (size / 2)) * 3, 0, 1) * np.clip(1.25 + (wear - 0.5) * 1.3 - t * (1.9 - wear), 0, 1)
        cell = grey(np.where(thick > 0.08, tone, 0))
        cell[..., 3] = (np.ceil(thick * 6) / 6 * 225 * (thick > 0.08)).astype(np.uint8)
        cells.append(cell)
    return side_by_side(cells)


def drawn(rows):
    key = {".": 0, "o": SHADE, "+": MIDDLE, "#": LIGHT}
    return grey(np.array([[key[c] for c in row] for row in rows]))


def shards():
    return side_by_side([drawn(cell) for cell in (
        ["........", "....#...", "...##...", "...#+...", "..#++...", "..#+o...", "..+o....", "........"],
        ["........", ".##.....", ".#++#...", "..#+++#.", "...++oo.", "....oo..", "........", "........"],
        ["........", "...#....", "..##+...", ".##++o..", "..#+oo..", "...+o...", "....o...", "........"],
        ["........", "........", "...##...", "..#+++..", "..++oo..", "...oo...", "........", "........"],
    )])


def crumbs():
    return side_by_side([drawn(cell) for cell in (
        ["......", ".##+..", "#+++o.", "#++oo.", ".+oo..", "......"],
        ["......", "..#+..", ".#++o.", ".++oo.", "......", "......"],
        ["......", ".#+...", ".++oo.", "..+oo.", "...o..", "......"],
        ["......", "......", "..#+..", "..+o..", "......", "......"],
    )])


def spark():
    """Round and bright, thinning outwards: it is light, and is added."""
    ys, xs = np.mgrid[0:12, 0:12] + 0.5 - 6
    near = np.clip(1 - np.hypot(xs, ys) / 6, 0, 1)
    out = np.full((12, 12, 4), 255, dtype=np.uint8)
    out[..., 3] = np.round(np.where(near > 0.62, 1, np.floor(near ** 1.7 * 9) / 9 * 0.8) * 255)
    return out


# Each with the names its parts go by, which an emitter's `frames` are.
SHEETS = {
    "cloud": (lambda: cloud(24), [f"at-{i}" for i in range(STAGES)]),
    "billow": (lambda: cloud(64), [f"at-{i}" for i in range(STAGES)]),
    "shard": (shards, [f"bit-{i}" for i in range(4)]),
    "crumb": (crumbs, [f"bit-{i}" for i in range(4)]),
}
