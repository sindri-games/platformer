//! The school on the hill, and whoever is still in it: what they do when the
//! bell goes is what the board says, and somebody who has read that can get
//! them home.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const FLOOR: f32 = 32.0;
const LEFT: f32 = 58.0;
const RIGHT: f32 = 92.0;
const FREE: f32 = 69.7;
const HOLE: f32 = 75.5;

fn at_school(x: f64, floor: f64, before: &[&str]) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        ..Found::default()
    };
    let mut run = Run::open_area("school", [x, floor + 0.43, 0.0, 0.0], found).unwrap();
    run.saved_before(&[("hearts", SaveValue::Number(6.0))]);
    for flag in before {
        run.saved_before(&[(flag, SaveValue::Flag(true))]);
    }
    run.wait(0.2);
    run
}

fn place(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).expect(name))
}

fn class(run: &Run, name: &str) -> f32 {
    run.board(&format!("Class.{name}"))
}

fn clapper(run: &Run, name: &str) -> f32 {
    run.board(&format!("Clapper.{name}"))
}

fn go_to(run: &mut Run, x: f32) {
    for _ in 0..400 {
        let off = x - run.hare()[0];
        if off.abs() < 0.3 {
            break;
        }
        run.hold(Pad {
            x: if off > 0.0 { 1 } else { -1 },
            ..Pad::default()
        });
        run.advance();
    }
    run.hold(Pad::default());
    run.wait(0.15);
}

/// What somebody saw a moment ago.
#[derive(Clone)]
struct Seen {
    order: f32,
    at: f32,
    mixed: bool,
    low: bool,
    pupils: Vec<[f32; 2]>,
    /// The sleeves that are up, by where they are.
    arms: Vec<f32>,
    bell: [f32; 2],
    /// Who it was that rang it: where its face is, if it can be got at, and where a hand is coming down.
    face: Option<[f32; 2]>,
    hand: Option<f32>,
}

fn sees(run: &Run) -> Seen {
    Seen {
        order: class(run, "order"),
        at: class(run, "at"),
        mixed: class(run, "mixed") > 0.5,
        low: class(run, "low") > 0.5 && class(run, "bell_y") < FLOOR + 7.2,
        pupils: (0..6).map(|i| place(run, &format!("pupil-{i}"))).collect(),
        arms: (0..6)
            .map(|i| place(run, &format!("school-arm-{i}")))
            .filter(|at| at[1] > FLOOR + 4.8)
            .map(|at| at[0])
            .collect(),
        bell: [class(run, "bell_x"), class(run, "bell_y")],
        face: (clapper(run, "low") > 0.5).then(|| [clapper(run, "x"), clapper(run, "y")]),
        hand: (clapper(run, "aims") > 0.5).then(|| clapper(run, "aims_x")),
    }
}

/// One that is coming along the floor at somebody at `x`, and how far off it is.
fn coming(seen: &Seen, was: &Seen, x: f32) -> Option<f32> {
    seen.pupils
        .iter()
        .zip(&was.pupils)
        .filter(|(now, then)| {
            now[1] < FLOOR + 1.0
                && (now[0] - then[0]).abs() > 0.12
                && (now[0] - then[0]) * (x - now[0]) > 0.0
        })
        .map(|(now, _)| (now[0] - x).abs())
        .min_by(f32::total_cmp)
}

fn toward(from: f32, to: f32) -> i8 {
    if (to - from).abs() < 0.25 {
        0
    } else if to > from {
        1
    } else {
        -1
    }
}

/// Up to something and at it, facing it.
fn at_it(x: f32, facing: f32, it: f32) -> Pad {
    let off = it - x;
    let turn = off.abs() > 1.5 || off * facing < 0.0;
    Pad {
        x: if turn { toward(x, it) } else { 0 },
        flare: off.abs() < 2.0,
        ..Pad::default()
    }
}

/// How somebody plays who has read the board, `slow` steps late.
fn plays(run: &mut Run, seconds: usize, slow: usize, until: f32) -> bool {
    let mut flared = 0;
    let (mut jump, mut fled): (u32, i8) = (0, 0);
    let mut was = std::collections::VecDeque::new();
    for step in 0..seconds * 60 {
        if class(run, "part") >= until {
            return true;
        }
        if run.shared("falls") > 0.5 {
            return false;
        }
        was.push_back(sees(run));
        if was.len() > slow + 2 {
            was.pop_front();
        }
        let (seen, then) = (&was[was.len().min(2) - 1], &was[0]);
        let ([x, y], facing) = (run.hare(), run.shared("facing"));
        let up = y > FLOOR + 0.6;
        // Beside one of those that are left, and never at its desk.
        let wait = seen
            .pupils
            .iter()
            .filter(|at| at[0] > LEFT + 1.5 && at[1] < FLOOR + 0.1)
            .map(|at| at[0] + 0.5 - 2.0)
            .min_by(|a, b| (a - x).abs().total_cmp(&(b - x).abs()))
            .unwrap_or(FREE);
        let mut pad = Pad::default();
        if seen.order > 2.5 {
            // Not a hair.
        } else if let Some(off) = coming(seen, then, x) {
            if off < 5.5 {
                jump = 20;
            }
        } else if let Some(hand) = seen.hand {
            // On, the way there is most room, and not back.
            if fled == 0 {
                fled = if x > HOLE { -1 } else { 1 };
            }
            pad.x = if (x - hand).abs() < 6.0 { fled } else { 0 };
        } else if let Some(face) = seen.face {
            pad = at_it(x, facing, face[0]);
        } else if seen.low && (!up || (x - seen.bell[0]).abs() < 1.5) {
            pad = at_it(x, facing, seen.bell[0]);
            if seen.bell[1] > FLOOR + 3.0 {
                // Over their head: under it, and up.
                pad.x = toward(x, seen.bell[0]);
                pad.flare = y > seen.bell[1] - 4.0 && jump < 10;
                pad.y = 1;
                if (x - seen.bell[0]).abs() < 1.0 && jump == 0 && !up {
                    jump = 22;
                }
            }
        } else if let Some(arm) = seen
            .arms
            .iter()
            .copied()
            .min_by(|a, b| (a - x).abs().total_cmp(&(b - x).abs()))
        {
            pad = at_it(x, facing, arm);
        } else if class(run, "part") > 1.5 && seen.order < 0.5 && seen.bell[1] < FLOOR + 10.0 {
            // Out from under it.
            let clear = if x > HOLE { RIGHT - 1.5 } else { LEFT + 3.0 };
            pad.x = toward(x, clear);
        } else if seen.order > 1.5 || seen.mixed || seen.order < 0.5 {
            pad.x = toward(x, wait);
        } else if seen.at < 1.6 {
            // Not by the wall they are all making for.
            pad.x = toward(x, FREE);
        }
        if seen.hand.is_none() {
            fled = 0;
        }
        pad.jump = jump > 0;
        jump = jump.saturating_sub(1);
        if pad.flare && !(step >= flared + 24 && run.shared("fire") >= 1.0) {
            pad.flare = false;
        }
        if pad.flare {
            flared = step;
        }
        run.hold(pad);
        run.advance();
    }
    false
}

#[test]
fn somebody_who_has_read_the_board_gets_them_all_home() {
    let mut run = at_school(64.0, 32.0, &["wick_17_0", "bell_let_down"]);
    run.wait(1.0);
    assert!(class(&run, "on") > 0.5, "the bell is down, and nothing");
    run.wait(1.0);
    for wall in ["rime-0", "rime-1"] {
        assert!(place(&run, wall)[1] < FLOOR + 2.5, "{wall}");
    }
    let mut hurts = Vec::new();
    for part in [1.5, 2.5, 3.5] {
        let clock = run.shared("clock");
        assert!(clapper(&run, "here") < 0.5 || part > 3.0, "it is a bell");
        assert!(
            plays(&mut run, 120, 9, part),
            "not past {part}: warmed {}, home {}, hurt {}, {hurts:?}",
            class(&run, "warmed"),
            class(&run, "gone"),
            run.shared("hurts")
        );
        hurts.push((run.shared("clock") - clock, run.shared("hurts")));
    }
    println!("{hurts:?}");
    run.hold(Pad::default());
    assert!(clapper(&run, "here") > 0.5, "who rang it, then?");
    // It is some time breaking open.
    while run.board("Blow.hold") > 0.0 {
        run.advance();
    }
    run.wait(6.5);
    assert!(clapper(&run, "here") < 0.5 && place(&run, "clapper")[1] < 0.0);
    assert!(run.flag("school_warm") && !run.flag("school_home"));
    assert!((run.shared("warmth") - run.shared("warmth_most")).abs() < 0.1);
    assert!(place(&run, "rime-1")[1] > FLOOR + 5.0, "still shut in");
    four(&mut run);
    // And nobody has to be told where it is, after that.
    go_to(&mut run, 90.0);
    run.wait(1.0);
    go_to(&mut run, HOLE);
    assert!(run.flag("found_bell"));
}

/// At the moment the bell stops, in the middle of a stroke.
fn until_it_stops(run: &mut Run) {
    run.set_board("Class.part", 2.0);
    run.set_board("Class.warmed", 3.5);
    assert!(plays(run, 60, 9, 2.5), "never got at it");
    run.hold(Pad::default());
}

#[test]
fn it_was_never_the_bell() {
    let mut run = at_school(64.0, 32.0, &["wick_17_0", "bell_let_down", "met_school"]);
    run.wait(2.5);
    until_it_stops(&mut run);
    // Nobody is hurt while it comes out, and it does not come all at once.
    let hurts = run.shared("hurts");
    run.wait(2.0);
    assert!(clapper(&run, "here") > 0.5 && clapper(&run, "y") > FLOOR + 6.0);
    run.wait(5.2);
    assert!(run.shared("hurts") < hurts + 0.5, "hurt while it comes out");
    assert!(clapper(&run, "y") < place(&run, "school-bell")[1] - 3.0);
    // It comes down by whoever it is, and a flare at the bell does nothing to it.
    let (mut low, mut slammed) = (false, false);
    for _ in 0..30 * 60 {
        run.advance();
        slammed |= place(&run, "clapper-hand-0")[1] < FLOOR + 0.1
            || place(&run, "clapper-hand-1")[1] < FLOOR + 0.1;
        low |= clapper(&run, "low") > 0.5;
        if low || run.shared("falls") > 0.5 {
            break;
        }
    }
    assert!(low && slammed, "it only hangs there: {low} {slammed}");
    run.wait(0.5);
    let off = (clapper(&run, "x") - run.hare()[0]).abs();
    assert!((1.2..4.0).contains(&off), "{off} from them");
}

#[test]
fn it_goes_back_in_when_there_is_nobody() {
    let mut run = at_school(64.0, 32.0, &["wick_17_0", "bell_let_down", "met_school"]);
    for (name, value) in [("rest_area", 17.0), ("rest_x", 38.5), ("rest_y", 30.43)] {
        run.saved_before(&[(name, SaveValue::Number(value))]);
    }
    run.wait(2.5);
    until_it_stops(&mut run);
    run.wait(8.0);
    assert!(clapper(&run, "here") > 0.5);
    // Until they are out, and wake by the fire they last sat at.
    for _ in 0..120 * 60 {
        run.advance();
        if run.hare()[0] < LEFT - 8.0 {
            break;
        }
    }
    run.wait(1.5);
    println!(
        "{:?} {} {}",
        run.hare(),
        class(&run, "on"),
        clapper(&run, "here")
    );
    assert!(clapper(&run, "here") < 0.5 && class(&run, "part") < 0.5);
    for part in [
        "clapper",
        "clapper-hand-0",
        "clapper-upper-1",
        "clapper-knuckle-3",
    ] {
        assert!(place(&run, part)[1] < 0.0, "{part} is still there");
    }
}

/// The rope, four times; and only four.
fn four(run: &mut Run) {
    go_to(run, HOLE);
    for pull in 0..4 {
        assert!(class(run, "part") < 4.5, "home after {pull}");
        run.hold(Pad {
            jump: true,
            ..Pad::default()
        });
        run.wait(0.4);
        run.hold(Pad::default());
        run.wait(0.9);
    }
    run.wait(1.5);
    assert!(run.flag("school_home") && class(run, "part") > 4.5);
    run.wait(5.0);
    for i in 0..6 {
        assert!(place(run, &format!("pupil-{i}"))[0] < LEFT + 1.0, "{i}");
    }
}

#[test]
fn the_rope_waits_for_whoever_comes_back() {
    let before = ["wick_17_0", "bell_let_down", "school_warm"];
    let mut run = at_school(72.0, 32.0, &before);
    run.wait(3.0);
    assert!(class(&run, "on") < 0.5 && class(&run, "part") > 3.5);
    four(&mut run);
}

#[test]
fn whoever_does_not_do_as_they_are_told_is_not_there_long() {
    let mut run = at_school(76.0, 32.0, &["wick_17_0", "bell_let_down"]);
    for _ in 0..90 * 60 {
        run.advance();
        if run.shared("hurts") > 1.5 {
            break;
        }
    }
    assert!(run.shared("hurts") > 1.5, "it let them be");
    assert!(!run.flag("school_warm"));
}

/// Whatever is going on, until it is the third.
fn until_three(run: &mut Run) {
    for _ in 0..60 * 60 {
        if class(run, "order") > 2.5 {
            return;
        }
        let jump = class(run, "order") > 0.5 && class(run, "at") > 1.7;
        run.hold(Pad {
            jump: jump && run.shared("clock") % 0.8 < 0.4,
            ..Pad::default()
        });
        run.advance();
    }
    panic!("they were never told");
}

#[test]
fn nobody_who_stands_still_is_told_on() {
    for moves in [false, true] {
        let mut run = at_school(69.7, 32.0, &["wick_17_0", "bell_let_down"]);
        until_three(&mut run);
        run.hold(Pad::default());
        while class(&run, "watched") < 0.5 {
            run.advance();
        }
        let hurts = run.shared("hurts");
        if moves {
            run.hold(Pad {
                x: 1,
                ..Pad::default()
            });
        }
        run.wait(1.2);
        assert_eq!(run.shared("hurts") > hurts + 0.5, moves);
    }
}

#[test]
fn until_the_bell_does_they_only_sit_there() {
    let mut run = at_school(62.0, 32.0, &["wick_17_0"]);
    go_to(&mut run, 88.0);
    run.hold(Pad {
        x: -1,
        flare: true,
        ..Pad::default()
    });
    run.wait(0.1);
    run.hold(Pad::default());
    run.wait(1.0);
    go_to(&mut run, FREE);
    run.wait(4.0);
    assert!(run.shared("hurts") < 0.5 && class(&run, "on") < 0.5);
    assert!(class(&run, "gone") < 0.5, "one of them went home early");
}

#[test]
fn whoever_goes_away_finds_them_all_sitting_again() {
    // Out of the door again, before it is shut.
    let mut run = at_school(58.7, 32.0, &["wick_17_0", "bell_let_down", "met_school"]);
    while class(&run, "on") < 0.5 {
        run.advance();
    }
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    run.wait(0.8);
    run.hold(Pad::default());
    run.wait(1.2);
    assert!(run.hare()[0] < LEFT - 1.0, "{:?}", run.hare());
    assert!(class(&run, "on") < 0.5 && class(&run, "part") < 0.5);
    assert!(place(&run, "rime-0")[1] > FLOOR + 3.0);
}

#[test]
fn her_scarf_comes_off_and_the_bell_comes_down() {
    let mut run = at_school(73.0, 60.0, &["wick_17_0"]);
    run.wait(0.5);
    let bell = place(&run, "school-bell");
    assert!(bell[1] > 62.0);
    run.hold(Pad {
        x: 1,
        flare: true,
        ..Pad::default()
    });
    run.advance();
    run.hold(Pad::default());
    run.wait(4.0);
    assert!(run.flag("bell_let_down"));
    assert!(place(&run, "school-bell")[1] < FLOOR + 14.0);
    assert!(
        place(&run, "school-boards")[1] < 0.0,
        "it went through them"
    );
}

#[test]
fn the_door_is_for_a_flame_and_then_for_anybody() {
    // A hare gets nowhere with it.
    let mut run = at_school(40.6, 32.0, &[]);
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(1.0);
    assert!(run.hare()[0] < 42.0, "{:?}", run.hare());
    // Its flame does, and across the room, with all of them looking.
    let mut run = at_school(38.5, 30.0, &["brazier_17_0"]);
    run.wait(0.5);
    run.hold(Pad {
        y: -1,
        ..Pad::default()
    });
    run.wait(1.8);
    run.hold(Pad::default());
    run.wait(0.8);
    assert!(run.board("Ashes.flame") > 0.5, "awake");
    for step in 0..60 * 9 {
        let [x, y] = run.hare();
        run.hold(Pad {
            x: 1,
            // Over the last step; and then low, by the desks.
            y: i8::from(x < 41.0 && y < 33.4) - i8::from(x > 45.0 && y > 33.2),
            ..Pad::default()
        });
        run.advance();
        if run.flag("wick_17_0") {
            break;
        }
        assert!(step < 60 * 9 - 1, "no further than {x}, {y}");
    }
    run.wait(3.0);
    assert!(place(&run, "door-0")[1] < 0.0, "the bolt still holds");
    assert!(class(&run, "on") < 0.5);
}

#[test]
fn somebody_in_there_is_counting_until_there_is_a_foot_on_the_steps() {
    let mut run = at_school(60.0, 22.0, &[]);
    run.wait(12.0);
    let tapped = class(&run, "tapped");
    assert!(run.shared("clock") - tapped < 4.0, "not a sound");
    let mut run = at_school(38.5, 30.0, &[]);
    run.wait(12.0);
    assert!(class(&run, "tapped") < 0.0, "it went on counting");
}

#[test]
fn the_oldest_have_always_changed_places() {
    let mut run = at_school(90.0, 46.0, &["wick_17_0"]);
    let seats = |run: &Run| [0, 1, 2].map(|i| place(run, &format!("older-{i}"))[0].to_bits());
    let first = seats(&run);
    run.wait(1.0);
    assert_eq!(seats(&run), first, "nobody is ever seen to move");
    go_to(&mut run, 70.6);
    go_to(&mut run, 83.5);
    let then = seats(&run);
    assert_ne!(first, then);
    assert!(run.flag("school_moved"));
    let mut apart = then;
    apart.sort_unstable();
    assert!(apart[0] != apart[1] && apart[1] != apart[2]);
}

#[test]
fn a_little_bell_rings_by_what_is_hidden_and_not_by_what_was() {
    let mut rings = Vec::new();
    for before in [vec!["found_bell"], vec!["found_bell", "wick_17_0"], vec![]] {
        let mut run = at_school(88.0, 32.0, &before);
        run.wait(5.0);
        rings.push(run.board("Little.rung"));
    }
    assert!(rings[0] > 2.0, "{rings:?}");
    assert!(rings[1] < 0.5 && rings[2] < 0.5, "{rings:?}");
}
