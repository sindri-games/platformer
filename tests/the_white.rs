//! What comes when the last fire is lit: a hand, and everybody who is in it.
use sindri_core::SaveValue;
use tinderfoot::{
    Run,
    sim::{Found, Pad},
};

const STILL: Pad = Pad {
    x: 0,
    y: 0,
    jump: false,
    dash: false,
    flare: false,
    lantern: false,
    hook: false,
};
const FLOOR: f32 = 8.0;
const FIRE: f32 = 127.0;

fn palm(run: &Run, name: &str) -> f32 {
    run.board(&format!("Palm.{name}"))
}

/// A small number of things, whole.
fn count(run: &Run, name: &str) -> usize {
    palm(run, name).to_string().parse().unwrap()
}

fn person(run: &Run, i: usize) -> [f32; 2] {
    run.position(run.find(&format!("palm-{i}")).unwrap())
}

fn by_the_fire(won: bool) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        spark: true,
        hook: true,
        coat: true,
        great: true,
        ..Found::default()
    };
    let mut run = Run::open_area("under", [125.4, 8.43, 0.0, 0.0], found).unwrap();
    let mut before = vec![("hearts", SaveValue::Number(24.0))];
    for flag in [
        "whole_road",
        "whole_kitchen",
        "whole_school",
        "whole_well",
        "places_whole",
    ] {
        before.push((flag, SaveValue::Flag(true)));
    }
    if won {
        before.push(("known_white", SaveValue::Flag(true)));
    }
    run.saved_before(&before);
    run.hold(STILL);
    run.wait(0.5);
    run
}

fn lit(run: &mut Run) {
    run.hold(Pad {
        x: 1,
        flare: true,
        ..STILL
    });
    run.wait(0.05);
    run.hold(STILL);
}

/// Out of the way of whatever it does, and at the finger that has something when it rests.
#[derive(Default)]
struct Plays {
    clock: u32,
    /// What the hand was at, and since when.
    was: f32,
    since: u32,
    way: i8,
    jumping: u32,
}

fn towards(x: f32, to: f32, near: f32) -> i8 {
    if (to - x).abs() < near {
        0
    } else if to > x {
        1
    } else {
        -1
    }
}

impl Plays {
    fn pad(&mut self, run: &Run) -> Pad {
        let [x, _] = run.hare();
        let at = palm(run, "at");
        self.clock += 1;
        self.since += 1;
        let hand = person(run, 1)[0];
        if (at - self.was).abs() > 0.1 {
            self.was = at;
            self.since = 0;
            self.way = if x < FIRE { 1 } else { -1 };
        }
        let mut pad = STILL;
        if self.jumping > 0 {
            self.jumping -= 1;
            pad.jump = true;
        }
        match count(run, "at") {
            // From under it, and out of what shuts: to the other side of the hall.
            1 | 4 => pad.x = self.way,
            2 => {
                let ends: Vec<f32> = [12, 14, 16, 18]
                    .iter()
                    .map(|i| person(run, *i)[0])
                    .collect();
                let near = ends.iter().map(|e| (e - x).abs()).fold(f32::MAX, f32::min);
                if self.jumping == 0 && self.since > 50 && near < 6.0 {
                    self.jumping = 40;
                }
                // Over it, and against the way it goes.
                if self.since > 50 {
                    pad.x = towards(x, hand, 0.5);
                }
            }
            3 => {
                let mut ends: Vec<f32> = [12, 14, 16, 18, 20]
                    .iter()
                    .filter(|i| person(run, **i)[1] > FLOOR + 0.5)
                    .map(|i| person(run, *i)[0])
                    .collect();
                ends.sort_by(f32::total_cmp);
                let between = ends
                    .windows(2)
                    .filter(|w| w[1] - w[0] > 2.0)
                    .map(|w| f32::midpoint(w[0], w[1]))
                    .min_by(|a, b| (a - x).abs().total_cmp(&(b - x).abs()));
                if self.since > 30
                    && let Some(to) = between
                {
                    pad.x = towards(x, to, 0.25);
                }
            }
            5 if self.since > 20 => {
                let end = person(run, 12 + 2 * count(run, "known"))[0];
                let foot = person(run, 11 + 2 * count(run, "known"))[0];
                let to = end + (end - foot).signum() * 1.6;
                pad.x = towards(x, to, 0.4);
                if pad.x == 0 || (x - end).abs() < 1.9 {
                    pad.x = towards(x, end, 0.0);
                    pad.flare = self.clock % 24 < 3;
                }
            }
            _ => {}
        }
        pad
    }
}

#[test]
fn it_takes_everything_and_every_finger_that_is_warm_gives_it_back() {
    let mut run = by_the_fire(false);
    lit(&mut run);
    run.wait(1.0);
    assert!(run.flag("company_lit"));
    let mut plays = Plays::default();
    let mut known = 0.0;
    let mut steps = 0;
    let mut lost = Vec::new();
    while palm(&run, "known") < 4.0 {
        let pad = plays.pad(&run);
        run.hold(pad);
        run.advance();
        steps += 1;
        assert!(steps < 200 * 60, "{known} by now");
        assert!(
            run.shared("out") < 0.5,
            "it went out, after {known} of them"
        );
        if palm(&run, "has_fire") > 0.5 && !lost.contains(&"fire") {
            lost.push("fire");
        }
        if run.shared("can_dash") < 0.5 && !lost.contains(&"dash") {
            assert_eq!(palm(&run, "known").to_string(), "2");
            lost.push("dash");
        }
        if run.shared("can_spark") < 0.5 && !lost.contains(&"spark") {
            assert_eq!(palm(&run, "known").to_string(), "3");
            lost.push("spark");
        }
        if palm(&run, "known") > known {
            known = palm(&run, "known");
            eprintln!(
                "{known} after {} s, warmth {}",
                steps / 60,
                run.shared("warmth")
            );
            assert!(run.shared("can_dash") > 0.5 && run.shared("can_spark") > 0.5);
        }
    }
    assert_eq!(lost, ["fire", "dash", "spark"]);
    assert!(!run.flag("known_white"));
    // And then the hare, whatever it does.
    run.hold(Pad { x: 1, ..STILL });
    run.wait(5.0);
    assert!(run.shared("out") > 0.5 && run.board("Ashes.flame") > 0.5);
    let mut steps = 0;
    while !run.flag("known_white") {
        let [x, y] = run.hare();
        let next = (0..21)
            .map(|i| person(&run, i))
            .filter(|p| p[1] > FLOOR + 0.05)
            .min_by(|a, b| {
                let far = |p: &[f32; 2]| (p[0] - x).hypot(p[1] + 1.0 - y);
                far(a).total_cmp(&far(b))
            });
        let mut pad = STILL;
        if let Some([to_x, to_y]) = next {
            pad.x = towards(x, to_x, 0.3);
            pad.y = towards(y, to_y + 1.0, 0.3);
        }
        run.hold(pad);
        run.advance();
        steps += 1;
        assert!(steps < 90 * 60, "{} found, at {x} {y}", palm(&run, "found"));
    }
    eprintln!("all of them known after {} s", steps / 60);
    // It lies by the fire, and gets up when that comes to it.
    run.hold(STILL);
    run.wait(2.5);
    let mut steps = 0;
    while run.shared("out") > 0.5 {
        let [x, y] = run.hare();
        run.hold(Pad {
            x: towards(x, FIRE - 2.6, 0.2),
            y: towards(y, FLOOR + 0.8, 0.2),
            ..STILL
        });
        run.advance();
        steps += 1;
        assert!(steps < 20 * 60, "at {x} {y}");
    }
    run.hold(STILL);
    run.wait(1.5);
    assert!(run.board("Ashes.flame") < 0.5);
    assert!((run.hare()[1] - 8.43).abs() < 0.3, "{:?}", run.hare());
    assert!(run.shared("can_dash") > 0.5 && run.shared("can_spark") > 0.5);
    assert!(palm(&run, "over") > 0.5 && palm(&run, "on") < 0.5);
}

/// Whoever does nothing is put out, and the fire with it: and both can be lit again.
#[test]
fn whoever_stands_there_goes_out_and_can_light_it_again() {
    let mut run = by_the_fire(false);
    lit(&mut run);
    let mut steps = 0;
    while run.shared("out") < 0.5 {
        run.advance();
        steps += 1;
        assert!(steps < 240 * 60);
    }
    run.wait(1.0);
    assert!(palm(&run, "on") < 0.5 && palm(&run, "has_fire") < 0.5);
    assert!(run.shared("can_dash") > 0.5 && run.shared("can_spark") > 0.5);
    assert!(!run.flag("known_white"));
}

#[test]
fn afterwards_the_fire_burns_and_nothing_comes() {
    let mut run = by_the_fire(true);
    lit(&mut run);
    run.wait(8.0);
    assert!(palm(&run, "on") < 0.5 && palm(&run, "over") > 0.5);
    // They are all there, on their feet.
    for i in 0..21 {
        assert!((person(&run, i)[1] - FLOOR).abs() < 0.1);
    }
    assert!(run.shared("hurts") < 0.5);
}
