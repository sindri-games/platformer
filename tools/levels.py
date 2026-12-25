"""Reads `levels/*.txt`: the shape of each level, drawn in characters.

A file is `key: value` lines, a line of dashes, the map, a line of dashes, and
one line for each thing a character cannot say. Every place is in tiles from
the bottom-left corner of the map.

    #  ground            =  ice a dash melts      -  ledge, solid from above
    ~  thin ice          ^ v < >  icicles         w  freezing water
    o  cinder            *  heart, three a level  S  spring
    c  coal, a dash back E  frostling             F  chillwisp
    B  brazier           H  the hearth            P  where the hare starts
    :  ground seen behind, not solid

    slab X Y WIDTH DX DY PERIOD [PHASE]     a moving slab, by its left end
    wisp X Y DX DY PERIOD [PHASE]           a chillwisp on a longer path
    draught X Y WIDTH HEIGHT                a column of rising air
    sign X Y ACTION TEXT                    a hint; ACTION picks its key names
"""

from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ROOT / "levels"

LEDGE_THICK = 0.3
FROSTLING_PACE = 1.7


@dataclass
class Level:
    number: int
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
    start: tuple = None
    hearth: tuple = None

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
    level = Level(int(path.stem.split("-")[1]), keys["name"], keys["region"], keys, rows)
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
    for row in range(height):
        for column in range(width):
            if rows[row][column] == "<":  # points left, off a wall to its right
                level.hazards.append((column + 0.58, height - row - 0.84, 0.42, 0.68))
            if rows[row][column] == ">":
                level.hazards.append((column, height - row - 0.84, 0.42, 0.68))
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
        elif words[0] == "draught":
            x, y, w, h = map(float, words[1:])
            level.draughts.append((x, y, w, h))
        elif words[0] == "sign":
            level.signs.append(dict(x=float(words[1]), y=float(words[2]), action=words[3], text=" ".join(words[4:])))
        else:
            raise ValueError(f"{path.name}: {line}")
    if not level.start or not level.hearth or len(level.hearts) != 3:
        raise ValueError(f"{path.name}: a level has a start, a hearth and three hearts")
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
    return [load(path) for path in sorted(LEVELS.glob("level-*.txt"))]


def for_the_solver(level):
    """What `src/sim.rs` reads: the same level with nothing in it but shapes."""
    return dict(
        name=level.name, width=level.width, height=level.height, start=level.start, hearth=level.hearth,
        solids=level.solids, ledges=level.ledges, thin=level.thin, ice=level.ice, hazards=level.hazards,
        slabs=level.slabs, springs=level.springs, coals=level.coals, foes=level.foes, draughts=level.draughts,
        braziers=level.braziers, hearts=level.hearts, cinders=level.cinders,
        via=[tuple(map(float, p.split(','))) for p in level.keys.get('via', '').split()],
        cold=float(level.keys.get('cold', 0)), climbs=level.keys.get('braziers') == 'up',
    )
