//! The last of those nobody remembers, by themselves, and the last they have
//! got into: the stilts, the veil, the mouths, the bear, the fox, and a heap
//! of snow.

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

fn there(area: &str, x: f64, floor: f64) -> Run {
    let found = Found {
        flare: true,
        ..Found::default()
    };
    let mut run = Run::open_area(area, [x, floor + 0.43, 0.0, 0.0], found).unwrap();
    // None of them is about before the one in the dog.
    run.saved_before(&[("met_husk", sindri_core::SaveValue::Flag(true))]);
    run.wait(0.1);
    run
}

/// The only one of a kind, or the one that is nearest.
fn nearest(run: &Run, kind: &str) -> String {
    let x = run.hare()[0];
    (0..60)
        .map(|i| format!("{kind}-{i}"))
        .filter(|name| run.find(name).is_some())
        .min_by(|a, b| {
            let off = |name: &str| (at(run, name)[0] - x).abs();
            off(a).total_cmp(&off(b))
        })
        .expect(kind)
}

fn at(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).expect(name))
}

fn gone(run: &Run, name: &str) -> bool {
    at(run, name)[1] < -100.0
}

fn hurt(run: &Run) -> bool {
    run.shared("hurts") > 0.5
}

fn doing(run: &Run, name: &str) -> String {
    let one = run.world.get(run.find(name).expect(name)).unwrap();
    one.components["sindri.animation.sprite"]["playing"]
        .as_str()
        .unwrap()
        .to_string()
}

fn until(run: &mut Run, name: &str, does: &str) {
    for _ in 0..600 {
        if doing(run, name) == does {
            return;
        }
        run.advance();
    }
    panic!("{name} never does {does}, but {}", doing(run, name));
}

fn step(run: &mut Run, pad: Pad) {
    run.hold(pad);
    run.advance();
    run.hold(STILL);
}

fn go(run: &mut Run, x: i8, steps: u32) {
    for _ in 0..steps {
        step(run, Pad { x, ..STILL });
    }
}

/// Towards `x`, and a flare that way once it is near enough, every so often.
fn goes_for(run: &mut Run, x: f32, near: f32, steps: u32) {
    let off = x - run.hare()[0];
    let pad = Pad {
        x: if off > 0.0 { 1 } else { -1 },
        flare: off.abs() < near && steps % 20 < 2,
        ..STILL
    };
    step(run, pad);
}

#[test]
fn the_stilts_show_where_a_foot_will_be_and_come_down_when_it_is_hit_twice() {
    let mut run = there("works", 109.0, 25.0);
    let it = nearest(&run, "stilts");
    until(&mut run, &it, "looks");
    run.wait(0.7);
    assert!(!hurt(&run), "it is up there, and waits");
    run.wait(0.5);
    assert!(hurt(&run));
    // From under it in time.
    let mut run = there("works", 109.0, 25.0);
    until(&mut run, &it, "looks");
    run.wait(0.4);
    go(&mut run, 1, 20);
    run.wait(0.3);
    assert!(!hurt(&run));
    // By its feet, and then by all of it.
    let mut run = there("works", 109.0, 25.0);
    let mut down = 0;
    for steps in 0..60 * 60 {
        if gone(&run, &it) {
            assert!(down > 20, "{down}");
            return;
        }
        let low = at(&run, &it)[1] < 26.0;
        down += u32::from(low);
        let x = run.hare()[0];
        let foot = (0..2)
            .map(|k| at(&run, &format!("{it}-foot-{k}")))
            .filter(|foot| foot[1] < 25.1)
            .min_by(|a, b| (a[0] - x).abs().total_cmp(&(b[0] - x).abs()))
            .map_or(x, |foot| foot[0]);
        let to = if low { at(&run, &it)[0] } else { foot };
        goes_for(&mut run, to, 2.0, steps);
    }
    panic!("still up");
}

/// How dark it is.
fn dark(run: &Run, veil: &str) -> f64 {
    let one = run
        .world
        .get(run.find(&format!("{veil}-dark")).unwrap())
        .unwrap();
    one.components["sindri.sprite"]["tint"][3].as_f64().unwrap()
}

#[test]
fn a_veil_is_dark_until_it_is_shaken_off() {
    let under = || {
        let mut run = there("undercroft", 86.4, 8.0);
        let it = nearest(&run, "veil");
        until(&mut run, &it, "on");
        run.wait(0.3);
        assert!(dark(&run, &it) > 0.9 && !hurt(&run));
        (run, it)
    };
    // This way, and that way.
    let (mut run, it) = under();
    for way in [-1, 1, -1, 1, -1] {
        go(&mut run, way, 8);
    }
    run.wait(0.4);
    assert!(dark(&run, &it) < 0.1 && !hurt(&run));
    // Not done anything about, it is cold in there.
    let (mut run, _) = under();
    run.wait(3.0);
    assert!(hurt(&run));
    // A flare, and another as it gets away.
    let (mut run, it) = under();
    step(
        &mut run,
        Pad {
            flare: true,
            ..STILL
        },
    );
    run.wait(0.3);
    assert!(!gone(&run, &it) && !hurt(&run));
    for steps in 0..60 * 20 {
        if gone(&run, &it) {
            return;
        }
        let pad = Pad {
            y: 1,
            flare: steps % 24 < 2,
            ..STILL
        };
        step(&mut run, pad);
    }
    panic!("still there");
}

#[test]
fn the_mouths_call_and_somebody_comes_until_they_stop() {
    let mut run = there("works", 76.0, 4.0);
    let it = nearest(&run, "mouths");
    let others = |run: &Run| {
        (0..3)
            .filter(|k| !gone(run, &format!("{}-{k}", it.replace("mouths", "ooze"))))
            .count()
    };
    assert_eq!(others(&run), 0);
    until(&mut run, &it, "call");
    run.wait(1.5);
    assert_eq!(others(&run), 1);
    // By them, they are nothing much; and then nobody has been called.
    let mut run = there("works", 80.0, 4.0);
    for steps in 0..60 * 20 {
        if gone(&run, &it) {
            break;
        }
        goes_for(&mut run, 84.0, 3.2, steps);
    }
    assert!(gone(&run, &it));
    run.wait(1.0);
    assert_eq!(others(&run), 0);
}

#[test]
fn the_bear_gets_up_and_comes_down_twice_and_then_has_to_rest() {
    let mut run = there("peak", 127.0, 46.0);
    let it = nearest(&run, "bear");
    until(&mut run, &it, "roar");
    until(&mut run, &it, "rear");
    assert!(!hurt(&run), "told first");
    run.wait(1.0);
    assert!(hurt(&run));
    // Only while it gets its breath, and that is six.
    let mut run = there("peak", 127.0, 46.0);
    let mut opened = false;
    let mut told = 0;
    for steps in 0..60 * 90 {
        if run.flag("bear_peak") {
            assert!(opened);
            run.wait(0.5);
            assert_eq!(doing(&run, &it), "sleep");
            return;
        }
        let does = doing(&run, &it);
        opened |= does.starts_with("open-");
        let [x, _] = at(&run, &it);
        let [here, _] = run.hare();
        if does.ends_with("reel") || does == "sleep" {
            goes_for(&mut run, x, 3.2, steps);
            continue;
        }
        told = if does.ends_with("rear") { told + 1 } else { 0 };
        // Out of the way of it, as long as there is anywhere; and then over what it does.
        let away: i8 = if x > here { -1 } else { 1 };
        let pad = Pad {
            x: if here < 122.0 {
                1
            } else if (x - here).abs() < 7.0 {
                away
            } else {
                0
            },
            jump: does.ends_with("swipe") || told > 20,
            ..STILL
        };
        step(&mut run, pad);
    }
    panic!("not let go of: {:?} {:?}", run.hare(), at(&run, &it));
}

#[test]
fn the_fox_comes_up_where_its_tail_does_not_point() {
    let stands = |side: f32| {
        let mut run = there("frost", 115.4, 28.0);
        let it = nearest(&run, "fox");
        until(&mut run, &it, "tail");
        let one = run.world.get(run.find(&it).unwrap()).unwrap();
        let way = one.transform_3d.unwrap().scale[0] * side;
        let mut left = 12;
        while doing(&run, &it) == "tail" {
            left -= 1;
            go(
                &mut run,
                if left > 0 {
                    i8::from(way > 0.0) * 2 - 1
                } else {
                    0
                },
                1,
            );
        }
        run.wait(0.3);
        hurt(&run)
    };
    assert!(!stands(1.0));
    assert!(stands(-1.0));
    let mut run = there("frost", 115.4, 28.0);
    let it = nearest(&run, "fox");
    for steps in 0..60 * 60 {
        if run.flag("fox_frost") {
            run.wait(0.5);
            assert_eq!(doing(&run, &it), "sit");
            return;
        }
        let [x, _] = at(&run, &it);
        goes_for(&mut run, x, 2.0, steps);
    }
    panic!("not let go of");
}

#[test]
fn a_heap_with_somebody_in_it_spills_where_it_lands() {
    let mut run = there("crossing", 43.0, 40.0);
    let it = nearest(&run, "drift");
    until(&mut run, &it, "pant");
    run.wait(0.5);
    let lying = (0..2)
        .filter(|k| doing(&run, &format!("{it}-goo-{k}")) == "lie")
        .count();
    assert_eq!(lying, 2);
}
