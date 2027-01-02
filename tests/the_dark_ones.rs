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
    woken: false,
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
    // None of them is about before the one in the miller's dog.
    run.saved_before(&[("met_husk", SaveValue::Flag(true))]);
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
    // Over the brook, and freed before it has as much as looked up.
    let mut run = Run::open_area("bells", [183.5, 22.43, 0.0, 0.0], FOUND).unwrap();
    run.saved_before(&[
        ("wolf_bells", SaveValue::Flag(true)),
        ("met_husk", SaveValue::Flag(true)),
    ]);
    run.wait(0.1);
    let wolf = nearest(&run, "wolf");
    for _ in 0..600 {
        if at(&run, &wolf)[0] - run.hare()[0] <= 1.0 {
            break;
        }
        step(&mut run, Pad { x: 1, ..STILL });
    }
    assert!(
        at(&run, &wolf)[0] - run.hare()[0] <= 1.0,
        "{:?}",
        run.hare()
    );
    run.wait(4.0);
    assert!(!hurt(&run) && ["sit", "howl"].contains(&doing(&run, &wolf).as_str()));
}

/// How much of the hare is left where it was, after so long of trying to go.
fn goes_nowhere(run: &mut Run, steps: u32) -> bool {
    let was = run.hare()[0];
    for _ in 0..steps {
        step(run, Pad { x: 1, ..STILL });
    }
    (run.hare()[0] - was).abs() < 0.2
}

#[test]
fn hands_hold_on_and_do_no_more_than_that() {
    let mut run = there("undercroft", 49.6, 8.0);
    let hands = nearest(&run, "hands");
    until(&mut run, &hands, "reach");
    until(&mut run, &hands, "hold");
    run.wait(0.1);
    assert!(goes_nowhere(&mut run, 40));
    // A flare, whichever way, and it is loose; and another, and they are gone.
    flare(&mut run, 0, 1);
    run.wait(0.2);
    assert!(!goes_nowhere(&mut run, 20) && !gone(&run, &hands));
    until(&mut run, &hands, "wait");
    up_to_and_flare(&mut run, &hands, 1.6);
    run.wait(0.3);
    assert!(gone(&run, &hands) && !hurt(&run));
}

#[test]
fn hands_can_be_got_loose_from_by_trying_and_gone_by_in_time() {
    let mut run = there("undercroft", 49.6, 8.0);
    let hands = nearest(&run, "hands");
    until(&mut run, &hands, "hold");
    let mut steps = 0;
    while doing(&run, &hands) == "hold" {
        steps += 1;
        step(
            &mut run,
            Pad {
                jump: steps % 10 < 5,
                ..STILL
            },
        );
    }
    assert!((20..70).contains(&steps), "{steps}");
    // Whoever does not stop is not held.
    let mut run = there("undercroft", 46.5, 8.0);
    assert!(!goes_nowhere(&mut run, 50) && run.hare()[0] > 51.5 && !hurt(&run));
}

fn flare(run: &mut Run, x: i8, y: i8) {
    for _ in 0..2 {
        run.hold(Pad {
            x,
            y,
            flare: true,
            ..STILL
        });
        run.advance();
    }
    run.hold(STILL);
}

#[test]
fn the_shreds_gather_and_go_through_whoever_stands_there() {
    let mut run = there("school", 64.0, 46.0);
    let shreds = nearest(&run, "shreds");
    for _ in 0..400 {
        run.advance();
        if hurt(&run) {
            break;
        }
    }
    assert!(hurt(&run));
    let [x, y] = at(&run, &shreds);
    assert!((x - run.hare()[0]).hypot(y - run.hare()[1]) < 2.5);
    // A flare when they are near, and they are somewhere else; the third is the last.
    let mut run = there("school", 64.0, 46.0);
    let mut hits = 0;
    for _ in 0..60 * 40 {
        if gone(&run, &shreds) {
            break;
        }
        let [x, y] = at(&run, &shreds);
        let [hare_x, hare_y] = run.hare();
        let (off, up) = (x - hare_x, y - hare_y);
        if off.hypot(up) < 2.2 && run.shared("flaring") < 0.5 {
            let way = |much: f32| {
                if much.abs() < 0.7 {
                    0
                } else if much > 0.0 {
                    1
                } else {
                    -1
                }
            };
            flare(&mut run, way(off), way(up));
            run.wait(0.3);
            hits += 1;
            continue;
        }
        step(&mut run, STILL);
    }
    assert!(gone(&run, &shreds), "{hits}");
    assert!(hits >= 3);
}

/// On the Long Watch, where there are no crows before the mountain has walked.
fn up_there() -> Run {
    let mut run = Run::open_area("watch", [70.5, 96.43, 0.0, 0.0], FOUND).unwrap();
    run.saved_before(&[("woken", SaveValue::Flag(true))]);
    run.wait(0.1);
    run
}

#[test]
fn they_are_only_crows_until_one_of_them_is_not_and_they_come_by_turns() {
    let mut run = up_there();
    let first = nearest(&run, "crows").replace("crows", "crow") + "-0";
    assert!(!hurt(&run));
    until(&mut run, &first, "fly");
    // Standing there, one of them gets there.
    let crows: Vec<String> = (0..5)
        .map(|k| format!("{}{k}", first.strip_suffix('0').unwrap()))
        .collect();
    let mut most = 0;
    for _ in 0..600 {
        run.advance();
        let down = crows
            .iter()
            .filter(|c| doing(&run, &format!("{c}-in")) == "dive")
            .count();
        most = most.max(down);
        if run.shared("hurts") > 1.5 {
            break;
        }
    }
    assert!(hurt(&run) && most == 1, "{most}");
    // Going along, with a flare for whoever comes down, nobody does, and they go one by one.
    let mut run = up_there();
    let mut left = 5;
    for _ in 0..60 * 60 {
        left = crows.iter().filter(|c| !gone(&run, c)).count();
        if left == 0 {
            break;
        }
        let [hare_x, hare_y] = run.hare();
        let near = crows
            .iter()
            .map(|c| (doing(&run, &format!("{c}-in")), at(&run, c)))
            .find(|(does, [x, y])| does == "dive" && (x - hare_x).hypot(y + 0.9 - hare_y) < 2.6);
        if let Some((_, [x, y])) = near {
            let way = |much: f32| i8::from(much > 0.8) - i8::from(much < -0.8);
            flare(&mut run, way(x - hare_x), way(y + 0.9 - hare_y));
        } else {
            run.advance();
        }
    }
    assert_eq!(left, 0);
}

#[test]
fn the_stag_runs_till_the_wall_stops_it_and_that_is_when_to_get_at_it() {
    let mut run = there("still", 146.0, 4.0);
    let stag = nearest(&run, "stag");
    until(&mut run, &stag, "scrape");
    assert!(!hurt(&run));
    until(&mut run, &stag, "stuck");
    assert!(hurt(&run));

    let mut run = there("still", 146.0, 4.0);
    let mut told = Vec::new();
    for steps in 0..60 * 90 {
        if run.flag("stag_still") {
            break;
        }
        let does = doing(&run, &stag);
        if told.last() != Some(&does) {
            told.push(does.clone());
        }
        let off = at(&run, &stag)[0] - run.hare()[0];
        let to = toward(&run, &stag);
        let mid = Pad {
            // Some way off from it, and not up against the wall.
            x: i8::from(off > 6.5) - i8::from(off < -6.5),
            ..STILL
        };
        let pad = match does.as_str() {
            "walk" | "stand" | "scrape" | "open-stand" | "open-scrape" => mid,
            // Up as it comes, and over its back.
            "charge" | "open-charge" => Pad {
                x: to,
                jump: off.abs() < 4.6,
                ..STILL
            },
            // Those arms are to be let come down first: what is open is got at when it backs out.
            "open-stuck" if off.abs() < 4.5 => Pad { x: -to, ..STILL },
            "stuck" | "open-walk" if off.abs() > 2.6 => Pad { x: to, ..STILL },
            "stuck" | "open-walk" | "reel" | "open-reel" => Pad {
                x: to,
                flare: steps % 24 < 2,
                ..STILL
            },
            _ => STILL,
        };
        step(&mut run, pad);
    }
    assert!(run.flag("stag_still"), "{told:?}");
    assert!(told.iter().any(|does| does == "open-charge"), "{told:?}");
    for (i, does) in told.iter().enumerate() {
        if does == "charge" {
            assert_eq!(told[i - 1], "scrape");
        }
    }
    assert!(!gone(&run, &stag));
}

#[test]
fn none_of_them_is_about_before_the_one_in_the_dog() {
    let places = [
        ("road", 251.0, 24.0, "ooze", Some("heap")),
        ("road", 206.0, 8.0, "crawler", None),
        ("bells", 186.5, 21.0, "wolf", Some("heap")),
        ("school", 64.0, 46.0, "shreds", None),
        ("school", 77.0, 8.0, "crawler", Some("heap")),
        ("wick", 108.0, 29.0, "bulge", Some("heap")),
        ("still", 146.0, 4.0, "stag", Some("heap")),
        ("undercroft", 116.0, 8.0, "crawler", Some("hanger")),
        ("undercroft", 205.0, 31.0, "shreds", None),
        ("works", 84.0, 4.0, "mouths", None),
        ("works", 96.0, 52.0, "swollen", Some("drop")),
        ("hollow", 100.0, 3.0, "likeyou", None),
    ];
    for (area, x, floor, who, instead) in places {
        for met in [false, true] {
            let mut run = Run::open_area(area, [x, floor + 0.43, 0.0, 0.0], FOUND).unwrap();
            run.saved_before(&[("met_husk", SaveValue::Flag(met))]);
            run.wait(0.3);
            let is_about = |name: &str| run.world.is_active(run.find(name).unwrap());
            assert_eq!(is_about(&nearest(&run, who)), met, "{who} in {area}");
            if let Some(heap) = instead {
                assert_eq!(is_about(&nearest(&run, heap)), !met, "{heap} in {area}");
            }
        }
    }
}
