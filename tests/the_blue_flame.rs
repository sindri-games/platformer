//! A dash that is nothing but fire: through bars and thorns, once in a while,
//! and never left standing between two bars.

use platformer::Run;
use platformer::sim::{Found, Pad};

fn there(blue: bool, area: &str, x: f64, floor: f64) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        spark: true,
        coat: true,
        blue,
        ..Found::default()
    };
    let mut run = Run::open_area(area, [x, floor + 0.43, 0.0, 0.0], found).unwrap();
    run.wait(0.3);
    run
}

fn dash(run: &mut Run, x: i8, y: i8) {
    run.hold(Pad {
        x,
        y,
        dash: true,
        ..Pad::default()
    });
    run.advance();
    run.advance();
    run.hold(Pad::default());
}

fn hurt(run: &Run) -> bool {
    run.shared("hurts") > 0.5
}

#[test]
fn bars_let_a_flame_in_and_a_hare_never() {
    for (blue, inside) in [(false, false), (true, true)] {
        // The cellar of the inn, behind two tiles of iron.
        let mut run = there(blue, "crossing", 32.6, 26.0);
        dash(&mut run, 1, 0);
        run.wait(1.0);
        assert_eq!(run.hare()[0] > 36.0, inside, "{:?}", run.hare());
        if inside {
            // And they are as shut as they were.
            run.hold(Pad {
                x: -1,
                ..Pad::default()
            });
            run.wait(1.0);
            assert!(run.hare()[0] > 36.0, "{:?}", run.hare());
        }
    }
}

#[test]
fn it_takes_a_second_and_a_half_to_burn_blue_again() {
    let mut run = there(true, "crossing", 12.0, 26.0);
    assert!(run.shared("blue_ready") > 0.5);
    dash(&mut run, 1, 0);
    assert!(run.shared("blue") > 0.5);
    run.wait(0.7);
    dash(&mut run, -1, 0);
    assert!(run.shared("dashing") > 0.5 && run.shared("blue") < 0.5);
    run.wait(0.9);
    assert!(run.shared("blue_ready") > 0.5);
}

#[test]
fn thorns_have_nothing_to_catch() {
    for blue in [false, true] {
        // Three tiles of them, in the lowest of Glass Hollow, from just short of them.
        let mut run = there(blue, "hollow", 49.4, 3.0);
        dash(&mut run, 1, 0);
        let mut caught = false;
        while run.shared("dashing") > 0.5 {
            caught |= hurt(&run);
            run.advance();
        }
        // A hare is stopped by the first of them.
        let far = run.hare()[0] > 51.5;
        assert_eq!((caught, far), (false, blue), "{:?}", run.hare());
        assert!(blue || hurt(&run));
    }
}

#[test]
fn it_is_never_left_between_two_bars() {
    std::thread::scope(|scope| {
        for (x, y) in [(0, -1), (1, -1), (-1, -1)] {
            scope.spawn(move || {
                for step in 0..9 {
                    // On and beside the grate over the bell cellar.
                    let at = 21.0 + f64::from(step) * 0.6;
                    let mut run = there(true, "bells", at, 19.0);
                    dash(&mut run, x, y);
                    run.wait(2.0);
                    let [end_x, end_y] = run.hare();
                    let among = (21.7..25.3).contains(&end_x) && (16.6..18.9).contains(&end_y);
                    assert!(!among, "from {at} by {x}, {y}: {end_x}, {end_y}");
                }
            });
        }
    });
}
