//! The fourth great hearth, whichever it is: who comes to it, what they do, and
//! what is there when they have done it.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

fn found() -> Found {
    Found {
        flare: true,
        dash: true,
        ..Found::default()
    }
}

/// A little to the left of the hearth of a place, with so many of the others lit.
fn by_the_hearth(area: &str, others: usize, before: &[&str]) -> Run {
    let level = tinderfoot::area(area);
    let [x, y] = level.hearth.expect("a hearth");
    let mut run =
        Run::open_area(area, [x - 1.6, y.floor() + 0.43, 0.0, 0.0], found()).expect("a run");
    let saved: Vec<String> = [2, 3, 4, 5, 6, 16]
        .into_iter()
        .filter(|n| *n != level.number)
        .take(others)
        .map(|n| format!("hearth_{n}"))
        .chain(before.iter().map(|s| (*s).to_owned()))
        // And nobody of theirs comes before the one in the dog has.
        .chain(["met_husk".to_owned()])
        .collect();
    // Nobody has lit three without finding a few hearts on the way.
    let saved: Vec<(&str, SaveValue)> = saved
        .iter()
        .map(|name| (name.as_str(), SaveValue::Flag(true)))
        .chain([("hearts", SaveValue::Number(3.0))])
        .collect();
    run.saved_before(&saved);
    run.wait(0.3);
    run
}

fn lit(run: &Run, area: &str) -> bool {
    run.flag(&format!("hearth_{}", tinderfoot::area(area).number))
}

fn night(run: &Run, name: &str) -> f32 {
    run.board(&format!("Vigil.{name}"))
}

fn place(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).expect(name))
}

fn steps_up_to_it(run: &mut Run) {
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(0.25);
    run.hold(Pad::default());
}

/// How much of somebody is there to be seen.
fn seen(run: &Run, name: &str) -> f32 {
    shown(run, name, 3)
}

fn shown(run: &Run, name: &str, param: usize) -> f32 {
    let id = run.find(name).expect(name);
    let sprite = &run.world.get(id).unwrap().components["sindri.sprite"];
    #[allow(clippy::cast_possible_truncation)]
    let much = sprite["shader_params"][param].as_f64().unwrap() as f32;
    much
}

fn towards(from: f32, to: f32) -> i8 {
    if to > from { 1 } else { -1 }
}

/// Somebody who watches: over what comes along the ground, out from under what
/// comes from above, and a flare for whatever has nothing left. How long they
/// take to see what is in front of them, in steps.
fn plays(run: &mut Run, seconds: usize, slow: usize) -> bool {
    let mut was = std::collections::VecDeque::new();
    let mut jump = 0;
    let mut flared = 0;
    let mut bright = [0; 5];
    for step in 0..seconds * 60 {
        if night(run, "part") > 3.5 {
            return true;
        }
        let names = (0..5)
            .map(|i| format!("forgotten-{i}"))
            .chain((0..2).map(|i| format!("forgotten-arm-{i}")));
        let there = names.map(|n| (place(run, &n), shown(run, &n, 1) > 0.95));
        was.push_back(there.collect::<Vec<_>>());
        if was.len() < slow + 2 {
            run.advance();
            continue;
        }
        if was.len() > slow + 2 {
            was.pop_front();
        }
        let [x, _] = run.hare();
        let floor = night(run, "floor_y");
        let (fire, left, right) = (night(run, "x"), night(run, "left"), night(run, "right"));
        let mut pad = Pad::default();
        let mut wanted: Option<f32> = None;
        let mut flare = false;
        for i in 0..5 {
            let (([bx, by], means), ([ax, ay], _)) = (was[1][i], was[0][i]);
            bright[i] = if means && by > 0.0 { bright[i] + 1 } else { 0 };
            if by < 0.0 {
                continue;
            }
            let speed = (bx - ax) * 60.0;
            let off = bx - x;
            // Its edge has gone bright, and it has drawn back: half a second.
            if by < floor + 1.5 && bright[i] + slow == 17 {
                jump = 20;
            } else if bright[i] > 0 && by < floor + 1.5 {
                wanted.get_or_insert(x);
            } else if by > floor + 4.0 && ay > floor + 4.0 {
                // Over the hare: be somewhere else, before it comes.
                // Whichever way there is more room.
                if off.abs() < 2.6 {
                    wanted = Some(bx + f32::from(towards(bx, f32::midpoint(left, right))) * 3.2);
                }
            } else if (by - floor).abs() < 0.3 && speed.abs() < 0.1 && off.abs() < 5.0 {
                wanted.get_or_insert(bx - f32::from(towards(x, bx)) * 1.2);
                flare |= off.abs() < 2.4;
                if flare {
                    pad.x = towards(x, bx);
                }
            }
        }
        for ([ax, ay], _) in was[1][5..].iter().copied() {
            if ay > floor + 1.0 && (ax - x).abs() < 1.7 {
                wanted = Some(x + f32::from(towards(ax, x)) * 3.0);
            }
        }
        if night(run, "tall") > 2.5 && night(run, "tall") < 3.5 {
            let side = if x > fire { 1.35 } else { -1.35 };
            wanted = Some(fire + side * 1.5);
            if (x - fire - side).abs() < 1.8 {
                flare = true;
                pad.x = towards(x, fire + side);
            }
        }
        // With their back to nothing.
        let wanted = wanted.unwrap_or(f32::midpoint(left, right));
        let wanted = wanted.clamp(left + 1.0, right - 1.0);
        if pad.x == 0 && (wanted - x).abs() > 0.5 {
            pad.x = towards(x, wanted);
        }
        if flare && step > flared + 26 {
            flared = step;
            pad.flare = true;
        }
        if jump > 0 {
            jump -= 1;
            pad.jump = true;
        }
        run.hold(pad);
        run.advance();
        if run.shared("falls") > 0.5 || run.shared("out") > 0.5 {
            return false;
        }
    }
    false
}

#[test]
fn the_first_three_are_only_fires() {
    for others in 0..3 {
        let mut run = by_the_hearth("crossing", others, &[]);
        steps_up_to_it(&mut run);
        run.wait(1.0);
        assert!(lit(&run, "crossing") && night(&run, "on") < 0.5);
    }
}

#[test]
fn at_the_fourth_they_come_and_turn_round_and_blow_it_out() {
    let mut run = by_the_hearth("crossing", 3, &[]);
    steps_up_to_it(&mut run);
    let from = run.hare();
    assert!(night(&run, "on") > 0.5 && !lit(&run, "crossing"));
    // They have come, and nobody has a face.
    run.wait(5.5);
    assert!(seen(&run, "comer-0") > 0.9 && seen(&run, "comer-7") > 0.9);
    assert!(seen(&run, "comer-0-0") < 0.1 && seen(&run, "comer-7-0") < 0.1);
    // Nor is there any going anywhere.
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(1.6);
    run.hold(Pad::default());
    assert!((run.hare()[0] - from[0]).abs() < 0.2);
    // The child has, first; and then all of them.
    assert!(seen(&run, "comer-0-0") > 0.5 && seen(&run, "comer-7-0") < 0.1);
    run.wait(2.7);
    assert!(seen(&run, "comer-7-0") > 0.9 && seen(&run, "comer-7") < 0.1);
    // Hush.
    run.wait(3.2);
    assert!(seen(&run, "comer-1-1") > 0.9);
    // It is out, and there is something behind them.
    run.wait(3.0);
    assert!(night(&run, "dark") > 0.99 && run.flag("gathered"));
    assert!(place(&run, "forgotten-0")[1] > 0.0);
    run.wait(1.6);
    assert!(night(&run, "part") > 1.5 && !lit(&run, "crossing"));
    assert!(run.shared("hurts") < 0.5);
}

#[test]
fn it_can_be_lit_again_under_the_sky() {
    lit_again(&["crossing", "mill"]);
}

#[test]
fn it_can_be_lit_again_where_there_is_little_room() {
    lit_again(&["hollow", "drip"]);
}

#[test]
fn it_can_be_lit_again_under_a_roof() {
    lit_again(&["works", "lakebed"]);
}

fn lit_again(areas: &[&str]) {
    for area in areas {
        let mut run = by_the_hearth(area, 3, &["gathered"]);
        steps_up_to_it(&mut run);
        run.wait(2.4);
        let clock = run.shared("clock");
        let won = plays(&mut run, 150, 8);
        println!(
            "{area}: {won}, {:.0} s, hurt {}, known {}, turned {}",
            run.shared("clock") - clock,
            run.shared("hurts"),
            night(&run, "known"),
            night(&run, "turned")
        );
        assert!(won, "{area}: still dark");
        run.hold(Pad::default());
        // It is some time breaking open, and it is dark until it has.
        while run.board("Blow.hold") > 0.0 {
            assert!(!lit(&run, area));
            run.advance();
        }
        run.wait(4.5);
        assert!(lit(&run, area) && run.flag("shushed"));
        // One of them is still there when the rest have gone.
        run.wait(2.6);
        assert!(seen(&run, "comer-0-1") > 0.2 && seen(&run, "comer-1-0") < 0.1);
        run.wait(3.0);
        assert!(night(&run, "on") < 0.5 && night(&run, "dark") < 0.1);
        assert!(run.shared("rapt") < 0.5);
    }
}

#[test]
fn whoever_does_nothing_goes_out_and_can_try_again() {
    let mut run = by_the_hearth("crossing", 3, &["gathered"]);
    steps_up_to_it(&mut run);
    for _ in 0..90 * 60 {
        run.advance();
        if run.shared("falls") > 0.5 {
            break;
        }
    }
    assert!(run.shared("falls") > 0.5, "never out of warmth");
    // It lies by the coals, and is up again in no time.
    run.wait(12.0);
    assert!(night(&run, "on") < 0.5 && !lit(&run, "crossing"));
    let x = night(&run, "x");
    assert!((place(&run, "cold-hare")[0] - x).abs() < 3.0 || (run.hare()[0] - x).abs() < 3.0);
}

#[test]
fn it_can_be_walked_away_from_and_is_there_another_night() {
    let mut run = by_the_hearth("crossing", 3, &["gathered"]);
    steps_up_to_it(&mut run);
    run.wait(2.4);
    for step in 0..60 * 5 {
        run.hold(Pad {
            x: 1,
            jump: step % 40 < 20,
            ..Pad::default()
        });
        run.advance();
        if night(&run, "on") < 0.5 {
            break;
        }
    }
    assert!(night(&run, "on") < 0.5, "{:?}", run.hare());
    assert!(!lit(&run, "crossing"));
}
