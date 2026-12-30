//! The houses of Hearthwick are frozen shut, each until there is a fire in it.
use sindri_core::SaveValue;
use tinderfoot::{
    Run,
    sim::{Found, Pad},
};

/// Beside the hole in the clockmaker's floor, and off to the door on that side.
fn at_the_clockmakers(lit: &[&str], x: i8) -> f32 {
    let found = Found {
        flare: true,
        ..Found::default()
    };
    let from = if x < 0 { 146.6 } else { 151.0 };
    let mut run = Run::open_area("wick", [from, 34.43, 0.0, 0.0], found).unwrap();
    for fire in lit {
        run.saved_before(&[(fire, SaveValue::Flag(true))]);
    }
    run.wait(2.0);
    run.hold(Pad {
        x,
        ..Pad::default()
    });
    run.wait(1.0);
    let [at, up] = run.hare();
    assert!(up > 34.0, "fell at {at}");
    at
}

#[test]
fn a_house_opens_for_the_fire_that_is_its_own() {
    for other in [&[][..], &["fire_1", "fire_2"]] {
        let shut = [-1, 1].map(|x| at_the_clockmakers(other, x));
        assert!(
            shut[0] > 146.0 && shut[1] < 156.0,
            "{shut:?} with {other:?}"
        );
    }
    let open = [-1, 1].map(|x| at_the_clockmakers(&["fire_3"], x));
    assert!(open[0] < 144.0 && open[1] > 158.0, "{open:?}");
}
