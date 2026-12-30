//! Down there a thing is only there while there is light on it.
use tinderfoot::{
    Run,
    sim::{Found, Pad},
};

const STILL: Pad = Pad {
    x: 0,
    y: 0,
    jump: false,
    dash: false,
    flare: false,
    lantern: false,
    hook: false,
};
const RIGHT: Pad = Pad { x: 1, ..STILL };
const LEFT: Pad = Pad { x: -1, ..STILL };
const DOWN: Pad = Pad { y: -1, ..STILL };

fn there(x: f64, y: f64) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        spark: true,
        great: true,
        ..Found::default()
    };
    let mut run = Run::open_area("under", [x, y + 0.43, 0.0, 0.0], found).unwrap();
    run.hold(STILL);
    run.wait(0.2);
    run
}

/// Whether there is anything drawn there, that has this in it, and that is there to be stood on.
fn is_there(run: &Run, x: f32, y: f32) -> bool {
    (0..)
        .map_while(|i| run.find(&format!("drawn-{i}")))
        .any(|id| {
            let size = run.world.get(id).unwrap().components["sindri.sprite"]["size"].clone();
            let half = |k: usize| (size[k].as_f64().unwrap() - 0.5) / 2.0;
            let [a, b] = run.position(id);
            f64::from((a - x).abs()) < half(0) && f64::from((b - y).abs()) < half(1)
        })
}

fn flare(run: &mut Run, pad: Pad) {
    run.hold(Pad { flare: true, ..pad });
    run.wait(0.05);
    run.hold(pad);
}

/// Along the ground as far as `x`, whichever way that is.
fn on_to(run: &mut Run, x: f32, pad: Pad) {
    let way = if x > run.hare()[0] { 1 } else { -1 };
    for _ in 0..400 {
        if (x - run.hare()[0]) * f32::from(way) <= 0.0 {
            run.hold(STILL);
            return;
        }
        run.hold(Pad { x: way, ..pad });
        run.advance();
    }
    panic!("to {x}: {:?} {}", run.hare(), run.shared("hurts"));
}

/// A jump that comes down at `x` and at a height of `y`, and hurts nobody.
fn leap(run: &mut Run, x: f32, y: f32) {
    let hurts = run.shared("hurts");
    for i in 0..150 {
        let off = x - run.hare()[0];
        run.hold(Pad {
            x: i8::from(off > 0.3) - i8::from(off < -0.3),
            jump: true,
            ..STILL
        });
        run.advance();
        if i > 6 && run.shared("grounded") > 0.5 {
            break;
        }
    }
    run.hold(STILL);
    run.wait(0.1);
    let at = run.hare();
    assert!(run.shared("hurts") < hurts + 0.5, "{x} {y}: {at:?}");
    assert!(
        run.shared("grounded") > 0.5 && (at[1] - y).abs() < 0.9 && (at[0] - x).abs() < 2.0,
        "{x} {y}: {at:?}"
    );
}

/// Turns that way, and lets a flare go to see what there is; and then over to it.
fn light_and_leap(run: &mut Run, x: f32, y: f32) {
    let way = if x > run.hare()[0] { RIGHT } else { LEFT };
    flare(run, way);
    run.hold(STILL);
    run.wait(0.25);
    leap(run, x, y);
    // What is in the lantern comes back a little at a time.
    run.wait(0.8);
}

fn lights_the_lamp(run: &mut Run) {
    flare(run, Pad { y: 1, ..STILL });
    run.hold(STILL);
    run.wait(0.4);
}

#[test]
fn there_is_floor_where_there_is_light_and_for_a_little_after() {
    let mut run = there(74.0, 60.0);
    assert!(!is_there(&run, 68.5, 59.5));
    on_to(&mut run, 71.2, STILL);
    run.wait(0.3);
    assert!(is_there(&run, 68.5, 59.5) && !is_there(&run, 62.5, 59.5));
    flare(&mut run, LEFT);
    run.hold(STILL);
    run.wait(0.3);
    assert!(is_there(&run, 62.5, 59.5), "a flare gets further");
    run.wait(5.0);
    assert!(is_there(&run, 68.5, 59.5), "the lantern does for this");
    assert!(!is_there(&run, 62.5, 59.5), "and that has gone again");
}

#[test]
fn the_road_is_gone_along_from_lamp_to_lamp() {
    let mut run = there(72.0, 60.0);
    on_to(&mut run, 61.7, STILL);
    light_and_leap(&mut run, 55.5, 61.0);
    leap(&mut run, 50.6, 60.0);
    lights_the_lamp(&mut run);
    leap(&mut run, 46.0, 63.0);
    leap(&mut run, 52.0, 66.0);
    leap(&mut run, 47.8, 69.0);
    assert!((run.board("Ink.carried") - 1.0).abs() < 0.1);
    on_to(&mut run, 45.4, STILL);
    run.wait(1.0);
    for (x, y) in [(38.5, 63.0), (31.5, 63.0), (24.5, 62.0), (17.0, 62.0)] {
        light_and_leap(&mut run, x, y);
    }
    on_to(&mut run, 12.6, STILL);
    run.wait(1.0);
    assert!(run.flag("whole_road") && !run.flag("places_whole"));
    // It has no need of a light now.
    run.wait(6.0);
    assert!(is_there(&run, 7.0, 61.5) && is_there(&run, 17.0, 61.5));
}

#[test]
fn a_covered_lantern_takes_away_the_wall_and_the_floor_as_well() {
    let mut run = there(77.0, 30.0);
    run.hold(LEFT);
    run.wait(1.5);
    run.hold(STILL);
    assert!(run.hare()[0] > 72.0, "it is in the way");
    run.hold(DOWN);
    run.wait(1.4);
    on_to(&mut run, 69.4, DOWN);
    run.wait(0.4);
    on_to(&mut run, 62.0, STILL);
    run.wait(0.5);
    assert!(run.hare()[1] > 30.0, "{:?}", run.hare());
    run.hold(DOWN);
    run.wait(3.0);
    run.hold(STILL);
    assert!(run.hare()[1] < 23.0, "{:?}", run.hare());
    assert!((run.board("Ink.carried") - 2.0).abs() < 0.1);
    on_to(&mut run, 56.6, STILL);
    leap(&mut run, 49.6, 24.0);
    lights_the_lamp(&mut run);
    for (x, y) in [(44.8, 27.0), (49.0, 30.0), (44.0, 33.0)] {
        leap(&mut run, x, y);
    }
    on_to(&mut run, 42.6, STILL);
    for (x, y) in [(37.0, 33.0), (31.0, 34.0), (25.0, 34.0), (18.6, 34.0)] {
        light_and_leap(&mut run, x, y);
    }
    on_to(&mut run, 10.4, STILL);
    run.wait(1.0);
    assert!(run.flag("whole_kitchen"));
    assert!(run.shared("hurts") < 0.5);
}

/// Up a wall that is only there by light, with claws, and on to the top of it.
fn up_the_wall(run: &mut Run, top: f32) {
    for i in 0..600 {
        run.hold(Pad {
            jump: i % 24 < 16,
            ..RIGHT
        });
        run.advance();
        if run.hare()[1] > top + 0.6 {
            run.hold(STILL);
            run.wait(0.05);
            leap(run, 169.0, top);
            return;
        }
    }
    panic!("{:?}", run.hare());
}

#[test]
fn the_school_is_up_between_two_walls() {
    let mut run = there(154.0, 74.0);
    on_to(&mut run, 166.6, STILL);
    run.wait(0.4);
    assert!(is_there(&run, 169.0, 80.0));
    up_the_wall(&mut run, 86.0);
    leap(&mut run, 163.0, 86.0);
    run.wait(0.6);
    assert!(
        (run.board("Ink.carried") - 3.0).abs() < 0.1,
        "{:?}",
        run.hare()
    );
    leap(&mut run, 169.0, 86.0);
    light_and_leap(&mut run, 176.0, 84.0);
    lights_the_lamp(&mut run);
    leap(&mut run, 181.5, 82.0);
    leap(&mut run, 186.4, 80.0);
    light_and_leap(&mut run, 191.5, 78.0);
    on_to(&mut run, 202.0, STILL);
    run.wait(1.0);
    assert!(run.flag("whole_school"));
}

#[test]
fn the_well_is_gone_down_by_letting_go_of_each_lid() {
    let mut run = there(106.0, 30.0);
    on_to(&mut run, 107.4, STILL);
    for (x, y) in [(112.0, 32.0), (117.0, 34.0), (122.0, 36.0), (127.4, 37.0)] {
        light_and_leap(&mut run, x, y);
    }
    lights_the_lamp(&mut run);
    light_and_leap(&mut run, 133.4, 40.0);
    light_and_leap(&mut run, 138.4, 43.0);
    light_and_leap(&mut run, 143.4, 46.0);
    on_to(&mut run, 149.4, STILL);
    run.wait(0.3);
    on_to(&mut run, 153.6, STILL);
    run.wait(0.6);
    assert!(run.hare()[1] > 41.0, "{:?}", run.hare());
    run.hold(DOWN);
    run.wait(3.2);
    assert!(run.hare()[1] < 33.0, "{:?}", run.hare());
    run.hold(STILL);
    run.wait(0.4);
    assert!((run.board("Ink.carried") - 4.0).abs() < 0.1);
    on_to(&mut run, 170.0, STILL);
    lights_the_lamp(&mut run);
    on_to(&mut run, 192.0, STILL);
    run.wait(1.0);
    assert!(run.flag("whole_well"));
    // And up again by what the lamp keeps.
    on_to(&mut run, 181.0, STILL);
    for (x, y) in [
        (176.4, 35.0),
        (170.6, 38.0),
        (176.0, 41.0),
        (170.6, 44.0),
        (167.0, 46.0),
    ] {
        leap(&mut run, x, y);
    }
}

fn whole(places: &[&'static str]) -> Vec<(&'static str, sindri_core::SaveValue)> {
    places
        .iter()
        .map(|p| (*p, sindri_core::SaveValue::Flag(true)))
        .collect()
}

#[test]
fn whoever_was_nobody_is_somebody_and_they_all_come_to_the_fire() {
    let mut run = there(88.0, 8.0);
    run.saved_before(&whole(&["whole_road", "whole_kitchen", "whole_school"]));
    run.wait(0.5);
    run.hold(RIGHT);
    run.wait(1.5);
    assert!(run.hare()[0] < 92.0, "it is shut: {:?}", run.hare());
    let mut run = there(88.0, 8.0);
    run.saved_before(&whole(&[
        "whole_road",
        "whole_kitchen",
        "whole_school",
        "whole_well",
        "places_whole",
    ]));
    run.wait(0.5);
    on_to(&mut run, 119.0, STILL);
    on_to(&mut run, 125.4, STILL);
    assert!(!run.flag("company_lit"));
    flare(&mut run, RIGHT);
    run.wait(1.0);
    assert!(run.flag("company_lit"));
}

#[test]
fn it_is_nearer_each_time_it_is_looked_at_and_hurts_nobody() {
    let off = |run: &Run| run.board("White.near");
    let look = |run: &mut Run, way: Pad| {
        run.hold(way);
        run.wait(0.06);
        run.hold(STILL);
        run.wait(0.6);
    };
    let mut run = there(50.0, 60.0);
    look(&mut run, RIGHT);
    run.wait(6.0);
    let far = off(&run);
    assert!(far > 15.0, "{far}");
    run.wait(4.0);
    assert!((off(&run) - far).abs() < 0.1, "it does nothing by itself");
    look(&mut run, LEFT);
    assert!((off(&run) - far).abs() < 1.0, "nor while nobody looks");
    look(&mut run, RIGHT);
    let nearer = off(&run);
    assert!(nearer < far - 2.5, "{nearer}");
    // Until it is here; and then it has what it was after.
    for _ in 0..3 {
        look(&mut run, LEFT);
        look(&mut run, RIGHT);
    }
    assert!(off(&run) < 0.1);
    assert!(run.board("Ink.taken") > 0.5);
    assert!(run.shared("hurts") < 0.5);
    // A flare is too much for it.
    let mut run = there(50.0, 60.0);
    look(&mut run, RIGHT);
    run.wait(6.0);
    for _ in 0..2 {
        look(&mut run, LEFT);
        look(&mut run, RIGHT);
    }
    assert!(off(&run) > 3.0);
    flare(&mut run, RIGHT);
    run.hold(STILL);
    run.wait(0.6);
    assert!(off(&run) < 0.1);
    assert!(run.board("Ink.taken") < 0.1);
}
