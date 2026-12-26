//! The stoker of the old works, met by somebody who watches it: it throws dead
//! coal, and what is lit goes back in at its door.

use platformer::Run;
use platformer::sim::{Found, Pad};
use sindri_core::SaveValue;

/// The furnace room, from the shaft at its far end to the way in.
const ROOM: [f32; 2] = [46.0, 86.0];
const FLOOR: f32 = 4.0;

fn found() -> Found {
    Found {
        flare: true,
        dash: true,
        claws: true,
        ..Found::default()
    }
}

fn in_the_works(x: f64, y: f64) -> Run {
    Run::open_area("works", [x, y + 0.43, 0.0, 0.0], found()).unwrap()
}

fn place(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).expect(name))
}

fn towards(from: f32, to: f32) -> i8 {
    if to > from { 1 } else { -1 }
}

/// Keeps well off it, lights what comes near enough and what is lying about,
/// jumps what runs along the floor, and never flares at the iron.
fn work_the_shift(run: &mut Run, seconds: u32) -> bool {
    let mut was = [[0.0_f32; 2]; 9];
    let (mut jump_for, mut flared) = (0, 0);
    for step in 0..seconds * 60 {
        if run.flag("warmed_stoker") {
            return true;
        }
        let [x, y] = run.hare();
        let it = place(run, "stoker")[0];
        let away = -towards(x, it);
        let mut pad = Pad::default();
        let off = (it - x).abs();
        if off < 7.0 {
            pad.x = away;
        } else if off > 10.0 {
            pad.x = -away;
        }
        // Cornered, it is better to go over.
        if x > ROOM[1] - 1.2 && pad.x > 0 || x < ROOM[0] + 1.2 && pad.x < 0 {
            pad.x = 0;
        }
        let mut lying: Option<f32> = None;
        for (i, last) in was.iter_mut().enumerate() {
            let at = place(run, &format!("dead-coal-{i}"));
            let speed = [(at[0] - last[0]) * 60.0, (at[1] - last[1]) * 60.0];
            *last = at;
            if at[1] < FLOOR - 1.0 {
                continue;
            }
            let (dx, dy) = (at[0] - x, at[1] - y);
            if at[1] < FLOOR + 0.5 {
                if lying.is_none_or(|l| dx.abs() < (l - x).abs()) {
                    lying = Some(at[0]);
                }
            } else if speed[1] < 0.0 && dx.abs() < 2.2 && dy < 2.6 && step > flared + 20 {
                // In the air, and coming down here.
                pad.y = i8::from(dy > 1.0);
                pad.x = if dx.abs() > 0.5 || dy < 1.0 {
                    towards(0.0, dx)
                } else {
                    0
                };
                pad.flare = true;
            }
        }
        if let (Some(at), false) = (lying, pad.flare) {
            let dx = at - x;
            if (at - it).abs() > 3.0 && dx.abs() < 9.0 {
                pad.x = towards(0.0, dx);
                if dx.abs() < 1.7 && step > flared + 20 {
                    pad.flare = true;
                }
            }
        }
        if pad.flare {
            flared = step;
        }
        for i in 0..2 {
            let run_at = place(run, &format!("ash-run-{i}"));
            if run_at[1] > 0.0 && (run_at[0] - x).abs() < 2.4 && jump_for == 0 && y < FLOOR + 0.6 {
                jump_for = 20;
            }
        }
        if jump_for > 0 {
            jump_for -= 1;
            pad.jump = jump_for > 0;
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
fn it_can_be_given_a_light_and_goes_back_to_its_place() {
    let mut run = in_the_works(70.0, 4.0);
    run.wait(0.3);
    assert!(work_the_shift(&mut run, 150), "still at it");
    run.hold(Pad::default());
    run.wait(14.0);
    assert!((place(&run, "stoker")[0] - 49.0).abs() < 0.1);
    assert!(place(&run, "rime-0")[1] < FLOOR);
    assert!(!run.flag("fire_7"), "that is for the hare to do");
}

#[test]
fn a_flare_on_iron_is_only_a_noise() {
    let mut run = in_the_works(70.0, 4.0);
    // Close to, facing it, and nothing but flares.
    for step in 0..60 * 8 {
        let it = place(&run, "stoker")[0];
        let x = run.hare()[0];
        run.hold(Pad {
            x: if (it - x).abs() > 2.6 {
                towards(x, it)
            } else {
                0
            },
            flare: step % 24 < 4,
            ..Pad::default()
        });
        run.advance();
    }
    assert!(!run.flag("warmed_stoker"));
}

#[test]
fn it_goes_back_to_its_shovelling_when_nobody_is_left() {
    let mut run = in_the_works(64.0, 4.0);
    run.saved_before(&[
        ("rest_area", SaveValue::Number(5.0)),
        ("rest_x", SaveValue::Number(98.5)),
        ("rest_y", SaveValue::Number(4.44)),
        ("dug", SaveValue::Flag(true)),
    ]);
    for _ in 0..60 * 60 {
        run.advance();
        if run.shared("falls") > 0.5 {
            break;
        }
    }
    assert!(run.shared("falls") > 0.5, "never out of warmth");
    run.wait(1.5);
    assert!((run.hare()[0] - 98.5).abs() < 0.3, "{:?}", run.hare());
    assert!((place(&run, "stoker")[0] - 49.0).abs() < 0.1);
}

#[test]
fn the_furnace_waits_for_it_and_then_the_works_run_warm() {
    let mut run = in_the_works(56.0, 4.0);
    run.saved_before(&[("warmed_stoker", SaveValue::Flag(true))]);
    run.wait(2.0);
    let crane = place(&run, "slab-0")[0];
    run.wait(1.0);
    assert!(
        (place(&run, "slab-0")[0] - crane).abs() < 0.01,
        "the crane is stopped"
    );
    assert!(!run.flag("fire_7"));
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    run.wait(0.9);
    run.hold(Pad::default());
    assert!(run.flag("fire_7"), "{:?}", run.hare());
    run.wait(2.0);
    assert!((place(&run, "slab-0")[0] - crane).abs() > 0.5);
    for i in 0..4 {
        assert!(place(&run, &format!("door-{i}"))[1] < 0.0, "door {i}");
    }
    // And what blew cold carries the hare up, out of the furnace room.
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    for _ in 0..200 {
        run.advance();
        if run.hare()[0] < 42.0 {
            break;
        }
    }
    run.hold(Pad::default());
    run.wait(3.0);
    assert!(run.hare()[1] > 25.0, "{:?}", run.hare());
}

#[test]
fn an_old_rest_in_the_works_is_not_in_the_rock() {
    let mut run = Run::open().unwrap();
    run.saved_before(&[
        ("one_world", SaveValue::Flag(true)),
        ("rest_area", SaveValue::Number(5.0)),
        ("rest_x", SaveValue::Number(149.5)),
        ("rest_y", SaveValue::Number(22.44)),
    ]);
    run.wait(0.2);
    run.press("play");
    run.wait(1.5);
    assert_eq!(run.scene(), "drip.scene");
}
