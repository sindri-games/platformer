"""Rooms, as the ground has them: how much of it each of them is, and where one goes from one into another."""

import math

ROUND = 3  # tiles of the ground round a room that its front has in it


def extent(chamber, part="back"):
    """The tiles a room is painted on: x, y, w, h. One that is seen from the street as well has nothing round its back, and
    only its own walls round its front."""
    x, y, w, h = chamber["box"]
    x0, y0, x1, y1 = math.floor(x), math.floor(y), math.ceil(x + w), math.ceil(y + h)
    round_it = ROUND if "size" in chamber else 2 if part == "front" else 0
    return x0 - round_it, y0 - round_it, x1 - x0 + 2 * round_it, y1 - y0 + 2 * round_it


def solid(level, x, y):
    """Past the edge it goes on as it was at the edge, so that a room can have a way out there."""
    x, y = min(max(x, 0), level.width - 1), min(max(y, 0), level.height - 1)
    return level.rows[level.height - 1 - y][x] in "#%|:"


def room_at(level, x, y):
    """The room the middle of a tile is in, or none."""
    for i, c in enumerate(level.chambers):
        a, b, w, h = c["box"]
        if a <= x + 0.5 < a + w and b <= y + 0.5 < b + h:
            return i
    return -1


def ways(level):
    """Where one can go from one room into another, or out: (room, room, along, x, y, long); `along` is 1 for a way to the right,
    and 0 for one up, X and Y are the lower left end of the line between them, and LONG is how far that is open."""
    if not level.chambers:
        return []
    inside = {(x, y): room_at(level, x, y) for c in level.chambers for a, b, w, h in [extent(c)] for x in range(a, a + w) for y in range(b, b + h) if not solid(level, x, y)}
    lines = {}
    for (x, y), i in inside.items():
        for along, there in ((1, (x + 1, y)), (0, (x, y + 1))):
            j = inside.get(there, i)
            if i != j:
                lines.setdefault((i, j, along, x if along else y), []).append(y if along else x)
    out = []
    for (i, j, along, line_), cells in sorted(lines.items()):
        cells.sort()
        while cells:
            n = 1
            while n < len(cells) and cells[n] == cells[0] + n:
                n += 1
            out.append((i, j, along, line_ + 1, cells[0], n) if along else (i, j, along, cells[0], line_ + 1, n))
            cells = cells[n:]
    return out
