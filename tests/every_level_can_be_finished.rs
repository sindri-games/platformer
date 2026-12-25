//! Every level is finished, for real, with every heart: the way through that
//! `cargo run --bin solve` found is played on the game itself, key by key.
//!
//! The way holds as long as the rules and the levels do. When one of these
//! fails after a change to `hare.decay` or to a level, solve again: a way will
//! be found, or the level can no longer be finished.

use platformer::{Run, project, sim, solver};

fn plays_to_the_hearth(number: usize) {
    let routes = project().join("tests/routes");
    let read = |kind: &str| {
        std::fs::read_to_string(routes.join(format!("level-{number}.{kind}"))).expect("a route")
    };
    let level: sim::Level = serde_json::from_str(&read("json")).expect("a level");
    let mut run = Run::open_level(number).unwrap();
    for (steps, pad) in solver::read(&read("txt")) {
        for _ in 0..steps {
            run.hold(pad);
            run.advance();
            let [x, y] = run.hare();
            if std::env::var_os("TRACE").is_some() {
                println!(
                    "game {x:.4} {y:.4} v {:.3} {:.3} {pad:?}",
                    run.shared("vx"),
                    run.shared("vy")
                );
            }
            assert!(
                run.shared("out") < 0.5,
                "level {number}: burnt out at {x}, {y}"
            );
        }
    }
    assert!(
        (run.shared("checkpoint") - f32::from(u8::try_from(level.braziers.len()).unwrap())).abs()
            < 0.01,
        "every brazier is lit on the way"
    );
    assert!(run.shared("home") > 0.5, "the hearth is lit");
    assert!(
        (run.shared("hearts") - 3.0).abs() < 0.01,
        "with every heart"
    );
}

#[test]
fn level_1() {
    plays_to_the_hearth(1);
}

#[test]
fn level_2() {
    plays_to_the_hearth(2);
}

#[test]
fn level_3() {
    plays_to_the_hearth(3);
}

#[test]
fn level_4() {
    plays_to_the_hearth(4);
}

#[test]
fn level_5() {
    plays_to_the_hearth(5);
}

#[test]
fn level_6() {
    plays_to_the_hearth(6);
}
