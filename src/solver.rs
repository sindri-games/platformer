//! Finds a way through a level, by playing [`crate::sim`] over and over.
//!
//! `tests/routes/journey.txt` lists the whole game as visits: which area, which
//! way in, what the hare can do by then, and everything to do there. Each visit
//! starts from a state the game itself always starts it from, so they can be
//! searched, and played back, side by side.
//!
//! A search over held inputs: from the most promising moment found so far,
//! try everything a player could hold for the next few steps. "Promising" is
//! how far the next place is by the open tiles, and how long it took to get
//! here. It finds a way, not the best one; a player will do it better.

use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashSet, VecDeque};
use std::fmt::Write;

use sindri_core::SaveValue;

use crate::Run;
use crate::sim::{Found, Level, Pad, State};

/// Inputs held for some steps, one after another.
pub type Route = Vec<(u32, Pad)>;

struct Node {
    state: State,
    parent: usize,
    held: (u32, Pad),
}

/// How far each tile is from a place, through tiles that are not ground.
struct Distances {
    width: usize,
    height: usize,
    steps: Vec<f64>,
}

#[allow(
    clippy::cast_possible_truncation,
    clippy::cast_possible_wrap,
    clippy::cast_sign_loss,
    clippy::cast_precision_loss
)]
impl Distances {
    fn to(level: &Level, goal: [f64; 2], digs: bool) -> Self {
        let (width, height) = (level.width, level.height + 6);
        let mut cost = vec![1.0_f64; width * height];
        let mut paint = |x: f64, y: f64, w: f64, h: f64, value: f64| {
            for row in y.floor().max(0.0) as usize..((y + h).ceil().max(0.0) as usize).min(height) {
                for column in
                    x.floor().max(0.0) as usize..((x + w).ceil().max(0.0) as usize).min(width)
                {
                    cost[row * width + column] = value;
                }
            }
        };
        for r in &level.hazards {
            paint(r.0, r.1, r.2, r.3, 6.0);
        }
        for r in level.loose.iter().filter(|_| !digs) {
            paint(r.0, r.1, r.2, r.3, f64::INFINITY);
        }
        for r in level.solids.iter().chain(&level.sheer) {
            paint(r.0, r.1, r.2, r.3, f64::INFINITY);
        }
        let mut steps = vec![f64::INFINITY; width * height];
        let cell = goal[1] as usize * width + goal[0] as usize;
        steps[cell] = 0.0;
        let mut queue = VecDeque::from([cell]);
        while let Some(at) = queue.pop_front() {
            let (x, y) = ((at % width) as i64, (at / width) as i64);
            for (dx, dy) in [
                (1, 0),
                (-1, 0),
                (0, 1),
                (0, -1),
                (1, 1),
                (1, -1),
                (-1, 1),
                (-1, -1),
            ] {
                let (nx, ny) = (x + dx, y + dy);
                if nx < 0 || ny < 0 || nx >= width as i64 || ny >= height as i64 {
                    continue;
                }
                let next = ny as usize * width + nx as usize;
                let corner = [
                    y as usize * width + nx as usize,
                    ny as usize * width + x as usize,
                ];
                if dx != 0 && dy != 0 && corner.iter().any(|c| cost[*c].is_infinite()) {
                    continue;
                }
                let far = steps[at] + cost[next] * f64::from((dx * dx + dy * dy) as i32).sqrt();
                if far + 1e-9 < steps[next] {
                    steps[next] = far;
                    queue.push_back(next);
                }
            }
        }
        Self {
            width,
            height,
            steps,
        }
    }

    fn at(&self, x: f64, y: f64) -> f64 {
        let column = (x.max(0.0) as usize).min(self.width - 1);
        let row = (y.max(0.0) as usize).min(self.height - 1);
        self.steps[row * self.width + column]
    }
}

/// The eight ways to aim.
const WAYS: [(i8, i8); 8] = [
    (1, 0),
    (-1, 0),
    (0, 1),
    (1, 1),
    (-1, 1),
    (0, -1),
    (1, -1),
    (-1, -1),
];

fn choices(level: &Level, state: &State) -> Vec<Pad> {
    let mut out = Vec::with_capacity(16);
    if state.under {
        for (x, y) in WAYS {
            for jump in [false, true] {
                out.push(Pad {
                    x,
                    y,
                    jump,
                    ..Pad::default()
                });
            }
        }
        return out;
    }
    for x in [1, -1, 0] {
        for jump in [false, true] {
            out.push(Pad {
                x,
                y: 0,
                jump,
                ..Pad::default()
            });
        }
    }
    if state.found.hook && level.worth_a_hook(state) {
        for x in [1, -1, 0] {
            out.push(Pad {
                x,
                y: 0,
                // What is held on the way up goes on being held.
                jump: state.held.jump,
                hook: true,
                ..Pad::default()
            });
        }
    }
    if state.grounded {
        out.push(Pad {
            x: 0,
            y: -1,
            jump: true,
            ..Pad::default()
        });
    }
    if state.dash_ready && state.found.dash {
        for (x, y) in WAYS {
            out.push(Pad {
                x,
                y,
                dash: true,
                ..Pad::default()
            });
        }
    }
    if state.found.flare && state.flare_rest <= 0.0 && level.worth_a_flare(state) {
        for (x, y) in WAYS {
            for jump in [false, true] {
                out.push(Pad {
                    x,
                    y,
                    jump,
                    flare: true,
                    ..Pad::default()
                });
            }
        }
    }
    out
}

#[allow(clippy::cast_possible_truncation)]
fn key(level: &Level, s: &State, held: Pad) -> [i64; 6] {
    let moving = !level.slabs.is_empty()
        || !level.foes.is_empty()
        || !level.breaths.is_empty()
        || !level.leaves.is_empty()
        || level.moves();
    [
        (s.x * 4.0).floor() as i64,
        (s.y * 4.0).floor() as i64,
        (s.vx / 4.0).round() as i64 * 64 + (s.vy / 3.0).round() as i64,
        i64::from(s.dash_ready)
            + 2 * i64::from(s.grounded)
            + 4 * i64::from(held.jump)
            + 8 * i64::from(held.dash)
            + 16 * i64::from(s.dash_left > 0.0)
            + 32 * (s.wall as i64 + 1)
            + 128 * (s.wall_last as i64 + 1)
            + 512 * i64::from(s.spark_ready)
            + 1024 * i64::from(s.flare_rest > 0.0)
            + 2048 * i64::from(s.blue_rest > 0.0)
            + 4096 * i64::from(s.blue)
            + 8192 * i64::from(s.through)
            + 16384 * i64::from(s.hooked)
            + 32768 * i64::from(s.let_go > 0.0)
            + 65536 * i64::from(s.reaching)
            + 131_072 * i64::from(held.hook)
            + 262_144 * i64::from(s.under),
        (s.ice
            ^ s.foes.rotate_left(32)
            ^ u64::from(s.lamps).rotate_left(48)
            ^ u64::from(s.fires).rotate_left(56)
            ^ level.open_leaves(s).rotate_left(16))
        .cast_signed(),
        if moving { i64::from(s.step / 24) } else { 0 },
    ]
}

/// Somewhere to get to.
#[derive(Clone, Debug)]
pub enum Goal {
    /// Within reach of a place.
    Place([f64; 2]),
    /// Taking the gift there, and reading what it says.
    Gift([f64; 2]),
    /// Out by the way to this area.
    Exit(String),
    /// Standing still, until the mountain breathes out.
    Breath,
}

impl Goal {
    fn place(&self, level: &Level) -> [f64; 2] {
        match self {
            Self::Place(at) | Self::Gift(at) => *at,
            Self::Exit(to) => {
                let exit = level.exit(to);
                [exit.arrive[0], exit.arrive[1]]
            }
            Self::Breath => [0.0; 2],
        }
    }

    fn met(&self, level: &Level, s: &State) -> bool {
        match self {
            Self::Place(at) | Self::Gift(at) => {
                (s.x - at[0]).abs() < 0.6 && (s.y - at[1]).abs() < 0.7
            }
            Self::Exit(to) => {
                let exit = level.exit(to);
                #[allow(clippy::cast_precision_loss)]
                let (past, along) = match exit.side.as_str() {
                    "left" => (-s.x, s.y),
                    "right" => (s.x - level.width as f64, s.y),
                    "top" => (s.y - level.height as f64, s.x),
                    _ => (-s.y, s.x),
                };
                past > 0.1 && along > exit.low - 0.5 && along < exit.high + 0.5
            }
            Self::Breath => s.grounded && s.vx == 0.0 && crate::sim::breathes_out(s.step),
        }
    }
}

/// The inputs that take a run from `from` to a goal, and the run once it is
/// there.
///
/// # Errors
/// If the search tried `most` moments, or everything, and never got there.
#[allow(clippy::cast_possible_truncation, clippy::missing_panics_doc)]
pub fn reach(
    level: &Level,
    from: &State,
    goal: &Goal,
    most: usize,
) -> Result<(Route, State), String> {
    const HOLD: u32 = 5;
    if matches!(goal, Goal::Breath) {
        let mut state = from.clone();
        for steps in 1..=600 {
            level.step(&mut state, Pad::default());
            if state.out {
                break;
            }
            if goal.met(level, &state) {
                return Ok((vec![(steps, Pad::default())], state));
            }
        }
        return Err("it cannot be waited for here".to_owned());
    }
    let place = goal.place(level);
    let far = Distances::to(level, place, from.found.burrow);
    let mut nodes = vec![Node {
        state: from.clone(),
        parent: 0,
        held: (0, Pad::default()),
    }];
    let mut seen = HashSet::new();
    let score = |s: &State| {
        let along = f64::from(s.step - from.step) / 60.0 * 8.0;
        ((far.at(s.x, s.y) * 1.8 + along) * 1000.0) as i64
    };
    let mut open = BinaryHeap::from([Reverse((score(from), 0_usize))]);
    let mut nearest = (f64::INFINITY, [0.0; 2]);
    while let Some(Reverse((_, at))) = open.pop() {
        for pad in choices(level, &nodes[at].state) {
            let mut state = nodes[at].state.clone();
            let mut steps = 0;
            while steps < HOLD {
                level.step(&mut state, pad);
                steps += 1;
                if state.out {
                    break;
                }
                if goal.met(level, &state) {
                    let mut route = vec![(steps, pad)];
                    let mut back = at;
                    while back != 0 {
                        route.push(nodes[back].held);
                        back = nodes[back].parent;
                    }
                    route.reverse();
                    return Ok((route, state));
                }
            }
            if state.out || level.outside(&state) || !seen.insert(key(level, &state, pad)) {
                continue;
            }
            let distance = far.at(state.x, state.y);
            if distance.is_infinite() {
                continue;
            }
            if distance < nearest.0 {
                nearest = (distance, [state.x, state.y]);
            }
            open.push(Reverse((score(&state), nodes.len())));
            nodes.push(Node {
                state,
                parent: at,
                held: (steps, pad),
            });
        }
        if nodes.len() > most {
            break;
        }
    }
    Err(format!(
        "no way to {place:?} in {} moments; nearest was {:.1?}, {:.1} tiles short",
        nodes.len(),
        nearest.1,
        nearest.0
    ))
}

/// One stay in one area: a line of `tests/routes/journey.txt`.
///
/// ```text
/// hollow from crossing with dash claws: 47.5,30.5 gift hearth exit:drip
/// ```
///
/// The way in is a neighbour (`watch#2` is the second of the ways there), a
/// place as `x,y`, `start`, or `hearth`. On the mountain, `breath`
/// is to stand and wait until it breathes out.
#[derive(Clone, Debug)]
pub struct Visit {
    pub area: String,
    pub arrive: [f64; 4],
    pub found: Found,
    pub goals: Vec<Goal>,
}

impl Visit {
    /// # Panics
    /// On a line that does not read as one, or names what is not there.
    #[must_use]
    pub fn read(line: &str, area: &dyn Fn(&str) -> Level) -> Self {
        let (head, goals) = line.split_once(':').expect("a colon");
        let mut words = head.split(' ').filter(|w| *w != "from" && *w != "with");
        let name = words.next().expect("an area");
        let way = words.next().expect("a way in");
        let level = area(name);
        let mut found = Found::default();
        for word in words {
            match word {
                "flare" => found.flare = true,
                "dash" => found.dash = true,
                "claws" => found.claws = true,
                "spark" => found.spark = true,
                "coat" => found.coat = true,
                "blue" => found.blue = true,
                "throw" => found.throw = true,
                "great" => found.great = true,
                "hook" => found.hook = true,
                "burrow" => found.burrow = true,
                "wicks" => found.wicks = true,
                "fires" => found.fires = true,
                "lit" => found.lit = true,
                "woken" => found.woken = true,
                "friends" => found.friends = true,
                _ => panic!("{word} is not something the hare finds"),
            }
        }
        let hearth = level.hearth.unwrap_or_default();
        let arrive = match way {
            "start" => {
                let [x, y] = level.start.expect("a start");
                [x, y, 0.0, 0.0]
            }
            "hearth" => [hearth[0], hearth[1] - 0.06, 0.0, 0.0],
            at if at.contains(',') => {
                let (x, y) = at.split_once(',').expect("a comma");
                let [x, y] = [x, y].map(|n| n.parse::<f64>().expect("a place as x,y"));
                [x + 0.5, y + 0.43, 0.0, 0.0]
            }
            to => level.exit(to).arrive,
        };
        let goals = goals
            .split_whitespace()
            .map(|word| match word {
                "hearth" => Goal::Place(hearth),
                "breath" => Goal::Breath,
                "gift" => Goal::Gift(level.gifts[0]),
                word if word.starts_with("gift:") => {
                    let which: usize = word[5..].parse().expect("which gift");
                    Goal::Gift(level.gifts[which])
                }
                word => word.strip_prefix("exit:").map_or_else(
                    || {
                        let (x, y) = word.split_once(',').expect("a place as x,y");
                        Goal::Place([
                            x.parse::<f64>().expect("x") + 0.5,
                            y.parse::<f64>().expect("y") + 0.5,
                        ])
                    },
                    |to| Goal::Exit(to.to_owned()),
                ),
            })
            .collect();
        Self {
            area: name.to_owned(),
            arrive,
            found,
            goals,
        }
    }

    /// Opens the game as this visit finds it.
    ///
    /// # Errors
    /// As [`Run::open_area`].
    pub fn open(&self) -> Result<Run, String> {
        let mut run = Run::open_area(&self.area, self.arrive, self.found)?;
        // The way is planned past the dog, the quilt and the stoker, not
        // through them: tests/the_dog.rs, the_quilt.rs and the_stoker.rs are
        // where they are met.
        // On the mountain they are only there to help if it says so.
        let warmed = self.area != "peak" || self.found.friends;
        run.saved_before(&[
            ("warmed_dog", SaveValue::Flag(warmed)),
            ("warmed_quilt", SaveValue::Flag(warmed)),
            ("warmed_stoker", SaveValue::Flag(warmed)),
            ("warmed_snowman", SaveValue::Flag(warmed)),
            ("warmed_digger", SaveValue::Flag(true)),
            ("warmed_giant", SaveValue::Flag(self.area == "drip")),
            (
                "warmed_bridge",
                SaveValue::Flag(self.area == "gorge" || self.found.friends),
            ),
            (
                "fed_the_light",
                SaveValue::Flag(self.area == "gorge" && self.found.wicks),
            ),
            ("laid_bridge", SaveValue::Flag(self.found.friends)),
            ("fire_6", SaveValue::Flag(self.found.lit)),
            ("fire_7", SaveValue::Flag(self.found.lit)),
        ]);
        if self.area == "wick" && self.found.lit {
            run.saved_before(
                &["fire_1", "fire_2", "fire_3", "fire_4", "hearth_11"]
                    .map(|key| (key, SaveValue::Flag(true))),
            );
        }
        // Whoever burns blue saw the mountain get up long ago.
        if self.found.blue || self.found.woken {
            run.saved_before(
                &["woken", "met_husk", "escaped_dog"].map(|key| (key, SaveValue::Flag(true))),
            );
        }
        // And whoever has the great flare has been here with it.
        if self.found.great {
            let level = crate::area(&self.area);
            for i in 0..level.old.len() {
                let key = format!("old_{}_{i}", level.number);
                run.saved_before(&[(key.as_str(), SaveValue::Flag(true))]);
            }
        }
        if self.found.wicks {
            let level = crate::area(&self.area);
            for i in 0..level.within.len() {
                let key = format!("wick_{}_{i}", level.number);
                run.saved_before(&[(key.as_str(), SaveValue::Flag(true))]);
            }
            let key = format!("bowls_{}", level.number);
            run.saved_before(&[(key.as_str(), SaveValue::Flag(true))]);
        }
        Ok(run)
    }
}

/// How far the game may have the hare from where the plan has it before the
/// rest of the plan is thrown away.
const ASTRAY: f64 = 0.02;

/// The way through a whole visit.
///
/// Each stretch is planned on the simulation and then played on the game
/// itself. Wherever the two part company the game is right, and the way on is
/// planned afresh from where the hare really is.
///
/// # Errors
/// Names the first place there is no way to.
pub fn solve(level: &Level, visit: &Visit, most: usize) -> Result<Route, String> {
    let mut run = visit.open()?;
    let level = &if visit.found.blue {
        level.broken()
    } else {
        level.clone()
    }
    .on_foot();
    // As the way is played: the small ones are not what it is planned past.
    run.set_board("Small.asleep", 1.0);
    let mut state = level.begin(visit.arrive, visit.found);
    let mut route = Route::new();
    for goal in &visit.goals {
        let mut tries = 0;
        loop {
            let (plan, _) = reach(level, &state, goal, most)?;
            if follow(level, &mut run, &mut state, &plan, &mut route)? {
                // Something else to read, and it presses the rest of the way into nothing.
                let [x, y] = run.hare().map(f64::from);
                let meant = matches!(goal, Goal::Gift(at) if (x - at[0]).hypot(y - at[1]) < 2.2);
                if run.shared("reading") > 0.5 && !meant {
                    return Err(format!(
                        "there is a gift in the way at {x:.1}, {y:.1}: take it first"
                    ));
                }
                break;
            }
            tries += 1;
            if tries > 60 {
                return Err(format!(
                    "the game and the simulation never agree near {:.1}, {:.1}",
                    state.x, state.y
                ));
            }
        }
        if matches!(goal, Goal::Gift(_)) {
            uncovered(level, goal, most, &mut run, &mut state, &mut route)?;
            read_the_gift(&mut run, &mut state, &mut route)?;
        }
    }
    // A moment for the last thing to be taken.
    if !matches!(visit.goals.last(), Some(Goal::Exit(_))) {
        route.push((6, Pad::default()));
    }
    Ok(route)
}

/// There may be something that has to get off a gift before it can be taken:
/// waits for that, and then goes the last of the way again.
#[allow(clippy::cast_possible_truncation)]
fn uncovered(
    level: &Level,
    goal: &Goal,
    most: usize,
    run: &mut Run,
    state: &mut State,
    route: &mut Route,
) -> Result<(), String> {
    for _ in 0..4 {
        for _ in 0..120 {
            if run.shared("reading") > 0.5 {
                return Ok(());
            }
            run.hold(Pad::default());
            run.advance();
            route.push((1, Pad::default()));
        }
        let [x, y] = run.hare().map(f64::from);
        state.stand(x, y, route.len() as u32);
        let (plan, _) = reach(level, state, goal, most)?;
        follow(level, run, state, &plan, route)?;
    }
    Ok(())
}

/// Stands and reads, then puts the words away, as anyone would.
#[allow(clippy::cast_possible_truncation)]
fn read_the_gift(run: &mut Run, state: &mut State, route: &mut Route) -> Result<(), String> {
    let press = Pad {
        jump: true,
        ..Pad::default()
    };
    for (steps, pad) in [(90, Pad::default()), (3, press), (30, Pad::default())] {
        for _ in 0..steps {
            run.hold(pad);
            run.advance();
            route.push((1, pad));
        }
    }
    if run.shared("reading") > 0.5 {
        return Err("the gift is still being read".into());
    }
    let [x, y] = run.hare().map(f64::from);
    state.stand(x, y, route.len() as u32);
    // With the dash comes the flare, for whoever had missed it; a route is still
    // to do without one.
    let flare = state.found.flare;
    state.found = Found {
        flare,
        ..run.found()
    };
    Ok(())
}

/// Plays a plan on the game. False if it went astray, with `state` brought
/// back to what the game says.
fn follow(
    level: &Level,
    run: &mut Run,
    state: &mut State,
    plan: &Route,
    route: &mut Route,
) -> Result<bool, String> {
    for (steps, pad) in plan {
        for _ in 0..*steps {
            run.hold(*pad);
            run.advance();
            level.step(state, *pad);
            route.push((1, *pad));
            if run.shared("leaving") > 0.5 || run.shared("reading") > 0.5 {
                return Ok(true);
            }
            let [x, y] = run.hare().map(f64::from);
            if run.shared("hurts") > 0.5 {
                return Err(format!(
                    "the game hurt the hare at {x:.2}, {y:.2}, where the simulation did not"
                ));
            }
            if (x - state.x).hypot(y - state.y) > ASTRAY {
                (state.x, state.y) = (x, y + 1e-4);
                (state.vx, state.vy) = (f64::from(run.shared("vx")), f64::from(run.shared("vy")));
                state.grounded = run.shared("grounded") > 0.5;
                state.dash_ready = run.shared("dash_ready") > 0.5;
                state.spark_ready = run.shared("spark_ready") > 0.5;
                state.blue_is(run.shared("blue") > 0.5, run.shared("blue_ready") > 0.5);
                state.retravel();
                return Ok(false);
            }
        }
    }
    Ok(true)
}

/// Where a route goes, every quarter of a second.
#[must_use]
pub fn places(level: &Level, mut state: State, route: &Route) -> Vec<[f64; 2]> {
    let mut out = Vec::new();
    for (steps, pad) in route {
        for _ in 0..*steps {
            level.step(&mut state, *pad);
            if state.step.is_multiple_of(15) {
                out.push([state.x, state.y]);
            }
        }
    }
    out
}

/// A route as text: one line for each run of the same inputs, as
/// `steps x y jump dash`, and then whether the hook is held out, and whether
/// there is a flare, if there is either.
#[must_use]
pub fn write(route: &Route) -> String {
    let mut merged: Route = Vec::new();
    for (steps, pad) in route {
        match merged.last_mut() {
            Some(last) if last.1 == *pad => last.0 += steps,
            _ => merged.push((*steps, *pad)),
        }
    }
    let mut text = String::new();
    for (steps, p) in merged {
        let (jump, dash) = (u8::from(p.jump), u8::from(p.dash));
        let hook = match (p.hook, p.flare) {
            (hook, true) => format!(" {} 1", u8::from(hook)),
            (true, false) => " 1".to_owned(),
            _ => String::new(),
        };
        writeln!(text, "{steps} {} {} {jump} {dash}{hook}", p.x, p.y).expect("a string");
    }
    text
}

/// Reads what [`write`] wrote.
///
/// # Panics
/// On anything [`write`] would not have written.
#[must_use]
pub fn read(text: &str) -> Route {
    text.lines()
        .map(|line| {
            let mut words = line
                .split(' ')
                .map(|word| word.parse::<i32>().expect("a number"));
            let mut next = || words.next().unwrap_or(0);
            let steps = next().unsigned_abs();
            let small = |n: i32| i8::try_from(n).expect("-1, 0 or 1");
            let (x, y) = (small(next()), small(next()));
            let [jump, dash, hook, flare] = std::array::from_fn(|_| next() == 1);
            (
                steps,
                Pad {
                    x,
                    y,
                    jump,
                    dash,
                    flare,
                    lantern: false,
                    hook,
                },
            )
        })
        .collect()
}
