//! What is dug out under a place is rooms, and only the one the hare is in is seen.
use tinderfoot::{
    Run,
    sim::{Found, Pad},
};

fn road(x: f64, y: f64) -> Run {
    let found = Found {
        flare: true,
        ..Found::default()
    };
    Run::open_area("road", [x, y, 0.0, 0.0], found).unwrap()
}

#[test]
fn from_outside_they_are_shut_and_inside_there_is_only_the_one() {
    let mut run = road(184.0, 12.43);
    run.wait(0.3);
    assert!(run.board("Cell.now") < 0.0);
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(1.4);
    run.hold(Pad::default());
    run.wait(0.6);
    assert!((run.board("Cell.now")).abs() < 0.01, "in the store");
    let wall = run.position(run.find("wall-0").unwrap());
    assert!(wall[0] + 60.0 < run.hare()[0] && wall[0] + 60.0 > 188.0);
}

#[test]
fn there_is_no_moment_between_two_of_them_that_is_outside() {
    // Down the hatch, from the store into the low way.
    let mut run = road(211.0, 8.43);
    run.wait(0.3);
    assert!((run.board("Cell.now")).abs() < 0.01);
    let mut run = road(211.0, 6.2);
    // The first step is the one they are told of the place in.
    run.wait(0.05);
    assert!((run.board("Cell.now")).abs() < 0.01, "still in the store");
    for _ in 0..60 {
        run.advance();
        assert!(run.board("Cell.now") >= 0.0, "at {:?}", run.hare());
    }
    assert!((run.board("Cell.now") - 1.0).abs() < 0.01, "in the low way");
}

#[test]
fn a_room_is_known_of_once_it_has_been_in() {
    let mut run = road(200.0, 8.43);
    run.wait(0.4);
    let saves = run.session.saves();
    assert!(saves.has("room_9_0") && !saves.has("room_9_1"));
}

/// Up on the road, there is one lamp that waits until it is not looked at.
#[test]
fn one_lamp_goes_out_behind_it_and_only_once() {
    let mut run = road(54.0, 12.43);
    run.wait(0.2);
    let lamp = "lamp_9_3";
    let go = |run: &mut Run, x: i8, to: f32| {
        while f32::from(x) * (to - run.hare()[0]) > 0.0 {
            run.hold(Pad {
                x,
                ..Pad::default()
            });
            run.advance();
        }
        run.hold(Pad::default());
        run.wait(0.3);
    };
    go(&mut run, 1, 61.0);
    assert!(run.flag(lamp));
    // Looked at from as far off, it burns.
    go(&mut run, 1, 62.4);
    go(&mut run, -1, 62.3);
    assert!(run.flag(lamp));
    go(&mut run, 1, 66.0);
    assert!(!run.flag(lamp) && run.flag("lamp_failed"));
    go(&mut run, -1, 55.0);
    assert!(run.flag(lamp));
    go(&mut run, 1, 67.0);
    assert!(run.flag(lamp), "twice");
}
