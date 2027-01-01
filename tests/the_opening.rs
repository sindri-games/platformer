//! How a fight begins: everything stops, whoever it is gets up, and roars.

use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

fn run_at_the_dog() -> Run {
    let found = Found {
        flare: true,
        dash: true,
        ..Found::default()
    };
    let mut run = Run::open_area("mill", [19.4, 5.43, 0.0, 0.0], found).unwrap();
    run.wait(0.3);
    run
}

/// On to it, until it has begun.
fn go_in(run: &mut Run) {
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    for _ in 0..240 {
        run.advance();
        if run.board("Opening.since") >= 0.0 {
            return;
        }
    }
    panic!("nothing began at {:?}", run.hare());
}

#[test]
fn everything_stops_while_it_gets_up_and_then_it_is_a_fight() {
    let mut run = run_at_the_dog();
    assert!(run.shared("rapt") < 0.5);
    go_in(&mut run);
    assert!(run.shared("rapt") > 0.5);
    // It has somewhere to go, and does not go there.
    run.wait(0.5);
    let stood = run.hare()[0];
    let mut seconds = 0.5;
    while run.board("Opening.since") >= 0.0 {
        run.wait(0.1);
        seconds += 0.1;
        assert!(seconds < 6.0, "it goes on for ever");
    }
    assert!((run.hare()[0] - stood).abs() < 0.3);
    assert!((3.0..4.8).contains(&seconds), "{seconds}");
    assert!(run.shared("hurts") < 0.5 && run.shared("rapt") < 0.5);
    assert!(run.shared("fought") > 0.5);
    run.wait(0.3);
    assert!(run.hare()[0] > stood + 0.5, "it goes by itself again");
}

#[test]
fn whoever_has_met_it_before_gets_only_the_roar() {
    let mut run = run_at_the_dog();
    run.saved_before(&[("met_dog", sindri_core::SaveValue::Flag(true))]);
    go_in(&mut run);
    assert!(run.shared("rapt") < 0.5);
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    let from = run.hare()[0];
    run.wait(0.4);
    assert!(run.hare()[0] < from - 1.0, "nobody holds it");
    run.wait(1.4);
    assert!(run.board("Opening.since") < 0.0);
}
