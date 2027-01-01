//! Those nobody remembers, in each of their shapes, and whoever they have got
//! into: each tells what it is about to do, can be got out of the way of, and
//! takes more than one hit.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const FOUND: Found = Found {
    flare: true,
    dash: false,
    claws: false,
    spark: false,
    coat: false,
    blue: false,
    throw: false,
    great: false,
    hook: false,
    burrow: false,
    wicks: false,
    fires: false,
    lit: false,
    friends: false,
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

fn there(area: &str, x: f64, floor: f64) -> Run {
    let mut run = Run::open_area(area, [x, floor + 0.43, 0.0, 0.0], FOUND).unwrap();
    run.wait(0.1);
    run
}

/// The one of a kind that is nearest to the hare.
fn nearest(run: &Run, kind: &str) -> String {
    let [x, y] = run.hare();
    (0..60)
        .map(|i| format!("{kind}-{i}"))
        .filter(|name| run.find(name).is_some())
        .min_by(|a, b| {
            let off = |name: &str| (at(run, name)[0] - x).hypot(at(run, name)[1] - y);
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

/// What it is doing, as it is drawn.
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

fn toward(run: &Run, name: &str) -> i8 {
    if at(run, name)[0] < run.hare()[0] {
        -1
    } else {
        1
    }
}

/// Goes up to it, and flares once.
fn up_to_and_flare(run: &mut Run, name: &str, far: f32) {
    for _ in 0..240 {
        let x = toward(run, name);
        if (at(run, name)[0] - run.hare()[0]).abs() < far {
            for _ in 0..2 {
                run.hold(Pad {
                    x,
                    flare: true,
                    ..STILL
                });
                run.advance();
            }
            run.hold(STILL);
            return;
        }
        step(run, Pad { x, ..STILL });
    }
    panic!("never near {name}");
}

#[test]
fn ooze_comes_up_where_somebody_stands_and_not_where_nobody_does() {
    // Up on the step it cannot get at anybody, and it goes on looking.
    let mut run = there("road", 244.0, 25.0);
    let ooze = nearest(&run, "ooze");
    run.wait(3.0);
    assert!(!hurt(&run) && at(&run, &ooze)[0] < 250.0);
    // Down where it is, and no further.
    let mut run = there("road", 251.0, 24.0);
    until(&mut run, &ooze, "gather");
    assert!(!hurt(&run));
    run.wait(0.9);
    assert!(hurt(&run));
    // And out of the way, once it has drawn itself in: soft after that, twice.
    let mut run = there("road", 251.0, 24.0);
    for left in [false, true] {
        until(&mut run, &ooze, "gather");
        for _ in 0..26 {
            step(&mut run, Pad { x: -1, ..STILL });
        }
        until(&mut run, &ooze, "spent");
        assert!(!hurt(&run));
        up_to_and_flare(&mut run, &ooze, 1.9);
        run.wait(0.3);
        assert_eq!(gone(&run, &ooze), left);
    }
    assert!(!hurt(&run));
}

#[test]
fn the_crawler_goes_along_the_roof_and_lets_go_over_whoever_stops() {
    let mut run = there("road", 206.0, 8.0);
    let crawler = nearest(&run, "crawler");
    until(&mut run, &crawler, "stare");
    assert!(at(&run, &crawler)[1] > 15.0);
    until(&mut run, &crawler, "fall");
    assert!((at(&run, &crawler)[0] - run.hare()[0]).abs() < 2.0 && !hurt(&run));
    run.wait(0.8);
    assert!(hurt(&run));

    // Its head has come round: that is the time to be somewhere else. And then it is flat on its face.
    let mut run = there("road", 206.0, 8.0);
    let mut hits = 0;
    while !gone(&run, &crawler) {
        until(&mut run, &crawler, "stare");
        run.wait(0.1);
        let way = if run.hare()[0] > 214.0 { -1 } else { 1 };
        for _ in 0..600 {
            if doing(&run, &crawler) == "down" {
                break;
            }
            let away = (at(&run, &crawler)[0] - run.hare()[0]).abs() < 4.5;
            step(
                &mut run,
                Pad {
                    x: if away { way } else { 0 },
                    ..STILL
                },
            );
        }
        assert!(!hurt(&run), "after {hits}");
        up_to_and_flare(&mut run, &crawler, 2.2);
        hits += 1;
        run.wait(0.3);
        assert!(hits < 6);
    }
    assert_eq!(hits, 3);
}

/// As somebody would who knows it by now: over it as it springs, in under its arms, and a flare when it is done.
fn fight(run: &mut Run, wolf: &str, mut seen: impl FnMut(&str)) -> bool {
    let mut under = 1;
    for _ in 0..60 * 60 {
        let does = doing(run, wolf);
        seen(&does);
        if run.flag("wolf_bells") {
            return true;
        }
        let off = (at(run, wolf)[0] - run.hare()[0]).abs();
        let to = toward(run, wolf);
        let pad = match does.as_str() {
            "crouch" | "open-crouch" => {
                under = to;
                STILL
            }
            "spring" | "open-spring" => Pad { x: under, ..STILL },
            "lash-back" => Pad { x: -to, ..STILL },
            "skid" | "open-skid" | "slack" if off > 1.9 => Pad { x: to, ..STILL },
            "skid" | "open-skid" | "slack" => Pad {
                x: to,
                flare: run.shared("flaring") < 0.5,
                ..STILL
            },
            _ => STILL,
        };
        step(run, pad);
    }
    false
}

#[test]
fn the_wolf_bursts_open_halfway_and_is_itself_when_the_last_of_it_is_off() {
    let mut run = there("bells", 184.6, 22.0);
    let wolf = nearest(&run, "wolf");
    let mut told = Vec::new();
    let done = fight(&mut run, &wolf, |does| {
        if told.last().map(String::as_str) != Some(does) {
            told.push(does.to_string());
        }
    });
    assert!(done, "{told:?}");
    // It crouches before it springs, draws its arms back before they come down, and bursts only once.
    let before = |what: &str, first: &str| {
        for (i, does) in told.iter().enumerate() {
            if does == what {
                assert_eq!(told[i - 1], first, "{told:?}");
            }
        }
    };
    before("spring", "crouch");
    before("open-spring", "open-crouch");
    before("lash", "lash-back");
    assert!(told.iter().any(|does| does == "lash"), "{told:?}");
    assert_eq!(told.iter().filter(|does| *does == "tear").count(), 1);
    // And then it is a wolf, and nobody is hurt by that.
    let was = run.shared("hurts");
    run.wait(2.0);
    for _ in 0..90 {
        let x = toward(&run, &wolf);
        step(&mut run, Pad { x, ..STILL });
    }
    assert!((run.shared("hurts") - was).abs() < 0.5 && !gone(&run, &wolf));
}

#[test]
fn a_wolf_comes_down_on_whoever_stands_still() {
    let mut run = there("bells", 186.5, 21.0);
    let wolf = nearest(&run, "wolf");
    until(&mut run, &wolf, "crouch");
    assert!(!hurt(&run));
    until(&mut run, &wolf, "skid");
    assert!(hurt(&run));
}

#[test]
fn a_wolf_that_has_been_let_go_of_stays_so() {
    let mut run = there("bells", 172.0, 22.0);
    run.saved_before(&[("wolf_bells", SaveValue::Flag(true))]);
    let wolf = nearest(&run, "wolf");
    while at(&run, &wolf)[0] - run.hare()[0] > 1.0 {
        step(&mut run, Pad { x: 1, ..STILL });
    }
    run.wait(4.0);
    assert!(!hurt(&run) && ["sit", "howl"].contains(&doing(&run, &wolf).as_str()));
}
