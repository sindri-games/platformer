//! The second way from the Bell Wood to Hearthwick: under the brook and the
//! school, the way the children went when the snow was over the doors.

use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

fn there(area: &str, x: f64, floor: f64) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        ..Found::default()
    };
    let mut run = Run::open_area(area, [x, floor + 0.43, 0.0, 0.0], found).unwrap();
    run.wait(0.3);
    run
}

/// Goes one way until it is somewhere else, and where it comes in there.
fn goes_on(run: &mut Run, x: i8, to: &str) -> [f32; 2] {
    for _ in 0..60 * 5 {
        run.hold(Pad {
            x,
            ..Pad::default()
        });
        run.advance();
        if run.scene() == format!("{to}.scene") {
            run.hold(Pad::default());
            run.wait(0.2);
            return run.hare();
        }
    }
    panic!("not in {to}, but {:?}", run.hare());
}

#[test]
fn the_ice_in_the_bank_holds_a_hare_and_a_dash_goes_through() {
    for dash in [false, true] {
        let mut run = there("bells", 153.0, 8.0);
        run.hold(Pad {
            x: -1,
            dash,
            ..Pad::default()
        });
        run.wait(0.3);
        let x = run.hare()[0];
        assert_eq!(x < 150.0, dash, "{x}");
    }
}

#[test]
fn it_goes_from_the_wood_under_the_school_and_into_the_cellar() {
    let mut run = there("bells", 199.0, 13.0);
    let [x, y] = goes_on(&mut run, 1, "school");
    assert!(x < 4.0 && (14.0..15.0).contains(&y), "{x} {y}");

    let mut run = there("school", 122.0, 1.0);
    let [x, y] = goes_on(&mut run, 1, "wick");
    assert!(x < 4.0 && (13.0..14.0).contains(&y), "{x} {y}");
}

#[test]
fn and_back_again() {
    let mut run = there("wick", 3.0, 13.0);
    let [x, y] = goes_on(&mut run, -1, "school");
    assert!(x > 124.0 && (1.0..2.0).contains(&y), "{x} {y}");

    let mut run = there("school", 3.0, 14.0);
    let [x, y] = goes_on(&mut run, -1, "bells");
    assert!(x > 200.0 && (13.0..14.0).contains(&y), "{x} {y}");
}
