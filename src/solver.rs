//! Finds a way through a level, by playing [`crate::sim`] over and over.
//!
//! A search over held inputs: from the most promising moment found so far,
//! try everything a player could hold for the next few steps. "Promising" is
//! how far the next place is by the open tiles, and how long it took to get
//! here. It finds a way, not the best one; a player will do it better.

use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashSet, VecDeque};

use crate::Run;
use crate::sim::{Level, Pad, State};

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
    clippy::cast_sign_loss,
    clippy::cast_precision_loss
)]
impl Distances {
    fn to(level: &Level, goal: [f64; 2]) -> Self {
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
        for r in &level.solids {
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

fn choices(state: &State) -> Vec<Pad> {
    let mut out = Vec::with_capacity(16);
    for x in [1, -1, 0] {
        for jump in [false, true] {
            out.push(Pad {
                x,
                y: 0,
                jump,
                dash: false,
            });
        }
    }
    if state.grounded {
        out.push(Pad {
            x: 0,
            y: -1,
            jump: true,
            dash: false,
        });
    }
    if state.dash_ready {
        for (x, y) in [
            (1, 0),
            (-1, 0),
            (0, 1),
            (1, 1),
            (-1, 1),
            (0, -1),
            (1, -1),
            (-1, -1),
        ] {
            out.push(Pad {
                x,
                y,
                jump: false,
                dash: true,
            });
        }
    }
    out
}

#[allow(clippy::cast_possible_truncation)]
fn key(level: &Level, s: &State, held: Pad) -> [i64; 6] {
    let moving = !level.slabs.is_empty() || !level.foes.is_empty() || level.cold > 0.0;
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
            + 128 * (s.wall_last as i64 + 1),
        (s.ice ^ s.foes.rotate_left(32)).cast_signed(),
        if moving { i64::from(s.step / 24) } else { 0 },
    ]
}

/// The inputs that take a run from `from` to within reach of `goal`, and the
/// run once it is there.
#[must_use]
#[allow(clippy::cast_possible_truncation, clippy::missing_panics_doc)]
pub fn reach(
    level: &Level,
    from: &State,
    goal: [f64; 2],
    most: usize,
) -> Result<(Route, State), String> {
    const HOLD: u32 = 5;
    let far = Distances::to(level, goal);
    let hearth = goal == level.hearth;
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
        let held = nodes[at].held.1;
        for pad in choices(&nodes[at].state) {
            let mut state = nodes[at].state.clone();
            let mut steps = 0;
            while steps < HOLD {
                level.step(&mut state, pad);
                steps += 1;
                let there = if hearth {
                    state.home
                } else {
                    (state.x - goal[0]).abs() < 0.6 && (state.y - goal[1]).abs() < 0.7
                };
                if there && !state.out {
                    let mut route = vec![(steps, pad)];
                    let mut back = at;
                    while back != 0 {
                        route.push(nodes[back].held);
                        back = nodes[back].parent;
                    }
                    route.reverse();
                    return Ok((route, state));
                }
                if state.out || state.home {
                    break;
                }
            }
            if state.out || state.home || !seen.insert(key(level, &state, pad)) {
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
        let _ = held;
        if nodes.len() > most {
            break;
        }
    }
    Err(format!(
        "no way to {goal:?} in {} moments; nearest was {:?}, {:.1} tiles short",
        nodes.len(),
        nearest.1,
        nearest.0
    ))
}

/// How far the game may have the hare from where the plan has it before the
/// rest of the plan is thrown away.
const ASTRAY: f64 = 0.02;

/// A run through the whole level: every brazier and every heart, furthest from
/// the hearth first (or lowest first, on a climb), then the hearth.
///
/// Each stretch is planned on the simulation and then played on the game
/// itself. Wherever the two part company the game is right, and the way on is
/// planned afresh from where the hare really is.
///
/// # Errors
/// Names the first place there is no way to.
pub fn whole_level(level: &Level, run: &mut Run, most: usize) -> Result<Route, String> {
    let home = Distances::to(level, level.hearth);
    let mut places: Vec<[f64; 2]> = level
        .hearts
        .iter()
        .chain(&level.braziers)
        .chain(&level.via)
        .copied()
        .collect();
    if level.climbs {
        places.sort_by(|a, b| a[1].total_cmp(&b[1]));
    } else {
        places.sort_by(|a, b| home.at(b[0], b[1]).total_cmp(&home.at(a[0], a[1])));
    }
    let mut state = level.begin();
    let mut route = Route::new();
    for goal in places.into_iter().chain([level.hearth]) {
        loop {
            let (plan, _) = reach(level, &state, goal, most)?;
            if follow(level, run, &mut state, &plan, &mut route)? {
                break;
            }
        }
    }
    Ok(route)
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
            let [x, y] = run.hare().map(f64::from);
            if run.shared("out") > 0.5 {
                return Err(format!(
                    "the game burnt the hare out at {x:.2}, {y:.2}, where the simulation did not"
                ));
            }
            if (x - state.x).hypot(y - state.y) > ASTRAY {
                (state.x, state.y) = (x, y);
                (state.vx, state.vy) = (f64::from(run.shared("vx")), f64::from(run.shared("vy")));
                state.grounded = run.shared("grounded") > 0.5;
                state.dash_ready = run.shared("dash_ready") > 0.5;
                state.retravel();
                return Ok(false);
            }
        }
    }
    Ok(true)
}

/// A route as text: one line for each run of the same inputs, as
/// `steps x y jump dash`.
#[must_use]
pub fn write(route: &Route) -> String {
    let mut merged: Route = Vec::new();
    for (steps, pad) in route {
        match merged.last_mut() {
            Some(last) if last.1 == *pad => last.0 += steps,
            _ => merged.push((*steps, *pad)),
        }
    }
    merged
        .iter()
        .map(|(steps, p)| {
            format!(
                "{steps} {} {} {} {}\n",
                p.x,
                p.y,
                u8::from(p.jump),
                u8::from(p.dash)
            )
        })
        .collect()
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
            let mut next = || words.next().expect("five numbers");
            let steps = next().unsigned_abs();
            let small = |n: i32| i8::try_from(n).expect("-1, 0 or 1");
            let (x, y) = (small(next()), small(next()));
            (
                steps,
                Pad {
                    x,
                    y,
                    jump: next() == 1,
                    dash: next() == 1,
                },
            )
        })
        .collect()
}
