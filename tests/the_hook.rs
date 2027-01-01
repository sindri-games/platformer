//! The lamplighter's hook: it catches what is near, swings as a hare would
//! like to, and lets go well; and the solver swings as the game does.

use tinderfoot::sim::{Found, Level, Pad, State};
use tinderfoot::{Run, area};

const REST: Pad = Pad {
    x: 0,
    y: 0,
    jump: false,
    dash: false,
    flare: false,
    lantern: false,
    hook: false,
};
const HOOKED: Found = Found {
    flare: true,
    claws: true,
    hook: true,
    burrow: false,
    dash: false,
    spark: false,
    coat: false,
    blue: false,
    throw: false,
    great: false,
    wicks: false,
    fires: false,
    lit: false,
    friends: false,
    woken: false,
};

/// What is held at every step: which way, and whether jump and the hook are.
type Plan<'a> = &'a dyn Fn(&State) -> (i8, bool, bool);

/// Off the ledge, a hop, and the hook held out from the top of it.
fn off_the_ledge(s: &State) -> (i8, bool, bool) {
    let hop = !s.hooked && s.x > 15.0 && (s.grounded || s.vy > 5.0);
    (1, hop, s.hooked || !s.grounded && s.vy < 2.0)
}

struct Both {
    level: Level,
    run: Run,
    state: State,
}

impl Both {
    fn at(x: f64, y: f64) -> Self {
        Self::with(x, y, HOOKED)
    }

    fn with(x: f64, y: f64, found: Found) -> Self {
        let level = area("gorge");
        let state = level.begin([x, y, 0.0, 0.0], found);
        let run = Run::open_area("gorge", [x, y, 0.0, 0.0], found).unwrap();
        let mut both = Self { level, run, state };
        both.go(20, &|_| (0, false, false));
        both
    }

    /// The same thing done to both, which have to be in the same place after it.
    fn go(&mut self, steps: u32, plan: Plan) {
        for i in 0..steps {
            let (x, jump, hook) = plan(&self.state);
            let pad = Pad {
                x,
                jump,
                hook,
                ..REST
            };
            self.level.step(&mut self.state, pad);
            self.run.hold(pad);
            self.run.advance();
            let [x, y] = self.run.hare().map(f64::from);
            assert!(
                (x - self.state.x).hypot(y - self.state.y) < 0.02,
                "step {i}: {x:.3} {y:.3}, and the solver has {:.3} {:.3}",
                self.state.x,
                self.state.y
            );
        }
    }
}

/// Off the ledge and over the water: let go of each lamp once it is so far
/// past it and going on, press again so many after that, and get where?
fn over_the_water(level: &Level, past: f64, again: u32) -> (usize, State) {
    let mut s = level.begin([10.0, 58.43, 0.0, 0.0], HOOKED);
    let (mut since, mut lamps) = (0, 0);
    for _ in 0..400 {
        let was = s.hooked;
        let (x, jump, hook) = if s.hooked {
            (1, false, !(s.swing > 0.0 && s.x - s.hook()[0] > past))
        } else if lamps == 0 {
            off_the_ledge(&s)
        } else {
            (1, false, lamps < 3 && since > again)
        };
        let pad = Pad {
            x,
            jump,
            hook,
            ..REST
        };
        level.step(&mut s, pad);
        if s.hooked && !was {
            lamps += 1;
        }
        if s.hooked {
            since = 0;
        } else {
            since += 1;
        }
        if s.out || (s.grounded && s.x > 43.0) {
            break;
        }
    }
    (lamps, s)
}

#[test]
fn a_swing_goes_as_it_was_planned_to() {
    let mut both = Both::at(10.0, 58.43);
    both.go(200, &off_the_ledge);
    assert!(both.state.hooked, "still in the air at {}", both.state.x);
    // To and fro on it for a while, and off at the far side.
    both.go(90, &|s| (if s.swing > 0.0 { 1 } else { -1 }, false, true));
    assert!(both.state.hooked);
    both.go(60, &|s| {
        let go_on = s.hooked && !(s.swing > 0.0 && s.x > s.hook()[0] + 1.5);
        (1, false, go_on)
    });
    assert!(!both.state.hooked && both.state.x > 24.0);
}

#[test]
fn three_lamps_forgive_nearly_any_way_of_letting_go() {
    let level = area("gorge");
    for again in [2, 8, 16, 26] {
        for tenth in 6..24 {
            let past = f64::from(tenth) * 0.1;
            let (lamps, s) = over_the_water(&level, past, again);
            assert!(
                s.grounded && s.x > 43.0,
                "let go {past:.1} past it and pressed {again} after: {lamps} lamps, {:.1}",
                s.x
            );
        }
    }
}

#[test]
fn without_the_hook_there_is_nothing_to_hold_on_by() {
    let level = area("gorge");
    let mut s = level.begin(
        [20.0, 62.5, 0.0, 0.0],
        Found {
            hook: false,
            ..HOOKED
        },
    );
    for _ in 0..30 {
        level.step(&mut s, REST);
        level.step(&mut s, Pad { hook: true, ..REST });
        assert!(!s.hooked);
    }
}

#[test]
fn a_lamp_is_lit_by_whoever_swings_from_it() {
    let mut both = Both::at(10.0, 58.43);
    both.go(200, &off_the_ledge);
    assert!((0..12).any(|i| both.run.flag(&format!("swing_18_{i}"))));
}

#[test]
fn jump_beside_a_lamp_is_a_jump() {
    let level = area("gorge");
    let near = |s: &State| level.worth_a_hook(s);
    let found = Found {
        spark: true,
        ..HOOKED
    };
    let mut both = Both::with(10.0, 58.43, found);
    let mut twice = false;
    for _ in 0..90 {
        let beside = near(&both.state) && both.state.vy < 0.0;
        let was = both.state.vy;
        both.go(1, &|s| {
            let hop = s.x > 15.0 && (s.grounded || s.vy > 5.0);
            (1, hop || beside, false)
        });
        assert!(!both.state.hooked);
        twice |= beside && both.state.vy > was + 5.0;
    }
    assert!(twice, "it never jumped again");
}

#[test]
fn a_jump_lets_go_and_the_hook_has_to_be_pressed_again() {
    let mut both = Both::at(10.0, 58.43);
    both.go(200, &off_the_ledge);
    assert!(both.state.hooked, "at {}", both.state.x);
    both.go(1, &|_| (1, true, true));
    assert!(!both.state.hooked);
    // Still held out, it does not take hold of anything by itself.
    for _ in 0..40 {
        both.go(1, &|_| (0, false, true));
        assert!(!both.state.hooked);
    }
}

#[test]
fn held_out_from_the_ground_it_catches_on_the_way_up() {
    let level = area("gorge");
    let mut s = level.begin([10.0, 58.43, 0.0, 0.0], HOOKED);
    for _ in 0..200 {
        let jump = s.x > 15.0;
        let pad = Pad {
            x: 1,
            jump,
            hook: true,
            ..REST
        };
        level.step(&mut s, pad);
        if s.hooked {
            return;
        }
    }
    panic!("it got to {:.1} {:.1} and caught nothing", s.x, s.y);
}
