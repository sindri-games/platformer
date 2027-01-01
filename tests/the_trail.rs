//! What came to the miller's dog has gone by everything that was warm on the way there, and can be seen to have.
use sindri_core::SaveValue::Flag;
use tinderfoot::{
    Run,
    sim::{Found, Pad},
};

fn at(area: &str, x: f64, y: f64, before: &[&'static str]) -> Run {
    let found = Found {
        flare: true,
        ..Found::default()
    };
    let mut run = Run::open_area(area, [x, y + 0.43, 0.0, 0.0], found).unwrap();
    run.saved_before(&before.iter().map(|n| (*n, Flag(true))).collect::<Vec<_>>());
    run.wait(0.3);
    run
}

/// All the black in a place: its name, where it is, how much of it is there, and what it is doing.
fn black(run: &Run) -> Vec<(String, [f32; 2], f64, String)> {
    (0..99)
        .map(|i| format!("black-{i}"))
        .map_while(|name| {
            let one = run.find(&name)?;
            let of = &run.world.get(one).unwrap().components;
            let here = of["sindri.sprite"]["shader_params"][0].as_f64().unwrap();
            let doing = of["sindri.animation.sprite"]["playing"].as_str().unwrap();
            let [x, y, ..] = run.position(one);
            Some((name, [x, y], here, doing.to_owned()))
        })
        .collect()
}

#[test]
fn long_ago_it_was_in_the_wood_and_it_has_only_just_been_at_the_dog() {
    for (_, [x, y], here, doing) in black(&at("bells", 62.0, 33.0, &[])) {
        let waits = x > 180.0;
        assert!(here > 0.9 && (waits || y > 40.0 || doing == "dry"));
    }
    let mill = black(&at(
        "mill",
        7.0,
        5.0,
        &["met_dog", "met_husk", "escaped_dog"],
    ));
    assert!(mill.iter().all(|(.., doing)| doing == "still"));
    // It ends there.
    let last = mill.iter().map(|(_, [x, _], ..)| *x).fold(0.0, f32::max);
    assert!((29.0..34.0).contains(&last), "{last}");
    assert!(mill.iter().all(|(_, [_, y], ..)| *y < 10.0));
    // And once the dog is well there is nobody to have been by.
    let after = black(&at(
        "mill",
        7.0,
        5.0,
        &["met_dog", "met_husk", "escaped_dog", "warmed_dog"],
    ));
    assert!(after.iter().all(|(.., doing)| doing == "dry"));
}

#[test]
fn it_goes_off_a_door_with_what_was_keeping_the_door() {
    let on = |run: &Run, from: f32, to: f32| -> Vec<f64> {
        let there: Vec<_> = black(run)
            .into_iter()
            .filter(|(_, [x, y], ..)| (from..to).contains(x) && *y > 30.0)
            .map(|(.., here, _)| here)
            .collect();
        assert!(!there.is_empty());
        there
    };
    let cold = at("wick", 82.0, 29.0, &[]);
    let mut lit = at("wick", 82.0, 29.0, &["fire_2"]);
    lit.wait(4.0);
    for (from, to, open) in [
        (86.0, 88.0, true),
        (144.0, 146.0, false),
        (184.0, 186.0, false),
    ] {
        assert!(on(&cold, from, to).iter().all(|here| *here > 0.9));
        assert!(on(&lit, from, to).iter().all(|here| (*here < 0.1) == open));
    }
}

#[test]
fn it_does_nothing_to_anybody_and_a_flare_takes_it() {
    let mut run = at("still", 65.0, 4.0, &[]);
    let near = |run: &Run| {
        black(run)
            .into_iter()
            .filter(|(_, [x, _], ..)| (x - 65.0).abs() < 1.0)
            .map(|(.., here, _)| here)
            .next()
            .unwrap()
    };
    let warmth = run.shared("warmth");
    run.wait(2.0);
    assert!(near(&run) > 0.9 && run.shared("hurts") < 0.5 && warmth - run.shared("warmth") < 0.5);
    run.hold(Pad {
        flare: true,
        ..Pad::default()
    });
    run.wait(1.5);
    assert!(near(&run) < 0.1, "{}", near(&run));
}
