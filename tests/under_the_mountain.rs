//! Down there a thing is only there while there is light on it.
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
const RIGHT: Pad = Pad { x: 1, ..STILL };
const DOWN: Pad = Pad { y: -1, ..STILL };

fn there(x: f64, y: f64) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        ..Found::default()
    };
    let mut run = Run::open_area("under", [x, y + 0.43, 0.0, 0.0], found).unwrap();
    run.hold(STILL);
    run.wait(0.2);
    run
}

/// Whether one of the things that are drawn is there to be stood on.
fn is_there(run: &Run, which: usize) -> bool {
    let id = run.find(&format!("drawn-{which}")).unwrap();
    run.position(id)[1] > 0.0
}

fn flare(run: &mut Run, pad: Pad) {
    run.hold(Pad { flare: true, ..pad });
    run.wait(0.05);
    run.hold(pad);
}

/// On as far as `x`, for so long at the most. It says so if the hare has been hurt.
fn on_to(run: &mut Run, x: f32, pad: Pad) {
    let hurts = run.shared("hurts");
    for _ in 0..240 {
        if run.hare()[0] >= x {
            return;
        }
        run.hold(pad);
        run.advance();
    }
    panic!("{:?} {}", run.hare(), run.shared("hurts") - hurts);
}

/// A jump that comes down at `x`, or as near as makes no difference.
fn leap(run: &mut Run, x: f32) {
    let hurts = run.shared("hurts");
    let toward = |run: &Run| {
        let off = x - run.hare()[0];
        i8::from(off > 0.3) - i8::from(off < -0.3)
    };
    for i in 0..120 {
        run.hold(Pad {
            x: toward(run),
            jump: true,
            ..STILL
        });
        run.advance();
        if i > 6 && run.shared("grounded") > 0.5 {
            break;
        }
    }
    run.hold(STILL);
    run.wait(0.1);
    assert!(run.shared("hurts") < hurts + 0.5, "{x}: {:?}", run.hare());
    assert!(run.shared("grounded") > 0.5, "{x}: {:?}", run.hare());
}

#[test]
fn there_is_floor_where_there_is_light_and_for_a_little_after() {
    let mut run = there(8.5, 30.0);
    assert!(!is_there(&run, 0));
    on_to(&mut run, 14.5, RIGHT);
    run.hold(STILL);
    run.wait(0.3);
    assert!(is_there(&run, 0) && !is_there(&run, 1));
    flare(&mut run, RIGHT);
    run.hold(STILL);
    run.wait(0.3);
    assert!(is_there(&run, 1), "a flare gets further");
    run.wait(5.0);
    assert!(is_there(&run, 0) && !is_there(&run, 1), "and it goes again");
}

#[test]
fn a_covered_lantern_takes_the_wall_away_and_the_floor_as_well() {
    let mut run = there(64.5, 35.0);
    run.hold(RIGHT);
    run.wait(1.0);
    assert!(run.hare()[0] < 66.0, "it is in the way");
    run.hold(DOWN);
    run.wait(1.3);
    on_to(&mut run, 68.6, Pad { x: 1, ..DOWN });
    // It is not to come back round whoever is in it, and it does come back.
    run.hold(STILL);
    run.wait(0.4);
    assert!(is_there(&run, 9));
    on_to(&mut run, 81.0, RIGHT);
    run.hold(STILL);
    run.wait(0.5);
    assert!(run.hare()[1] > 35.0, "{:?}", run.hare());
    run.hold(DOWN);
    run.wait(3.0);
    assert!(run.hare()[1] < 23.0, "{:?}", run.hare());
    assert!(run.shared("hurts") < 0.5);
}

#[test]
fn it_can_be_gone_through_and_what_was_lost_put_back() {
    let mut run = there(8.5, 30.0);
    on_to(&mut run, 29.0, RIGHT);
    for x in [35.5, 42.5, 48.0, 52.0, 58.0] {
        flare(&mut run, RIGHT);
        leap(&mut run, x);
    }
    on_to(&mut run, 65.0, RIGHT);
    run.hold(DOWN);
    run.wait(1.4);
    on_to(&mut run, 69.0, Pad { x: 1, ..DOWN });
    on_to(&mut run, 81.0, RIGHT);
    run.hold(DOWN);
    run.wait(3.0);
    assert!(run.board("Ink.carried") > 0.5);
    on_to(&mut run, 91.0, RIGHT);
    leap(&mut run, 97.6);
    flare(&mut run, Pad { y: 1, ..STILL });
    run.hold(STILL);
    run.wait(6.0);
    assert!((12..15).all(|i| is_there(&run, i)), "the lamp keeps it");
    for (x, y) in [(103.0, 27.0), (99.0, 30.0), (103.5, 33.0)] {
        leap(&mut run, x);
        assert!((run.hare()[1] - y).abs() < 0.8, "{x}: {:?}", run.hare());
    }
    for x in [110.0, 116.0, 122.0, 127.0] {
        flare(&mut run, RIGHT);
        run.hold(STILL);
        run.wait(0.2);
        leap(&mut run, x);
    }
    on_to(&mut run, 136.0, RIGHT);
    run.hold(STILL);
    run.wait(6.0);
    assert!(run.board("Ink.put_back") > 0.5);
    assert!((18..23).all(|i| is_there(&run, i)), "it stays now");
}
