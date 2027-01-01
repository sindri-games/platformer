//! The wood that is still in summer: loose earth is swum in as the solver
//! swims in it, leaves open for a light and not for long, and a bell tells it
//! what time of year it is.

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
const DIGS: Found = Found {
    flare: true,
    claws: true,
    hook: true,
    dash: true,
    spark: true,
    burrow: true,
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

struct Both {
    level: Level,
    run: Run,
    state: State,
}

impl Both {
    fn with(x: f64, floor: f64, found: Found) -> Self {
        let level = area("buried");
        let at = [x, floor + 0.43, 0.0, 0.0];
        let state = level.begin(at, found);
        let mut run = Run::open_area("buried", at, found).unwrap();
        run.set_board("Small.asleep", 1.0);
        let mut both = Self { level, run, state };
        both.go(20, &|_, _| REST);
        both
    }

    /// The same thing done to both, which have to be in the same place after it.
    fn go(&mut self, steps: u32, plan: &dyn Fn(u32, &State) -> Pad) {
        for i in 0..steps {
            let pad = plan(i, &self.state);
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
            assert_eq!(self.run.shared("under") > 0.5, self.state.under, "step {i}");
        }
    }
}

fn down(i: u32) -> Pad {
    Pad {
        y: -1,
        dash: i < 4,
        ..REST
    }
}

#[test]
fn a_dash_goes_into_loose_earth_and_comes_out_at_the_other_end() {
    let mut both = Both::with(35.2, 16.0, DIGS);
    both.go(12, &|i, _| down(i));
    assert!(both.state.under);
    // It turns in there, any way it is steered, and hangs in it left alone.
    both.go(16, &|i, _| Pad {
        x: if i % 8 < 4 { 1 } else { -1 },
        y: -1,
        ..REST
    });
    assert!(both.state.under, "out at {:.1}", both.state.y);
    both.go(80, &|_, _| Pad { y: -1, ..REST });
    assert!(!both.state.under && both.state.grounded && both.state.y < 4.0);
    // And up through all seven tiles of it again, into the air over the top.
    both.go(140, &|i, s| Pad {
        x: if (s.x - 35.0).abs() < 0.2 {
            0
        } else if s.x < 35.0 {
            1
        } else {
            -1
        },
        y: 1,
        jump: i % 60 > 20 && i % 60 < 50,
        dash: i % 60 == 38,
        ..REST
    });
    assert!(both.state.y > 15.0, "no further than {:.1}", both.state.y);
}

#[test]
fn without_the_spade_it_is_ground() {
    let mut both = Both::with(
        35.2,
        16.0,
        Found {
            burrow: false,
            ..DIGS
        },
    );
    both.go(40, &|i, _| Pad {
        x: 0,
        y: -1,
        jump: i < 6,
        dash: i == 12,
        ..REST
    });
    both.go(40, &|_, _| REST);
    assert!(both.state.grounded && both.state.y > 16.0 && !both.state.under);
}

/// Off the edge of the dell, with a flare for the first leaf on the way to it.
fn onto_the_leaf(i: u32, s: &State) -> Pad {
    let flare = s.x > 97.0 && s.x < 97.6 && !s.grounded;
    Pad {
        x: i8::from(s.x < 98.6),
        jump: i > 2 && i < 26,
        flare,
        ..REST
    }
}

#[test]
fn a_leaf_opens_for_a_light_and_not_for_long() {
    let mut both = Both::with(90.2, 19.0, DIGS);
    both.go(90, &onto_the_leaf);
    assert!(
        both.state.grounded && (both.state.y - 17.43).abs() < 0.1,
        "at {:.2}, {:.2}",
        both.state.x,
        both.state.y
    );
    // Then it finds out that it was only a hare.
    both.go(200, &|_, _| REST);
    assert!(both.state.grounded);
    for _ in 0..120 {
        both.level.step(&mut both.state, REST);
        both.run.hold(REST);
        both.run.advance();
        if !both.state.grounded {
            break;
        }
    }
    both.run.wait(0.1);
    assert!(!both.state.grounded && both.run.shared("grounded") < 0.5);
}

#[test]
fn a_light_on_it_again_keeps_it_open() {
    let mut both = Both::with(90.2, 19.0, DIGS);
    both.go(90, &onto_the_leaf);
    for _ in 0..3 {
        both.go(220, &|i, _| Pad {
            flare: i == 200,
            ..REST
        });
        assert!(both.state.grounded);
    }
}

#[test]
fn the_bell_tells_it_what_time_of_year_it_is_and_it_stays_told() {
    let found = Found { ..DIGS };
    let mut run = Run::open_area("buried", [115.4, 40.43, 0.0, 0.0], found).unwrap();
    run.set_board("Small.asleep", 1.0);
    run.wait(1.0);
    assert!(run.board("Wood.turned") < 0.01 && !run.flag("wood_rung"));
    run.hold(Pad {
        jump: true,
        x: 1,
        ..REST
    });
    run.wait(0.25);
    run.hold(Pad { jump: true, ..REST });
    run.wait(0.5);
    run.hold(REST);
    assert!(run.flag("wood_rung"));
    run.wait(8.0);
    assert!(run.board("Wood.turned") > 0.99);
    // A leaf that has turned lies open, with nobody by.
    let leaf = run.find("leaf-5").expect("a leaf");
    assert!(run.position(leaf)[1] > 0.0);
}

/// Where the first of them stands is where the hare is after this.
fn beside(kind: &str, off: f32) -> (Run, String) {
    let probe = Run::open_area("buried", [30.0, 16.43, 0.0, 0.0], DIGS).unwrap();
    let name = (0..40)
        .map(|i| format!("{kind}-{i}"))
        .find(|n| probe.find(n).is_some())
        .expect(kind);
    let [x, _] = probe.position(probe.find(&name).unwrap());
    let floor = if kind == "snapper" { 16.0 } else { 19.0 };
    let mut run =
        Run::open_area("buried", [f64::from(x + off), floor + 0.43, 0.0, 0.0], DIGS).unwrap();
    run.hold(REST);
    run.wait(0.05);
    (run, name)
}

#[test]
fn a_flower_draws_back_before_it_goes_for_the_light_and_wants_only_that() {
    let (mut run, name) = beside("snapper", -2.6);
    let head = |run: &Run| run.position(run.find(&name).unwrap());
    let before = head(&run);
    run.wait(0.9);
    // It has gone back from the hare, and there is time to have gone.
    assert!(head(&run)[0] > before[0] - 0.4 && run.shared("hurts") < 0.5);
    run.wait(0.6);
    assert!(run.shared("hurts") > 0.5 || head(&run)[0] < before[0] - 1.5);

    let (mut run, _) = beside("snapper", -1.5);
    run.hold(Pad {
        x: 1,
        y: 1,
        flare: true,
        ..REST
    });
    run.wait(0.05);
    run.hold(REST);
    run.wait(3.0);
    // Warm, it stays where it is and has no more to ask.
    assert!(run.shared("hurts") < 0.5);
    assert!((head(&run)[0] - before[0]).abs() < 0.6);
}

#[test]
fn a_hedgehog_that_is_woken_goes_the_way_the_noise_was() {
    let (mut run, name) = beside("curl", -4.0);
    run.wait(1.0);
    let at = |run: &Run| run.position(run.find(&name).unwrap())[0];
    let home = at(&run);
    // Quietly, it goes on sleeping.
    assert!((at(&run) - home).abs() < 0.05);
    run.hold(Pad {
        x: -1,
        dash: true,
        ..REST
    });
    run.wait(0.05);
    run.hold(REST);
    run.wait(1.3);
    assert!(at(&run) < home - 1.0, "{} from {home}", at(&run));
}
