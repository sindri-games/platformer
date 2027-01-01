//! The bell that came down in the ringer's tree, what it kept, and what only
//! opens once the mountain has walked.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

fn there(area: &str, x: f64, y: f64, found: Found) -> Run {
    let mut run = Run::open_area(area, [x, y + 0.43, 0.0, 0.0], found).unwrap();
    run.wait(0.1);
    run
}

fn flare() -> Found {
    Found {
        flare: true,
        ..Found::default()
    }
}

fn at(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).expect(name))
}

#[test]
fn whoever_comes_down_on_it_is_thrown_and_it_goes_over() {
    let mut run = there("bells", 108.0, 20.0, flare());
    assert!(at(&run, "bell-fallen")[1] > 7.9);
    let mut up = 0.0_f32;
    for _ in 0..60 * 4 {
        let before = run.hare()[1];
        run.advance();
        up = up.max(run.hare()[1] - before);
        assert!(run.shared("hurts") < 0.5);
        if run.flag("found_dash") {
            break;
        }
    }
    assert!(up > 0.05, "it bears a hare, as all the bells do: {up}");
    assert!(run.flag("found_dash"), "and there is what it kept");
}

#[test]
fn it_goes_over_for_whoever_walks_into_it_as_well() {
    let mut run = there("bells", 104.0, 8.0, flare());
    run.wait(1.0);
    assert!(!run.flag("found_dash"), "not by itself");
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(1.2);
    assert!(!run.flag("found_dash"), "the bell is still on its way");
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    run.wait(1.2);
    assert!(run.flag("found_dash"));
}

#[test]
fn the_lid_is_on_the_well_until_the_mountain_has_walked() {
    for woken in [false, true] {
        let mut run = there(
            "wick",
            174.0,
            36.0,
            Found {
                dash: true,
                ..flare()
            },
        );
        run.saved_before(&[("woken", SaveValue::Flag(woken))]);
        run.wait(1.5);
        let body = run
            .find("door-6")
            .map(|door| run.position(door)[1])
            .expect("the lid");
        assert_eq!(body > 0.0, !woken);
        assert!(run.hare()[1] > if woken { 32.5 } else { 33.9 });
    }
}
