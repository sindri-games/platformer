"""Reads `levels/*.txt`: the shape of each area of the world, drawn in characters.

A file is `key: value` lines, a line of dashes, the map, a line of dashes, and
one line for each thing a character cannot say. Every place is in tiles from
the bottom-left corner of the area; `at` says where that corner is in the world,
and areas really do join there: an exit must meet its other half exactly.
`sky` is for one that has another behind it than its region's, and `ground` for
one laid from other pieces in `art/ground`; `trees: none`
keeps the pines from coming up by themselves; and `prints` are where the
mountain has stood, each FROM TO Y, trodden down to ice.

    #  ground            =  ice a dash melts      -  ledge, solid from above
    ~  thin ice          ^ v < >  icicles         w  freezing water
    o  ember             *  heart                 S  spring
    c  coal, a dash back E  frostling             F  chillwisp
    B  brazier           H  the area's hearth     P  where the hare first stands
    :  loose earth, as solid as the ground but for a hare with the spade
    %  timber, as solid as the ground            |  ground under a frozen fall, which nothing can hold on to

    exit SIDE FROM TO AREA [far]            a way out; FROM and TO are tiles along that side. A `far` one
                                            need not meet its other half: there is a way between, in the dark.
                                            One with nothing but sky over it, on both sides, has no top to it
    gift X Y KIND                           dash, claws, spark, coat, blue, throw, great, hook or burrow, found here
    leaf X Y W FOOT                         a leaf on a stalk, rolled up at Y until there is a flare on it, and then W wide from X; it grows from FOOT
    vine X Y LONG                           one let down from the roof at Y, 2, 3 or 5 long. Others come up by themselves
    great-bloom X Y FOOT                    a flower as big as a door, behind everything, by its middle
    wood-bell X Y FOOT                      the ringer's, by what it hangs from; its rope comes down to where it can be jumped at from FOOT
    swing X Y LONG                          a lamp to swing from, by the ring under it, on so many tiles of chain
    bridge LEFT RIGHT Y                     what is left of the bridge, from one ledge to the other
    mended X Y WIDE                         where it belongs, by its left end, once it has been helped across
    line X Y X Y SAG TALL TALL              a rope over the roofs, for lamps to hang on, and how long a post it has at either end
    strung X Y X Y SAG                      a piece of the bridge, from one place to another, where nobody would put one
    reaches X Y LONG                        the end of a rope of it, by where it is tied, that holds itself out to whoever comes by
    old X Y WIDTH HEIGHT [heart] [crowd=N]  ice so old that it is blue: only a great flare opens it, and then it is gone for good.
                                            What is in it, if there is, is a heart. So many of those nobody remembers
                                            kneel on it, for what is behind it, and go in when it opens
    crack X Y WIDTH HEIGHT KIND             a way through the ground that only a flame fits: a `flue`, a `crack` or a hole between `roots`. The
                                            ground there stays as it is, and is as solid as ever to a hare
    wick X Y [bolt]                         a small lamp, by its foot, where only a flame gets to it; the doors by a `wick` open once it is
                                            lit, the first of them by the first lamp. A `bolt` is no lamp but the end of the cord that
                                            holds the bolt of such a door
    oil X Y                                 a flask of lamp oil, by its foot: the lantern holds a bar more
    bitter X Y WIDTH HEIGHT                 air too cold to be in without the coat
    deep X Y WIDTH HEIGHT                   where it goes down into the dark: it is a fall, without claws to hold on with
    slab X Y WIDTH DX DY PERIOD [PHASE] [thaw]
                                            a moving slab, by its left end; one that is to `thaw` hangs still
                                            until the area's stove or furnace is
    signal X Y FROM_X FROM_Y TO_X TO_Y [post] [by X Y]
                                            a fire bowl, by its foot, and the line it is tied to: a basket with a heart in it, at FROM until
                                            the bowl is lit, from a way off, and then at TO, which is where a post stands; and another at FROM, if it is said.
                                            Straight under FROM, it is let down on its own rope. BY is a ring the tie goes through
    wisp X Y DX DY PERIOD [PHASE]           a chillwisp on a longer path
    moths X Y WIDE MANY PERIOD              a lamp nobody lit, and so many moths going round it, as WIDE as that
    draught X Y WIDTH HEIGHT                a column of rising air
    breath X Y WIDTH HEIGHT PERIOD [PHASE]  the same, once the furnace is lit; until then it breathes out cold every
                                            PERIOD seconds, or for a PERIOD of nought not at all
    stream X Y WIDTH HEIGHT WAY             air that goes along, 1 to the right or -1, once the ice it is shut in behind is gone: that is
                                            the block of ice that is in it. Whatever is in the air there goes with it
    sign X Y ACTION TEXT                    a hint; ACTION picks its key names
    room X Y WIDTH HEIGHT                   the inside of a house, seen as if cut open
    inside X Y WIDTH HEIGHT KIND            that house painted as a whole, once there is a picture of it: see `cellars.py`
    hollow X Y WIDTH HEIGHT                 the same, but only rock behind it
    heat                                    all of it is too hot: the lantern fills by itself, and runs over
    pocket X Y WIDTH HEIGHT [N]             but not in here, where the cold got in; and so many of those nobody remembers with it
    bowl X Y                                a bowl that has to be fed three times; the doors by the `bowls` open once all of them are
    ember X Y                               what the mountain slept round
    ship WHICH X Y                          one of three, by the bottom left of its hull; the hull is drawn in the map as well
    harbour-light                           what goes round up there, when somebody comes to look at it
    drawn X Y WIDTH HEIGHT                  ground, or a wall, that is only there while there is light on it, and for a little after
    faded KIND X Y                          scenery of the same kind: nothing to bump into, but only to be seen by light
    mark X Y REACH                          a lamp there, by its foot; lit, it keeps whatever is within REACH
    mislaid PLACE X Y KIND                  a keepsake that has got lost down there, and comes along; PLACE is what the place is saved as
    belongs PLACE X Y REACH HX HY           where that belongs, and where it is hung: put back, it keeps all of the place for good, as far
                                            as REACH to either side
    somebody PLACE KIND X Y FACING          who lived there: nobody, until then. For `all` of the places it is once every one is whole
    company X Y                             the fire they wait at, once they all are
    white LEFT RIGHT Y                      a stretch where it stands, and is nearer each time it is looked at
    nothing X Y WIDTH HEIGHT                where whoever falls has fallen far enough
    beacon X Y SEA                          a light that goes round, by its lamp, over a sea with its top at SEA. What it falls on it takes
                                            the warmth from; and the water, every `w` with its top there, is ice for a while after
    bole X Y WIDTH HEIGHT                   a tree so big that there is room in it: the ground in there is bark, and what is hollow is wood
    scenery KIND X Y [LAYER]                a picture standing at X, Y
    black KIND X Y [wet=W] [turn=DEGREES] [until=FLAG]
                                            what they leave, where one has been: a `pool` of it on the ground; `drips`, by the top of what they hang over;
                                            a `hand`, by the middle of it, where one has leant on something; `tracks` of hands, by the middle of six tiles
                                            of them. W is from 0, dried in long ago, to 1, just now. On a door, it is gone when the door is
    lamp X Y [fails|ahead|black]            a dead street lamp, lit in passing; a `black` one has it run down over it; one that `fails` goes out again once, behind the hare,
                                            and then the one `ahead` is lit, by nobody
    follows FROM TO LAMP                    somebody's feet in the snow, behind the hare, as far as the lamp at TO; and then by the one at LAMP
    fouls LAMP                              that lamp, by its number, goes black once the hare is past it, and nobody is by it
    peeks X Y                               somebody looks over the edge at X, from the ground at Y, once the hare has its back to it
    shade KIND X Y FACING [HOUSE] [then:KIND]
                                            one of those who were here, seen only by firelight; and what it does once it has seen a flame
    memory KIND X Y [HOUSE]                 a thing as it was, seen the same way
    bell X Y NOTE                           a hanging bell that throws whatever lands on it
    chime X Y NOTE                          a small one, that rings in passing
    toll X Y                                the great bell, and what answers it
    bellfell X Y                            a bell that came down in a tree, over a fire, and has kept it: by the middle of its rim
    goesby X Y                              where the hare is, and the ground there, when what answered it goes over
    fire X Y HOUSE                          a household's hearth, to be lit
    door X Y WIDTH HEIGHT BY                a gate that opens when the `fires` of the village are lit, or its
                                            `hearth`, or all `seven` great ones, or all `places` under the mountain are whole, or the area's `stove`, or a `wick`, or the mountain has `woken`, or what was in the dog has `escaped`, or for `house1` that
                                            household's fire, which its door was frozen for the want of; what
                                            it is made of, and why it opens, is in tools/gates.py. One with a `keyhole` lets a flame by
    bars X Y WIDTH HEIGHT KIND              iron that never opens, and that a dash goes through once it is only flame: a `grate`, across a way or
                                            let into a floor, the bars of a `window`, or a `stove` with its door shut
    keepsake X Y KIND                       something left behind, to be read
    look X Y [after=FLAG] [until=FLAG] TEXT what is to be known of whatever is there, for whoever stands by it and looks
                                            up; on the floor; `/` starts a line, up to three, and `|` a page, up to three
    view X Y WIDTH HEIGHT SIZE [UP]         how much is seen from here, in tiles from top to bottom
    dog yard X Y LEFT RIGHT POST            the miller's dog, as far as it goes, and what it is tied to; `dog hearth X Y` once home
    giant                                   what holds up the lake: `tools/giant.py` knows where
    digger X Y LEFT RIGHT                   what listens under a wood, and how far along it goes
    snowman X Y LEFT RIGHT                  what three children made, and as far along its bit of road as it goes
    school LEFT RIGHT X Y FREE TIED         the classroom, wall to wall, and its floor; by the middle, where the bell comes down into it; the
                                            desk that is nobody's; and how high the bell is tied. Whoever is there sits at the desks
    class older X Y EVERY                   the first of the five seats of the three oldest, and how far apart they are
    night_lamp X Y                          hangs there, and burns from when the hare goes by until something else does
    hung_quilt X Y                          the quilt on its line, by the top of it, until somebody has been by
    snow_track X Y WIDE                     what it left in the snow when it went, once it has gone
    strayed X Y TO                          where it stands looking for whoever went by, and which way it goes when nobody looks
    leveret LEFT RIGHT FLOOR TOP            the hare when it was very small, going up between two walls, over and over
    snow_hare STEP X Y [waits=FLAG]         a small one that the snowman is making: at each of its steps in turn it is somewhere
                                            else, and does not go on from this one before FLAG
    foe KIND X Y [MORE] [found_X]            one of those that belong to a place, by its feet, from the start, or once found_X
                                            has been saved, or, with until_found_X, until then; `foes.decay` has what they do:
                                            heap X Y RANGE, as far as it goes either way; and drift, which is one with somebody in under it
                                            hill X Y RANGE, the same, and it comes along to whatever is warm
                                            hanger X Y FLOOR, by what it hangs from, over that floor
                                            owl X Y RANGE, where it sits, and how far it hears
                                            pike, cat, goat X Y LEFT RIGHT, and as far as they go; a pike is under the ice at Y
                                            drop X Y FLOOR PHASE, by what it hangs from, over that floor
                                            veil X Y FLOOR, where it hangs, by its lower edge, and where it lands
                                            stilts, bear, fox X Y LEFT RIGHT, as far as they go
                                            mouths X Y RANGE LEFT RIGHT, how far off they call, and where those that come keep to
                                            snapper X Y, by the foot of its stalk
                                            curl X Y RANGE, as far as it rolls either way
                                            ooze, wolf, stag X Y LEFT RIGHT, and as far as they go, all of it level; a stag wants a wall a bit past each
                                            crows X Y LEFT RIGHT, by the one that looks, the others to the right of it
                                            shreds X Y RANGE, by the middle of them, in the air
                                            swollen X Y LEFT RIGHT; what it throws up may lie a bit past each
                                            bulge X Y FLOOR LEFT RIGHT, by the roof it is in, and where it goes about when it has come down
                                            folded X Y, by the foot of it; it wants a wall, or something to stand among
                                            likeyou X Y RANGE, where it waits, and how far off it goes along
                                            hands X Y, in the middle of where they hold
                                            crawler X Y LEFT RIGHT, by the roof it hangs under, and how far along roofs and walls it goes
    howl X Y WIDTH HEIGHT LOUD              where the miller's dog is heard, for as long as it is left out there
    quilt LEFT RIGHT X Y                    the quilt, as far as it goes, and the beds it belongs on
    stoker LEFT RIGHT X Y                   the stoker, as far as it goes, and where it stood its shift
    belts LEFT RIGHT                        what of its floor goes, once the lever is down
    lift X TURN                             a grating in that floor, and whether it blows first or second
    tip X Y                                 a ladle over it, by the middle, hung from the roof
    furnace LEFT RIGHT FLOOR IN OUT         the inside of it: where the hare lands, and as far as it has to get to be out
    embers X Y                              a bed in there to be lit, from the lowest; the last of them burns blue
    ashfall X Y HEIGHT PHASE                where ash comes down in there, and how many beats after
    chamber X Y WIDTH HEIGHT SIZE [KIND]    a room: from outside it is not to be seen into, and inside it there is nothing else
                                            to see, at that SIZE. Doors are where two of them touch, and are found, framed and lit by themselves.
                                            One of a KIND is painted as a whole, by `cellars.py`
    finale X Y                              from where the mountain is seen to get up
    lip X Y DEPTH,DEPTH,...                 ground that comes down when it does, a tile wide for each DEPTH, its top at Y
    cloud X Y FULL CLEAR                    a bank of it across a way down, by its middle; all white at a height of FULL, and clear at CLEAR
    lands KIND X Y AFTER                    scenery that came down with the hare, so many seconds behind
    bird X Y [FLAG]                         a bird, until something comes near; with a FLAG, one that has come to that fire
    smoke X Y FLAG                          from a chimney's top, once FLAG has been saved
    flume X TO WEAK TO_WEAK                 the trough that stands on the timber from X to TO, and where it only holds a hare
    wheel X Y FLAG HX HY                    the mill's wheel, by its middle, and its house; it goes round again after FLAG
    kiln X Y                                a charcoal burners' stack, still going under its earth
    knock X Y                               a wall with somebody behind it, by the foot of it; as near as that, and three times
    sift X Y WIDTH                          where something comes down off the roof whenever the mountain takes a step
    rests X Y                               the mountain, by the middle of its head, once all seven fires are lit

and on the mountain itself, which breathes, all of it at once:

    sigh X Y WIDTH HEIGHT [PHASE]           a cleft it breathes by: out, it lifts, and in, it draws down
    heave X Y WIDTH DY [PHASE]              ground that comes up DY as it breathes in, by its left end
    dream FROM TO SPEED                     between these heights it sleeps badly, and the cold comes up after the hare
    storm X Y WIDTH HEIGHT                  where there is nothing to be seen but white
    guide X Y                               where the miller's dog waits next, if it was warmed
    quilted X Y WIDTH                       where the quilt lies, if it was, over whatever is there
    stoked X Y WIDTH HEIGHT                 what the stoker blows up, by the middle of the foot of it, if it was
    meets REGION AREA REACH                 the way to AREA leads into that REGION, and so many tiles on this side of it
                                            are between the two: ground, light and weather. Both sides say so
    gathered KIND X Y FACING [KEEPSAKE]     one who is seen by the last fire, if that was found
    vista FROM                              above this height the wind drops, and the valley and its fires are seen
"""

from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ROOT / "levels"

# By number, from one, which is how a save knows them. A new game starts in the
# keeper's house, the eighth.
AREAS = ["frost", "crossing", "hollow", "drip", "works", "mill", "peak", "keeper", "road", "bells", "wick", "watch", "undercroft", "lay", "still", "lakebed", "school", "gorge", "buried", "core", "harbour", "under"]
LAST = "peak"
CELL = (16, 12)  # a square of the map, in tiles; `hud.decay` marks the same ones
KEEPSAKES = ["mittens", "pole", "tongue", "recipe", "drawing", "rope", "lantern", "candle", "boot", "glass", "loaf", "names", "matches", "knitting", "toy", "list"]
HEARTHS = ["wick", "crossing", "hollow", "drip", "works", "mill", "lakebed"]  # the seven that bring the mountain down; `things.decay` knows them too
GIFTS = ["dash", "claws", "spark", "coat", "blue", "throw", "great", "hook", "burrow"]
BARS = ["grate", "window", "stove"]
BLACKS = ["pool", "drips", "hand", "tracks"]
CRACKS = ["flue", "crack", "roots"]
OPPOSITE = {"left": "right", "right": "left", "top": "bottom", "bottom": "top"}

STOVES = (6, 7)  # among the household fires

LEDGE_THICK = 0.3
LINE = 2.0  # how high over its foot a post holds its line
BREATH = 6.4  # how long the mountain takes over one; `alive.decay` and `src/sim.rs` know it too
FROSTLING_PACE = 1.7


SOLID = "#%|:"  # what nothing goes through


@dataclass
class Level:
    number: int
    slug: str
    name: str
    region: str
    keys: dict
    rows: list
    solids: list = field(default_factory=list)
    sheer: list = field(default_factory=list)
    loose: list = field(default_factory=list)
    leaves: list = field(default_factory=list)
    vines: list = field(default_factory=list)
    great_blooms: list = field(default_factory=list)
    wood_bells: list = field(default_factory=list)
    ledges: list = field(default_factory=list)
    thin: list = field(default_factory=list)
    ice: list = field(default_factory=list)
    hazards: list = field(default_factory=list)
    slabs: list = field(default_factory=list)
    springs: list = field(default_factory=list)
    coals: list = field(default_factory=list)
    foes: list = field(default_factory=list)
    draughts: list = field(default_factory=list)
    breaths: list = field(default_factory=list)
    cinders: list = field(default_factory=list)
    hearts: list = field(default_factory=list)
    braziers: list = field(default_factory=list)
    signs: list = field(default_factory=list)
    exits: list = field(default_factory=list)
    gifts: list = field(default_factory=list)
    bitter: list = field(default_factory=list)
    deep: list = field(default_factory=list)
    rooms: list = field(default_factory=list)
    insides: list = field(default_factory=list)
    hollows: list = field(default_factory=list)
    boles: list = field(default_factory=list)
    heat: bool = False
    pockets: list = field(default_factory=list)
    bowls: list = field(default_factory=list)
    ember: tuple | None = None
    beacon: tuple | None = None
    harbour_light: bool = False
    drawn: list = field(default_factory=list)
    faded: list = field(default_factory=list)
    marks: list = field(default_factory=list)
    mislaid: list = field(default_factory=list)
    belongs: dict = field(default_factory=dict)
    somebody: list = field(default_factory=list)
    company: tuple | None = None
    whites: list = field(default_factory=list)
    ships: list = field(default_factory=list)
    scenery: list = field(default_factory=list)
    lamps: list = field(default_factory=list)
    fails: list = field(default_factory=list)
    ahead: list = field(default_factory=list)
    follows: tuple = None
    fouls: int = None
    black: list = field(default_factory=list)
    fouled: list = field(default_factory=list)
    peeks: tuple = None
    swings: list = field(default_factory=list)
    strung: list = field(default_factory=list)
    lines: list = field(default_factory=list)
    bridge: tuple | None = None
    mended: list = field(default_factory=list)
    reaches: list = field(default_factory=list)
    shades: list = field(default_factory=list)
    memories: list = field(default_factory=list)
    bells: list = field(default_factory=list)
    chimes: list = field(default_factory=list)
    tolls: list = field(default_factory=list)
    goes_by: list = field(default_factory=list)
    fell: tuple | None = None
    fires: list = field(default_factory=list)
    doors: list = field(default_factory=list)
    bars: list = field(default_factory=list)
    keepsakes: list = field(default_factory=list)
    looks: list = field(default_factory=list)
    views: list = field(default_factory=list)
    chambers: list = field(default_factory=list)
    finale: tuple = None
    lip: dict = None
    clouds: list = field(default_factory=list)
    lands: list = field(default_factory=list)
    birds: list = field(default_factory=list)
    smokes: list = field(default_factory=list)
    wheels: list = field(default_factory=list)
    flume: list = field(default_factory=list)
    rests: tuple = None
    kilns: list = field(default_factory=list)
    sifts: list = field(default_factory=list)
    knocks: list = field(default_factory=list)
    dog: dict = None
    snowman: dict = None
    digger: dict = None
    giant: bool = False
    school: dict = None
    older: tuple = None
    strayed: list = field(default_factory=list)
    night_lamps: list = field(default_factory=list)
    hung_quilts: list = field(default_factory=list)
    snow_tracks: list = field(default_factory=list)
    snow_hares: list = field(default_factory=list)
    leverets: list = field(default_factory=list)
    quilt: dict = None
    stoker: dict = None
    hall: dict = field(default_factory=lambda: dict(belts=None, lift=[], tip=[], furnace=None, embers=[], ashfall=[]))
    signals: list = field(default_factory=list)
    old: list = field(default_factory=list)
    oils: list = field(default_factory=list)
    cracks: list = field(default_factory=list)
    wicks: list = field(default_factory=list)
    bolts: list = field(default_factory=list)
    moth_lamps: list = field(default_factory=list)
    streams: list = field(default_factory=list)
    sighs: list = field(default_factory=list)
    dreams: list = field(default_factory=list)
    storms: list = field(default_factory=list)
    guides: list = field(default_factory=list)
    howls: list = field(default_factory=list)
    small: list = field(default_factory=list)
    quilted: list = field(default_factory=list)
    stoked: list = field(default_factory=list)
    gathered: list = field(default_factory=list)
    meets: list = field(default_factory=list)
    vista: float = None
    start: tuple = None
    hearth: tuple = None

    @property
    def boards(self):
        """What goes over the hole in the school's ceiling, until the bell comes through it: (x, y, wide)."""
        return [(self.school["at"][0] - 3.5, self.school["at"][1] + 14, 7)] if self.school else []

    @property
    def firm(self):
        """The ground, but for what a flame gets through, which is a thing of its own."""
        inside = {(c, r) for x, y, w, h in (c["box"] for c in self.cracks) for c in range(x, x + w) for r in range(y, y + h)}
        if not inside:
            return self.solids
        left = [(c, r) for x, y, w, h in self.solids for c in range(x, x + w) for r in range(y, y + h) if (c, r) not in inside]
        return [piece for box in rectangles(left) for piece in in_pieces(*box)]

    @property
    def stove(self):
        """The fire that changes the place it is in: under Hearthwick, or in the works. Nought if there is none."""
        return next((f["house"] for f in self.fires if f["house"] in STOVES), 0)

    @property
    def sky(self):
        return self.keys.get("sky", self.region)

    @property
    def ground(self):
        return self.keys.get("ground", self.region)

    @property
    def prints(self):
        return [tuple(int(v) for v in one.split()) for one in self.keys.get("prints", "").split(",") if one.strip()]

    @property
    def corner(self):
        return tuple(int(v) for v in self.keys["at"].split(","))

    @property
    def edges(self):
        """What stops anything that gets past the ground on the way round. There is always something to see in front of it,
        nothing can hold on to it, and it is open where there is a way out, and over that if there is only sky."""
        w, h, tall = self.width, self.height, 2 * self.height + 30
        out = []
        for side, x in (("left", -2), ("right", w)):
            y = -4
            for e in sorted((e for e in self.exits if e["side"] == side), key=lambda e: e["low"]):
                out.append((x, y, 2, e["low"] - y))
                y = tall if self.open_above(e) else e["high"]
            if y < tall:
                out.append((x, y, 2, tall - y))
        return out

    def open_above(self, way):
        """Whether there is nothing over this way out but the sky."""
        if way["side"] not in ("left", "right"):
            return False
        return all(row[0 if way["side"] == "left" else -1] not in SOLID for row in self.rows[: self.height - way["high"]])

    def bare_sides(self):
        """Where air comes to the side of the area and there is no way out: (side, y)."""
        out = []
        for side, column in (("left", 0), ("right", -1)):
            ways = [e for e in self.exits if e["side"] == side]
            for y in range(self.height):
                if self.rows[self.height - 1 - y][column] not in SOLID and not any(e["low"] <= y and (y < e["high"] or self.open_above(e)) for e in ways):
                    out.append((side, y))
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


LONGEST = 48  # tiles, of one piece of ground: near the middle of a very long one the hare sinks into it, and is caught


def in_pieces(x, y, w, h):
    """A box as boxes that are none of them too long, side by side."""
    across, up = -(-w // LONGEST), -(-h // LONGEST)
    xs, ys = [x + w * i // across for i in range(across + 1)], [y + h * i // up for i in range(up + 1)]
    return [(a, b, c - a, d - b) for a, c in zip(xs, xs[1:]) for b, d in zip(ys, ys[1:])]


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
    solid = [(c, r) for r, line in enumerate(rows) for c, ch in enumerate(line) if ch in "#%"]
    sheer = [(c, r) for r, line in enumerate(rows) for c, ch in enumerate(line) if ch == "|"]

    def rect(c, r, w, h):
        return (c, height - r - h, w, h)

    level.solids = [rect(*piece) for box in rectangles(solid) for piece in in_pieces(*box)]
    level.sheer = [rect(*box) for box in rectangles(sheer)]
    level.loose = [rect(*box) for cells in groups(level, ":") for box in rectangles(cells)]
    # What goes out of the top of the picture goes on, too smooth to be followed.
    level.sheer += [(c, height, w, height + 30) for c, _, w, _ in rectangles([(c, 0) for c, ch in enumerate(rows[0]) if ch in SOLID])]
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
            thaw = words[-1] == "thaw"
            x, y, w, dx, dy, period, *phase = map(float, words[1:-1] if thaw else words[1:])
            level.slabs.append(dict(x=x, y=y, w=int(w), dx=dx, dy=dy, period=period, phase=phase[0] if phase else 0.0, thaw=thaw))
        elif words[0] == "wisp":
            x, y, dx, dy, period, *phase = map(float, words[1:])
            level.foes.append(dict(x=x, y=y, dx=dx, dy=dy, period=period, phase=phase[0] if phase else 0.0, walks=False))
        elif words[0] == "exit":
            level.exits.append(dict(side=words[1], low=int(words[2]), high=int(words[3]), to=words[4], far=words[5:] == ["far"]))
        elif words[0] == "gift":
            level.gifts.append(dict(x=float(words[1]) + 0.5, y=float(words[2]) + 0.5, kind=words[3]))
        elif words[0] == "bitter":
            level.bitter.append(tuple(map(int, words[1:5])))
        elif words[0] == "deep":
            level.deep.append(tuple(map(int, words[1:5])))
        elif words[0] == "draught":
            x, y, w, h = map(float, words[1:])
            level.draughts.append((x, y, w, h))
        elif words[0] == "stream":
            x, y, w, h = box = tuple(map(int, words[1:5]))
            shut = [i for i, boxes in enumerate(level.ice) if any(a < x + w and a + c > x and b < y + h and b + d > y for a, b, c, d in boxes)]
            if len(shut) != 1:
                raise ValueError(f"{level.name}: a stream is shut in behind one block of ice, and not {len(shut)}")
            level.streams.append(dict(box=box, way=int(words[5]), ice=shut[0]))
        elif words[0] == "breath":
            x, y, w, h, period, *phase = map(float, words[1:])
            level.breaths.append(dict(box=(x, y, w, h), period=period, phase=phase[0] if phase else 0.0))
        elif words[0] == "signal":
            at = [float(v) for v in words[1:7]]
            level.signals.append(dict(at=tuple(at[:2]), start=tuple(at[2:4]), end=(at[4], at[5] + LINE), heart=len(level.hearts), post="post" in words, by=[tuple(float(v) for v in words[-2:])] if "by" in words else []))
            level.hearts.append((at[2], at[3] - 0.82))
        elif words[0] == "sign":
            level.signs.append(dict(x=float(words[1]), y=float(words[2]), action=words[3], text=" ".join(words[4:])))
        elif not standing(level, words):
            raise ValueError(f"{path.name}: {line}")
    level.braziers.sort()
    if keys.get("braziers") == "up":
        level.braziers.sort(key=lambda b: b[1])
    return level


def standing(level, words):
    """Something that is there to be seen, heard or lit. False if it is not one."""
    kind, rest = words[0], words[1:]
    num = lambda *at: tuple(float(rest[i]) for i in at)  # noqa: E731
    if kind == "room":
        level.rooms.append(tuple(map(int, rest)))
    elif kind == "inside":
        level.insides.append(dict(box=num(0, 1, 2, 3), kind=rest[4]))
    elif kind == "hollow":
        level.hollows.append(tuple(map(int, rest)))
    elif kind == "heat":
        level.heat = True
    elif kind == "pocket":
        level.pockets.append(tuple(map(int, rest)))
    elif kind == "bowl":
        level.bowls.append(num(0, 1))
    elif kind == "ship":
        level.ships.append(num(0, 1, 2))
    elif kind == "drawn":
        level.drawn.append(tuple(map(int, rest)))
    elif kind == "faded":
        level.faded.append((rest[0], *num(1, 2)))
    elif kind == "mark":
        level.marks.append(num(0, 1, 2))
    elif kind == "mislaid":
        level.mislaid.append((rest[0], *num(1, 2), rest[3]))
    elif kind == "belongs":
        level.belongs[rest[0]] = num(1, 2, 3, 4, 5)
    elif kind == "somebody":
        level.somebody.append((rest[0], rest[1], *num(2, 3), int(rest[4])))
    elif kind == "company":
        level.company = num(0, 1)
    elif kind == "white":
        level.whites.append(num(0, 1, 2))
    elif kind == "nothing":
        level.hazards.append(num(0, 1, 2, 3))
    elif kind == "harbour-light":
        level.harbour_light = True
    elif kind == "beacon":
        level.beacon = num(0, 1, 2)
    elif kind == "ember":
        level.ember = num(0, 1)
    elif kind == "bole":
        level.boles.append(tuple(map(int, rest)))
    elif kind == "scenery":
        level.scenery.append(dict(kind=rest[0], x=float(rest[1]), y=float(rest[2]), layer=int(rest[3]) if len(rest) > 3 else None))
    elif kind == "black":
        more = dict(part.split("=") for part in rest[3:])
        if rest[0] not in BLACKS or set(more) - {"wet", "turn", "until"}:
            return False
        level.black.append(dict(kind=rest[0], x=float(rest[1]), y=float(rest[2]), wet=float(more.get("wet", 1)), turn=float(more.get("turn", 0)), until=more.get("until", "")))
    elif kind == "fouls":
        level.fouls = int(rest[0])
    elif kind == "lamp":
        level.lamps.append(num(0, 1))
        if "black" in rest:
            level.fouled.append(len(level.lamps) - 1)
        if "fails" in rest:
            level.fails.append(len(level.lamps) - 1)
        if "ahead" in rest:
            level.ahead.append(len(level.lamps) - 1)
    elif kind == "follows":
        level.follows = num(0, 1, 2)
    elif kind == "peeks":
        level.peeks = num(0, 1)
    elif kind == "bridge":
        level.bridge = num(0, 1, 2)
    elif kind == "mended":
        level.mended.append(tuple(map(int, rest)))
    elif kind == "line":
        level.lines.append(num(0, 1, 2, 3, 4, 5, 6))
    elif kind == "strung":
        level.strung.append(num(0, 1, 2, 3, 4))
    elif kind == "reaches":
        level.reaches.append((*num(0, 1), int(rest[2])))
    elif kind == "leaf":
        level.leaves.append(num(0, 1, 2, 3))
    elif kind == "vine":
        level.vines.append(num(0, 1, 2))
    elif kind == "great-bloom":
        level.great_blooms.append(num(0, 1, 2))
    elif kind == "wood-bell":
        level.wood_bells.append(num(0, 1, 2))
    elif kind == "swing":
        level.swings.append(num(0, 1, 2))
    elif kind == "shade":
        then = next((w[5:] for w in rest if w.startswith("then:")), "")
        rest = [w for w in rest if not w.startswith("then:")]
        level.shades.append(dict(kind=rest[0], x=float(rest[1]), y=float(rest[2]), facing=int(rest[3]), house=int(rest[4]) if len(rest) > 4 else 0, then=then))
    elif kind == "memory":
        level.memories.append(dict(kind=rest[0], x=float(rest[1]), y=float(rest[2]), house=int(rest[3]) if len(rest) > 3 else 0))
    elif kind == "bell":
        level.bells.append(dict(x=float(rest[0]), y=float(rest[1]), note=int(rest[2])))
        level.springs.append(num(0, 1))
    elif kind == "chime":
        level.chimes.append(dict(x=float(rest[0]), y=float(rest[1]), note=int(rest[2])))
    elif kind == "toll":
        level.tolls.append(num(0, 1))
    elif kind == "bellfell":
        level.fell = num(0, 1)
    elif kind == "goesby":
        level.goes_by.append(num(0, 1))
    elif kind == "fire":
        level.fires.append(dict(x=float(rest[0]), y=float(rest[1]), house=int(rest[2])))
    elif kind == "door":
        level.doors.append(dict(box=tuple(map(int, rest[:4])), by=rest[4], keyhole=rest[5:] == ["keyhole"]))
    elif kind == "bars":
        x, y, w, h = map(int, rest[:4])
        if rest[4] not in BARS:
            return False
        level.bars.append(dict(box=(x, y, w, h), kind=rest[4]))
    elif kind == "old":
        x, y, w, h = map(int, rest[:4])
        crowd = [int(part.removeprefix("crowd=")) for part in rest[4:] if part.startswith("crowd=")]
        heart = "heart" in rest[4:]
        level.old.append(dict(box=(x, y, w, h), heart=len(level.hearts) if heart else -1, crowd=sum(crowd)))
        if heart:
            level.hearts.append((x + w / 2, y + 1.1))
    elif kind == "crack":
        if rest[4] not in CRACKS:
            return False
        level.cracks.append(dict(box=tuple(map(int, rest[:4])), kind=rest[4]))
    elif kind == "wick":
        level.wicks.append(num(0, 1))
        if rest[2:] == ["bolt"]:
            level.bolts.append(len(level.wicks) - 1)
    elif kind == "oil":
        level.oils.append(num(0, 1))
    elif kind == "keepsake":
        level.keepsakes.append(dict(x=float(rest[0]), y=float(rest[1]), kind=rest[2]))
    elif kind == "look":
        if not any(len(w) > 1 and "=" not in w for w in rest[2:]):
            raise ValueError(f"a look at {rest[0]} {rest[1]} that says nothing")
        when = dict(w.split("=") for w in rest[2:4] if "=" in w)
        level.looks.append(dict(at=num(0, 1), after=when.get("after", ""), until=when.get("until", ""), pages=[page.split("/") for page in " ".join(w for w in rest[2:] if "=" not in w).split("|")]))
    elif kind == "view":
        level.views.append(dict(box=num(0, 1, 2, 3), size=float(rest[4]), up=float(rest[5]) if len(rest) > 5 else 0.0))
    elif kind == "chamber":
        level.chambers.append(dict(box=num(0, 1, 2, 3), size=float(rest[4]), kind=rest[5] if len(rest) > 5 else ""))
    elif kind == "dog":
        level.dog = dict(at=num(1, 2), ends=num(3, 4) if rest[0] == "yard" else None, post=float(rest[5]) if rest[0] == "yard" else 0.0)
    elif kind == "giant":
        level.giant = True
    elif kind == "digger":
        level.digger = dict(at=num(0, 1), ends=num(2, 3))
    elif kind == "snowman":
        level.snowman = dict(at=num(0, 1), ends=num(2, 3))
    elif kind == "school":
        level.school = dict(ends=num(0, 1), at=num(2, 3), free=num(4)[0], tied=num(5)[0])
    elif kind == "class":
        level.older = num(1, 2, 3)
    elif kind in ("night_lamp", "hung_quilt"):
        getattr(level, kind + "s").append(num(0, 1))
    elif kind == "snow_track":
        level.snow_tracks.append(num(0, 1, 2))
    elif kind == "strayed":
        level.strayed.append(num(0, 1, 2))
    elif kind == "leveret":
        level.leverets.append(num(0, 1, 2, 3))
    elif kind == "snow_hare":
        level.snow_hares.append((*num(0, 1, 2), rest[3].split("=")[1] if len(rest) > 3 else ""))
    elif kind == "quilt":
        level.quilt = dict(ends=num(0, 1), at=num(2, 3))
    elif kind == "stoker":
        level.stoker = dict(ends=num(0, 1), at=num(2, 3))
    elif kind in level.hall:
        numbers = num(*range(len(rest)))
        if kind in ("belts", "furnace"):
            level.hall[kind] = numbers
        else:
            level.hall[kind].append(numbers)
    elif kind == "moths":
        x, y, wide, many, period = num(0, 1, 2, 3, 4)
        for i in range(int(many)):
            level.foes.append(dict(x=x, y=y, dx=wide, dy=round(wide * 0.8, 4), period=period, phase=round(i / many, 4), walks=False, lamp=len(level.moth_lamps)))
        level.moth_lamps.append((x, y))
    elif kind == "finale":
        level.finale = num(0, 1)
    elif kind == "lip":
        x, y, depths = int(rest[0]), int(rest[1]), [int(d) for d in rest[2].split(",")]
        level.lip = dict(x=x, y=y, wide=len(depths), depths=depths, solids=rectangles([(x + i, y - 1 - k) for i, deep in enumerate(depths) for k in range(deep)]))
    elif kind == "cloud":
        level.clouds.append(num(0, 1, 2, 3))
    elif kind == "lands":
        level.lands.append(dict(kind=rest[0], x=float(rest[1]), y=float(rest[2]), after=float(rest[3])))
    elif kind == "bird":
        level.birds.append(dict(x=float(rest[0]), y=float(rest[1]), when=rest[2] if len(rest) > 2 else ""))
    elif kind == "smoke":
        level.smokes.append(dict(x=float(rest[0]), y=float(rest[1]), when=rest[2]))
    elif kind == "flume":
        level.flume = [int(n) for n in rest]
    elif kind == "wheel":
        level.wheels.append(dict(at=num(0, 1), when=rest[2], house=num(3, 4)))
    elif kind == "kiln":
        level.kilns.append(num(0, 1))
    elif kind == "knock":
        level.knocks.append(num(0, 1))
    elif kind == "sift":
        level.sifts.append(num(0, 1, 2))
    elif kind == "rests":
        level.rests = num(0, 1)
    elif kind == "sigh":
        level.sighs.append(dict(box=num(0, 1, 2, 3), phase=float(rest[4]) if len(rest) > 4 else 0.0))
    elif kind == "heave":
        x, y, wide, dy = num(0, 1, 2, 3)
        level.slabs.append(dict(x=x, y=y, w=int(wide), dx=0.0, dy=dy, period=BREATH, phase=float(rest[4]) if len(rest) > 4 else 0.5, thaw=False, heaves=True))
    elif kind == "dream":
        level.dreams.append(num(0, 1, 2))
    elif kind == "storm":
        level.storms.append(num(0, 1, 2, 3))
    elif kind == "foe":
        level.small.append(dict(kind=rest[0], at=num(1, 2), more=[float(n) for n in rest[3:] if not n[0].isalpha()], after=rest[-1] if rest[-1][0].isalpha() else ""))
    elif kind == "howl":
        level.howls.append(num(0, 1, 2, 3, 4))
    elif kind == "guide":
        level.guides.append(num(0, 1))
    elif kind == "quilted":
        level.quilted.append(num(0, 1, 2))
    elif kind == "stoked":
        level.stoked.append(num(0, 1, 2, 3))
    elif kind == "meets":
        level.meets.append(dict(region=rest[0], to=rest[1], reach=int(rest[2])))
    elif kind == "gathered":
        level.gathered.append(dict(kind=rest[0], x=float(rest[1]), y=float(rest[2]), facing=int(rest[3]), keepsake=KEEPSAKES.index(rest[4]) if len(rest) > 4 else -1))
    elif kind == "vista":
        level.vista = num(0)[0]
    else:
        return False
    return True


def frostling(level, column, row):
    """Walks as far as the ground under it goes, up to six tiles either way."""
    def open_floor(c):
        return level.at(c, row) not in "#=^wv<>" and level.at(c, row + 1) in "#=-:" and 0 <= c < level.width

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
        for meets in area.meets:
            there = areas[AREAS.index(meets["to"])]
            back = next((m for m in there.meets if m["to"] == area.slug), None)
            if back is None or there.region != meets["region"]:
                raise ValueError(f"{area.slug} says it meets {meets['to']}, which is {there.region} and does not say so")
            meets["ground"] = there.keys.get("ground", there.region)
            meets["back"] = back["reach"]  # how far the same stretch goes on over there
    return areas


def span(area, way):
    """Where an exit is in the world: the line it lies on, and from where to where along it."""
    x, y = area.corner
    if way["side"] in ("left", "right"):
        return (x + (area.width if way["side"] == "right" else 0), y + way["low"], y + way["high"])
    return (y + (area.height if way["side"] == "top" else 0), x + way["low"], x + way["high"])


def other_half(areas, area, way):
    there = areas[AREAS.index(way["to"])]
    backs = [back for back in there.exits if back["to"] == area.slug and (way["far"] or back["side"] == OPPOSITE[way["side"]])]
    if not backs:
        raise ValueError(f"{there.slug} has no way back to {area.slug}")
    if way["far"]:
        return backs[0]
    for back in backs:
        if span(there, back) == span(area, way):
            return back
    raise ValueError(f"{area.slug} and {there.slug} do not meet: {span(area, way)}, {[span(there, back) for back in backs]}")


def arrival(area, way):
    """Where, and how fast, the hare comes in by this way: (x, y, vx, vy)."""
    middle = (way["low"] + way["high"]) / 2
    return {
        "left": (0.6, way["low"] + 0.43, 8, 0),
        "right": (area.width - 0.6, way["low"] + 0.43, -8, 0),
        "top": (middle, area.height - 0.5, 0, -4),
        "bottom": (middle, 0.43, 0, 16.5),
    }[way["side"]]


# The light at the harbour: how fast its foot goes over the sea, in tiles a second, how often
# it comes, how wide it is, and for how long the water stays ice behind it.
BEACON = dict(speed=14, period=11, wide=11, holds=6.8, dark=41)
FLOE = 2


def floes(level):
    """The sea in pieces, as it freezes: (x, y, w, how long after the light has left the lamp)."""
    if not level.beacon:
        return []
    lamp, _, sea = level.beacon
    out, r = [], int(level.height - sea)
    for cs in together(c for c in range(level.width) if level.at(c, r) == "w" and level.at(c, r - 1) != "w"):
        for x in range(cs[0], cs[-1] + 1, FLOE):
            if abs(x + 1 - lamp) < BEACON["dark"]:
                continue  # it is darkest under the lamp
            w = min(FLOE, cs[-1] + 1 - x)
            out.append((x, sea, w, round(abs(x + w / 2 - lamp) / BEACON["speed"], 4)))
    return out


def together(columns):
    out = []
    for c in columns:
        if out and out[-1][-1] == c - 1:
            out[-1].append(c)
        else:
            out.append([c])
    return out


# Doors by something that has happened, and not by anything lit.
LATER = ("woken", "escaped")


def for_the_solver(level):
    """What `src/sim.rs` reads: the same area with nothing in it but shapes."""
    return dict(
        name=level.name, number=level.number, width=level.width, height=level.height, start=level.start, hearth=level.hearth,
        solids=level.solids + (level.lip["solids"] if level.lip else []), lip=level.lip["solids"] if level.lip else [], sheer=level.sheer + level.edges, loose=level.loose, leaves=[dict(x=x, y=y, w=w, bud=(x + w / 2, y + 0.1)) for x, y, w, _ in level.leaves], ledges=level.ledges + level.boards, thin=level.thin, ice=level.ice, hazards=level.hazards, bitter=level.bitter, deep=level.deep,
        floes=[dict(x=x, y=y, w=w, after=after, period=BEACON["period"], holds=BEACON["holds"]) for x, y, w, after in floes(level)],
        slabs=level.slabs, springs=level.springs[len(level.bells):], **({"bells": [(b["x"], b["y"]) for b in level.bells]} if level.bells else {}), coals=level.coals, hooks=[(x, y) for x, y, _ in level.swings], mended=level.mended, foes=level.foes, lamps=level.moth_lamps, draughts=level.draughts, breaths=level.breaths,
        exits=[dict(side=e["side"], low=e["low"], high=e["high"], to=e["to"], arrive=arrival(level, e)) for e in level.exits],
        gifts=[(g["x"], g["y"]) for g in level.gifts] + [(k["x"], k["y"] + 0.5) for k in level.keepsakes] + [(x, y + 0.5) for x, y in level.oils],
        fires=[(f["x"], f["y"]) for f in level.fires], doors=[(d["box"], 2 + int(d["by"][5:]) if d["by"].startswith("house") else ["fires", "hearth", "seven"].index("fires" if d["by"] == "stove" else d["by"])) for d in level.doors if d["by"] not in ("wick", "bowls", "light", "places", *LATER)],
        lids=[d["box"] for d in level.doors if d["by"] in LATER], within=[d["box"] for d in level.doors if d["by"] in ("wick", "bowls", "light", "places")], bars=[b["box"] for b in level.bars], old=[o["box"] for o in level.old], sighs=level.sighs, streams=level.streams, dreams=[dict(zip(("from", "to", "speed"), d)) for d in level.dreams], quilted=level.quilted, stoked=[(x - w / 2, y, w, h) for x, y, w, h in level.stoked],
    )
