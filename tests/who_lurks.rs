//! More of those nobody remembers, by themselves: the swollen one, the bulge,
//! the folded one, and the one like whoever is there.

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

/// Lying where it landed.
fn pools(run: &Run, whose: &str) -> usize {
    (0..6)
        .map(|k| format!("{whose}-goo-{k}"))
        .filter(|goo| !gone(run, goo) && doing(run, goo) == "lie")
        .count()
}

/// It is too full whoever is there, and can be seen to be.
#[test]
fn a_swollen_one_has_enough_to_do_by_itself() {
    let mut run = there("mill", 102.5, 10.0);
    let it = nearest(&run, "swollen");
    let (mut least, mut most, mut pool) = (at(&run, &it)[0], 0.0f32, 0);
    for _ in 0..16 * 60 {
        run.advance();
        let [x, _] = at(&run, &it);
        (least, most) = (least.min(x), most.max(x));
        pool = pool.max(pools(&run, &it));
    }
    assert!(most - least > 3.0, "{least} to {most}");
    assert!(pool > 0 && !hurt(&run));
}

#[test]
fn a_swollen_one_throws_up_where_somebody_stood_and_bursts_when_it_is_over() {
    // Told, and then there is a pool there, and it is not to be stood in.
    let mut run = there("mill", 95.0, 10.0);
    let it = nearest(&run, "swollen");
    until(&mut run, &it, "heave");
    assert!(!hurt(&run));
    until(&mut run, &it, "spit");
    run.wait(1.0);
    assert!(hurt(&run));
    // Three, and it is fuller and fuller; and then it is all over the place, but for whoever went.
    let mut run = there("mill", 92.0, 10.0);
    let mut hits = 0;
    for steps in 0..60 * 20 {
        if doing(&run, &it) == "full" {
            break;
        }
        let off = at(&run, &it)[0] - run.hare()[0];
        let near = off.abs() < 2.4 && steps % 30 < 2;
        hits += u32::from(near && steps % 30 == 0);
        let pad = Pad {
            x: if off > 0.0 { 1 } else { -1 },
            flare: near,
            ..STILL
        };
        step(&mut run, pad);
    }
    assert!(hits >= 3, "{hits}");
    assert_eq!(doing(&run, &it), "full");
    assert!(!gone(&run, &it));
    go(&mut run, 1, 50);
    run.wait(1.0);
    assert!(pools(&run, &it) >= 4, "{}", pools(&run, &it));
    run.wait(5.0);
    assert!(gone(&run, &it) && pools(&run, &it) == 0);
}

#[test]
fn a_bulge_swells_first_and_goes_about_on_the_floor_after_that() {
    let mut run = there("wick", 108.0, 29.0);
    let bulge = nearest(&run, "bulge");
    let ooze = bulge.replace("bulge", "ooze");
    assert!(gone(&run, &ooze));
    run.wait(1.0);
    assert_eq!(doing(&run, &bulge), "hang");
    // Under it, and there it stays.
    go(&mut run, 1, 26);
    until(&mut run, &bulge, "swell");
    assert!(!hurt(&run));
    run.wait(1.4);
    assert!(hurt(&run) && gone(&run, &bulge) && !gone(&run, &ooze));
    // On and out from under it, and it only comes down.
    let mut run = there("wick", 108.0, 29.0);
    go(&mut run, 1, 75);
    run.wait(0.7);
    assert!(!hurt(&run) && gone(&run, &bulge) && !gone(&run, &ooze));
    until(&mut run, &ooze, "slide");
}

#[test]
fn a_folded_one_is_a_stick_for_as_long_as_it_is_looked_at() {
    let mut run = there("harbour", 220.0, 32.0);
    let it = nearest(&run, "folded");
    go(&mut run, 1, 8);
    run.wait(4.0);
    assert_eq!(doing(&run, &it), "lean");
    // And then somebody turns round.
    go(&mut run, -1, 2);
    until(&mut run, &it, "unfold");
    assert!(!hurt(&run));
    run.wait(0.9);
    assert!(hurt(&run));
    // Gone from there, it reaches where nobody is, and is stuck there; and that is three.
    let mut run = there("harbour", 220.0, 32.0);
    go(&mut run, 1, 8);
    for round in 0..3 {
        run.wait(1.2);
        go(&mut run, -1, 2);
        until(&mut run, &it, "unfold");
        go(&mut run, -1, 24);
        until(&mut run, &it, "stuck");
        assert!(!gone(&run, &it), "after {round}");
        for _ in 0..60 {
            if at(&run, &it)[0] - run.hare()[0] < 3.6 {
                break;
            }
            go(&mut run, 1, 1);
        }
        step(
            &mut run,
            Pad {
                x: 1,
                flare: true,
                ..STILL
            },
        );
        go(&mut run, 1, 12);
    }
    run.wait(0.3);
    assert!(gone(&run, &it) && !hurt(&run));
}

#[test]
fn the_one_like_you_goes_where_you_went() {
    let mut run = there("hollow", 100.0, 3.0);
    let it = nearest(&run, "likeyou");
    run.wait(0.5);
    let home = at(&run, &it);
    assert!((home[0] - 108.0).abs() < 0.1);
    // Nearer, and it is down in the ground, and then it is behind.
    let mut went = Vec::new();
    for _ in 0..150 {
        go(&mut run, 1, 1);
        went.push(run.hare()[0]);
        if run.hare()[0] > 112.0 {
            break;
        }
    }
    let behind = went.len() - 1;
    let now = at(&run, &it)[0];
    let steps = behind - went.iter().position(|x| *x >= now - 0.05).unwrap();
    assert!((50..75).contains(&steps), "{steps}");
    assert!(!hurt(&run));
    // Whoever stands still is caught up with.
    run.wait(1.6);
    assert!(hurt(&run));
}

#[test]
fn the_one_like_you_is_nearer_each_time_and_then_it_is_nobody() {
    let mut run = there("hollow", 104.0, 3.0);
    let it = nearest(&run, "likeyou");
    let mut way: i8 = 1;
    let mut hits = 0;
    for steps in 0..60 * 60 {
        if gone(&run, &it) {
            break;
        }
        let x = run.hare()[0];
        if x > 113.0 {
            way = -1;
        } else if x < 102.0 {
            way = 1;
        }
        let [other, _] = at(&run, &it);
        let off = other - x;
        // It comes along behind; round, once it is near, and at it.
        let behind = off * f32::from(way) < 0.0;
        let near = off.abs() < 2.3;
        let pad = if near {
            hits += 1;
            Pad {
                x: if off > 0.0 { 1 } else { -1 },
                flare: steps % 20 < 2,
                ..STILL
            }
        } else if behind && off.abs() < 4.0 {
            STILL
        } else {
            Pad { x: way, ..STILL }
        };
        step(&mut run, pad);
    }
    assert!(gone(&run, &it), "{hits}");
}
