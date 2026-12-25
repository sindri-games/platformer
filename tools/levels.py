"""Reads `levels/*.txt`: the shape of each area of the world, drawn in characters.

A file is `key: value` lines, a line of dashes, the map, a line of dashes, and
one line for each thing a character cannot say. Every place is in tiles from
the bottom-left corner of the area; `at` says where that corner is in the world,
and areas really do join there: an exit must meet its other half exactly.

    #  ground            =  ice a dash melts      -  ledge, solid from above
    ~  thin ice          ^ v < >  icicles         w  freezing water
    o  cinder            *  heart, three an area  S  spring
    c  coal, a dash back E  frostling             F  chillwisp
    B  brazier           H  the area's hearth     P  where a new game starts

    exit SIDE FROM TO AREA                  a way out; FROM and TO are tiles along that side
    gift X Y KIND                           dash, claws, spark or coat, found here
    bitter X Y WIDTH HEIGHT                 air too cold to be in without the coat
    under X Y WIDTH HEIGHT                  indoors, in an area that has a sky
    slab X Y WIDTH DX DY PERIOD [PHASE]     a moving slab, by its left end
    wisp X Y DX DY PERIOD [PHASE]           a chillwisp on a longer path
    draught X Y WIDTH HEIGHT                a column of rising air
    sign X Y ACTION TEXT                    a hint; ACTION picks its key names
"""

from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ROOT / "levels"

# In the order they are numbered, from one. Saves know an area by its number.
AREAS = ["frost", "crossing", "hollow", "drip", "works", "mill", "peak"]
GIFTS = ["dash", "claws", "spark", "coat"]
OPPOSITE = {"left": "right", "right": "left", "top": "bottom", "bottom": "top"}

LEDGE_THICK = 0.3
FROSTLING_PACE = 1.7


@dataclass
class Level:
    number: int
    slug: str
    name: str
    region: str
    keys: dict
    rows: list
    solids: list = field(default_factory=list)
    ledges: list = field(default_factory=list)
    thin: list = field(default_factory=list)
    ice: list = field(default_factory=list)
    hazards: list = field(default_factory=list)
    slabs: list = field(default_factory=list)
    springs: list = field(default_factory=list)
    coals: list = field(default_factory=list)
    foes: list = field(default_factory=list)
    draughts: list = field(default_factory=list)
    cinders: list = field(default_factory=list)
    hearts: list = field(default_factory=list)
    braziers: list = field(default_factory=list)
    signs: list = field(default_factory=list)
    exits: list = field(default_factory=list)
    gifts: list = field(default_factory=list)
    bitter: list = field(default_factory=list)
    under: list = field(default_factory=list)
    start: tuple = None
    hearth: tuple = None

    @property
    def corner(self):
        return tuple(int(v) for v in self.keys["at"].split(","))

    @property
    def edges(self):
        """The walls round the area, as high as anyone could climb, open where there is a way out."""
        w, h, tall = self.width, self.height, 2 * self.height + 30
        out = []
        for side, x in (("left", -2), ("right", w)):
            y = -4
            for low, high in sorted((e["low"], e["high"]) for e in self.exits if e["side"] == side):
                out.append((x, y, 2, low - y))
                y = high
            out.append((x, y, 2, tall - y))
        return out

    @property
    def width(self):
        return len(self.rows[0])

    @property
    def height(self):
        return len(self.rows)

    def at(self, column, row):
        """The character at a column and a row from the top; ground runs on past every side but the top."""
        if row < 0:
            return " "
        column = min(max(column, 0), self.width - 1)
        row = min(row, self.height - 1)
        return self.rows[row][column]


def rectangles(cells):
    """As few rectangles as cover the cells, greedily: (x, y, w, h) in cells."""
    left = set(cells)
    out = []
    for column, row in sorted(cells, key=lambda c: (c[1], c[0])):
        if (column, row) not in left:
            continue
        width = 1
        while (column + width, row) in left:
            width += 1
        height = 1
        while all((column + i, row + height) in left for i in range(width)):
            height += 1
        for i in range(width):
            for j in range(height):
                left.discard((column + i, row + j))
        out.append((column, row, width, height))
    return out


def runs(level, character):
    """Side-by-side cells of one character: (column, row, width)."""
    out = []
    for row, line in enumerate(level.rows):
        column = 0
        while column < len(line):
            if line[column] == character:
                start = column
                while column < len(line) and line[column] == character:
                    column += 1
                out.append((start, row, column - start))
            else:
                column += 1
    return out


def groups(level, character):
    """Cells of one character that touch, each group on its own."""
    cells = {(c, r) for r, line in enumerate(level.rows) for c, ch in enumerate(line) if ch == character}
    out = []
    while cells:
        stack, group = [min(cells)], set()
        while stack:
            cell = stack.pop()
            if cell in cells:
                cells.discard(cell)
                group.add(cell)
                c, r = cell
                stack += [(c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)]
        out.append(sorted(group))
    return sorted(out)


def load(path):
    head, body, tail = path.read_text().split("\n---\n")
    keys = dict(line.split(": ", 1) for line in head.splitlines() if line.strip())
    rows = body.split("\n")
    width = max(len(row) for row in rows)
    rows = [row.ljust(width) for row in rows]
    level = Level(AREAS.index(path.stem) + 1, path.stem, keys["name"], keys["region"], keys, rows)
    height = level.height
    solid = [(c, r) for r, line in enumerate(rows) for c, ch in enumerate(line) if ch == "#"]

    def rect(c, r, w, h):
        return (c, height - r - h, w, h)

    level.solids = [rect(*box) for box in rectangles(solid)]
    level.ledges = [(c, height - r, w) for c, r, w in runs(level, "-")]
    level.thin = [(c, height - r, w) for c, r, w in runs(level, "~")]
    level.ice = [[rect(*box) for box in rectangles(group)] for group in groups(level, "=")]
    for c, r, w in runs(level, "^"):
        level.hazards.append((c + 0.16, height - r - 1, w - 0.32, 0.42))
    for c, r, w in runs(level, "v"):
        level.hazards.append((c + 0.16, height - r - 0.42, w - 0.32, 0.42))
    for ch, shift in (("<", 0.58), (">", 0.0)):  # "<" points left, off a wall to its right
        for c, r, w, h in rectangles([(c, r) for r, line in enumerate(rows) for c, one in enumerate(line) if one == ch]):
            if w != 1:
                raise ValueError(f"{path.name}: {ch} at {c}, {height - r} is not on a wall")
            level.hazards.append((c + shift, height - r - h + 0.16, 0.42, h - 0.32))
    for c, r, w in runs(level, "w"):
        if r == 0 or rows[r - 1][c] != "w":
            level.hazards.append((c, height - r - 1, w, 0.6))
    for row, line in enumerate(rows):
        for column, ch in enumerate(line):
            x, y = column + 0.5, height - row - 0.5
            if ch == "o":
                level.cinders.append((x, y))
            elif ch == "*":
                level.hearts.append((x, y))
            elif ch == "S":
                level.springs.append((x, y - 0.5))
            elif ch == "c":
                level.coals.append((x, y))
            elif ch == "B":
                level.braziers.append((x, y))
            elif ch == "H":
                level.hearth = (x, y)
            elif ch == "P":
                level.start = (x, y - 0.07)
            elif ch == "F":
                level.foes.append(dict(x=x, y=y - 0.6, dx=0, dy=1.2, period=2.6, phase=(column % 5) / 5, walks=False))
            elif ch == "E":
                level.foes.append(frostling(level, column, row))
    for line in tail.splitlines():
        words = line.split()
        if not words or words[0] == "//":
            continue
        if words[0] == "slab":
            x, y, w, dx, dy, period, *phase = map(float, words[1:])
            level.slabs.append(dict(x=x, y=y, w=int(w), dx=dx, dy=dy, period=period, phase=phase[0] if phase else 0.0))
        elif words[0] == "wisp":
            x, y, dx, dy, period, *phase = map(float, words[1:])
            level.foes.append(dict(x=x, y=y, dx=dx, dy=dy, period=period, phase=phase[0] if phase else 0.0, walks=False))
        elif words[0] == "exit":
            level.exits.append(dict(side=words[1], low=int(words[2]), high=int(words[3]), to=words[4]))
        elif words[0] == "gift":
            level.gifts.append(dict(x=float(words[1]) + 0.5, y=float(words[2]) + 0.5, kind=words[3]))
        elif words[0] in ("bitter", "under"):
            getattr(level, words[0]).append(tuple(map(int, words[1:5])))
        elif words[0] == "draught":
            x, y, w, h = map(float, words[1:])
            level.draughts.append((x, y, w, h))
        elif words[0] == "sign":
            level.signs.append(dict(x=float(words[1]), y=float(words[2]), action=words[3], text=" ".join(words[4:])))
        else:
            raise ValueError(f"{path.name}: {line}")
    if len(level.hearts) != 3:
        raise ValueError(f"{path.name}: an area has three hearts")
    level.braziers.sort()
    if keys.get("braziers") == "up":
        level.braziers.sort(key=lambda b: b[1])
    return level


def frostling(level, column, row):
    """Walks as far as the ground under it goes, up to six tiles either way."""
    def open_floor(c):
        return level.at(c, row) not in "#=^wv<>" and level.at(c, row + 1) in "#=-" and 0 <= c < level.width

    left = right = column
    while left > column - 6 and open_floor(left - 1):
        left -= 1
    while right < column + 6 and open_floor(right + 1):
        right += 1
    span = max(right - left, 0.2)
    phase = 0.5 * (column - left) / span
    return dict(x=left + 0.5, y=level.height - row - 0.6, dx=span, dy=0, period=2 * span / FROSTLING_PACE, phase=round(phase, 4), walks=True)


def every():
    areas = [load(LEVELS / f"{slug}.txt") for slug in AREAS]
    for area in areas:
        for way in area.exits:
            way["back"] = other_half(areas, area, way)
    return areas


def span(area, way):
    """Where an exit is in the world: the line it lies on, and from where to where along it."""
    x, y = area.corner
    if way["side"] in ("left", "right"):
        return (x + (area.width if way["side"] == "right" else 0), y + way["low"], y + way["high"])
    return (y + (area.height if way["side"] == "top" else 0), x + way["low"], x + way["high"])


def other_half(areas, area, way):
    there = areas[AREAS.index(way["to"])]
    for back in there.exits:
        if back["to"] == area.slug and back["side"] == OPPOSITE[way["side"]]:
            if span(there, back) != span(area, way):
                raise ValueError(f"{area.slug} and {there.slug} do not meet: {span(area, way)}, {span(there, back)}")
            return back
    raise ValueError(f"{there.slug} has no way back to {area.slug}")


def arrival(area, way):
    """Where, and how fast, the hare comes in by this way: (x, y, vx, vy)."""
    middle = (way["low"] + way["high"]) / 2
    return {
        "left": (0.6, way["low"] + 0.43, 8, 0),
        "right": (area.width - 0.6, way["low"] + 0.43, -8, 0),
        "top": (middle, area.height - 0.5, 0, -4),
        "bottom": (middle, 0.43, 0, 16.5),
    }[way["side"]]


def for_the_solver(level):
    """What `src/sim.rs` reads: the same area with nothing in it but shapes."""
    return dict(
        name=level.name, number=level.number, width=level.width, height=level.height, start=level.start, hearth=level.hearth,
        solids=level.solids + level.edges, ledges=level.ledges, thin=level.thin, ice=level.ice, hazards=level.hazards, bitter=level.bitter,
        slabs=level.slabs, springs=level.springs, coals=level.coals, foes=level.foes, draughts=level.draughts,
        exits=[dict(side=e["side"], low=e["low"], high=e["high"], to=e["to"], arrive=arrival(level, e)) for e in level.exits],
        gifts=[(g["x"], g["y"]) for g in level.gifts],
        cold=float(level.keys.get("cold", 0)), cold_from=float(level.keys.get("cold_from", 0)),
    )
