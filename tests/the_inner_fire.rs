//! What is in the hare's lantern: what fills it, and what it is for.

use sindri_core::SaveValue::Number;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const STILL: Pad = Pad {
    x: 0,
    y: 0,
    jump: false,
    dash: false,
    flare: false,
    lantern: false,
    hook: false,
};
const LANTERN: Pad = Pad {
    lantern: true,
    ..STILL
};

fn there(area: &str, x: f64, y: f64) -> Run {
    let found = Found {
        flare: true,
        ..Found::default()
    };
    Run::open_area(area, [x, y, 0.0, 0.0], found).unwrap()
}

/// On its feet by a hearth, once hurt, with so much to burn.
fn hurt(fire: f32) -> Run {
    let mut run = there("crossing", 27.0, 40.43);
    run.wait(0.2);
    run.set_board("Run.warmth", 2.0);
    run.set_board("Run.fire", fire);
    run
}

fn is(run: &Run, name: &str, much: f32) -> bool {
    (run.shared(name) - much).abs() < 0.01
}

#[test]
fn standing_still_with_the_lantern_held_mends_one_warmth() {
    let mut run = hurt(5.0);
    run.hold(LANTERN);
    run.wait(0.9);
    assert!(is(&run, "warmth", 2.0) && is(&run, "fire", 5.0));
    run.wait(0.4);
    assert!(is(&run, "warmth", 3.0) && is(&run, "fire", 1.0));
    // Warm through, there is nothing to mend.
    run.set_board("Run.fire", 12.0);
    run.wait(1.5);
    assert!(is(&run, "fire", 12.0));
}

#[test]
fn it_goes_on_mending_for_as_long_as_there_is_fire() {
    let mut run = hurt(8.0);
    run.set_board("Run.warmth", 1.0);
    run.hold(LANTERN);
    run.wait(2.4);
    assert!(is(&run, "warmth", 3.0) && is(&run, "fire", 0.0));
}

#[test]
fn it_costs_nothing_to_stop_and_takes_a_whole_bar() {
    for (fire, pad) in [
        (3.0, LANTERN),
        (12.0, Pad { x: 1, ..LANTERN }),
        (
            12.0,
            Pad {
                jump: true,
                ..LANTERN
            },
        ),
        (12.0, STILL),
    ] {
        let mut run = hurt(fire);
        run.hold(LANTERN);
        run.wait(0.7);
        // It lets go, or goes, or there was never enough.
        run.hold(pad);
        run.wait(0.4);
        assert!(is(&run, "warmth", 2.0) && is(&run, "fire", fire), "{pad:?}");
    }
}

#[test]
fn a_foe_that_is_warmed_gives_some_back() {
    let mut run = there("frost", 74.0, 30.43);
    run.wait(0.1);
    run.set_board("Run.fire", 0.0);
    // A heap of snow, asleep: from beside it.
    let heap = (0..9)
        .filter_map(|i| run.find(&format!("heap-{i}")))
        .min_by(|a, b| {
            let off = |e| (run.position(e)[0] - 74.0).abs();
            off(*a).total_cmp(&off(*b))
        })
        .expect("a heap");
    for step in 0..240 {
        let off = run.position(heap)[0] - run.hare()[0];
        if run.position(heap)[1] < 0.0 {
            break;
        }
        run.hold(Pad {
            x: if off.abs() > 1.4 {
                i8::from(off > 0.0) * 2 - 1
            } else {
                0
            },
            flare: step % 24 < 3,
            ..STILL
        });
        run.advance();
    }
    assert!(run.position(heap)[1] < 0.0, "it was never warmed");
    // A little for each hit, and a little more for the one that lets it out.
    assert!(is(&run, "fire", 3.0), "{}", run.shared("fire"));
}

/// Over the ember on the stair at the Crossing, on the way down past it.
fn past_an_ember(fire: f32, taken_after: Option<f64>) -> f32 {
    let mut run = there("crossing", 9.5, 51.5);
    let mut saved = vec![("rests", Number(3.0))];
    if let Some(rest) = taken_after {
        saved.push(("ember_2_1", Number(rest)));
    }
    run.saved_before(&saved);
    run.advance();
    run.set_board("Run.fire", fire);
    run.wait(1.0);
    run.shared("fire") - fire
}

#[test]
fn an_ember_fills_a_bar_and_is_back_after_a_rest() {
    assert!((past_an_ember(0.0, None) - 4.0).abs() < 0.01);
    // Taken since the last rest, and before it.
    assert!(past_an_ember(0.0, Some(3.0)).abs() < 0.01);
    assert!((past_an_ember(0.0, Some(2.0)) - 4.0).abs() < 0.01);
    // It is left for when there is room for it.
    assert!(past_an_ember(12.0, None).abs() < 0.01);
}

/// On a flat, with something to throw and somewhere for it to go.
fn thrower(area: &str, x: f64, y: f64) -> Run {
    let found = Found {
        flare: true,
        throw: true,
        great: false,
        hook: false,
        burrow: false,
        wicks: false,
        ..Found::default()
    };
    Run::open_area(area, [x, y, 0.0, 0.0], found).unwrap()
}

fn tap(run: &mut Run) {
    run.hold(LANTERN);
    run.wait(0.05);
    run.hold(STILL);
}

#[test]
fn a_tap_throws_an_ember_and_costs_a_bar() {
    let mut run = thrower("watch", 63.8, 50.43);
    run.wait(0.3);
    tap(&mut run);
    run.wait(0.1);
    assert!(is(&run, "fire", 8.0));
    // One at a time.
    tap(&mut run);
    run.wait(0.1);
    assert!(is(&run, "fire", 8.0));
    // And with less than a bar, none.
    run.wait(2.0);
    run.set_board("Run.fire", 3.0);
    tap(&mut run);
    run.wait(0.1);
    assert!(is(&run, "fire", 3.0));
}

#[test]
fn hurt_a_tap_still_throws_and_holding_still_mends() {
    let mut run = thrower("watch", 63.8, 50.43);
    run.wait(0.3);
    run.set_board("Run.warmth", 2.0);
    tap(&mut run);
    run.wait(0.2);
    assert!(is(&run, "fire", 8.0) && is(&run, "warmth", 2.0));
    run.wait(1.0);
    run.hold(LANTERN);
    run.wait(1.2);
    run.hold(STILL);
    run.wait(0.3);
    assert!(is(&run, "fire", 4.0) && is(&run, "warmth", 3.0));
}

#[test]
fn without_having_found_it_there_is_nothing_to_throw() {
    let mut run = there("watch", 63.8, 50.43);
    run.wait(0.3);
    run.set_board("Run.fire", 12.0);
    tap(&mut run);
    run.wait(0.8);
    assert!(is(&run, "fire", 12.0), "{}", run.shared("fire"));
    assert!(!run.flag("signal_12_1"));
}

/// Lights the bowl from where the hare stands, and has what was in the basket.
fn line(area: &str, from: [f64; 2], way: i8, key: &str, heart: &str, post: f32) {
    let mut run = thrower(area, from[0], from[1]);
    run.wait(0.3);
    run.hold(Pad { x: way, ..STILL });
    run.advance();
    run.hold(STILL);
    run.advance();
    tap(&mut run);
    run.wait(7.0);
    assert!(run.flag(key), "{key} was never lit");
    for _ in 0..180 {
        let off = post - run.hare()[0];
        run.hold(Pad {
            x: if off.abs() > 0.3 {
                i8::from(off > 0.0) * 2 - 1
            } else {
                0
            },
            ..STILL
        });
        run.advance();
    }
    assert!(run.flag(heart), "{heart} is still in its basket");
}

#[test]
fn a_bowl_lit_from_far_off_lets_a_basket_go() {
    line(
        "watch",
        [130.6, 52.43],
        -1,
        "signal_12_0",
        "heart_12_2",
        131.6,
    );
    line("watch", [63.6, 50.43], 1, "signal_12_1", "heart_12_3", 61.5);
    line(
        "bells",
        [106.3, 64.43],
        1,
        "signal_10_0",
        "heart_10_6",
        101.6,
    );
}

#[test]
fn an_ember_warms_a_foe_and_nothing_comes_back() {
    let mut run = thrower("frost", 74.0, 30.43);
    run.wait(0.1);
    let heap = (0..9)
        .filter_map(|i| run.find(&format!("heap-{i}")))
        .min_by(|a, b| {
            let off = |e| (run.position(e)[0] - 74.0).abs();
            off(*a).total_cmp(&off(*b))
        })
        .expect("a heap");
    for _ in 0..4 {
        if run.position(heap)[1] < 0.0 {
            break;
        }
        // It comes back at whoever threw it, and over them.
        let way = i8::from(run.position(heap)[0] > run.hare()[0]) * 2 - 1;
        run.hold(Pad { x: way, ..STILL });
        run.advance();
        run.hold(STILL);
        run.advance();
        tap(&mut run);
        run.wait(1.2);
    }
    assert!(run.position(heap)[1] < 0.0, "it was never warmed");
    assert!(run.shared("fire") < 9.0, "{}", run.shared("fire"));
}

const GREAT: Pad = Pad { y: 1, ..LANTERN };

/// By the old ice at the foot of the shaft in First Frost, able to do it all.
fn by_old_ice() -> Run {
    let found = Found {
        flare: true,
        dash: true,
        throw: true,
        great: true,
        wicks: false,
        ..Found::default()
    };
    let mut run = Run::open_area("frost", [85.8, 5.43, 0.0, 0.0], found).unwrap();
    run.wait(0.3);
    run
}

fn great(run: &mut Run) {
    run.hold(GREAT);
    run.wait(0.05);
    run.hold(STILL);
    run.wait(0.5);
}

#[test]
fn a_great_flare_opens_old_ice_and_costs_two_bars() {
    let mut run = by_old_ice();
    great(&mut run);
    assert!(is(&run, "fire", 4.0), "{}", run.shared("fire"));
    assert!(run.flag("old_1_0"));
    // And what was in it is there to be had.
    let hearts = run.shared("hearts");
    run.hold(Pad { x: 1, ..STILL });
    run.wait(1.0);
    assert!(is(&run, "hearts", hearts + 1.0));
}

#[test]
fn nothing_less_opens_old_ice() {
    let mut run = by_old_ice();
    for pad in [
        LANTERN,
        Pad {
            flare: true,
            ..STILL
        },
        Pad {
            dash: true,
            x: 1,
            ..STILL
        },
    ] {
        run.hold(pad);
        run.wait(0.05);
        run.hold(STILL);
        run.wait(1.2);
    }
    // Nor is there a great one in less than two bars.
    run.set_board("Run.fire", 7.0);
    great(&mut run);
    assert!(is(&run, "fire", 7.0));
    run.hold(Pad { x: 1, ..STILL });
    run.wait(1.0);
    assert!(!run.flag("old_1_0") && run.shared("x") < 87.0);
}

#[test]
fn a_flask_of_oil_is_a_bar_more_for_good() {
    let mut run = there("still", 36.0, 1.43);
    run.set_board("Run.fire", 2.0);
    run.hold(Pad { x: -1, ..STILL });
    run.wait(0.6);
    assert!(is(&run, "fire_most", 16.0) && is(&run, "fire", 16.0));
    // And in the next place, by what was saved.
    let mut run = there("crossing", 27.0, 40.43);
    run.saved_before(&[("oils", Number(2.0))]);
    run.advance();
    run.wait(0.2);
    assert!(is(&run, "fire_most", 20.0), "{}", run.shared("fire_most"));
}
