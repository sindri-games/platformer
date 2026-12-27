//! What is in the hare's lantern: what fills it, and what it is for.

use platformer::Run;
use platformer::sim::{Found, Pad};
use sindri_core::SaveValue::Number;

const STILL: Pad = Pad {
    x: 0,
    y: 0,
    jump: false,
    dash: false,
    flare: false,
};
const FLARE: Pad = Pad {
    flare: true,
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
fn standing_still_with_the_flare_held_mends_one_warmth() {
    let mut run = hurt(5.0);
    run.hold(FLARE);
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
    run.hold(FLARE);
    run.wait(2.4);
    assert!(is(&run, "warmth", 3.0) && is(&run, "fire", 0.0));
}

#[test]
fn it_costs_nothing_to_stop_and_takes_a_whole_bar() {
    for (fire, pad) in [
        (3.0, FLARE),
        (12.0, Pad { x: 1, ..FLARE }),
        (
            12.0,
            Pad {
                jump: true,
                ..FLARE
            },
        ),
        (12.0, STILL),
    ] {
        let mut run = hurt(fire);
        run.hold(FLARE);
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
    assert!(is(&run, "fire", 2.0), "{}", run.shared("fire"));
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
