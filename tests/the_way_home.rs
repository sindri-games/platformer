//! The other way home from First Frost: down where the heel went through, by the
//! cages, and up the chimney of the works to the mill.

use sindri_core::SaveValue::Flag;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

fn there(area: &str, x: f64, floor: f64, before: &[&'static str]) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        ..Found::default()
    };
    let mut run = Run::open_area(area, [x, floor + 0.43, 0.0, 0.0], found).unwrap();
    run.saved_before(&before.iter().map(|n| (*n, Flag(true))).collect::<Vec<_>>());
    run.wait(0.3);
    run
}

fn walks(run: &mut Run, x: i8, seconds: f32) -> f32 {
    run.hold(Pad {
        x,
        ..Pad::default()
    });
    run.wait(seconds);
    run.hare()[0]
}

#[test]
fn its_heel_went_through_and_a_dash_goes_after() {
    let mut run = there("frost", 12.0, 20.0, &["woken"]);
    run.wait(0.5);
    assert!(run.hare()[1] > 20.0, "the ice holds a hare");
    run.hold(Pad {
        y: -1,
        dash: true,
        ..Pad::default()
    });
    run.wait(0.3);
    // On the first ledge: off that, and out to the left.
    run.hold(Pad::default());
    run.wait(1.0);
    assert!(run.hare()[1] < 17.6, "{:?}", run.hare());
    walks(&mut run, 1, 0.4);
    for _ in 0..60 * 6 {
        run.hold(Pad {
            x: -1,
            ..Pad::default()
        });
        run.advance();
        if run.scene() == "works.scene" {
            return;
        }
    }
    panic!("{:?}", run.hare());
}

#[test]
fn one_cage_comes_down_when_the_other_goes_up_and_they_meet() {
    let mut run = there("works", 158.5, 90.0, &["woken"]);
    let mut meets = f32::INFINITY;
    for _ in 0..60 * 8 {
        run.advance();
        let [low, high] = ["slab-1", "slab-2"].map(|name| run.position(run.find(name).unwrap())[1]);
        assert!((low + high - 213.0).abs() < 1.5, "{low} {high}");
        meets = meets.min(high - low);
    }
    assert!((0.0..1.6).contains(&meets), "{meets}");
}

#[test]
fn it_was_boarded_up_until_the_mountain_walked() {
    for (before, through) in [(&[][..], false), (&["woken"][..], true)] {
        let mut run = there("works", 130.5, 124.0, before);
        run.wait(2.6);
        assert_eq!(walks(&mut run, 1, 1.0) > 134.0, through);
    }
}

#[test]
fn nobody_gets_into_the_works_from_up_there_before_the_furnace_is_lit() {
    for (before, through) in [(&["woken"][..], false), (&["woken", "fire_7"][..], true)] {
        let mut run = there("works", 127.0, 118.0, before);
        run.wait(2.6);
        assert_eq!(walks(&mut run, -1, 1.0) < 123.5, through);
    }
}
