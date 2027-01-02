//! Down where the fire was, the lantern fills by itself, and runs over.
use sindri_core::SaveValue::{Flag, Number};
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

fn before(x: f64, y: f64) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        throw: true,
        great: true,
        ..Found::default()
    };
    Run::open_area("core", [x, y + 0.43, 0.0, 0.0], found).unwrap()
}

fn down_there(x: f64, y: f64) -> Run {
    let mut run = before(x, y);
    run.wait(0.3);
    run
}

fn throws(run: &mut Run, x: i8) {
    run.hold(Pad { x, ..STILL });
    run.advance();
    run.hold(Pad {
        lantern: true,
        ..STILL
    });
    run.wait(0.1);
    run.hold(STILL);
    run.wait(0.9);
}

#[test]
fn whoever_does_nothing_boils_over() {
    let mut run = down_there(134.0, 65.0);
    let warm = run.shared("warmth");
    run.wait(12.0);
    assert!(run.board("Heat.burst") > 0.5);
    assert!(run.shared("warmth") < warm - 0.5);
    let [x, y] = run.hare();
    assert!(
        (x - 134.0).abs() < 1.0 && y > 64.0,
        "it is left where it was, not at {x}, {y}"
    );
}

#[test]
fn whoever_throws_it_away_does_not() {
    let mut run = down_there(134.0, 65.0);
    let warm = run.shared("warmth");
    for _ in 0..18 {
        throws(&mut run, 0);
    }
    assert!(run.board("Heat.burst") < 0.5);
    assert!((run.shared("warmth") - warm).abs() < 0.01);
    assert!(
        run.shared("fire") > 3.0,
        "there is always another: {}",
        run.shared("fire")
    );
}

#[test]
fn it_is_quiet_where_it_is_cold() {
    // At the top, where there is so much of it that nobody has to stand close.
    let mut run = down_there(119.0, 80.0);
    run.wait(20.0);
    assert!(run.board("Heat.burst") < 0.5 && run.board("Heat.over") < 0.01);
    let half = run.shared("fire_most") * 0.5;
    assert!((run.shared("fire") - half).abs() < 0.1);
}

/// Three embers to a bowl, and three bowls to the door.
#[test]
fn a_door_opens_for_bowls_that_have_had_enough() {
    let mut run = before(63.5, 18.0);
    run.saved_before(&[("bowl_20_0", Number(3.0)), ("bowl_20_2", Number(3.0))]);
    run.wait(0.3);
    for fed in 1..=3_i8 {
        assert!(!run.flag("bowls_20"), "after {}", fed - 1);
        throws(&mut run, -1);
        let had = run.number("bowl_20_1");
        assert!((had - f64::from(fed)).abs() < 0.01, "{had} after {fed}");
        run.wait(1.6);
    }
    assert!(run.flag("bowls_20"));
}

#[test]
fn with_its_own_ember_a_lantern_fills_anywhere() {
    let fire = |own: bool| {
        let found = Found {
            flare: true,
            throw: true,
            ..Found::default()
        };
        let mut run = Run::open_area("frost", [74.0, 30.43, 0.0, 0.0], found).unwrap();
        run.saved_before(&[("own_ember", Flag(own))]);
        run.wait(0.3);
        throws(&mut run, 0);
        let before = run.shared("fire");
        run.wait(5.0);
        run.shared("fire") - before
    };
    assert!(fire(false).abs() < 0.01);
    assert!((fire(true) - 1.0).abs() < 0.15);
}

#[test]
fn it_is_there_to_be_found_and_only_once() {
    let mut run = down_there(20.0, 12.0);
    run.hold(Pad { x: -1, ..STILL });
    run.wait(0.4);
    run.hold(STILL);
    run.wait(3.0);
    assert!(run.flag("own_ember"));
    let ember = run.find("ember").unwrap();
    assert!(run.position(ember)[1] < -100.0);
}

/// Or nobody would get out by it with a full one.
#[test]
fn the_wind_blows_it_off() {
    let mut run = before(86.0, 13.0);
    run.saved_before(&[("old_20_0", Flag(true))]);
    run.wait(0.3);
    let warm = run.shared("warmth");
    run.set_board("Heat.over", 0.9);
    for _ in 0..80 {
        run.wait(0.1);
        if run.shared("leaving") > 0.5 {
            break;
        }
    }
    assert!(run.hare()[1] > 80.0, "{:?}", run.hare());
    assert!(run.board("Heat.over") < 0.01);
    assert!((run.shared("warmth") - warm).abs() < 0.01);
}

/// The first time, there is ice in the way up, and the wind holds a hare against it.
#[test]
fn a_great_flare_opens_the_way_up_from_below() {
    let mut run = before(86.0, 85.0);
    run.wait(1.5);
    assert!(run.hare()[1] < 92.0, "{:?}", run.hare());
    assert!(!run.flag("old_20_0"));
    run.stick(0.0, 1.0);
    run.wait(0.1);
    run.hold(Pad {
        lantern: true,
        ..STILL
    });
    run.stick(0.0, 1.0);
    run.wait(0.2);
    run.hold(STILL);
    run.wait(0.5);
    assert!(run.flag("old_20_0"), "{:?}", run.hare());
}
