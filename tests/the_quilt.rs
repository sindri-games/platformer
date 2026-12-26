//! The quilt under Hearthwick, met by somebody who watches it: what it does is
//! told by how it hangs, and can be got out from under by moving and jumping.

use platformer::Run;
use platformer::sim::{Found, Pad};
use sindri_core::SaveValue;

/// The dormitory, from the door the stove opens to the ice at the way in.
const ROOM: [f32; 2] = [66.0, 120.0];
const FLOOR: f32 = 26.0;

fn found() -> Found {
    Found {
        flare: true,
        dash: true,
        ..Found::default()
    }
}

fn in_the_dormitory(x: f64) -> Run {
    Run::open_area("undercroft", [x, 26.43, 0.0, 0.0], found()).unwrap()
}

fn place(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).expect(name))
}

fn towards(from: f32, to: f32) -> i8 {
    if to > from { 1 } else { -1 }
}

/// Keeps a little way off, runs out from under it when it is overhead, jumps
/// it when it comes rolling, stands between what it shakes out, and flares
/// when it is near and not coming down.
fn play_the_room(run: &mut Run, seconds: u32, pause: u32) -> bool {
    let mut was = place(run, "quilt");
    let (mut jump_for, mut flared, mut from_under) = (0, 0, 0);
    for step in 0..seconds * 60 {
        if run.flag("warmed_quilt") {
            return true;
        }
        let [x, y] = run.hare();
        let [quilt_x, quilt_y] = place(run, "quilt");
        let speed = [(quilt_x - was[0]) * 60.0, (quilt_y - was[1]) * 60.0];
        was = [quilt_x, quilt_y];
        let off = quilt_x - x;
        let up = quilt_y - FLOOR;
        let mut pad = Pad::default();
        // Overhead it hangs flat: go one way and keep going.
        let over = up > 2.9 || speed[1] < -15.0 || up < -0.1;
        if over {
            if from_under == 0 {
                let middle = f32::midpoint(ROOM[0], ROOM[1]);
                from_under = towards(x, middle);
            }
            pad.x = from_under;
        } else {
            from_under = 0;
            let rolling = speed[0].abs() > 5.5 && up.abs() < 0.05;
            if rolling && speed[0] * off < 0.0 && off.abs() < 6.0 {
                if off.abs() < 3.6 && jump_for == 0 && run.shared("grounded") > 0.5 {
                    jump_for = 24;
                }
                pad.x = towards(x, quilt_x);
            } else if off.abs() > 3.2 {
                pad.x = towards(x, quilt_x);
            } else if off.abs() < 2.5 {
                pad.x = -towards(x, quilt_x);
            }
        }
        // What it shakes out comes straight down.
        for i in 0..8 {
            let Some(id) = run.find(&format!("needle-{i}")) else {
                continue;
            };
            let [needle_x, needle_y] = run.position(id);
            if needle_y > FLOOR && (needle_x - x).abs() < 0.9 {
                pad.x = -towards(x, needle_x);
            }
        }
        if x < ROOM[0] + 0.8 && pad.x < 0 || x > ROOM[1] - 0.8 && pad.x > 0 {
            pad.x = 0;
        }
        if jump_for > 0 {
            jump_for -= 1;
            pad.jump = true;
        }
        if !over && off.abs() < 4.4 && y < FLOOR + 4.0 && step >= flared + pause {
            flared = step;
            pad.flare = true;
            pad.x = towards(x, quilt_x);
        }
        run.hold(pad);
        run.advance();
        if run.shared("leaving") > 0.5 {
            return false;
        }
    }
    false
}

#[test]
fn it_can_be_warmed_and_goes_back_on_the_beds() {
    let mut run = in_the_dormitory(108.0);
    run.wait(0.3);
    assert!(play_the_room(&mut run, 150, 26), "still at it");
    run.hold(Pad::default());
    // It lies down over the hare first, and then goes to bed.
    run.wait(16.0);
    let [x, y] = place(&run, "quilt");
    assert!(
        (x - 92.0).abs() < 0.1 && (y - FLOOR).abs() < 0.1,
        "{x}, {y}"
    );
    assert!(place(&run, "rime-0")[1] < FLOOR);
    // And whoever stands by it is let in, and rests there.
    run.hold(Pad {
        x: towards(run.hare()[0], 93.0),
        ..Pad::default()
    });
    for _ in 0..400 {
        run.advance();
        if (run.hare()[0] - 93.0).abs() < 0.4 {
            break;
        }
    }
    run.hold(Pad::default());
    run.wait(1.5);
    assert!((run.number("rest_x") - 93.0).abs() < 1.5);
}

#[test]
fn it_has_the_better_of_whoever_does_nothing_and_lies_down_again() {
    let mut run = in_the_dormitory(100.0);
    run.saved_before(&[
        ("rest_area", SaveValue::Number(13.0)),
        ("rest_x", SaveValue::Number(125.5)),
        ("rest_y", SaveValue::Number(26.44)),
    ]);
    for _ in 0..60 * 60 {
        run.advance();
        if run.shared("falls") > 0.5 {
            break;
        }
    }
    assert!(run.shared("falls") > 0.5, "never out of warmth");
    run.wait(1.5);
    assert!((run.hare()[0] - 125.5).abs() < 0.3, "{:?}", run.hare());
    assert!((place(&run, "quilt")[0] - 92.0).abs() < 0.1);
    assert!(!run.flag("warmed_quilt"));
}

#[test]
fn the_stove_waits_for_it_and_then_thaws_the_place() {
    // Not while it is still about, however near the stove is.
    let mut run = in_the_dormitory(67.5);
    run.wait(0.5);
    assert!(!run.flag("fire_6"));
    let hoist = place(&run, "slab-0")[1];

    let mut run = in_the_dormitory(73.0);
    run.saved_before(&[("warmed_quilt", SaveValue::Flag(true))]);
    run.wait(3.0);
    assert!((place(&run, "slab-0")[1] - hoist).abs() < 0.01);
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    run.wait(0.8);
    run.hold(Pad::default());
    run.wait(3.0);
    assert!(run.flag("fire_6"));
    // The door is out of the way, so is the ice on the water, and the hoist runs.
    for i in 0..5 {
        assert!(place(&run, &format!("door-{i}"))[1] < 0.0, "door {i}");
    }
    assert!(place(&run, "slab-0")[1] > hoist + 1.0);
}

#[test]
fn a_moth_leaves_off_once_its_lamp_is_lit() {
    let mut run = Run::open_area("undercroft", [205.0, 31.43, 0.0, 0.0], found()).unwrap();
    run.wait(1.0);
    let far = |run: &Run| {
        (0..2)
            .filter_map(|i| run.find(&format!("moth-{i}")))
            .map(|id| run.position(id))
            .map(|[x, y]| (x - 205.0).hypot(y - 34.4))
            .fold(0.0, f32::max)
    };
    assert!(far(&run) > 1.5);
    run.hold(Pad {
        y: 1,
        flare: true,
        jump: true,
        ..Pad::default()
    });
    run.wait(0.4);
    run.hold(Pad {
        y: 1,
        flare: false,
        ..Pad::default()
    });
    run.wait(2.0);
    // One may have been warmed by the flare itself, and be off.
    assert!((0..2).any(|i| run.find(&format!("moth-{i}")).is_some()));
    assert!(far(&run) < 1.2, "{}", far(&run));
}

#[test]
fn the_hoist_goes_up_the_well_and_the_hare_with_it() {
    let mut run = Run::open_area("undercroft", [10.5, 21.0, 0.0, 0.0], found()).unwrap();
    run.saved_before(&[
        ("warmed_quilt", SaveValue::Flag(true)),
        ("fire_6", SaveValue::Flag(true)),
    ]);
    run.wait(7.5);
    assert!(run.hare()[1] > 53.0, "{:?}", run.hare());
}
