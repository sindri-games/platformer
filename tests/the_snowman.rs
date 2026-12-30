//! What stands by the lamp road, met by somebody who has understood it: look
//! at it, and it stands still; look away, and it does not.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const LEFT: f32 = 192.0;
const RIGHT: f32 = 227.0;
const FLOOR: f32 = 24.0;

fn on_the_road(x: f64, dash: bool, before: &[&str]) -> Run {
    let found = Found {
        flare: true,
        dash,
        ..Found::default()
    };
    let mut run = Run::open_area("road", [x, 24.43, 0.0, 0.0], found).unwrap();
    run.saved_before(&[("hearts", SaveValue::Number(3.0))]);
    for flag in before {
        run.saved_before(&[(flag, SaveValue::Flag(true))]);
    }
    run.wait(0.2);
    run
}

fn place(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).expect(name))
}

fn company(run: &Run, name: &str) -> f32 {
    run.board(&format!("Company.{name}"))
}

fn go(run: &mut Run, x: i8, seconds: f32) {
    run.hold(Pad {
        x,
        ..Pad::default()
    });
    run.wait(seconds);
    run.hold(Pad::default());
}

/// Turned round, and hardly a step taken.
fn look(run: &mut Run, x: i8) {
    go(run, x, 0.07);
    run.wait(0.05);
}

fn toward(from: f32, to: f32) -> i8 {
    if to > from { 1 } else { -1 }
}

/// What somebody saw a moment ago: it, what it was about and which way, its
/// head if that was about by itself, and the others.
#[derive(Clone)]
struct Seen {
    man: f32,
    stance: u32,
    facing: f32,
    head: [f32; 2],
    folk: Vec<f32>,
}

/// What they do about it: which way, whether they flare, and for how many
/// steps they jump.
type Does = (i8, bool, u32);

fn sees(run: &Run) -> Seen {
    let folk = (0..3)
        .map(|i| place(run, &format!("snow-folk-{i}")))
        .filter(|at| at[1] > 0.0)
        .map(|at| at[0])
        .collect();
    Seen {
        man: company(run, "x"),
        stance: company(run, "stance").to_string().parse().unwrap(),
        facing: company(run, "facing"),
        head: place(run, "snow-head"),
        folk,
    }
}

/// Up to something and at it, facing it.
fn at_it(x: f32, facing: f32, it: f32) -> Does {
    let off = it - x;
    let turn = off.abs() > 2.2 || off * facing < 0.0;
    (if turn { toward(x, it) } else { 0 }, off.abs() < 2.4, 0)
}

/// Away from something, unless there is no more road that way.
fn away_from(x: f32, it: f32) -> i8 {
    if it < x && x > RIGHT - 3.0 {
        -1
    } else if it > x && x < LEFT + 3.0 {
        1
    } else {
        -toward(x, it)
    }
}

/// While it stands still for being looked at: whoever is nearest behind is
/// looked at, and seen to.
fn while_it_is_shy(x: f32, facing: f32, seen: &Seen) -> Does {
    let mut near = seen.folk.clone();
    let up = matches!(seen.stance, 1 | 2);
    if up {
        near.push(seen.man);
    }
    near.sort_by(|a, b| (a - x).abs().total_cmp(&(b - x).abs()));
    let close = near.first().is_some_and(|at| (at - x).abs() < 2.4);
    let behind = near
        .iter()
        .find(|at| (**at - x) * facing < 0.0 && (**at - x).abs() < 3.4);
    if let Some(at) = behind {
        return (toward(x, *at), close, 0);
    }
    if up && (seen.man - x).abs() < 9.0 {
        let (way, flare, _) = at_it(x, facing, seen.man);
        return (way, flare || close, 0);
    }
    (0, close, 0)
}

/// And once it does not mind.
fn once_it_is_not(x: f32, facing: f32, seen: &Seen) -> Does {
    let (man, off) = (seen.man, (seen.man - x).abs());
    let [head, high] = seen.head;
    if high > 0.0 {
        if high - FLOOR > 1.2 {
            return (away_from(x, head), false, 0);
        }
        let (way, flare, _) = at_it(x, facing, head);
        return (way, flare, if (head - x).abs() < 1.3 { 16 } else { 0 });
    }
    match seen.stance {
        // Along the ground, and jumped.
        4 if (man - x) * seen.facing < 0.0 && off < 5.2 => {
            (toward(x, man), false, if off < 4.4 { 22 } else { 0 })
        }
        2 if off < 5.0 => (toward(x, man), false, 22),
        // Kept ahead of, underneath.
        7 if x > RIGHT - 5.0 => (-1, false, 0),
        7 if x < LEFT + 5.0 => (1, false, 0),
        7 => (-toward(x, man), false, 0),
        5 => at_it(x, facing, man),
        9 if off < 4.0 => at_it(x, facing, man),
        0 | 3 | 6 | 8 if off < 5.0 => (away_from(x, man), false, 0),
        _ => (0, false, 0),
    }
}

/// How somebody plays who goes by what is in front of them and what they can
/// hear behind them, `slow` steps late.
fn plays(run: &mut Run, seconds: usize, slow: usize, until: f32) -> bool {
    let mut flared = 0;
    let mut jump = 0;
    // Whoever has just turned round stays turned for a moment.
    let (mut turned, mut toward_it) = (0, 0);
    let mut was = std::collections::VecDeque::new();
    for step in 0..seconds * 60 {
        let part = company(run, "part");
        if part >= until {
            return true;
        }
        if run.shared("falls") > 0.5 {
            return false;
        }
        was.push_back(sees(run));
        if was.len() > slow + 1 {
            was.pop_front();
        }
        let (x, facing) = (run.hare()[0], run.shared("facing"));
        let (way, flare, jumps) = if part < 2.9 {
            while_it_is_shy(x, facing, &was[0])
        } else {
            once_it_is_not(x, facing, &was[0])
        };
        let turns = f32::from(way) * facing < 0.0;
        let way = if part < 2.9 && turns && step < turned + 16 {
            toward_it
        } else {
            if turns {
                (turned, toward_it) = (step, way);
            }
            way
        };
        jump = jumps.max(jump);
        let mut pad = Pad {
            x: way,
            jump: jump > 0,
            ..Pad::default()
        };
        jump = jump.saturating_sub(1);
        if flare && step >= flared + 24 && run.shared("fire") >= 1.0 {
            flared = step;
            pad.flare = true;
        }
        run.hold(pad);
        run.advance();
    }
    false
}

#[test]
fn the_first_time_it_only_comes_along() {
    let mut run = on_the_road(200.0, false, &[]);
    // Looked at, it is where it was put.
    assert!((place(&run, "snowman")[0] - 204.0).abs() < 0.01);
    run.wait(3.0);
    assert!((place(&run, "snowman")[0] - 204.0).abs() < 0.01);
    go(&mut run, 1, 1.6);
    run.wait(2.5);
    let [behind, _] = place(&run, "snowman");
    let gap = run.hare()[0] - behind;
    assert!((1.5..3.2).contains(&gap), "{gap} behind");
    look(&mut run, -1);
    let [stood, _] = place(&run, "snowman");
    run.wait(3.0);
    assert!((place(&run, "snowman")[0] - stood).abs() < 0.01, "it moved");
    // Off past it, the way there is no crag; and it goes no further than that.
    for _ in 0..600 {
        run.hold(Pad {
            x: -1,
            ..Pad::default()
        });
        run.advance();
        if run.hare()[0] < LEFT - 4.0 {
            break;
        }
    }
    run.hold(Pad::default());
    assert!(run.hare()[0] < LEFT - 2.0, "{:?}", run.hare());
    run.wait(3.0);
    assert!(place(&run, "snowman")[0] >= LEFT);
    assert!(run.shared("hurts") < 0.5 && company(&run, "part") < 0.5);
    assert!(run.flag("snow_came_along"));
}

/// With the dash as well: it is not known what it wants until it has come along once.
#[test]
fn over_the_den_it_goes_where_they_go_and_is_at_the_door_first() {
    let mut run = on_the_road(213.0, true, &[]);
    // Past it, and it is only behind.
    look(&mut run, 1);
    run.wait(2.0);
    assert!(company(&run, "part") < 0.5 && !run.flag("snow_came_along"));
    let mut run = {
        let found = Found {
            flare: true,
            dash: true,
            claws: true,
            ..Found::default()
        };
        Run::open_area("road", [224.0, 20.43, 0.0, 0.0], found).unwrap()
    };
    run.wait(3.0);
    assert!(run.flag("snow_came_along"));
    go(&mut run, -1, 1.0);
    run.wait(1.5);
    let (x, over) = (run.hare()[0], place(&run, "snowman"));
    assert!(x < 219.0 && (over[0] - x).abs() < 1.0, "{x} and {over:?}");
    assert!((over[1] - FLOOR).abs() < 0.5);
    // And out: it is there, and stands still for being seen.
    for _ in 0..180 {
        run.hold(Pad {
            x: i8::from(run.hare()[0] < 228.0),
            ..Pad::default()
        });
        run.advance();
        if run.board("Cell.now") < 0.0 {
            break;
        }
    }
    assert!(run.board("Cell.now") < 0.0);
    let [there, _] = place(&run, "snowman");
    assert!((221.0..225.0).contains(&there), "at {there}");
    look(&mut run, -1);
    run.wait(2.0);
    assert!((place(&run, "snowman")[0] - there).abs() < 0.6);
    assert!(company(&run, "part") < 0.5 && run.shared("hurts") < 0.5);
}

/// Back, with the dash; and it has turned round.
fn come_back() -> Run {
    let mut run = on_the_road(214.0, true, &["snow_came_along"]);
    look(&mut run, -1);
    assert!(company(&run, "part") < 0.5);
    look(&mut run, 1);
    run.wait(0.3);
    assert!(company(&run, "part") > 0.5, "it let them go by");
    run
}

#[test]
fn whoever_comes_back_is_kept_until_it_is_warm() {
    let mut run = come_back();
    run.wait(1.0);
    for wall in ["rime-0", "rime-1"] {
        assert!(place(&run, wall)[1] > FLOOR + 2.0, "{wall}");
    }
    let mut hurts = Vec::new();
    for part in [1.5, 2.5, 3.5] {
        let clock = run.shared("clock");
        assert!(
            plays(&mut run, 90, 9, part),
            "not past {part}: warm {}, hurt {}",
            company(&run, "warm"),
            run.shared("hurts")
        );
        hurts.push((run.shared("clock") - clock, run.shared("hurts")));
    }
    println!("{hurts:?}");
    run.hold(Pad::default());
    // It is some time breaking open.
    while run.board("Blow.hold") > 0.0 {
        run.advance();
    }
    run.wait(3.0);
    assert!(run.flag("warmed_snowman"));
    assert!((run.shared("warmth") - run.shared("warmth_most")).abs() < 0.1);
    assert!(place(&run, "snow-small")[1] > 23.0 && place(&run, "maker-1")[1] > 23.0);
    run.wait(8.0);
    assert!(place(&run, "snowman")[1] < 0.0 && place(&run, "rime-1")[1] < FLOOR);
    // What it leaves is a coal, and the flare has a longer reach for it.
    let [coal, _] = place(&run, "kindling");
    for _ in 0..240 {
        let way = toward(run.hare()[0], coal);
        run.hold(Pad {
            x: way,
            ..Pad::default()
        });
        run.advance();
        if run.flag("kindled_flare") {
            break;
        }
    }
    assert!(run.flag("kindled_flare") && run.shared("flare_half") > 0.9);
}

#[test]
fn it_has_the_better_of_whoever_stands_there() {
    let mut run = come_back();
    for _ in 0..60 * 60 {
        run.advance();
        if run.shared("falls") > 0.5 {
            break;
        }
    }
    assert!(run.shared("falls") > 0.5, "never caught");
    assert!(!run.flag("warmed_snowman"));
}

#[test]
fn it_does_nothing_about_being_stared_at_but_does_not_stay() {
    let mut run = come_back();
    run.wait(1.6);
    let way = toward(run.hare()[0], company(&run, "x"));
    look(&mut run, way);
    let (at, hurts) = (company(&run, "x"), run.shared("hurts"));
    run.wait(0.8);
    assert!((company(&run, "x") - at).abs() < 0.2);
    // It goes round, under the snow, and gets up somewhere else.
    run.wait(1.9);
    assert!((company(&run, "x") - at).abs() > 2.0);
    assert!((run.shared("hurts") - hurts).abs() < 0.1);
}

#[test]
fn what_is_left_of_it_is_small_and_still_shy() {
    let mut run = on_the_road(210.0, true, &["warmed_snowman"]);
    assert!(place(&run, "snowman")[1] < 0.0);
    look(&mut run, -1);
    run.wait(4.5);
    let [small, _] = place(&run, "snow-small");
    assert!(
        (small - run.hare()[0]).abs() < 1.6,
        "{small} and {:?}",
        run.hare()
    );
    look(&mut run, 1);
    run.wait(2.0);
    assert!((place(&run, "snow-small")[0] - small).abs() < 0.3);
    assert!(run.shared("hurts") < 0.5);
}

#[test]
fn it_goes_looking_for_whoever_went_by() {
    for (dash, met) in [(false, false), (true, true)] {
        let found = Found {
            flare: true,
            dash,
            ..Found::default()
        };
        let mut run = Run::open_area("wick", [18.5, 34.43, 0.0, 0.0], found).unwrap();
        if dash {
            run.saved_before(&[("found_dash", SaveValue::Flag(true))]);
        }
        run.wait(0.2);
        assert_eq!(place(&run, "strayed-0")[1] > 0.0, met);
        if !met {
            continue;
        }
        look(&mut run, -1);
        run.wait(1.0);
        assert!((place(&run, "strayed-0")[0] - 12.0).abs() < 0.01);
        look(&mut run, 1);
        run.wait(3.5);
        assert!(place(&run, "strayed-0")[1] < 0.0, "still looking in");
    }
}

/// The small one it made. It is only somewhere else once nobody can have seen it go.
#[test]
fn what_it_made_goes_home_ahead_of_the_hare() {
    let warm = ["snow_came_along", "warmed_snowman"];
    let step = |run: &Run| run.number("snow_hare");
    let stands = |run: &Run, step: i32| place(run, &format!("snow-hare-{step}"))[1] > 0.0;

    // Nobody has been, and it is not finished.
    let mut run = on_the_road(199.0, true, &[]);
    assert!(stands(&run, 1) && !stands(&run, 2));
    go(&mut run, 1, 2.6);
    assert!(run.hare()[0] > 215.0 && stands(&run, 1));

    // By the signpost, on the way back to the house.
    let mut run = on_the_road(199.0, true, &warm);
    go(&mut run, 1, 2.6);
    run.wait(0.1);
    assert!((step(&run) - 2.0).abs() < 0.01, "{}", step(&run));
    let mut run = Run::open_area("road", [46.0, 13.43, 0.0, 0.0], Found::default()).unwrap();
    run.saved_before(&[("snow_hare", SaveValue::Number(4.0))]);
    run.wait(0.1);
    let at = place(&run, "snow-hare-4");
    while run.hare()[0] > at[0] - 18.0 {
        go(&mut run, -1, 0.1);
        let now = place(&run, "snow-hare-4");
        assert!(
            (now[0] - at[0]).hypot(now[1] - at[1]) < 0.01,
            "it was seen to go"
        );
        assert!(run.hare()[0] > 5.0);
    }
    go(&mut run, -1, 0.4);
    assert!(!stands(&run, 4) && (step(&run) - 5.0).abs() < 0.01);
}
