//! All those nobody remembers, by what is left of the warmth: they kneel on the ice that shuts it in,
//! and once that is open they are wherever it is cold in there.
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

fn there(area: &str, x: f64, y: f64) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        throw: true,
        great: true,
        ..Found::default()
    };
    let mut run = Run::open_area(area, [x, y + 0.43, 0.0, 0.0], found).unwrap();
    run.wait(0.4);
    run
}

fn at(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).unwrap_or_else(|| panic!("no {name}")))
}

fn flares(run: &mut Run, x: i8) {
    run.hold(Pad {
        x,
        flare: true,
        ..STILL
    });
    run.advance();
    run.hold(STILL);
    run.wait(0.6);
}

#[test]
fn they_care_for_nothing_but_the_ice_and_go_in_when_it_opens() {
    let mut run = there("lay", 194.5, 3.0);
    let warm = run.shared("warmth");
    run.wait(3.0);
    assert!(
        (run.shared("warmth") - warm).abs() < 0.01,
        "nobody is after it"
    );
    assert!((0..10).all(|k| at(&run, &format!("kneels-0-{k}"))[1] > 2.5));
    run.hold(Pad {
        y: 1,
        lantern: true,
        ..STILL
    });
    run.wait(0.3);
    run.hold(STILL);
    run.wait(1.0);
    assert!((0..10).any(|k| at(&run, &format!("kneels-0-{k}"))[1] > 2.5));
    run.wait(6.0);
    assert!((run.shared("warmth") - warm).abs() < 0.01);
    for k in 0..10 {
        assert!(
            at(&run, &format!("kneels-0-{k}"))[1] < -100.0,
            "{k} is left behind"
        );
    }
}

#[test]
fn nobody_is_bothered_outside_and_everybody_turns_round_inside() {
    let mut run = there("core", 146.5, 38.0);
    let warm = run.shared("warmth");
    // Less than it takes to run over.
    run.wait(3.0);
    assert!(
        (run.shared("warmth") - warm).abs() < 0.01,
        "they do not come out"
    );
    let mut run = there("core", 139.0, 38.0);
    let hurts = run.shared("hurts");
    run.wait(0.3);
    assert!(run.shared("hurts") <= hurts, "it is told first");
    run.wait(4.0);
    assert!(run.shared("hurts") > hurts + 0.5, "nobody can rest there");
    assert!(
        (0..3).all(|k| (134.0..144.0).contains(&at(&run, &format!("huddled-2-{k}"))[0])),
        "they stay where it is cold"
    );
}

/// What there is too much of is what they can have least of.
#[test]
fn one_that_is_driven_out_into_the_heat_is_gone_at_once() {
    let mut run = there("core", 141.4, 38.0);
    flares(&mut run, 1);
    run.wait(1.5);
    assert!(
        at(&run, "huddled-2-2")[1] < -100.0,
        "{:?}",
        at(&run, "huddled-2-2")
    );
    assert!(at(&run, "huddled-2-0")[1] > 30.0);
}

#[test]
fn it_is_cold_and_quiet_once_they_have_gone() {
    let mut run = there("core", 105.6, 61.0);
    for _ in 0..12 {
        if at(&run, "huddled-1-0")[1] < 0.0 {
            break;
        }
        let way = if at(&run, "huddled-1-0")[0] > run.hare()[0] {
            1
        } else {
            -1
        };
        run.hold(Pad { x: way, ..STILL });
        run.wait(0.2);
        flares(&mut run, way);
    }
    assert!(
        at(&run, "huddled-1-0")[1] < 0.0,
        "{:?} and {:?}",
        run.hare(),
        at(&run, "huddled-1-0")
    );
    // And then it is a place to rest, like any other.
    let hurts = run.shared("hurts");
    run.hold(STILL);
    run.wait(4.0);
    assert!(run.shared("hurts") <= hurts);
}
