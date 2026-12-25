//! The miller's dog, met by somebody who watches it: every attack is told
//! before it comes, and can be got out of the way of by moving and jumping.

use platformer::Run;
use platformer::sim::{Found, Pad};
use sindri_core::SaveValue;

/// The yard's floor, from the ice at the way in to the edge of the pond.
const YARD: [f32; 2] = [17.0, 42.0];

fn found() -> Found {
    Found {
        flare: true,
        dash: true,
        ..Found::default()
    }
}

fn at_the_yard(x: f64) -> Run {
    Run::open_area("mill", [x, 5.43, 0.0, 0.0], found()).unwrap()
}

fn dog(run: &Run) -> [f32; 2] {
    let dog = run.find("dog").expect("a dog");
    run.position(dog)
}

fn towards(from: f32, to: f32) -> i8 {
    if to > from { 1 } else { -1 }
}

/// How somebody plays: steps between flares, how near the dog may come before
/// they jump it, and how near they like to stand.
#[derive(Clone, Copy)]
struct Hands {
    pause: u32,
    jump_at: f32,
    stand_off: f32,
}

const CAREFUL: Hands = Hands {
    pause: 30,
    jump_at: 4.6,
    stand_off: 6.5,
};

/// Plays as a careful person would, on nothing but what can be seen: keeps a
/// little way off, jumps what comes along the ground, walks out from under
/// what comes from above, and flares when the dog is near and still.
fn play_the_yard(run: &mut Run, seconds: u32, hands: Hands) -> bool {
    let mut was = dog(run);
    let mut jump_for = 0;
    let mut flared = 0;
    for step in 0..seconds * 60 {
        if run.flag("warmed_dog") {
            return true;
        }
        let [x, y] = run.hare();
        let [dog_x, dog_y] = dog(run);
        let (speed, high) = ((dog_x - was[0]) * 60.0, dog_y > 5.1);
        was = [dog_x, dog_y];
        let off = dog_x - x;
        let coming = speed * off < -3.0;
        let mut pad = Pad::default();
        if high {
            // Under it and past, or on away from where it will come down.
            pad.x = if speed.abs() < 1.0 {
                -towards(x, dog_x)
            } else {
                -towards(0.0, speed)
            };
        } else if coming && off.abs() < 6.0 || speed.abs() > 3.0 && off.abs() < 1.6 {
            if off.abs() < hands.jump_at && jump_for == 0 && run.shared("grounded") > 0.5 {
                jump_for = 22;
            }
            pad.x = towards(x, dog_x);
        } else {
            // In close only while it is getting up from a miss.
            let ends = (dog_x - 17.7).abs() < 0.9 || (dog_x - 40.3).abs() < 0.9;
            let near = if ends && speed.abs() < 1.0 && run.shared("clock") > 6.0 {
                2.3
            } else {
                hands.stand_off
            };
            if off.abs() > near + 0.4 {
                pad.x = towards(x, dog_x);
            } else if off.abs() < near - 0.4 {
                pad.x = -towards(x, dog_x);
            }
        }
        // Not into the ice at either end.
        if x < YARD[0] + 0.6 && pad.x < 0 || x > YARD[1] - 0.6 && pad.x > 0 {
            pad.x = 0;
        }
        // What a bark sends along the ground.
        let frost = run.find("frost-run").map(|id| run.position(id));
        if let Some([frost_x, frost_y]) = frost
            && frost_y > 0.0
            && (frost_x - x).abs() < 2.4
            && run.shared("grounded") > 0.5
        {
            jump_for = 18;
        }
        if jump_for > 0 {
            jump_for -= 1;
            pad.jump = true;
        }
        if off.abs() < 3.3 && (y - dog_y).abs() < 4.0 && step >= flared + hands.pause {
            flared = step;
            pad.flare = true;
            if y > dog_y + 1.8 {
                pad.y = -1;
            } else if !high {
                pad.x = towards(x, dog_x);
            }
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
fn it_can_be_warmed_through_and_then_the_yard_is_open() {
    let mut run = at_the_yard(19.0);
    run.wait(0.3);
    assert!(play_the_yard(&mut run, 150, CAREFUL), "still guarding");
    run.hold(Pad::default());
    run.wait(4.0);
    // The ice has gone back into the ground, and the dog comes along.
    let wall = run.find("rime-1").expect("ice");
    assert!(run.position(wall)[1] < 1.0);
    let hurts = run.shared("hurts");
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    for _ in 0..300 {
        run.advance();
        if run.hare()[0] > YARD[1] {
            break;
        }
    }
    assert!(run.hare()[0] > YARD[1], "{:?}", run.hare());
    run.hold(Pad::default());
    run.wait(1.0);
    assert!((dog(&run)[0] - YARD[1]).abs() < 5.0, "{:?}", dog(&run));
    assert!((run.shared("hurts") - hurts).abs() < 0.1);
}

#[test]
fn crowding_it_is_quicker_and_hurts_more() {
    let mut run = at_the_yard(19.0);
    run.wait(0.3);
    let close = Hands {
        stand_off: 2.4,
        ..CAREFUL
    };
    assert!(play_the_yard(&mut run, 60, close), "still guarding");
    assert!(run.shared("hurts") > 0.5, "not even once");
}

#[test]
fn it_has_the_better_of_whoever_does_nothing_and_is_as_it_was() {
    let mut run = at_the_yard(23.0);
    // As if last rested at the brazier by the way in.
    run.saved_before(&[
        ("rest_area", SaveValue::Number(6.0)),
        ("rest_x", SaveValue::Number(8.5)),
        ("rest_y", SaveValue::Number(5.44)),
    ]);
    for _ in 0..60 * 60 {
        run.advance();
        if run.shared("falls") > 0.5 {
            break;
        }
    }
    assert!(run.shared("falls") > 0.5, "never out of warmth");
    run.wait(1.5);
    assert!((run.hare()[0] - 8.5).abs() < 0.2, "{:?}", run.hare());
    assert!((dog(&run)[0] - 31.0).abs() < 0.1, "{:?}", dog(&run));
    assert!(!run.flag("warmed_dog"));
}

#[test]
fn once_warm_it_is_at_home_and_not_in_the_yard() {
    let warmed = [("warmed_dog", SaveValue::Flag(true))];
    let mut run = at_the_yard(26.0);
    run.saved_before(&warmed);
    run.wait(3.0);
    assert!(dog(&run)[1] < 0.0 && run.shared("hurts") < 0.5);
    for (saved, there) in [(true, true), (false, false)] {
        let mut run = Run::open_area("wick", [196.0, 34.43, 0.0, 0.0], found()).unwrap();
        if saved {
            run.saved_before(&warmed);
        }
        run.wait(0.2);
        assert_eq!(dog(&run)[1] > 0.0, there);
    }
}
