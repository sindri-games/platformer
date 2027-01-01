//! Somebody comes along the lamp road after the lamps, and after the hare.
use sindri_core::SaveValue::Flag;
use tinderfoot::{
    Run,
    sim::{Found, Pad},
};

fn road(x: f64, y: f64, before: &[&'static str]) -> Run {
    let found = Found {
        flare: true,
        ..Found::default()
    };
    let mut run = Run::open_area("road", [x, y, 0.0, 0.0], found).unwrap();
    run.saved_before(&before.iter().map(|n| (*n, Flag(true))).collect::<Vec<_>>());
    run.wait(0.2);
    run
}

fn go(run: &mut Run, x: i8, to: f32) {
    let mut steps = 0;
    while f32::from(x) * (to - run.hare()[0]) > 0.0 {
        steps += 1;
        assert!(steps < 1200, "stuck at {:?}", run.hare());
        run.hold(Pad {
            x,
            ..Pad::default()
        });
        run.advance();
    }
    run.hold(Pad::default());
    run.advance();
}

fn seen(run: &Run, name: &str) -> bool {
    let one = run.find(name).expect(name);
    let tint = &run.world.get(one).unwrap().components["sindri.sprite"]["tint"];
    tint[3].as_f64().unwrap() > 0.5
}

/// Where the feet are that can be seen.
fn feet(run: &Run) -> Vec<f32> {
    (0..60)
        .map(|i| format!("mark-{i}"))
        .take_while(|name| run.find(name).is_some())
        .filter(|name| seen(run, name))
        .map(|name| run.position(run.find(&name).unwrap())[0])
        .collect()
}

/// A lamp has been seen to go out.
const PASSED: [&str; 1] = ["lamp_blackened"];

/// As it is the first time, with nothing but a jump.
fn first_time(x: f64, y: f64, before: &[&'static str]) -> Run {
    let mut run = Run::open_area("road", [x, y, 0.0, 0.0], Found::default()).unwrap();
    run.saved_before(&before.iter().map(|n| (*n, Flag(true))).collect::<Vec<_>>());
    run.wait(0.2);
    run
}

#[test]
fn a_lamp_goes_black_over_the_brook_and_nobody_is_by_it() {
    let mut run = first_time(32.5, 17.43, &["lamp_9_1"]);
    let warmth = run.shared("warmth");
    run.wait(0.6);
    assert!(run.flag("lamp_9_1"), "it was not seen to fail");
    run.wait(1.5);
    assert!(!run.flag("lamp_9_1") && run.flag("lamp_blackened"));
    assert!(run.flag("black_lamp_9_1") && run.find("tall").is_none());
    assert!((run.shared("warmth") - warmth).abs() < 0.1);
    // It can be lit again, and that is the end of it.
    let mut run = first_time(32.5, 17.43, &["lamp_9_1", "lamp_blackened"]);
    run.wait(3.0);
    assert!(run.flag("lamp_9_1"));
}

#[test]
fn feet_come_along_behind_it_and_stop_when_it_turns_round() {
    let mut run = road(46.8, 12.43, &PASSED);
    assert!(feet(&run).is_empty());
    go(&mut run, 1, 57.0);
    let behind = feet(&run);
    assert!(!behind.is_empty());
    let last = *behind.last().unwrap();
    assert!((49.0..53.5).contains(&last), "not on its heels: {last}");
    // Left to stand there, it is come nearer to, but not up to.
    run.wait(4.0);
    let near = *feet(&run).last().unwrap();
    let off = run.hare()[0] - near;
    assert!(near > last + 1.0 && (1.4..3.2).contains(&off), "{off}");
    // Turned round to, nobody takes another step.
    go(&mut run, -1, 56.8);
    let count = feet(&run).len();
    run.wait(3.0);
    assert_eq!(feet(&run).len(), count);
    // And nobody's feet are heard before there has been a lamp to see go out.
    let mut run = road(51.0, 12.43, &[]);
    go(&mut run, 1, 57.0);
    assert!(feet(&run).is_empty());
}

#[test]
fn the_lamp_goes_out_and_the_next_one_is_lit_by_nobody() {
    let mut run = road(59.8, 14.43, &PASSED);
    run.wait(3.0);
    assert!(run.flag("lamp_9_3") && !run.flag("lamp_9_4"));
    go(&mut run, 1, 66.0);
    assert!(!run.flag("lamp_9_3"));
    // They had come as far as that lamp.
    assert!(*feet(&run).last().unwrap() > 58.0, "{:?}", feet(&run));
    run.wait(1.0);
    assert!(run.flag("lamp_9_4"), "nobody has been near it");
    assert!(seen(&run, "mark-ahead-0") && seen(&run, "mark-ahead-1"));
    // And that is all of it: there is no more of it the next time.
    let mut run = road(
        51.0,
        12.43,
        &["lamp_blackened", "lamp_failed", "lamp_ahead"],
    );
    go(&mut run, 1, 57.0);
    assert!(feet(&run).is_empty());
}

#[test]
fn whoever_looks_over_the_edge_is_gone_when_it_is_looked_at() {
    let there = |run: &Run| {
        let one = run.find("peeks").unwrap();
        seen(run, "peeks") && run.world.get(one).unwrap().transform_3d.unwrap().scale[1] > 0.9
    };
    let mut run = road(131.0, 15.43, &["met_husk"]);
    assert!(!there(&run));
    go(&mut run, 1, 134.0);
    run.wait(2.0);
    assert!(there(&run));
    go(&mut run, -1, 133.8);
    run.wait(0.3);
    assert!(!there(&run) && run.flag("looked_after"));
    assert!(seen(&run, "mark-edge-0"));
    go(&mut run, 1, 134.5);
    run.wait(2.0);
    assert!(!there(&run), "twice");
    // Nobody is seen before the one in the miller's dog, nor once everybody down there is somebody again.
    for before in [&[][..], &["met_husk", "known_white"]] {
        let mut run = road(131.0, 15.43, before);
        go(&mut run, 1, 134.0);
        run.wait(2.0);
        assert!(!there(&run));
    }
}
