//! The hare's rules once more, in Rust: fast enough for a search to play a
//! level millions of steps deep.
//!
//! `assets/scripts/hare.decay` and `things.decay` are the game. This copies
//! them so [`crate::solver`] can look for a way through, and what it finds is
//! then played on the real game by `tests/the_world_can_be_finished.rs`,
//! which is where a disagreement between the two shows up.

use serde::Deserialize;

pub const DT: f64 = 1.0 / 60.0;
const HALF_W: f64 = 0.3;
const HALF_H: f64 = 0.42;
const SKIN: f64 = 0.01;
const LEDGE_THICK: f64 = 0.3;

const RUN: f64 = 8.0;
const JUMP: f64 = 15.0;
const DASH: f64 = 20.0;
const DASH_TIME: f64 = 0.145;
/// The flare: how long it burns, how soon there can be another, how far off
/// its middle is and how far it reaches from there.
const FLARE_TIME: f64 = 0.11;
const FLARE_REST: f64 = 0.295;
const FLARE_AWAY: f64 = 1.1;
const FLARE_HALF: f64 = 0.75;
const COYOTE: f64 = 0.095;
const BUFFER: f64 = 0.12;
/// From one blue dash until there can be another, and how long it may go on
/// between two bars before it turns back.
const BLUE_REST: f64 = 1.495;
const BLUE_LOST: f64 = 0.795;
/// The lamplighter's hook, as in `hook.decay` and `hare.decay`.
const HOOK_REACH: f64 = 3.6;
const HOOK_FAVOURS: f64 = 1.6;
const HOOK_OVER: f64 = 0.35;
const POLE: f64 = 2.5;
const POLE_DRAWS: f64 = 8.0;
const SWING_GRAVITY: f64 = 36.0;
const SWING_PUSH: f64 = 17.0;
const SWING_MOST: f64 = 13.6;
const SWING_START: f64 = 8.0;
const SWING_LOSES: f64 = 0.3;
const SWING_BUMPS: f64 = -0.35;
const LET_GO_UP: f64 = 4.6;
const LET_GO_REST: f64 = 0.245;
/// Loose earth: how fast it swims there, how soon it turns, and how it comes
/// up, with a held jump or without.
const DIGS: f64 = 12.0;
const DIG_TURNS: f64 = 110.0;
const OUT_X: f64 = 12.0;
const OUT_UP: f64 = 15.0;
const OUT_HELD: f64 = 18.5;
const OUT_HOP: f64 = 4.0;
/// A leaf: how many steps it lies open, and how near its bud a flare is on it.
const LEAF_LASTS: u32 = 312;
const BUD: [f64; 2] = [0.7, 0.8];
/// How near a coal the hare catches it, dashing or not.
const COAL_REACH: f64 = 0.65;
/// And how near a lamp it lights it.
const LAMP_REACH: f64 = 0.5;
/// How much of its time a cold vent is quiet.
const BREATH_FROM: f64 = 0.6;
/// How long the mountain takes over a breath, and how hard it draws one in.
const BREATH: f64 = 6.4;
const DRAWS: f64 = 24.0;
/// How far under the hare the cold is when it wakes, and at the most.
const COLD_UNDER: f64 = 10.0;
/// No dream: which one the mountain is in.
/// How fast the mountain's breath goes, and how soon the hare does.
const SWEPT: f64 = 21.0;
const SWEEPS: f64 = 170.0;
const NONE: u8 = u8::MAX;

#[derive(Clone, Copy, Debug, Deserialize, PartialEq)]
pub struct Rect(pub f64, pub f64, pub f64, pub f64);

impl Rect {
    fn grown(self, x: f64, y: f64) -> [f64; 4] {
        [
            self.0 - x,
            self.1 - y,
            self.0 + self.2 + x,
            self.1 + self.3 + y,
        ]
    }
}

#[derive(Clone, Debug, Deserialize)]
pub struct Slab {
    pub x: f64,
    pub y: f64,
    pub w: f64,
    pub dx: f64,
    pub dy: f64,
    pub period: f64,
    pub phase: f64,
    /// Hangs still until every household hearth in the area is lit.
    #[serde(default)]
    pub thaw: bool,
}

/// A piece of the sea, that is ice for a while after the light has gone over it.
#[derive(Clone, Copy, Debug, Deserialize)]
pub struct Floe {
    pub x: f64,
    pub y: f64,
    pub w: f64,
    /// How long after it left the lamp the light is here.
    pub after: f64,
    pub period: f64,
    pub holds: f64,
}

impl Floe {
    fn is_ice(&self, clock: f64) -> bool {
        (clock - self.after).rem_euclid(self.period) < self.holds
    }
}

/// A vent in the floor. It breathes out cold, on and off, until every
/// household hearth in the area is lit, and then warm, and all the time.
#[derive(Clone, Debug, Deserialize)]
pub struct Breath {
    pub r#box: Rect,
    /// Nought for one that is only ever warm.
    pub period: f64,
    pub phase: f64,
}

/// A leaf, rolled up until there is light on its bud, and then to be stood on.
#[derive(Clone, Copy, Debug, Deserialize)]
pub struct Leaf {
    pub x: f64,
    pub y: f64,
    pub w: f64,
    pub bud: [f64; 2],
}

/// Air that goes along, `way`, once the ice it was shut in behind is gone.
#[derive(Clone, Debug, Deserialize)]
pub struct Stream {
    pub r#box: Rect,
    pub way: f64,
    pub ice: usize,
}

/// A cleft the mountain breathes by: out, and then in.
#[derive(Clone, Debug, Deserialize)]
pub struct Sigh {
    pub r#box: Rect,
    pub phase: f64,
}

/// Between two heights the mountain sleeps badly, and the cold comes up so
/// many tiles a second.
#[derive(Clone, Copy, Debug, Deserialize)]
pub struct Dream {
    pub from: f64,
    pub to: f64,
    pub speed: f64,
}

impl Breath {
    fn cold(&self, clock: f64) -> bool {
        self.period > 0.0 && (clock / self.period + self.phase).fract() > BREATH_FROM
    }
}

#[derive(Clone, Debug, Deserialize)]
pub struct Foe {
    pub x: f64,
    pub y: f64,
    pub dx: f64,
    pub dy: f64,
    pub period: f64,
    pub phase: f64,
    pub walks: bool,
    /// Which lamp a moth goes round, `dx` and `dy` off. It is no foe once that
    /// is lit.
    #[serde(default)]
    pub lamp: Option<usize>,
}

/// A way out, and how the hare comes in by it: x, y, and its speed.
#[derive(Clone, Debug, Deserialize)]
pub struct Exit {
    pub side: String,
    pub low: f64,
    pub high: f64,
    pub to: String,
    pub arrive: [f64; 4],
}

/// What the hare has found it can do.
#[derive(Clone, Copy, Debug, Default)]
#[allow(clippy::struct_excessive_bools)]
pub struct Found {
    pub flare: bool,
    pub dash: bool,
    pub claws: bool,
    pub spark: bool,
    pub coat: bool,
    pub blue: bool,
    /// Opens no way the solver has to know of.
    pub throw: bool,
    /// The old ice is as good as gone: there is nothing it is ever short of.
    pub great: bool,
    /// The lamplighter's hook: it swings from whatever held a lamp.
    pub hook: bool,
    /// The spade: a dash into loose earth goes on through it.
    pub burrow: bool,
    /// Its flame has been in wherever only that gets in, and lit the lamps there.
    pub wicks: bool,
    /// Not a thing found, but as much of a key: all seven hearths are lit.
    pub fires: bool,
    /// Nor is this: the area's household hearths, and what they open to, were lit before.
    pub lit: bool,
    /// The mountain has got up, and what it shook loose is open; and so is what was
    /// come down through before that, at the mill.
    pub woken: bool,
    /// Nor these: the dog, the quilt, the stoker and the bridge were warmed.
    pub friends: bool,
}

/// What an area's gates open for.
#[derive(Clone, Copy, Debug, Deserialize, PartialEq, Eq)]
#[serde(from = "u8")]
pub enum By {
    /// Every household hearth in the area.
    Fires,
    /// The area's great one.
    Hearth,
    /// All seven of the world's.
    Seven,
    /// The hearth of one household, by its place in the list of them.
    House(u8),
}

impl From<u8> for By {
    fn from(index: u8) -> Self {
        match index {
            0 => Self::Fires,
            1 => Self::Hearth,
            2 => Self::Seven,
            house => Self::House(house - 3),
        }
    }
}

/// An area as `tools/levels.py` writes it for the solver.
#[derive(Clone, Debug, Deserialize)]
pub struct Level {
    pub name: String,
    pub number: usize,
    pub width: usize,
    pub height: usize,
    pub start: Option<[f64; 2]>,
    pub hearth: Option<[f64; 2]>,
    pub solids: Vec<Rect>,
    /// Those of them that go when the mountain gets up.
    pub lip: Vec<Rect>,
    /// As solid, but nothing can hold on to it.
    #[serde(default)]
    pub sheer: Vec<Rect>,
    /// And this, but for whoever digs.
    #[serde(default)]
    pub loose: Vec<Rect>,
    /// Leaves a flare opens for a while: where, how wide, and the middle of the bud.
    #[serde(default)]
    pub leaves: Vec<Leaf>,
    pub ledges: Vec<[f64; 3]>,
    pub thin: Vec<[f64; 3]>,
    pub ice: Vec<Vec<Rect>>,
    pub hazards: Vec<Rect>,
    pub bitter: Vec<Rect>,
    /// Too far to fall, without claws to hold on with.
    #[serde(default)]
    pub deep: Vec<Rect>,
    pub slabs: Vec<Slab>,
    #[serde(default)]
    pub floes: Vec<Floe>,
    pub springs: Vec<[f64; 2]>,
    /// What throws as they do, and is wider.
    #[serde(default)]
    pub bells: Vec<[f64; 2]>,
    pub coals: Vec<[f64; 2]>,
    /// What there is to swing from.
    #[serde(default)]
    pub hooks: Vec<[f64; 2]>,
    pub foes: Vec<Foe>,
    /// What moths go round.
    #[serde(default)]
    pub lamps: Vec<[f64; 2]>,
    pub draughts: Vec<Rect>,
    #[serde(default)]
    pub breaths: Vec<Breath>,
    pub exits: Vec<Exit>,
    pub gifts: Vec<[f64; 2]>,
    /// Household hearths, lit in passing.
    #[serde(default)]
    pub fires: Vec<[f64; 2]>,
    /// What stands in the way until something is lit.
    #[serde(default)]
    pub doors: Vec<(Rect, By)>,
    /// What only a dash that is all flame goes through.
    #[serde(default)]
    pub bars: Vec<Rect>,
    /// Ice that only a great flare opens, and that nothing holds on to.
    #[serde(default)]
    pub old: Vec<Rect>,
    /// Doors with a lamp on the inside, where only a flame gets to.
    #[serde(default)]
    pub within: Vec<Rect>,
    /// What holds until the mountain has walked, and is shaken loose then.
    #[serde(default)]
    pub lids: Vec<Rect>,
    #[serde(default)]
    pub streams: Vec<Stream>,
    #[serde(default)]
    pub sighs: Vec<Sigh>,
    #[serde(default)]
    pub dreams: Vec<Dream>,
    /// Where the quilt lies, and what the stoker blows up, once warmed.
    #[serde(default)]
    pub quilted: Vec<[f64; 3]>,
    /// And where the bridge belongs, once it has been helped across.
    #[serde(default)]
    pub mended: Vec<[f64; 3]>,
    #[serde(default)]
    pub stoked: Vec<Rect>,
}

/// What a player holds for one step.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Hash)]
#[allow(clippy::struct_excessive_bools)]
pub struct Pad {
    pub x: i8,
    pub y: i8,
    pub jump: bool,
    pub dash: bool,
    pub flare: bool,
    pub lantern: bool,
    pub hook: bool,
}

/// Where a run is. Small and flat, because a search keeps a great many.
#[derive(Clone, Debug)]
#[allow(clippy::struct_excessive_bools)]
pub struct State {
    pub step: u32,
    pub x: f64,
    pub y: f64,
    pub vx: f64,
    pub vy: f64,
    pub facing: f64,
    pub grounded: bool,
    pub wall: f64,
    pub dash_left: f64,
    pub dash_ready: bool,
    pub out: bool,
    pub found: Found,
    pub spark_ready: bool,
    /// Hanging, from where, and how fast it goes round that; whether it ran
    /// into something; and for how long the last one will not do.
    pub hooked: bool,
    hook: [f64; 2],
    pub swing: f64,
    bumped: bool,
    pub reaching: bool,
    pub let_go: f64,
    /// In loose earth; whether it has been all the way in; and for how long.
    pub under: bool,
    been_in: bool,
    under_for: f64,
    /// The dash is only flame; how soon the next can be; and which bars have
    /// let it in, whether it is between any, and for how long it has been.
    pub blue: bool,
    pub blue_rest: f64,
    let_in: u16,
    pub through: bool,
    blue_for: f64,
    /// How high the cold has risen, in which dream, and which are over.
    pub cold: f64,
    dream: u8,
    pub dreamt: u8,
    /// Bits, by index: ice melted, foes gone.
    pub ice: u64,
    pub foes: u64,
    /// Which fires are lit, and whether the hearth is.
    pub fires: u8,
    pub hearth: bool,
    /// The step the last of them was lit at.
    thawed_at: u32,
    pub lamps: u8,
    on_ledge: bool,
    coyote: f64,
    jump_buffer: f64,
    dash_buffer: f64,
    jumping: bool,
    wall_coyote: f64,
    wall_side: f64,
    pub wall_last: f64,
    lock: f64,
    pub flare_rest: f64,
    flare_buffer: f64,
    flare_left: f64,
    flare_way: [f64; 2],
    /// The middle of the flare, while it burns.
    flaring: Option<[f64; 2]>,
    sliding: bool,
    dash_rest: f64,
    dash_x: f64,
    dash_y: f64,
    drop: f64,
    lift: [f64; 2],
    pub(crate) held: Pad,
    travel: [f64; 2],
    snap: bool,
    riding: Option<u8>,
    /// When each cracks, and when each is back, in steps; zero for neither.
    thin: [(u32, u32); 24],
    coals: [u32; 24],
    spring_rest: [u32; 24],
    /// Until when each leaf is open, in steps.
    leaves: [u32; 32],
}

fn overlaps(x: f64, y: f64, w: f64, h: f64, r: &Rect) -> bool {
    x + w > r.0 && x - w < r.0 + r.2 && y + h > r.1 && y - h < r.1 + r.3
}

fn within(s: &State, x: f64, y: f64, w: f64, h: f64) -> bool {
    (s.x - x).abs() < w + 0.3 && (s.y - y).abs() < h + 0.42
}

fn toward(value: f64, target: f64, step: f64) -> f64 {
    if value < target {
        (value + step).min(target)
    } else {
        (value - step).max(target)
    }
}

impl State {
    /// What it hangs from, or last did.
    #[must_use]
    pub fn hook(&self) -> [f64; 2] {
        self.hook
    }

    /// Asks for next step's movement again, after its speed was set from outside.
    pub fn retravel(&mut self) {
        queue(self);
    }

    /// Set right by the game: whether it is only flame, and whether it could be.
    pub fn blue_is(&mut self, now: bool, ready: bool) {
        self.blue = now;
        if ready {
            self.blue_rest = 0.0;
        } else if self.blue_rest <= 0.0 {
            self.blue_rest = DT;
        }
    }

    /// Stands still at a place, some steps on, holding nothing.
    pub fn stand(&mut self, x: f64, y: f64, step: u32) {
        // A hair up, so that rounding does not have it start inside the floor.
        (self.x, self.y, self.vx, self.vy) = (x, y + 1e-4, 0.0, 0.0);
        self.dash_left = 0.0;
        (self.step, self.grounded, self.held) = (step, true, Pad::default());
        (self.jump_buffer, self.dash_buffer) = (0.0, 0.0);
        (self.flare_buffer, self.flare_left) = (0.0, 0.0);
        queue(self);
    }
}

impl Slab {
    #[must_use]
    pub fn at(&self, clock: f64) -> [f64; 2] {
        let along = 0.5 - 0.5 * ((clock / self.period + self.phase) * std::f64::consts::TAU).cos();
        [self.x + self.dx * along, self.y + self.dy * along]
    }
}

impl Foe {
    #[must_use]
    pub fn at(&self, clock: f64) -> [f64; 2] {
        let turns = clock / self.period + self.phase;
        let u = turns - turns.floor();
        if self.lamp.is_some() {
            let (up, along) = (u * std::f64::consts::TAU).sin_cos();
            return [self.x + self.dx * along, self.y + self.dy * up];
        }
        let along = if !self.walks {
            0.5 - 0.5 * (u * std::f64::consts::TAU).cos()
        } else if u < 0.5 {
            u * 2.0
        } else {
            2.0 - u * 2.0
        };
        [self.x + self.dx * along, self.y + self.dy * along]
    }
}

struct Hit {
    time: f64,
    normal: [f64; 2],
    on: Option<Under>,
}

#[derive(Clone, Copy, PartialEq)]
enum Under {
    Ground,
    Ledge,
    Thin(u8),
    Slab(u8),
    Quilt,
}

impl Level {
    #[must_use]
    pub fn begin(&self, [x, y, vx, vy]: [f64; 4], found: Found) -> State {
        State {
            step: 0,
            x,
            y,
            vx,
            vy,
            facing: if vx < 0.0 { -1.0 } else { 1.0 },
            grounded: false,
            wall: 0.0,
            dash_left: 0.0,
            dash_ready: true,
            out: false,
            found,
            spark_ready: true,
            hooked: false,
            hook: [0.0; 2],
            swing: 0.0,
            bumped: false,
            reaching: false,
            let_go: 0.0,
            under: false,
            been_in: false,
            under_for: 0.0,
            blue: false,
            blue_rest: 0.0,
            let_in: 0,
            through: false,
            blue_for: 0.0,
            cold: 0.0,
            dream: NONE,
            dreamt: 0,
            ice: 0,
            foes: 0,
            fires: if found.lit {
                !(u8::MAX << self.fires.len())
            } else {
                0
            },
            hearth: found.lit,
            thawed_at: 0,
            lamps: 0,
            on_ledge: false,
            coyote: 0.0,
            jump_buffer: 0.0,
            dash_buffer: 0.0,
            jumping: false,
            wall_coyote: 0.0,
            wall_side: 0.0,
            wall_last: 0.0,
            lock: 0.0,
            flare_rest: 0.0,
            flare_buffer: 0.0,
            flare_left: 0.0,
            flare_way: [1.0, 0.0],
            flaring: None,
            sliding: false,
            dash_rest: 0.0,
            dash_x: 1.0,
            dash_y: 0.0,
            drop: 0.0,
            lift: [0.0; 2],
            held: Pad::default(),
            travel: [0.0; 2],
            snap: false,
            riding: None,
            thin: [(0, 0); 24],
            coals: [0; 24],
            spring_rest: [0; 24],
            leaves: [0; 32],
        }
    }

    /// The area as it is once the mountain has got up and gone over it.
    #[must_use]
    pub fn broken(&self) -> Self {
        let mut out = self.clone();
        out.solids.retain(|r| !self.lip.contains(r));
        out
    }

    /// The area with its open borders only crossed along the ground. The hare
    /// comes into the next place as high as it left this one, and the way
    /// through that is planned from the ground.
    #[must_use]
    pub fn on_foot(mut self) -> Self {
        for exit in &mut self.exits {
            if exit.high > 900.0 {
                exit.high = exit.low - 0.05;
            }
        }
        self
    }

    /// The way out to an area.
    ///
    /// # Panics
    /// If there is none.
    #[must_use]
    pub fn exit(&self, to: &str) -> &Exit {
        let (place, which) = to.split_once('#').unwrap_or((to, "1"));
        let which: usize = which.parse().expect("which of the ways there");
        self.exits
            .iter()
            .filter(|e| e.to == place)
            .nth(which - 1)
            .unwrap_or_else(|| panic!("{} has no way to {to}", self.name))
    }

    /// Whether the hare has left the area.
    #[must_use]
    #[allow(clippy::cast_precision_loss)]
    pub fn outside(&self, s: &State) -> bool {
        let up = self.height as f64 + 0.1;
        let open = self
            .exits
            .iter()
            .any(|e| e.side == "top" && s.x > e.low && s.x < e.high);
        s.x < -0.1 || s.x > self.width as f64 + 0.1 || s.y < -0.1 || open && s.y > up
    }

    /// Whether every household hearth here is lit.
    fn warm(&self, s: &State) -> bool {
        !self.fires.is_empty() && s.fires.count_ones() as usize == self.fires.len()
    }

    /// Where a slab is, one that is still frozen in place or not.
    fn slab_at(&self, s: &State, slab: &Slab, clock: f64) -> [f64; 2] {
        slab.at(if !slab.thaw {
            clock
        } else if self.warm(s) {
            (clock - f64::from(s.thawed_at) * DT).max(0.0)
        } else {
            0.0
        })
    }

    fn solid_boxes<'a>(&'a self, s: &'a State) -> impl Iterator<Item = &'a Rect> {
        self.sheer
            .iter()
            .chain(self.loose.iter().filter(|_| !s.under))
            .chain(self.old.iter().filter(|_| !s.found.great))
            .chain(self.within.iter().filter(|_| !s.found.wicks))
            .chain(self.lids.iter().filter(|_| !s.found.woken))
            .chain(self.held_boxes(s))
    }

    fn held_boxes<'a>(&'a self, s: &'a State) -> impl Iterator<Item = &'a Rect> {
        self.solids.iter().chain(
            self.ice
                .iter()
                .enumerate()
                .filter(|(i, _)| s.ice >> i & 1 == 0)
                .flat_map(|(_, boxes)| boxes.iter())
                .chain(
                    self.doors
                        .iter()
                        .filter(|(_, by)| match by {
                            By::Fires => !self.warm(s),
                            By::Hearth => !s.hearth,
                            By::Seven => !s.found.fires,
                            By::House(i) => s.fires >> i & 1 == 0,
                        })
                        .map(|(r, _)| r),
                )
                .chain(
                    self.bars
                        .iter()
                        .enumerate()
                        .filter(|(i, _)| s.let_in >> i & 1 == 0)
                        .map(|(_, r)| r),
                ),
        )
    }

    fn touches(&self, s: &State, x: f64, y: f64, thin_x: f64, thin_y: f64) -> bool {
        self.solid_boxes(s)
            .any(|r| overlaps(s.x + x, s.y + y, HALF_W - thin_x, HALF_H - thin_y, r))
    }

    /// Whether there is something to hold on to so far to one side.
    fn grips(&self, s: &State, x: f64) -> bool {
        self.held_boxes(s)
            .any(|r| overlaps(s.x + x, s.y, HALF_W, HALF_H - 0.12, r))
    }

    fn thin_there(s: &State, i: usize) -> bool {
        s.thin[i].1 <= s.step
    }

    /// Everything that is only solid from above: its top, its ends, and what it is.
    fn tops<'a>(&'a self, s: &'a State, clock: f64) -> impl Iterator<Item = (Rect, Under)> + 'a {
        let ledge = |l: &[f64; 3]| Rect(l[0], l[1] - LEDGE_THICK, l[2], LEDGE_THICK);
        #[allow(clippy::cast_possible_truncation)]
        self.ledges
            .iter()
            .map(move |l| (ledge(l), Under::Ledge))
            .chain(
                self.thin
                    .iter()
                    .enumerate()
                    .filter(|(i, _)| Self::thin_there(s, *i))
                    .map(move |(i, l)| (ledge(l), Under::Thin(i as u8))),
            )
            .chain(
                self.floes
                    .iter()
                    .filter(move |f| f.is_ice(clock))
                    .map(move |f| (ledge(&[f.x, f.y, f.w]), Under::Ledge)),
            )
            .chain(
                self.leaves
                    .iter()
                    .enumerate()
                    .filter(|(i, _)| s.leaves[*i] > s.step)
                    .map(move |(_, l)| (ledge(&[l.x, l.y, l.w]), Under::Ledge)),
            )
            .chain(self.slabs.iter().enumerate().map(move |(i, slab)| {
                let [x, y] = self.slab_at(s, slab, clock);
                (
                    Rect(x, y - LEDGE_THICK, slab.w, LEDGE_THICK),
                    Under::Slab(i as u8),
                )
            }))
            .chain(
                self.quilted
                    .iter()
                    .filter(|_| s.found.friends)
                    .map(move |l| (ledge(l), Under::Quilt)),
            )
            .chain(
                self.mended
                    .iter()
                    .filter(|_| s.found.friends)
                    .map(move |l| (ledge(l), Under::Ledge)),
            )
    }

    fn sweep(&self, s: &State, clock: f64, d: [f64; 2], ledges: bool) -> Option<Hit> {
        let mut best: Option<Hit> = None;
        let mut consider = |r: &Rect, on: Under, one_way: bool| {
            let [l, b, rt, t] = r.grown(HALF_W + SKIN, HALF_H + SKIN);
            if one_way && (d[1] >= 0.0 || s.y < t - 1e-4) {
                return;
            }
            // Resting against it, give or take rounding: only a push in is met.
            let deep = [
                (s.x - l, 0, -1.0),
                (rt - s.x, 0, 1.0),
                (s.y - b, 1, -1.0),
                (t - s.y, 1, 1.0),
            ];
            let near = deep
                .into_iter()
                .min_by(|a, b| a.0.total_cmp(&b.0))
                .expect("four sides");
            if near.0 > 0.0 && near.0 < 0.01 && d[near.1] * near.2 >= 0.0 {
                return;
            }
            // Into the grown box: which face, and when.
            let (mut enter, mut leave, mut normal) = (f64::NEG_INFINITY, f64::INFINITY, [0.0; 2]);
            for (p, v, lo, hi, axis) in [(s.x, d[0], l, rt, 0), (s.y, d[1], b, t, 1)] {
                if v.abs() < 1e-12 {
                    if p <= lo + 1e-9 || p >= hi - 1e-9 {
                        return;
                    }
                    continue;
                }
                let (a, z) = if v > 0.0 {
                    ((lo - p) / v, (hi - p) / v)
                } else {
                    ((hi - p) / v, (lo - p) / v)
                };
                if a > enter {
                    enter = a;
                    normal = [0.0; 2];
                    normal[axis] = -v.signum();
                }
                leave = leave.min(z);
            }
            if enter >= leave || enter > 1.0 || leave <= 1e-9 {
                return;
            }
            if one_way && normal[1] < 0.5 {
                return;
            }
            let time = enter.max(0.0);
            if best.as_ref().is_none_or(|h| time < h.time) {
                best = Some(Hit {
                    time,
                    normal,
                    on: Some(on),
                });
            }
        };
        for r in self.solid_boxes(s) {
            consider(r, Under::Ground, false);
        }
        if ledges {
            for (r, on) in self.tops(s, clock) {
                consider(&r, on, true);
            }
        }
        best
    }

    /// One step of the game: the movement asked for last step, the hare, then
    /// everything it can meet.
    #[allow(clippy::too_many_lines)]
    pub fn step(&self, s: &mut State, pad: Pad) {
        s.step += 1;
        let clock = f64::from(s.step) * DT;
        let before = clock - DT;
        // The slab underfoot carries first.
        s.lift = [0.0; 2];
        if let Some(i) = s.riding {
            let slab = &self.slabs[i as usize];
            let (a, b) = (self.slab_at(s, slab, before), self.slab_at(s, slab, clock));
            let carry = [b[0] - a[0], b[1] - a[1]];
            s.x += carry[0];
            s.y += carry[1];
            s.lift = [carry[0] / DT, (carry[1] / DT).max(0.0)];
        }
        // Then its own movement, sliding along what it meets.
        let mut left = s.travel;
        let (mut hit_wall, mut hit_ceiling) = (false, false);
        let mut landed = None;
        s.bumped = false;
        let through = s.drop > 0.0;
        for _ in 0..4 {
            if left[0].abs() + left[1].abs() < 1e-9 {
                break;
            }
            match self.sweep(s, clock, left, !through) {
                None => {
                    s.x += left[0];
                    s.y += left[1];
                    break;
                }
                Some(hit) => {
                    s.x += left[0] * hit.time;
                    s.y += left[1] * hit.time;
                    let rest = 1.0 - hit.time;
                    s.bumped |= hit.normal[0] * s.vx + hit.normal[1] * s.vy < -0.5;
                    left = [left[0] * rest, left[1] * rest];
                    if hit.normal[0] == 0.0 {
                        if hit.normal[1] > 0.0 {
                            landed = hit.on;
                        } else {
                            hit_ceiling = true;
                        }
                        left[1] = 0.0;
                    } else {
                        hit_wall |= hit.normal[0] * s.vx < 0.0;
                        left[0] = 0.0;
                    }
                }
            }
        }
        // Is there something underfoot, and does a snap bring it there?
        if s.snap && landed.is_none() {
            let reach = 0.12;
            if let Some(hit) = self.sweep(s, clock, [0.0, -reach], !through)
                && hit.normal[1] > 0.0
            {
                s.y -= reach * hit.time;
                landed = hit.on;
            }
        }
        if s.travel[1] > 0.0 {
            landed = None;
        }
        s.riding = if let Some(Under::Slab(i)) = landed {
            Some(i)
        } else {
            None
        };
        // --- hare.decay ---
        if hit_wall {
            s.vx = 0.0;
            if s.dash_left > 0.0 && s.dash_y == 0.0 {
                s.dash_left = 0.0;
            }
        }
        if hit_ceiling && s.vy > 0.0 {
            s.vy = 0.0;
        }
        s.grounded = false;
        s.on_ledge = false;
        if s.under {
            if landed.is_some() {
                s.vy = s.vy.max(0.0);
            }
        } else if let (Some(on), true) = (landed, s.drop <= 0.0) {
            s.grounded = true;
            s.vy = s.vy.max(0.0);
            s.jumping = false;
            s.on_ledge = !matches!(on, Under::Ground | Under::Quilt);
            if let Under::Thin(i) = on {
                let t = &mut s.thin[i as usize];
                if t.0 == 0 {
                    t.0 = s.step + 30;
                }
            }
        }
        self.steer(s, pad);
        if !s.blue
            && self
                .hazards
                .iter()
                .any(|r| overlaps(s.x, s.y, HALF_W - 0.06, HALF_H - 0.06, r))
            || !s.found.coat
                && self
                    .bitter
                    .iter()
                    .any(|r| overlaps(s.x, s.y, HALF_W, HALF_H, r))
            || !s.found.claws && self.deep.iter().any(|r| overlaps(s.x, s.y, 0.0, 0.0, r))
        {
            s.out = true;
            return;
        }
        self.meet(s, pad, clock);
        self.sleep_badly(s);
    }

    /// `peak.decay`: the cold wakes, comes up, and settles.
    #[allow(clippy::cast_possible_truncation)]
    fn sleep_badly(&self, s: &mut State) {
        for (i, dream) in self.dreams.iter().enumerate() {
            let inside = s.y > dream.from && s.y < dream.to;
            if s.dream == NONE && s.dreamt >> i & 1 == 0 && inside {
                s.dream = i as u8;
                s.cold = dream.from - COLD_UNDER;
            }
            if s.dream != i as u8 {
                continue;
            }
            if s.y >= dream.to {
                s.dream = NONE;
                s.dreamt |= 1 << i;
                continue;
            }
            s.cold = (s.cold + dream.speed * DT).max(s.y - COLD_UNDER);
            s.out |= s.y - HALF_H < s.cold;
        }
    }

    /// Whether anything here goes by the clock, so that when matters.
    #[must_use]
    pub fn moves(&self) -> bool {
        !self.sighs.is_empty() || !self.dreams.is_empty()
    }

    #[allow(clippy::too_many_lines)]
    fn steer(&self, s: &mut State, pad: Pad) {
        let (x, y) = (f64::from(pad.x), f64::from(pad.y));
        s.jump_buffer = if pad.jump && !s.held.jump {
            BUFFER
        } else {
            (s.jump_buffer - DT).max(0.0)
        };
        s.dash_buffer = if pad.dash && !s.held.dash {
            BUFFER
        } else {
            (s.dash_buffer - DT).max(0.0)
        };
        s.flare_buffer = if pad.flare && !s.held.flare {
            BUFFER
        } else {
            (s.flare_buffer - DT).max(0.0)
        };
        s.reaching = pad.hook && s.found.hook && !s.under && (s.reaching || !s.held.hook);
        s.held = pad;
        if s.under {
            self.dig(s, x, y);
            return;
        }
        s.drop = (s.drop - DT).max(0.0);
        s.lock = (s.lock - DT).max(0.0);
        s.dash_rest = (s.dash_rest - DT).max(0.0);
        s.blue_rest = (s.blue_rest - DT).max(0.0);
        if s.grounded {
            s.coyote = COYOTE;
            s.wall_last = 0.0;
            s.spark_ready = true;
            if s.dash_left <= 0.0 && s.dash_rest <= 0.0 {
                s.dash_ready = true;
            }
        } else {
            s.coyote = (s.coyote - DT).max(0.0);
        }
        s.wall = 0.0;
        if !s.grounded {
            if x != 0.0 && self.grips(s, x * 0.09) {
                s.wall = x;
            } else if self.grips(s, 0.09) {
                s.wall = 1.0;
            } else if self.grips(s, -0.09) {
                s.wall = -1.0;
            }
        }
        if s.wall == 0.0 {
            s.wall_coyote = (s.wall_coyote - DT).max(0.0);
        } else {
            s.wall_coyote = 0.095;
            s.wall_side = s.wall;
            s.spark_ready = true;
            if s.found.claws && s.dash_left <= 0.0 && s.dash_rest <= 0.0 {
                s.dash_ready = true;
            }
        }
        if x != 0.0 && s.dash_left <= 0.0 && s.lock <= 0.0 {
            s.facing = x;
        }
        Self::flare(s, x, y);
        if s.dash_buffer > 0.0 && s.dash_ready && s.found.dash {
            s.dash_buffer = 0.0;
            s.dash_ready = false;
            s.dash_left = DASH_TIME;
            s.dash_rest = DASH_TIME + 0.12;
            s.jumping = false;
            s.lock = 0.0;
            (s.dash_x, s.dash_y) = (x, y);
            if x == 0.0 && y == 0.0 {
                s.dash_x = s.facing;
            }
            s.blue = s.found.blue && s.blue_rest <= 0.0;
            if s.blue {
                s.blue_rest = BLUE_REST;
                s.blue_for = 0.0;
            }
            let dug = s.found.burrow && self.in_earth(s.x, s.y - 0.2, HALF_W, HALF_H - 0.06);
            if s.grounded && y < 0.0 && !self.on_ice(s) && !dug {
                (s.dash_x, s.dash_y) = (s.facing, 0.0);
            }
            if s.dash_x != 0.0 && s.dash_y != 0.0 {
                s.dash_x *= std::f64::consts::FRAC_1_SQRT_2;
                s.dash_y *= std::f64::consts::FRAC_1_SQRT_2;
            }
            if s.dash_x != 0.0 {
                s.facing = s.dash_x.signum();
            }
        }
        s.let_go = (s.let_go - DT).max(0.0);
        if s.jump_buffer > 0.0 && !(s.blue && s.through) {
            if s.hooked {
                s.jump_buffer = 0.0;
                unhook(s);
            } else {
                self.try_jump(s, y);
            }
        }
        let hidden = s.blue && s.through;
        if s.reaching
            && !s.hooked
            && !s.grounded
            && !hidden
            && let Some(hook) = self.look_up(s)
        {
            hang(s, hook, x);
        }
        if s.hooked && (!pad.hook || s.dash_left > 0.0 || s.grounded) {
            unhook(s);
        }
        if s.hooked {
            swing_on(s, x);
        } else if s.dash_left > 0.0 {
            s.vx = s.dash_x * DASH;
            s.vy = s.dash_y * DASH;
            s.sliding = false;
            s.dash_left -= DT;
            self.melt_ahead(s);
            if s.blue {
                self.pass_ahead(s);
            }
            self.dig_ahead(s);
            if s.dash_left <= 0.0 && !s.under {
                s.dash_left = 0.0;
                if s.dash_x != 0.0 {
                    s.vx = s.dash_x.signum() * 11.0;
                }
                s.vy = if s.dash_y > 0.0 {
                    9.0
                } else if s.dash_y < 0.0 {
                    -12.0
                } else {
                    0.0
                };
            }
        } else {
            run_and_fall(s, x, pad.jump);
        }
        if !s.hooked && !s.under {
            self.help_corners(s, x);
        }
        s.blue &= s.dash_left > 0.0;
        queue(s);
    }

    fn in_earth(&self, x: f64, y: f64, w: f64, h: f64) -> bool {
        self.loose.iter().any(|r| overlaps(x, y, w, h, r))
    }

    fn dig_ahead(&self, s: &mut State) {
        let reach = DASH * DT + 0.08;
        let sign = |v: f64| if v == 0.0 { 0.0 } else { v.signum() };
        let (x, y) = (s.x + sign(s.dash_x) * reach, s.y + sign(s.dash_y) * reach);
        if !s.found.burrow || !self.in_earth(x, y, HALF_W, HALF_H - 0.06) {
            return;
        }
        (s.under, s.been_in, s.under_for) = (true, false, 0.0);
        s.dash_left = 0.0;
        (s.grounded, s.jumping) = (false, false);
    }

    /// `dig` in `hare.decay`: it swims, and there is no falling in there.
    fn dig(&self, s: &mut State, x: f64, y: f64) {
        (s.drop, s.lock, s.coyote) = (0.0, 0.0, 0.0);
        (s.wall, s.wall_coyote, s.jump_buffer) = (0.0, 0.0, 0.0);
        (s.sliding, s.flare_left, s.flaring) = (false, 0.0, None);
        s.dash_rest = (s.dash_rest - DT).max(0.0);
        s.blue_rest = (s.blue_rest - DT).max(0.0);
        s.flare_rest = (s.flare_rest - DT).max(0.0);
        s.under_for += DT;
        if x != 0.0 {
            s.facing = x;
        }
        let fast = s.vx.hypot(s.vy);
        if self.in_earth(s.x, s.y, HALF_W, HALF_H) {
            s.been_in = true;
        } else if s.been_in || s.under_for > 0.1 {
            s.under = false;
            let way = if fast > 0.5 {
                [s.vx / fast, s.vy / fast]
            } else {
                [0.0, 1.0]
            };
            s.vx = way[0] * OUT_X;
            s.vy = if way[1] > 0.3 {
                let most = if s.held.jump { OUT_HELD } else { OUT_UP };
                most * (way[1] * 1.25).min(1.0)
            } else if way[1] < -0.3 {
                way[1] * OUT_X
            } else if s.held.jump {
                OUT_HOP * 2.0
            } else {
                OUT_HOP
            };
            (s.dash_ready, s.dash_rest, s.spark_ready) = (true, 0.0, true);
            (s.wall_last, s.jumping) = (0.0, false);
            queue(s);
            return;
        }
        let mut to = [x, y];
        if x != 0.0 && y != 0.0 {
            to = to.map(|v| v * std::f64::consts::FRAC_1_SQRT_2);
        } else if x == 0.0 && y == 0.0 && fast > 0.5 {
            to = [s.vx / fast, s.vy / fast];
        }
        s.vx = toward(s.vx, to[0] * DIGS, DIG_TURNS * DT);
        s.vy = toward(s.vy, to[1] * DIGS, DIG_TURNS * DT);
        queue(s);
    }

    /// `Leaf` in `buried.decay`: a flare on its bud, or anywhere on it once it is open.
    fn unroll(&self, s: &mut State) {
        let Some([a, b]) = s.flaring else { return };
        for (i, leaf) in self.leaves.iter().enumerate() {
            let (x, half) = if s.leaves[i] > s.step {
                (leaf.x + leaf.w / 2.0, leaf.w / 2.0)
            } else {
                (leaf.bud[0], BUD[0])
            };
            if (a - x).abs() < half + FLARE_HALF && (b - leaf.bud[1]).abs() < BUD[1] + FLARE_HALF {
                s.leaves[i] = s.step + LEAF_LASTS;
            }
        }
    }

    /// Which leaves are open, by bits.
    #[must_use]
    pub fn open_leaves(&self, s: &State) -> u64 {
        (0..self.leaves.len()).fold(0, |bits, i| bits | u64::from(s.leaves[i] > s.step) << i)
    }

    /// Between bars it goes on, and if there is no way on it goes back.
    fn pass_ahead(&self, s: &mut State) {
        let reach = DASH * DT + 0.08;
        let sign = |v: f64| if v == 0.0 { 0.0 } else { v.signum() };
        let (x, y) = (s.x + sign(s.dash_x) * reach, s.y + sign(s.dash_y) * reach);
        for (i, r) in self.bars.iter().enumerate() {
            if overlaps(x, y, HALF_W, HALF_H - 0.06, r) {
                s.let_in |= 1 << i;
            }
        }
        if !s.through {
            return;
        }
        s.dash_left = s.dash_left.max(0.001);
        s.blue_for += DT;
        if s.blue_for >= BLUE_LOST {
            s.blue_for = 0.0;
            (s.dash_x, s.dash_y) = (-s.dash_x, -s.dash_y);
        }
    }

    fn flare(s: &mut State, x: f64, y: f64) {
        s.flare_rest = (s.flare_rest - DT).max(0.0);
        if s.flare_buffer > 0.0 && s.flare_rest <= 0.0 && s.found.flare {
            s.flare_buffer = 0.0;
            s.flare_left = FLARE_TIME;
            s.flare_rest = FLARE_REST;
            s.flare_way = [x, if s.grounded { y.max(0.0) } else { y }];
            if s.flare_way[1] == 0.0 {
                s.flare_way[0] = if s.sliding { -s.wall } else { s.facing };
            } else if x != 0.0 {
                s.flare_way = s.flare_way.map(|v| v * std::f64::consts::FRAC_1_SQRT_2);
            }
        }
        s.flaring = (s.flare_left > 0.0).then(|| {
            [
                s.x + s.flare_way[0] * FLARE_AWAY,
                s.y + s.flare_way[1] * FLARE_AWAY,
            ]
        });
        if s.flaring.is_none() {
            return;
        }
        s.flare_left -= DT;
    }

    fn try_jump(&self, s: &mut State, y: f64) {
        if s.coyote > 0.0 {
            if s.on_ledge && y < 0.0 {
                s.drop = 0.22;
                s.grounded = false;
                s.coyote = 0.0;
                s.jump_buffer = 0.0;
                s.vy = -3.0;
                return;
            }
            s.vy = JUMP + s.lift[1];
            if s.dash_left > 0.0 {
                if s.dash_x != 0.0 {
                    s.vx = s.dash_x.signum() * 13.0;
                }
                s.vy = 13.4;
                s.dash_left = 0.0;
            } else {
                s.vx += s.lift[0];
            }
        } else if s.wall_coyote > 0.0 {
            s.vx = -s.wall_side * 8.8;
            s.vy = if !s.found.claws && s.wall_last.total_cmp(&s.wall_side).is_eq() {
                6.0
            } else {
                14.2
            };
            s.wall_last = s.wall_side;
            s.facing = -s.wall_side;
            s.lock = 0.14;
            s.dash_left = 0.0;
            s.wall_coyote = 0.0;
        } else if s.found.spark && s.spark_ready {
            if s.vy < 0.0 && self.touches(s, 0.0, -0.7, 0.0, 0.0) {
                return;
            }
            s.spark_ready = false;
            s.vy = 13.6;
            s.dash_left = 0.0;
        } else {
            return;
        }
        s.jumping = true;
        s.sliding = false;
        s.grounded = false;
        s.coyote = 0.0;
        s.jump_buffer = 0.0;
    }

    /// What there is to hang from.
    fn look_up(&self, s: &State) -> Option<[f64; 2]> {
        let mut best = None;
        for h in &self.hooks {
            let (dx, dy) = (h[0] - s.x, h[1] - s.y);
            let again = s.let_go > 0.0
                && (h[0] - s.hook[0]).abs() < 0.01
                && (h[1] - s.hook[1]).abs() < 0.01;
            let far = dx.hypot(dy);
            if dy < HOOK_OVER || again || far > HOOK_REACH {
                continue;
            }
            let behind = dx * s.facing < 0.0;
            let cost = far + if behind { HOOK_FAVOURS } else { 0.0 };
            if best.is_none_or(|(c, _)| cost < c) {
                best = Some((cost, *h));
            }
        }
        best.map(|(_, h)| h)
    }

    /// Whether to hold the hook out might get hold of something before long.
    #[must_use]
    pub fn worth_a_hook(&self, s: &State) -> bool {
        s.hooked
            || !s.grounded
                && self.hooks.iter().any(|h| {
                    let (dx, dy) = (h[0] - s.x, h[1] - s.y);
                    dy > -1.0 && dx.hypot(dy) < HOOK_REACH + 1.5
                })
    }

    fn on_ice(&self, s: &State) -> bool {
        self.ice.iter().enumerate().any(|(i, boxes)| {
            s.ice >> i & 1 == 0
                && boxes
                    .iter()
                    .any(|r| overlaps(s.x, s.y - 0.2, HALF_W, HALF_H - 0.06, r))
        }) || s.blue
            && self
                .bars
                .iter()
                .any(|r| overlaps(s.x, s.y - 0.2, HALF_W, HALF_H - 0.06, r))
    }

    fn melt_ahead(&self, s: &mut State) {
        let reach = DASH * DT + 0.08;
        let sign = |v: f64| if v == 0.0 { 0.0 } else { v.signum() };
        let (x, y) = (s.x + sign(s.dash_x) * reach, s.y + sign(s.dash_y) * reach);
        for (i, boxes) in self.ice.iter().enumerate() {
            if s.ice >> i & 1 == 0
                && boxes
                    .iter()
                    .any(|r| overlaps(x, y, HALF_W, HALF_H - 0.06, r))
            {
                s.ice |= 1 << i;
                s.dash_ready = true;
            }
        }
    }

    fn help_corners(&self, s: &mut State, x: f64) {
        if s.grounded {
            return;
        }
        let up = s.vy * DT;
        if s.vy > 0.0 && self.touches(s, 0.0, up, 0.01, 0.01) {
            for i in 1..5 {
                let shift = 0.36 * f64::from(i) / 4.0;
                if s.vx > -0.5 && !self.touches(s, shift, up, -0.012, 0.01) {
                    s.x += shift;
                    return;
                }
                if s.vx < 0.5 && !self.touches(s, -shift, up, -0.012, 0.01) {
                    s.x -= shift;
                    return;
                }
            }
        }
        if s.vy <= 0.0 && s.drop <= 0.0 {
            let clock = f64::from(s.step) * DT;
            let inside = |rise: f64| {
                self.tops(s, clock)
                    .any(|(r, _)| overlaps(s.x, s.y + rise, HALF_W, HALF_H + 0.012, &r))
            };
            if inside(0.0)
                && let Some(rise) = (1..6)
                    .map(|i| 0.15 * f64::from(i) / 5.0)
                    .find(|rise| !inside(*rise))
            {
                s.y += rise;
                s.vy = 0.0;
                return;
            }
        }
        let ahead = if s.vx == 0.0 { 0.0 } else { s.vx.signum() };
        let level_dash = s.dash_left > 0.0 && s.dash_y == 0.0;
        if ahead == 0.0 || (x - ahead).abs() > 0.1 && !level_dash || s.vy > 0.0 {
            return;
        }
        if !self.touches(s, ahead * 0.12, 0.0, 0.01, 0.01) {
            return;
        }
        for i in 1..5 {
            let rise = 0.34 * f64::from(i) / 4.0;
            if !self.touches(s, ahead * 0.12, rise, 0.01, -0.012)
                && !self.touches(s, 0.0, rise, 0.01, -0.012)
            {
                s.y += rise;
                s.vy = 0.0;
                return;
            }
        }
    }

    /// Whether there is a lamp or a foe near enough to be worth aiming at.
    #[must_use]
    pub fn worth_a_flare(&self, s: &State) -> bool {
        let clock = f64::from(s.step) * DT;
        self.leaves.iter().enumerate().any(|(i, leaf)| {
            s.leaves[i] <= s.step + 30
                && (s.x - leaf.bud[0]).abs() < 3.0
                && (s.y - leaf.bud[1]).abs() < 3.0
        }) || self.lamps.iter().enumerate().any(|(i, lamp)| {
            s.lamps >> i & 1 == 0 && (s.x - lamp[0]).abs() < 3.0 && (s.y - lamp[1]).abs() < 3.0
        }) || self.foes.iter().enumerate().any(|(i, foe)| {
            let [x, y] = foe.at(clock);
            s.foes >> i & 1 == 0 && (s.x - x).abs() < 3.0 && (s.y - y).abs() < 3.0
        })
    }

    /// What is walked into, and whether that was the end of it.
    fn met(&self, s: &mut State, clock: f64, pad: Pad) -> bool {
        if s.under {
            return false;
        }
        for (i, foe) in self.foes.iter().enumerate() {
            if s.foes >> i & 1 == 1 || foe.lamp.is_some_and(|lamp| s.lamps >> lamp & 1 == 1) {
                continue;
            }
            let [x, y] = foe.at(clock);
            if s.flaring.is_some_and(|[a, b]| {
                (a - x).abs() < 0.35 + FLARE_HALF && (b - y).abs() < 0.35 + FLARE_HALF
            }) {
                if !s.grounded && s.flare_way[1] < 0.0 {
                    thrown(s, if pad.jump { 16.0 } else { 12.0 });
                }
                s.foes |= 1 << i;
                continue;
            }
            // What it walks by is planned to miss by more than a frame: the
            // game does not say which of the two moves first.
            if within(s, x, y, 0.4, 0.4) && !s.blue && (s.vy >= 0.5 || s.y <= y + 0.2) {
                s.out = true;
                return true;
            }
            if !within(s, x, y, 0.3, 0.3) {
                continue;
            }
            if s.blue && s.dash_left > DT {
                // All flame, it goes by; but not in the last moment of it,
                // which the game may see a moment late.
                continue;
            }
            if s.vy < 0.5 && s.y > y + 0.2 {
                thrown(s, if pad.jump { 16.0 } else { 12.0 });
            } else {
                s.out = true;
                return true;
            }
            s.foes |= 1 << i;
        }
        false
    }

    /// `things.decay`, in the order the level lists them.
    fn meet(&self, s: &mut State, pad: Pad, clock: f64) {
        self.unroll(s);
        for i in 0..self.thin.len() {
            let t = &mut s.thin[i];
            if t.0 != 0 && t.0 <= s.step {
                *t = (0, s.step + 144);
            }
        }
        for (i, p) in self.fires.iter().enumerate() {
            if s.fires >> i & 1 == 0 && within(s, p[0], p[1] + 0.5, 0.7, 0.9) {
                s.fires |= 1 << i;
                s.thawed_at = s.step;
            }
        }
        for (i, p) in self.lamps.iter().enumerate() {
            let flared = s.flaring.is_some_and(|[a, b]| {
                (a - p[0]).abs() < LAMP_REACH + FLARE_HALF
                    && (b - p[1]).abs() < LAMP_REACH + FLARE_HALF
            });
            if flared || within(s, p[0], p[1], LAMP_REACH, LAMP_REACH) || self.warm(s) {
                s.lamps |= 1 << i;
            }
        }
        if let (false, Some(p)) = (self.doors.is_empty(), self.hearth) {
            s.hearth |= within(s, p[0], p[1], 0.7, 0.9);
        }
        let bells = self.bells.iter().map(|p| (p, 0.8, 0.35));
        let springs = self.springs.iter().map(|p| (p, 0.38, 0.22));
        for (i, (p, w, h)) in bells.chain(springs).enumerate() {
            if s.spring_rest[i] <= s.step && s.vy <= 0.5 && within(s, p[0], p[1] + 0.3, w, h) {
                s.spring_rest[i] = s.step + 15;
                thrown(s, 21.0);
            }
        }
        for (i, p) in self.coals.iter().enumerate() {
            if s.coals[i] <= s.step
                && !s.dash_ready
                && within(s, p[0], p[1], COAL_REACH, COAL_REACH)
            {
                s.dash_ready = true;
                s.coals[i] = s.step + 150;
            }
        }
        if self.met(s, clock, pad) {
            return;
        }
        self.between_bars(s);
        let warm = self.warm(s);
        for breath in &self.breaths {
            let r = &breath.r#box;
            let (x, y) = (r.0 + r.2 / 2.0, r.1 + r.3 / 2.0);
            if !warm
                && !s.blue
                && breath.cold(clock)
                && within(s, x, y, r.2 / 2.0 - 0.45, r.3 / 2.0 - 0.2)
            {
                s.out = true;
                return;
            }
        }
        let warmed = self.breaths.iter().filter(|_| warm).map(|b| &b.r#box);
        let friends = s.found.friends;
        let stoked = self.stoked.iter().filter(|_| friends);
        for r in self.draughts.iter().chain(warmed).chain(stoked) {
            let (x, y) = (r.0 + r.2 / 2.0, r.1 + r.3 / 2.0);
            if within(s, x, y, r.2 / 2.0 - 0.2, r.3 / 2.0)
                && s.dash_left <= 0.0
                && !s.hooked
                && s.vy <= 9.5
            {
                s.vy = (s.vy + 95.0 * DT).min(9.5);
                s.jumping = false;
                queue(s);
            }
        }
        self.sigh(s, clock);
        self.carry(s);
    }

    /// `swept` in `hare.decay`: to the middle of it, and along.
    fn carry(&self, s: &mut State) {
        for stream in &self.streams {
            let r = &stream.r#box;
            let (x, y) = (r.0 + r.2 / 2.0, r.1 + r.3 / 2.0);
            if s.ice >> stream.ice & 1 == 0
                || s.dash_left > 0.0
                || !within(s, x, y, r.2 / 2.0, r.3 / 2.0)
            {
                continue;
            }
            let up = if s.held.y < 0 {
                -14.0
            } else {
                ((y - s.y) * 4.0).clamp(-8.0, 8.0)
            };
            let most = SWEEPS * DT;
            s.hooked = false;
            s.vx += (stream.way * SWEPT - s.vx).clamp(-most, most);
            s.vy += (up - s.vy).clamp(-most, most);
            s.jumping = false;
            s.grounded = false;
            queue(s);
        }
    }

    /// Whether it is among any that have let it in, and which of them it has left.
    fn between_bars(&self, s: &mut State) {
        s.through = false;
        for (i, r) in self.bars.iter().enumerate() {
            if s.let_in >> i & 1 == 0 {
                continue;
            }
            let between = overlaps(s.x, s.y, HALF_W + 0.02, HALF_H + 0.02, r);
            s.through |= between;
            if !between && !s.blue {
                s.let_in &= !(1 << i);
            }
        }
    }

    /// `peak.decay`: up as it breathes out, and down as it breathes in.
    fn sigh(&self, s: &mut State, clock: f64) {
        for sigh in &self.sighs {
            let r = &sigh.r#box;
            let (x, y) = (r.0 + r.2 / 2.0, r.1 + r.3 / 2.0);
            if s.dash_left > 0.0 || !within(s, x, y, r.2 / 2.0 - 0.2, r.3 / 2.0) {
                continue;
            }
            if (clock / BREATH + sigh.phase).fract() < 0.5 {
                if s.vy <= 9.5 && !s.hooked {
                    s.vy = (s.vy + 95.0 * DT).min(9.5);
                    s.jumping = false;
                }
            } else if !s.grounded {
                s.vy = (s.vy - DRAWS * DT).max(-17.0);
            }
            queue(s);
        }
    }
}

/// Whether the mountain has only just begun to breathe out.
#[must_use]
pub fn breathes_out(step: u32) -> bool {
    (f64::from(step) * DT / BREATH).fract() < 0.02
}

fn hang(s: &mut State, hook: [f64; 2], x: f64) {
    (s.hooked, s.hook, s.bumped, s.reaching) = (true, hook, false, false);
    (s.jump_buffer, s.dash_left, s.lock) = (0.0, 0.0, 0.0);
    (s.jumping, s.sliding) = (false, false);
    let (dx, dy) = (s.x - hook[0], s.y - hook[1]);
    s.swing = (s.vx * -dy + s.vy * dx) / dx.hypot(dy);
    if x != 0.0 && s.swing * x < SWING_START {
        s.swing = x * SWING_START;
    }
    s.swing = s.swing.clamp(-SWING_MOST, SWING_MOST);
}

/// `swing_on` in `hare.decay`: round it, at the end of the pole.
fn swing_on(s: &mut State, x: f64) {
    let (dx, dy) = (s.x - s.hook[0], s.y - s.hook[1]);
    let far = dx.hypot(dy).max(0.2);
    let (along, under) = (dx / far, -dy / far);
    if s.bumped {
        s.swing *= SWING_BUMPS;
    }
    s.swing += (x * SWING_PUSH * under.max(0.0) - SWING_GRAVITY * along) * DT;
    s.swing = (s.swing * (1.0 - SWING_LOSES * DT)).clamp(-SWING_MOST, SWING_MOST);
    let long = far + (POLE - far).clamp(-POLE_DRAWS * DT, POLE_DRAWS * DT);
    let (sin, cos) = (s.swing * DT / long).sin_cos();
    let (to_x, to_y) = (along * cos + under * sin, under * cos - along * sin);
    s.vx = (s.hook[0] + long * to_x - s.x) / DT;
    s.vy = (s.hook[1] - long * to_y - s.y) / DT;
    (s.dash_ready, s.spark_ready, s.wall_last) = (true, true, 0.0);
}

/// Off it, the way it was going, and a little up.
fn unhook(s: &mut State) {
    s.hooked = false;
    s.let_go = LET_GO_REST;
    if s.grounded || s.dash_left > 0.0 {
        return;
    }
    let (dx, dy) = (s.x - s.hook[0], s.y - s.hook[1]);
    let far = dx.hypot(dy).max(0.2);
    s.vx = s.swing * -dy / far;
    s.vy = s.swing * dx / far + LET_GO_UP;
    s.jumping = false;
}

fn thrown(s: &mut State, speed: f64) {
    s.hooked = false;
    s.vy = speed;
    s.dash_left = 0.0;
    s.dash_ready = true;
    s.spark_ready = true;
    s.wall_last = 0.0;
    s.jumping = false;
    s.grounded = false;
    s.coyote = 0.0;
    queue(s);
}

fn queue(s: &mut State) {
    s.travel = [s.vx * DT, s.vy * DT];
    s.snap = s.grounded && s.vy <= 0.0;
}

fn run_and_fall(s: &mut State, x: f64, holding: bool) {
    let mut rate = if s.vx.abs() > RUN && x * s.vx >= 0.0 {
        match (s.grounded, x == 0.0) {
            (true, true) => 80.0,
            (true, false) => 34.0,
            _ => 12.0,
        }
    } else if x == 0.0 {
        if s.grounded { 80.0 } else { 34.0 }
    } else if x * s.vx < 0.0 {
        if s.grounded { 150.0 } else { 95.0 }
    } else if s.grounded {
        95.0
    } else {
        72.0
    };
    if s.lock > 0.0 {
        rate *= 0.2;
    }
    s.vx = toward(s.vx, x * RUN, rate * DT);
    if s.jumping && !holding && s.vy > 0.0 {
        s.vy *= 0.45;
        s.jumping = false;
    }
    s.sliding = false;
    if s.grounded {
        s.vy = s.vy.max(0.0);
        return;
    }
    if s.wall != 0.0 && x.total_cmp(&s.wall).is_eq() && s.vy <= 0.0 {
        s.sliding = true;
        s.vy = if s.vy < -3.0 {
            toward(s.vy, -3.0, 70.0 * DT)
        } else {
            (s.vy - 34.0 * DT).max(-3.0)
        };
        return;
    }
    let gravity = if s.vy.abs() < 2.23 && holding {
        17.0
    } else if s.vy > 0.0 {
        34.0
    } else {
        46.0
    };
    s.vy = (s.vy - gravity * DT).max(-17.0);
}
