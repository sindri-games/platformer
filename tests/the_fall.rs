//! The end of the lookout, before and after the mountain has gone over it, and
//! the way down from there to where it lay.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const TOP: f32 = 96.0;

fn on_the_watch(x: f64) -> Run {
    let found = Found {
        flare: true,
        ..Found::default()
    };
    Run::open_area("watch", [x, 96.43, 0.0, 0.0], found).unwrap()
}

fn right() -> Pad {
    Pad {
        x: 1,
        ..Pad::default()
    }
}

#[test]
fn the_end_of_the_lookout_goes_from_under_it_and_it_is_let_go_in_the_air() {
    // From either end of where it can be standing when it sees it.
    for (x, held) in [(84.0, 0.45), (94.0, 0.05)] {
        let mut run = on_the_watch(x);
        run.wait(0.2);
        run.hold(right());
        run.wait(held);
        run.hold(Pad::default());
        run.wait(31.0);
        assert!((run.hare()[1] - TOP).abs() < 0.6, "{:?}", run.hare());
        assert!(!run.flag("woken") && run.shared("home") > 0.5);
        for _ in 0..60 * 5 {
            run.advance();
            if run.shared("home") < 0.5 {
                break;
            }
        }
        assert!(run.flag("woken"));
        let [at, high] = run.hare();
        assert!(run.shared("home") < 0.5, "it can be steered");
        assert!(high < TOP && at > 101.0, "{at} {high}");
        // Steered, it goes where it is told.
        run.hold(right());
        run.wait(0.5);
        assert!(run.hare()[0] > at + 2.0);
        run.hold(Pad::default());
        run.wait(3.5);
        run.until_in("lay.scene");
        run.wait(4.0);
        assert!(run.shared("grounded") > 0.5 && run.shared("hurts") < 0.5);
        assert!((run.hare()[1] - 36.0).abs() < 2.0, "{:?}", run.hare());
        assert!(run.shared("mist") < 0.01);
        // Up again, by the way in the west: the fog it went down into and came up
        // out of does not lie over everything there.
        let hare = run.find("hare").unwrap();
        let data = run.world.get_mut(hare).unwrap();
        let place = data.transform_3d.as_mut().unwrap();
        place.position[0] = 24.0;
        place.position[1] = 61.0;
        run.until_in("watch.scene");
        run.wait(0.5);
        for sheet in 0..4 {
            let sheet = run.find(&format!("fog-{sheet}")).unwrap();
            let at = run.world.get(sheet).unwrap().transform_3d.unwrap().position;
            assert!(at[1] < -300.0, "{at:?}");
        }
    }
}

#[test]
fn once_it_has_gone_it_stays_gone_and_is_still_a_way_down() {
    let mut run = on_the_watch(84.0);
    run.saved_before(&[("woken", SaveValue::Flag(true))]);
    run.wait(0.3);
    run.hold(right());
    run.wait(1.6);
    // On the shelf under it, with what is left of the lookout.
    assert!(run.hare()[1] < 80.0, "{:?}", run.hare());
    assert!(run.shared("home") < 0.5);
    for _ in 0..60 * 20 {
        run.advance();
        if run.shared("leaving") > 0.5 {
            break;
        }
    }
    assert!(run.shared("leaving") > 0.5, "{:?}", run.hare());
    run.until_in("lay.scene");
}
