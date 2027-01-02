//! What comes up out of the miller's dog, and after the hare, as far as the end of the trough.
use sindri_core::SaveValue::Flag;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

/// The ledges of the shaft, by the middle and the top.
const LEDGES: [[f32; 2]; 8] = [
    [9.5, 8.0],
    [4.5, 11.0],
    [9.5, 14.0],
    [4.5, 17.0],
    [9.5, 20.0],
    [4.5, 23.0],
    [9.5, 26.0],
    [4.5, 29.0],
];
/// Where the trough steps up, and how high it is from there.
const STEPS: [[f32; 2]; 8] = [
    [20.0, 33.0],
    [24.0, 34.0],
    [34.0, 34.0],
    [44.0, 33.0],
    [60.0, 33.0],
    [89.0, 33.0],
    [112.0, 34.0],
    [115.0, 35.0],
];

fn mill(x: f64, y: f64, before: &[&'static str]) -> Run {
    let found = Found {
        flare: true,
        ..Found::default()
    };
    let mut run = Run::open_area("mill", [x, y + 0.43, 0.0, 0.0], found).unwrap();
    run.saved_before(&before.iter().map(|n| (*n, Flag(true))).collect::<Vec<_>>());
    run
}

/// Somebody who keeps going, and looks where.
#[derive(Default)]
struct Hands {
    jump: u32,
    held: Pad,
}

impl Hands {
    fn step(&mut self, run: &mut Run, x: i8, jump: bool) {
        let down = run.shared("grounded") > 0.5;
        if down && jump && self.jump == 0 {
            self.jump = 30;
        }
        // One finger at a time.
        let jump = self.jump > 1;
        if jump != self.held.jump {
            self.held.jump = jump;
        } else if self.held.x != x {
            self.held.x = if self.held.x == 0 { x } else { 0 };
        }
        self.jump = self.jump.saturating_sub(1);
        run.hold(self.held);
        run.advance();
    }

    /// Up the ladder, a ledge at a time, and over the top of it.
    fn climbs(&mut self, run: &mut Run) {
        for [x, top] in LEDGES.into_iter().chain([[13.5, 32.0]]) {
            let mut steps = 0;
            while run.hare()[1] < top + 0.3 || run.shared("grounded") < 0.5 {
                let off = x - run.hare()[0];
                let to = if off.abs() > 0.4 {
                    if off > 0.0 { 1 } else { -1 }
                } else {
                    0
                };
                // Not before it is under the edge of it.
                let near = off.abs() < if top > 31.0 { 6.4 } else { 5.3 };
                self.step(run, to, near);
                steps += 1;
                assert!(steps < 400, "stuck at {:?} under {top}", run.hare());
            }
        }
    }

    /// Along the top as far as `to`, over whatever is in the way.
    fn runs(&mut self, run: &mut Run, to: f32) {
        let mut steps = 0;
        while run.hare()[0] < to {
            let [x, y] = run.hare();
            let up = STEPS
                .iter()
                .any(|[at, top]| (0.0..1.9).contains(&(at - x)) && *top > y);
            let black = run.board("Husk.marked") > 0.5
                && (0.3..2.7).contains(&(run.board("Husk.mark") - x));
            self.step(run, 1, up || black);
            steps += 1;
            assert!(steps < 2400, "stuck at {:?}", run.hare());
        }
    }
}

#[test]
fn it_comes_out_while_the_hare_looks_on_and_whoever_keeps_going_gets_away() {
    let mut run = mill(3.0, 5.0, &[]);
    run.wait(0.6);
    assert!(run.board("Husk.after") < 0.5 && !run.flag("met_husk"));
    let mut hands = Hands::default();
    while run.board("Opening.since") < 0.0 {
        hands.step(&mut run, 1, false);
        assert!(run.hare()[0] < 9.0, "nothing set it off");
    }
    // The hare stands there, whatever is held, and nobody has said a name.
    let stood = run.hare()[0];
    let mut looked = 0;
    while run.board("Opening.since") >= 0.0 {
        hands.step(&mut run, -1, false);
        looked += 1;
    }
    assert!((run.hare()[0] - stood).abs() < 0.6);
    assert!((300..480).contains(&looked), "{looked} steps");
    assert!(run.flag("met_husk") && !run.flag("escaped_dog"));
    hands.climbs(&mut run);
    hands.runs(&mut run, 148.0);
    assert!(run.shared("hurts") < 0.5, "caught {}", run.shared("hurts"));
    run.hold(Pad::default());
    run.wait(1.0);
    assert!(run.flag("escaped_dog") && run.board("Husk.after") < 0.5);
    run.wait(8.0);
    assert!(run.board("Husk.y") < -100.0 && run.board("Husk.near") < 0.01);
    // It was not the dog, and the dog is where it was.
    assert!(!run.flag("dog_loose") && !run.flag("warmed_dog"));
    assert!((run.board("Yard.post_x") - 29.5).abs() < 0.01);
    // What it went through will carry nobody, but there is a beam left for a hare.
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    run.wait(3.0);
    assert!(
        run.hare()[0] < 134.0 && run.hare()[1] > 31.0,
        "{:?}",
        run.hare()
    );
}

#[test]
fn standing_still_costs_warmth_but_never_the_last_of_it() {
    for (x, y) in [(6.5, 5.0), (40.0, 32.0), (66.0, 32.0), (80.0, 32.0)] {
        let mut run = mill(x, y, &["met_husk"]);
        run.wait(0.1);
        let warmth = run.shared("warmth");
        run.wait(0.8);
        assert!(run.shared("hurts") < 0.5, "time to see it first, at {x}");
        run.wait(28.0);
        assert!(run.shared("hurts") >= 2.0, "left alone at {x}");
        let left = run.shared("warmth");
        assert!(left < warmth && left >= 1.0, "{left} of {warmth} at {x}");
        assert!(!run.flag("escaped_dog"));
        assert!(
            (f64::from(run.hare()[0]) - x).abs() < 9.0,
            "{:?}",
            run.hare()
        );
    }
}

#[test]
fn a_flare_makes_it_draw_back() {
    let mut run = mill(30.0, 32.0, &["met_husk"]);
    run.wait(0.6);
    while run.hare()[0] - run.board("Husk.x") > 3.6 {
        run.advance();
    }
    for flare in [false, true] {
        run.hold(Pad {
            x: -1,
            flare,
            ..Pad::default()
        });
        run.wait(0.08);
    }
    run.hold(Pad::default());
    let at = run.board("Husk.x");
    run.wait(0.5);
    let on = run.board("Husk.x") - at;
    assert!(on.abs() < 0.6, "{on}");
    assert!(run.shared("hurts") < 0.5);
}

#[test]
fn it_is_over_for_whoever_got_away_and_does_not_come_on_a_recorded_walk() {
    for flag in ["escaped_dog", "woken", "warmed_dog", "dog_loose", "asleep"] {
        let mut run = if flag == "asleep" {
            let mut run = mill(30.0, 32.0, &[]);
            run.set_board("Small.asleep", 1.0);
            run
        } else {
            mill(30.0, 32.0, &[flag])
        };
        run.wait(3.0);
        assert!(
            run.board("Husk.after") < 0.5 && run.shared("hurts") < 0.5,
            "{flag}"
        );
    }
}

#[test]
fn the_fight_down_below_still_starts_tied() {
    let found = Found {
        flare: true,
        dash: true,
        ..Found::default()
    };
    let mut run = Run::open_area("mill", [25.0, 5.43, 0.0, 0.0], found).unwrap();
    run.saved_before(&[("escaped_dog", Flag(true)), ("woken", Flag(true))]);
    run.wait(2.0);
    assert!(run.shared("fought") > 0.5 && run.board("Husk.after") < 0.5);
    assert!(run.board("Yard.broken") < 0.5 && !run.flag("dog_loose"));
    assert!((run.board("Yard.part") - 1.0).abs() < 0.01);
    assert!((run.board("Yard.post_x") - 29.5).abs() < 0.01);
}

#[test]
fn nobody_comes_up_the_chimney_before_it_has_gone_down_there() {
    for gone in [false, true] {
        let found = Found {
            flare: true,
            dash: true,
            claws: true,
            ..Found::default()
        };
        let mut run = Run::open_area("mill", [149.0, 4.43, 0.0, 0.0], found).unwrap();
        run.saved_before(&[("escaped_dog", Flag(gone))]);
        run.wait(0.4);
        let mut highest: f32 = 0.0;
        for step in 0..40 {
            run.hold(Pad {
                y: 1,
                jump: step < 24,
                dash: step > 12 && step < 20,
                ..Pad::default()
            });
            run.advance();
            highest = highest.max(run.hare()[1]);
        }
        assert_eq!(highest > 9.0, gone, "{highest}");
        assert!(gone || highest > 6.5, "it did get up to it: {highest}");
    }
}
