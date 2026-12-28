//! What listens under the Buried Wood, met by somebody who has understood it:
//! where there was a noise is where it comes up, so be heard, and be elsewhere.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const LEFT: f32 = 145.0;
const RIGHT: f32 = 171.0;
const FLOOR: f32 = 4.0;

fn in_the_den(x: f64, before: &[&str]) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        hook: true,
        ..Found::default()
    };
    let mut run = Run::open_area("buried", [x, 4.43, 0.0, 0.0], found).unwrap();
    run.saved_before(&[("hearts", SaveValue::Number(21.0))]);
    for flag in before {
        run.saved_before(&[(flag, SaveValue::Flag(true))]);
    }
    run.wait(0.2);
    run
}

fn digger(run: &Run, name: &str) -> f32 {
    run.board(&format!("Digger.{name}"))
}

fn go(run: &mut Run, x: i8, seconds: f32) {
    run.hold(Pad {
        x,
        ..Pad::default()
    });
    run.wait(seconds);
    run.hold(Pad::default());
}

/// To where the spade is, until it is not there any more.
fn wake(run: &mut Run) {
    go(run, 1, 0.65);
    assert!(digger(run, "on") > 0.5, "at {:?}", run.hare());
    run.wait(1.0);
}

/// What there is to do about it as it is now.
fn answer(run: &Run, jumped: &mut u32) -> Pad {
    let [x, y] = run.hare();
    let (it, off) = (digger(run, "x"), digger(run, "x") - run.hare()[0]);
    let to = if off > 0.0 { 1 } else { -1 };
    // Away from it, unless there is no more den that way.
    let away = if off > 0.0 && x < LEFT + 3.0 {
        1
    } else if off < 0.0 && x > RIGHT - 3.0 {
        -1
    } else {
        -to
    };
    let mut pad = Pad::default();
    let mut jump = |pad: &mut Pad, wanted: bool| {
        if wanted && *jumped == 0 && run.shared("grounded") > 0.5 {
            *jumped = 26;
        }
        pad.jump = *jumped > 4;
        *jumped = jumped.saturating_sub(1);
    };
    match digger(run, "stance").to_string().as_str() {
        // It is coming up, or down: not here.
        "1" | "3" => {
            if off.abs() < 3.4 {
                pad.x = away;
            }
            jump(&mut pad, off.abs() < 1.6);
        }
        "2" => {
            if off.abs() > 2.2 || off * run.shared("facing") < 0.0 {
                pad.x = to;
            } else {
                pad.flare = true;
            }
            jump(&mut pad, false);
        }
        // Over it.
        "5" => {
            let coming = off * digger(run, "way") < 0.0;
            jump(&mut pad, coming && off.abs() < 4.6);
            if y > FLOOR + 1.0 && coming {
                pad.x = to;
            }
        }
        "4" => {
            // As far from where it will come from as there is.
            let end = if it > f32::midpoint(LEFT, RIGHT) {
                LEFT + 6.0
            } else {
                RIGHT - 6.0
            };
            if (end - x).abs() > 1.0 {
                pad.x = if end > x { 1 } else { -1 };
            }
            jump(&mut pad, false);
        }
        // It hears a hop, and that is what it is for.
        _ => jump(&mut pad, off.abs() > 1.5),
    }
    pad
}

/// Until it is warm, or for so many seconds, and how often it had the better of it.
fn fight(run: &mut Run, seconds: u32) -> (u32, f32) {
    let (mut hurts, mut was, mut jumped, mut held) = (0, false, 0, 0u32);
    for step in 0..seconds * 60 {
        let mut pad = answer(run, &mut jumped);
        // A button is let go of between.
        held = if pad.flare { held + 1 } else { 0 };
        pad.flare = held % 24 == 1;
        run.hold(pad);
        run.advance();
        let hurt = run.shared("hurts") > 0.5;
        hurts += u32::from(hurt && !was);
        was = hurt;
        if run.flag("warmed_digger") {
            run.hold(Pad::default());
            return (hurts, f32::from(u16::try_from(step).unwrap()) / 60.0);
        }
    }
    panic!(
        "warmed {} after {seconds} s, hurt {hurts}",
        digger(run, "warm")
    );
}

#[test]
fn it_takes_the_spade_and_gives_it_back_once_it_is_warm() {
    let mut run = in_the_den(154.0, &[]);
    let spade = run.find("gift-0").unwrap();
    let was = run.position(spade)[1];
    wake(&mut run);
    assert!(run.position(spade)[1] < was - 1.0);
    let (hurts, seconds) = fight(&mut run, 150);
    println!("{seconds} s, hurt {hurts}");
    assert!(seconds > 25.0, "that was over in {seconds}");
    assert!(hurts <= 4, "{hurts}");
    run.wait(5.0);
    assert!((run.position(spade)[1] - was).abs() < 0.3);
    // And there is nothing between the hare and it.
    for _ in 0..600 {
        let x = run.hare()[0];
        run.hold(Pad {
            x: if (x - 162.0).abs() < 0.2 {
                0
            } else if x < 162.0 {
                1
            } else {
                -1
            },
            ..Pad::default()
        });
        run.advance();
        if run.flag("found_burrow") {
            return;
        }
    }
    panic!("no spade at {:?}", run.hare());
}

#[test]
fn whoever_stands_still_is_not_there_until_the_wood_has_hold_of_them() {
    let mut run = in_the_den(154.0, &[]);
    wake(&mut run);
    // Away as it comes up where that last was, in one jump, and then not a sound.
    for _ in 0..600 {
        run.advance();
        if digger(&run, "stance") > 0.5 {
            break;
        }
    }
    run.hold(Pad {
        x: -1,
        jump: true,
        ..Pad::default()
    });
    run.wait(0.5);
    run.hold(Pad::default());
    run.wait(0.7);
    let heard = digger(&run, "heard_at");
    run.wait(3.5);
    assert!((digger(&run, "heard_at") - heard).abs() < 0.01);
    assert!(digger(&run, "stance") < 0.5 && run.shared("hurts") < 0.5);
    run.wait(4.0);
    assert!(digger(&run, "heard_at") > heard + 1.0, "it never rustled");
}

#[test]
fn it_says_where_it_is_coming_up_and_there_is_time_to_go() {
    let mut run = in_the_den(154.0, &[]);
    wake(&mut run);
    // Where the last step was, and staying there.
    let mut told = 0.0;
    for _ in 0..600 {
        run.advance();
        if digger(&run, "stance") > 0.5 && digger(&run, "stance") < 1.5 {
            told += 1.0 / 60.0;
        }
        if run.shared("hurts") > 0.5 {
            assert!(told > 0.5, "{told}");
            return;
        }
        if digger(&run, "stance") > 1.5 {
            // It was near, but not on the hare.
            break;
        }
    }
    assert!(told > 0.5, "{told}");
}

#[test]
fn once_warm_it_sits_there_and_listens() {
    let mut run = in_the_den(154.0, &["warmed_digger"]);
    go(&mut run, 1, 1.5);
    run.wait(4.0);
    assert!(digger(&run, "on") < 0.5 && run.shared("hurts") < 0.5);
    assert!(run.flag("found_burrow"));
}
