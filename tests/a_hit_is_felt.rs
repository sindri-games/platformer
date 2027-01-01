//! Whatever is hit is seen to be: everything stops for a moment, and nothing
//! that was pressed meanwhile is lost. A flare that is no use does neither.

use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const FLARE: Pad = Pad {
    x: 0,
    y: 0,
    jump: false,
    dash: false,
    flare: true,
    ..PAD
};
const PAD: Pad = Pad {
    x: 0,
    y: 0,
    jump: false,
    dash: false,
    flare: false,
    lantern: false,
    hook: false,
};

fn in_the_mill(x: f64, y: f64) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        ..Found::default()
    };
    let mut run = Run::open_area("mill", [x, y + 0.43, 0.0, 0.0], found).unwrap();
    run.wait(0.2);
    run
}

fn holds(run: &Run) -> bool {
    run.board("Blow.hold") > 0.0
}

/// Less cold than there is in one that has been hit once.
fn half_warm(run: &mut Run, name: &str) {
    let foe = run.find(name).expect("a frostling");
    flare_a_frostling(run);
    run.hold(PAD);
    run.wait(0.6);
    assert!(run.position(foe)[1] > 0.0, "one was enough");
}

/// Up to a frostling, facing it, and a flare as soon as it is near enough.
fn flare_a_frostling(run: &mut Run) -> [f32; 2] {
    let foe = run.find("frostling-1").expect("a frostling");
    for _ in 0..600 {
        let [x, _] = run.hare();
        let at = run.position(foe);
        let off = at[0] - x;
        if (1.0..1.6).contains(&off) && run.shared("facing") > 0.0 {
            run.hold(FLARE);
            run.advance();
            run.advance();
            return at;
        }
        // It comes to them.
        run.hold(Pad {
            x: i8::from(run.shared("facing") < 0.0),
            ..PAD
        });
        run.advance();
    }
    panic!("it never came by: {:?} {:?}", run.hare(), run.position(foe));
}

#[test]
fn a_small_one_is_seen_to_be_hit_before_it_is_gone() {
    let mut run = in_the_mill(80.4, 16.0);
    let foe = run.find("frostling-1").expect("a frostling");
    half_warm(&mut run, "frostling-1");
    flare_a_frostling(&mut run);
    assert!(holds(&run), "nothing stopped");
    assert!(run.position(foe)[1] > 0.0, "gone at once");
    run.hold(PAD);
    run.wait(0.25);
    assert!(!holds(&run) && run.position(foe)[1] < 0.0, "still there");
}

#[test]
fn what_is_pressed_while_all_is_still_is_not_lost() {
    let mut run = in_the_mill(80.4, 16.0);
    flare_a_frostling(&mut run);
    assert!(holds(&run));
    let [_, y] = run.hare();
    run.hold(Pad { jump: true, ..PAD });
    run.advance();
    assert!(holds(&run) && (run.hare()[1] - y).abs() < 0.01, "it moved");
    run.wait(0.2);
    assert!(run.hare()[1] > y + 0.8, "the jump was lost");
}

#[test]
fn a_flare_at_nothing_stops_nothing() {
    let mut run = in_the_mill(8.0, 5.0);
    run.hold(FLARE);
    for _ in 0..30 {
        run.advance();
        assert!(!holds(&run));
    }
}
