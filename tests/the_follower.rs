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

/// It has been seen, and got by.
const PASSED: [&str; 2] = ["tall_seen", "tall_passed"];

fn tall(run: &Run) -> [f32; 2] {
    run.position(run.find("tall").unwrap())
}

/// As it is the first time, with nothing but a jump.
fn first_time(x: f64, y: f64, before: &[&'static str]) -> Run {
    let mut run = Run::open_area("road", [x, y, 0.0, 0.0], Found::default()).unwrap();
    run.saved_before(&before.iter().map(|n| (*n, Flag(true))).collect::<Vec<_>>());
    run.wait(0.2);
    run
}

#[test]
fn a_lamp_is_put_out_where_it_can_be_seen_from_over_the_brook() {
    let mut run = first_time(32.5, 17.43, &["lamp_9_1"]);
    let warmth = run.shared("warmth");
    run.wait(1.2);
    assert!((tall(&run)[0] - 24.0).abs() < 4.0, "{:?}", tall(&run));
    assert!(run.flag("lamp_9_1"), "it was not seen to come");
    run.wait(1.5);
    assert!(!run.flag("lamp_9_1") && run.flag("tall_seen"));
    assert!((run.shared("warmth") - warmth).abs() < 0.1);
    run.wait(3.0);
    assert!(tall(&run)[0] > 50.0, "it stays there");
}

#[test]
fn it_stands_in_the_way_and_reaches_for_whoever_comes_up_to_it() {
    let mut run = first_time(50.4, 12.43, &["tall_seen"]);
    run.wait(1.5);
    assert!((tall(&run)[0] - 55.5).abs() < 0.1);
    let warmth = run.shared("warmth");
    go(&mut run, 1, 51.6);
    run.wait(0.6);
    assert!((run.shared("warmth") - warmth).abs() < 0.1, "not told");
    run.wait(0.8);
    assert!(run.shared("warmth") < warmth - 0.5);
}

#[test]
fn a_lit_lamp_is_what_it_wants_more_and_then_the_way_is_open() {
    let mut run = first_time(50.6, 12.43, &["tall_seen"]);
    run.wait(1.0);
    let warmth = run.shared("warmth");
    go(&mut run, -1, 50.0);
    run.wait(0.7);
    assert!(run.flag("lamp_9_2"));
    go(&mut run, 1, 57.0);
    assert!(tall(&run)[0] < 50.0, "{:?}", tall(&run));
    for jump in [true, false] {
        run.hold(Pad {
            x: 1,
            jump,
            ..Pad::default()
        });
        run.wait(0.3);
    }
    run.hold(Pad::default());
    run.wait(4.0);
    assert!(!run.flag("lamp_9_2"));
    assert!(run.flag("tall_passed"), "{:?}", run.hare());
    assert!((run.shared("warmth") - warmth).abs() < 0.1);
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
    // And nobody's feet are heard before it has been seen whose they are.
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
    let mut run = road(51.0, 12.43, &["tall_passed", "lamp_failed", "lamp_ahead"]);
    go(&mut run, 1, 57.0);
    assert!(feet(&run).is_empty());
}

#[test]
fn whoever_looks_over_the_edge_is_gone_when_it_is_looked_at() {
    let there = |run: &Run| {
        let one = run.find("peeks").unwrap();
        seen(run, "peeks") && run.world.get(one).unwrap().transform_3d.unwrap().scale[1] > 0.9
    };
    let mut run = road(131.0, 15.43, &[]);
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
    // Once everybody down there is somebody again, nobody comes.
    let mut run = road(131.0, 15.43, &["known_white"]);
    go(&mut run, 1, 134.0);
    run.wait(2.0);
    assert!(!there(&run));
}
