//! Those that belong to one place each: what they do is told first, and each
//! can be got out of the way of, and warmed.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const FOUND: Found = Found {
    flare: true,
    dash: true,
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
    run.wait(0.1);
    run
}

/// The nearest of a kind to the hare, by name, and where it is.
fn nearest(run: &Run, kind: &str) -> (String, [f32; 2]) {
    let [x, y] = run.hare();
    (0..40)
        .filter_map(|i| {
            let name = format!("{kind}-{i}");
            let at = run.position(run.find(&name)?);
            Some((name, at))
        })
        .min_by(|a, b| {
            let off = |[at_x, at_y]: [f32; 2]| (at_x - x).hypot(at_y - y);
            off(a.1).total_cmp(&off(b.1))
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

/// Holds something for so many steps, and lets go.
fn hold(run: &mut Run, steps: u32, pad: Pad) {
    run.hold(pad);
    for _ in 0..steps {
        run.advance();
    }
    run.hold(STILL);
}

fn flare(run: &mut Run, x: i8, y: i8) {
    hold(
        run,
        2,
        Pad {
            x,
            y,
            flare: true,
            ..STILL
        },
    );
}

#[test]
fn a_heap_shakes_before_it_leaps_and_is_warmed_when_it_lands() {
    let mut run = there("frost", 74.0, 30.0);
    let (heap, home) = nearest(&run, "heap");
    run.wait(1.0);
    // It has seen the hare, and is only shaking.
    assert!((at(&run, &heap)[0] - home[0]).abs() < 0.2 && !hurt(&run));
    // Off, out from under it, and back once it is down.
    let mut most: f32 = 0.0;
    run.hold(Pad { x: 1, ..STILL });
    for step in 0..60 {
        if step == 28 {
            run.hold(STILL);
        }
        run.advance();
        most = most.max(at(&run, &heap)[1] - home[1]);
    }
    run.hold(STILL);
    assert!(most > 1.0, "it never leapt");
    assert!(!hurt(&run));
    for _ in 0..60 {
        let off = at(&run, &heap)[0] - run.hare()[0];
        if off.abs() < 1.6 {
            break;
        }
        hold(&mut run, 1, Pad { x: -1, ..STILL });
    }
    let before = at(&run, &heap)[0];
    flare(&mut run, -1, 0);
    run.wait(0.4);
    // Thrown back, half of the cold off it, and no danger to anybody for a moment.
    assert!(!gone(&run, &heap) && at(&run, &heap)[0] < before - 0.8);
    assert!((thawed(&run, &heap) - 0.5).abs() < 0.01 && !hurt(&run));
    // And then it is off again, at whoever did it.
    up_to_and_flare(&mut run, &heap);
    run.wait(0.3);
    assert!(
        gone(&run, &heap),
        "{:?} and {:?}",
        at(&run, &heap),
        run.hare()
    );
}

/// How much of the cold is off it, as it is drawn.
fn thawed(run: &Run, name: &str) -> f64 {
    let foe = run.world.get(run.find(name).expect(name)).unwrap();
    let sprite = &foe.components["sindri.sprite"];
    sprite["shader_params"][0].as_f64().unwrap()
}

/// Goes at it until it is near enough, and flares once.
fn up_to_and_flare(run: &mut Run, name: &str) {
    for _ in 0..240 {
        let off = at(run, name)[0] - run.hare()[0];
        let way = if off < 0.0 { -1 } else { 1 };
        if off.abs() < 1.9 {
            flare(run, way, 0);
            return;
        }
        hold(run, 1, Pad { x: way, ..STILL });
    }
    panic!("never near {name}");
}

#[test]
fn a_frostling_takes_two_and_a_kindled_flare_is_no_slower() {
    for kindled in [false, true] {
        let mut run = Run::open_area("mill", [80.4, 16.43, 0.0, 0.0], FOUND).unwrap();
        run.saved_before(&[("kindled_flare", SaveValue::Flag(kindled))]);
        run.wait(0.1);
        let (foe, _) = nearest(&run, "frostling");
        up_to_and_flare(&mut run, &foe);
        run.wait(0.15);
        let off = if kindled { 0.75 } else { 0.5 };
        assert!((thawed(&run, &foe) - off).abs() < 0.01, "{kindled}");
        // One flare is one hit, for as long as it burns; and it was pushed.
        let back = (at(&run, &foe)[0] - run.hare()[0]).abs();
        assert!(back > 2.0 && !gone(&run, &foe), "{back}");
        run.wait(0.3);
        up_to_and_flare(&mut run, &foe);
        run.wait(0.3);
        assert!(gone(&run, &foe) && !hurt(&run));
    }
}

#[test]
fn a_frostling_is_a_way_over_and_not_gone_for_being_landed_on() {
    let mut run = there("mill", 80.4, 16.0);
    let (foe, _) = nearest(&run, "frostling");
    let mut bounced = 0;
    let mut was: f64 = 0.0;
    for _ in 0..400 {
        // Over it, whichever way it goes, and down.
        let off = at(&run, &foe)[0] - run.hare()[0];
        let x = if off.abs() < 0.15 {
            0
        } else {
            i8::from(off > 0.0) * 2 - 1
        };
        run.hold(Pad {
            x,
            jump: run.shared("vy") > 0.0 || run.shared("grounded") > 0.5,
            ..STILL
        });
        run.advance();
        let thawed = thawed(&run, &foe);
        if thawed > was {
            bounced += 1;
            assert!((thawed - was - 0.25).abs() < 0.01, "{thawed}");
            assert!(run.shared("vy") > 5.0);
            was = thawed;
        }
        if bounced == 2 {
            break;
        }
    }
    assert!(
        bounced == 2 && !gone(&run, &foe) && !hurt(&run),
        "{bounced}"
    );
}

#[test]
fn what_hangs_there_falls_behind_whoever_goes_by_and_on_whoever_stops() {
    // Straight on past under it, and it comes down where the hare was.
    let mut run = there("hollow", 117.0, 22.0);
    run.hold(Pad { x: 1, ..STILL });
    let (hanger, home) = nearest(&run, "hanger");
    let mut fell = false;
    for _ in 0..90 {
        run.advance();
        fell |= at(&run, &hanger)[1] < home[1] - 1.0;
        if run.hare()[0] > 128.0 {
            run.hold(STILL);
        }
    }
    assert!(fell && !hurt(&run), "{fell}");
    // Under it and no further, and it does not.
    let mut run = there("hollow", 124.3, 22.0);
    run.wait(1.5);
    assert!(hurt(&run));
}

#[test]
fn the_shadow_under_the_ice_comes_up_where_somebody_stands() {
    let mut run = there("still", 44.0, 4.0);
    let (pike, _) = nearest(&run, "pike");
    let mut out = 0;
    for _ in 0..60 * 8 {
        run.advance();
        if at(&run, &pike)[1] > 5.0 {
            out += 1;
        }
    }
    assert!(out > 0 && hurt(&run), "{out}");
    // Never standing still, nobody is there when it does.
    let mut run = there("still", 44.0, 4.0);
    let (mut way, mut out) = (1, 0);
    for step in 0..60 * 12 {
        let shadow = at(&run, &pike);
        let off = shadow[0] - run.hare()[0];
        if run.hare()[0] > 66.0 {
            way = -1;
        } else if run.hare()[0] < 30.0 {
            way = 1;
        }
        run.hold(Pad {
            x: way,
            jump: off.abs() < 2.5 && step % 50 < 22,
            ..STILL
        });
        run.advance();
        out += i32::from(shadow[1] > 5.0);
    }
    assert!(!hurt(&run), "{out}");
}

/// Somewhere after the mountain has walked, so that those who wait for that are about.
fn later(area: &str, x: f64, floor: f64) -> Run {
    let mut run = Run::open_area(area, [x, floor + 0.43, 0.0, 0.0], FOUND).unwrap();
    run.saved_before(&[("woken", SaveValue::Flag(true))]);
    run.wait(0.1);
    run
}

#[test]
fn the_cat_only_comes_while_nobody_looks() {
    let mut run = later("wick", 232.0, 34.0);
    let (cat, _) = nearest(&run, "cat");
    // Turned to it, for as long as anybody likes.
    hold(&mut run, 1, Pad { x: 1, ..STILL });
    run.wait(0.4);
    let was = at(&run, &cat);
    run.wait(2.0);
    assert!((at(&run, &cat)[0] - was[0]).abs() < 0.1, "it moved");
    // And away. It is nearer by the time the hare looks round, and stops again.
    hold(&mut run, 1, Pad { x: -1, ..STILL });
    run.wait(0.8);
    let near = at(&run, &cat);
    assert!(near[0] < was[0] - 1.5, "{near:?}");
    hold(&mut run, 1, Pad { x: 1, ..STILL });
    run.wait(1.0);
    assert!((at(&run, &cat)[0] - near[0]).abs() < 0.6 && !hurt(&run));
    // Never looking is another matter.
    hold(&mut run, 1, Pad { x: -1, ..STILL });
    run.wait(3.0);
    assert!(hurt(&run));
}

#[test]
fn the_goat_paws_the_ground_and_can_be_let_by() {
    let mut run = there("peak", 124.0, 46.0);
    let (goat, home) = nearest(&run, "goat");
    run.wait(0.9);
    assert!((at(&run, &goat)[0] - home[0]).abs() < 0.2, "no warning");
    let mut passed = false;
    for _ in 0..120 {
        let off = at(&run, &goat)[0] - run.hare()[0];
        run.hold(Pad {
            jump: off > 0.0 && off < 4.4 || !passed && run.shared("grounded") < 0.5,
            ..STILL
        });
        run.advance();
        passed |= off < -1.0;
        if passed && run.shared("grounded") > 0.5 {
            break;
        }
    }
    assert!(passed && !hurt(&run), "{passed}");
}

#[test]
fn the_owl_goes_for_where_it_heard_somebody() {
    // Standing still, nobody is there at all.
    let mut run = later("bells", 164.0, 22.0);
    let (owl, home) = nearest(&run, "owl");
    run.wait(6.0);
    assert!(
        (at(&run, &owl)[1] - home[1]).abs() < 0.1,
        "it heard nothing"
    );
    // Running, it hears; and whoever has gone on by then is not where it looks.
    let mut flew = false;
    for step in 0..60 * 8 {
        run.hold(Pad {
            x: if step / 70 % 2 == 0 { -1 } else { 1 },
            ..STILL
        });
        run.advance();
        flew |= at(&run, &owl)[1] < home[1] - 2.0;
    }
    assert!(flew, "it never flew");
}

#[test]
fn a_drop_swells_then_stands_where_it_fell_and_goes() {
    let mut run = there("drip", 40.0, 77.0);
    let (drop, home) = nearest(&run, "drop");
    let mut fell = 0.0;
    for step in 0..60 * 6 {
        run.advance();
        if at(&run, &drop)[1] < home[1] - 0.2 {
            fell = f64::from(step) / 60.0;
            break;
        }
    }
    assert!(fell > 1.0, "{fell}");
    run.wait(0.5);
    assert!(hurt(&run));
    // Stood clear of, it does nothing, and is gone again.
    let mut run = there("drip", 41.4, 77.0);
    run.wait(8.0);
    assert!(!hurt(&run));
}

#[test]
fn a_hill_gets_up_and_comes_along_and_sleeps_once_it_is_warm() {
    let mut run = there("lay", 225.5, 11.0);
    let (hill, home) = nearest(&run, "hill");
    // It opens its eyes first, and is where it was.
    run.wait(1.2);
    assert!((at(&run, &hill)[0] - home[0]).abs() < 0.2 && !hurt(&run));
    run.wait(1.2);
    assert!(at(&run, &hill)[0] < home[0] - 0.5, "it comes along");
    // Its back is good to land on, whatever it is doing.
    let off = at(&run, &hill)[0] - run.hare()[0];
    assert!(off > 1.2, "{off}");
    flare(&mut run, 1, 0);
    run.wait(0.4);
    let lies = at(&run, &hill);
    assert!(lies[1] > 0.0, "it is never gone");
    run.wait(2.0);
    assert!(
        (at(&run, &hill)[0] - lies[0]).abs() < 0.05,
        "it is asleep where it was warmed"
    );
    // The hare can sit down in it, and nothing comes of that.
    while run.hare()[0] < lies[0] - 0.2 {
        hold(&mut run, 1, Pad { x: 1, ..STILL });
    }
    run.wait(0.3);
    assert!(!hurt(&run));
    hold(
        &mut run,
        14,
        Pad {
            jump: true,
            ..STILL
        },
    );
    let mut most: f32 = 0.0;
    for _ in 0..90 {
        run.advance();
        most = most.max(run.hare()[1] - lies[1]);
    }
    assert!(most > 4.4, "thrown {most} up off its back");
}
