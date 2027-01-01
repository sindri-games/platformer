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
    // The room begins at 188, and a tile and a half of its own wall is seen.
    assert!((wall[0] + 60.0 - 186.5).abs() < 0.1, "{wall:?}");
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

/// From one to the next what is seen slides over, and it is never dark in between.
#[test]
fn it_slides_from_one_to_the_next() {
    let mut run = road(226.0, 8.43);
    run.wait(0.6);
    let from = run.board("Cell.left");
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    let mut on_the_way = 0;
    let mut was = from;
    for _ in 0..90 {
        run.advance();
        let left = run.board("Cell.left");
        assert!((left - was).abs() < 5.0, "from {was} to {left} at once");
        if left > from + 1.0 && left < 225.0 {
            on_the_way += 1;
        }
        was = left;
    }
    assert!((run.board("Cell.now") - 2.0).abs() < 0.01, "in the well");
    assert!((was - 226.5).abs() < 0.1, "{was}");
    assert!(on_the_way > 10, "{on_the_way}");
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
    let mut run = road(59.5, 14.43);
    run.wait(0.3);
    assert!(run.flag(lamp));
    // Looked at from as far off, it burns.
    go(&mut run, 1, 64.5);
    go(&mut run, -1, 64.4);
    assert!(run.flag(lamp));
    go(&mut run, 1, 68.0);
    assert!(!run.flag(lamp) && run.flag("lamp_failed"));
    let mut run = road(59.5, 14.43);
    run.saved_before(&[("lamp_failed", sindri_core::SaveValue::Flag(true))]);
    run.wait(0.3);
    go(&mut run, 1, 68.0);
    assert!(run.flag(lamp), "twice");
}
