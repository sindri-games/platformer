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
fn iron_is_not_warmed_from_the_front_but_from_underneath() {
    let mut run = there("works", 25.0, 24.0);
    let (clinker, _) = nearest(&run, "clinker");
    let near = |run: &mut Run| {
        for _ in 0..600 {
            let off = at(run, &clinker)[0] - run.hare()[0];
            if off.abs() < 1.9 {
                return;
            }
            let way = if off > 0.0 { 1 } else { -1 };
            hold(run, 1, Pad { x: way, ..STILL });
        }
        panic!("never near it");
    };
    near(&mut run);
    flare(&mut run, 1, 0);
    run.wait(0.2);
    assert!(!gone(&run, &clinker));
    // It is struck, and comes at the hare: over it, down on it, and it is over.
    let mut down = false;
    for step in 0..240 {
        let [x, y] = at(&run, &clinker);
        let off = x - run.hare()[0];
        run.hold(Pad {
            x: if off > 0.15 {
                1
            } else if off < -0.15 {
                -1
            } else {
                0
            },
            jump: off.abs() < 3.0 && step % 40 < 14,
            ..STILL
        });
        run.advance();
        if run.shared("vy") > 11.0 && run.hare()[1] > y + 0.8 && off.abs() < 1.0 {
            down = true;
            break;
        }
    }
    assert!(down, "never trodden on");
    for _ in 0..60 {
        let off = at(&run, &clinker)[0] - run.hare()[0];
        let way = if off > 0.0 { 1 } else { -1 };
        run.hold(Pad {
            x: if off.abs() > 1.0 { way } else { 0 },
            ..STILL
        });
        run.advance();
        if run.shared("grounded") > 0.5 {
            break;
        }
    }
    let off = at(&run, &clinker)[0] - run.hare()[0];
    flare(&mut run, if off > 0.0 { 1 } else { -1 }, 0);
    run.wait(0.1);
    assert!(gone(&run, &clinker), "still shut");
}

#[test]
fn flour_goes_up_and_takes_the_next_sack_with_it() {
    let mut run = there("mill", 128.9, 9.0);
    let sacks: Vec<String> = (0..4)
        .map(|i| format!("sack-{i}"))
        .filter(|name| at(&run, name)[0] > 120.0)
        .collect();
    assert_eq!(sacks.len(), 2);
    // Only once one of them has come hopping up.
    for _ in 0..600 {
        run.advance();
        if run.hare()[0] - at(&run, &sacks[1])[0] < 1.7 {
            break;
        }
    }
    flare(&mut run, -1, 0);
    // There is time to get away from it, and no more than that.
    run.wait(0.2);
    assert!(!gone(&run, &sacks[1]));
    hold(&mut run, 11, Pad { x: 1, ..STILL });
    run.hold(STILL);
    run.wait(1.2);
    assert!(gone(&run, &sacks[0]), "{:?}", at(&run, &sacks[0]));
    assert!(gone(&run, &sacks[1]), "{:?}", at(&run, &sacks[1]));
    assert!(!hurt(&run));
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

/// Somewhere found after the dash, so that those who wait for that are about.
fn later(area: &str, x: f64, floor: f64) -> Run {
    let mut run = Run::open_area(area, [x, floor + 0.43, 0.0, 0.0], FOUND).unwrap();
    run.saved_before(&[("found_dash", SaveValue::Flag(true))]);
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
fn the_other_hare_goes_the_other_way_and_breaks() {
    let mut run = there("hollow", 102.0, 3.0);
    run.wait(1.0);
    let (other, _) = nearest(&run, "mirrored");
    let both = |run: &Run| run.hare()[0] + at(run, &other)[0];
    assert!((both(&run) - 216.0).abs() < 0.2, "{}", both(&run));
    for _ in 0..200 {
        hold(&mut run, 1, Pad { x: 1, ..STILL });
        if run.hare()[0] > 106.9 {
            break;
        }
    }
    assert!((both(&run) - 216.0).abs() < 0.4, "{}", both(&run));
    flare(&mut run, 1, 0);
    run.wait(0.1);
    assert!(gone(&run, &other) && !hurt(&run));
}

#[test]
fn a_kite_can_be_let_go() {
    let mut run = later("watch", 67.6, 96.0);
    let (kite, _) = nearest(&run, "kite");
    let mut low: f32 = 999.0;
    for _ in 0..60 * 12 {
        let [x, y] = at(&run, &kite);
        low = low.min(y);
        let near = (x - run.hare()[0]).abs() < 1.3 && y < 97.9;
        run.hold(Pad {
            y: i8::from(near),
            flare: near,
            ..STILL
        });
        run.advance();
        if y > 104.0 {
            return;
        }
    }
    panic!("still on its string, no lower than {low}");
}

#[test]
fn a_coat_stirs_first_and_only_hugs_who_stays() {
    let mut run = there("undercroft", 101.0, 8.0);
    run.hold(Pad { x: 1, ..STILL });
    run.wait(0.7);
    run.hold(STILL);
    assert!(run.hare()[0] > 105.6 && !hurt(&run), "{:?}", run.hare());
    let mut run = there("undercroft", 104.0, 8.0);
    run.wait(1.2);
    assert!(!hurt(&run), "it did not say so first");
    run.wait(1.0);
    assert!(hurt(&run));
    // And warm, it is a coat.
    let mut run = there("undercroft", 104.0, 8.0);
    flare(&mut run, 1, 1);
    run.wait(4.0);
    assert!(!hurt(&run));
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
            x: if step / 70 % 2 == 0 { 1 } else { -1 },
            ..STILL
        });
        run.advance();
        flew |= at(&run, &owl)[1] < home[1] - 2.0;
    }
    assert!(flew, "it never flew");
}

#[test]
fn the_skates_leap_in_the_middle_and_can_be_let_by_underneath() {
    // Waiting where they leap: they go over.
    let mut run = there("crossing", 35.9, 6.0);
    let (skates, home) = nearest(&run, "skates");
    let mut high: f32 = 0.0;
    for _ in 0..60 * 3 {
        run.advance();
        let [x, y] = at(&run, &skates);
        high = high.max(y - home[1]);
        if x > 38.0 {
            break;
        }
    }
    assert!(high > 1.5 && !hurt(&run), "{high}");
    // Anywhere else they do not.
    let mut run = there("crossing", 30.4, 6.0);
    run.wait(4.0);
    assert!(hurt(&run));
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
fn the_snuffer_claps_where_the_light_was() {
    let mut run = later("road", 60.0, 12.0);
    let (snuffer, _) = nearest(&run, "snuffer");
    run.wait(1.15);
    assert!(!hurt(&run), "it did not aim first");
    run.wait(1.0);
    assert!(hurt(&run));
    // Told, and out from under it: then it is down, and can be warmed.
    let mut run = later("road", 60.0, 12.0);
    let mut aimed = false;
    for step in 0..60 * 6 {
        let [x, y] = at(&run, &snuffer);
        let down = y < 12.6;
        aimed |= step > 50;
        run.hold(Pad {
            x: if down {
                i8::from(x > run.hare()[0]) * 2 - 1
            } else {
                i8::from(aimed && (x - run.hare()[0]).abs() < 1.6)
            },
            flare: down,
            ..STILL
        });
        run.advance();
        if gone(&run, &snuffer) {
            assert!(!hurt(&run));
            return;
        }
    }
    panic!("still there, {:?} {:?}", run.hare(), at(&run, &snuffer));
}

#[test]
fn the_bellows_blow_along_and_swallow_a_flare() {
    let mut run = there("works", 86.5, 4.0);
    let (bellows, _) = nearest(&run, "bellows");
    let from = run.hare()[0];
    run.wait(1.0);
    assert!((run.hare()[0] - from).abs() < 0.1);
    run.wait(1.6);
    assert!(
        run.hare()[0] > from + 2.0 && !hurt(&run),
        "{:?}",
        run.hare()
    );
    // A flare in its face as it draws.
    let mut run = there("works", 85.7, 4.0);
    run.wait(1.2);
    flare(&mut run, -1, 0);
    run.wait(0.2);
    assert!(gone(&run, &bellows));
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

#[test]
fn a_satchel_is_only_open_when_it_has_bitten() {
    // Far off, it is a bag.
    let mut run = there("school", 97.0, 46.0);
    let (bag, home) = nearest(&run, "satchel");
    run.wait(3.0);
    assert!((at(&run, &bag)[0] - home[0]).abs() < 0.1);
    // Near, it rattles; and whoever goes back as it does is not bitten.
    hold(&mut run, 24, Pad { x: -1, ..STILL });
    let mut rattled = 0;
    while (at(&run, &bag)[0] - home[0]).abs() < 0.1 {
        run.advance();
        rattled += 1;
        assert!(rattled < 120, "it never went for anybody");
    }
    assert!(rattled > 20, "it did not say so first: {rattled}");
    // Shut, it is only leather; gaping, it can be warmed.
    let mut run = there("school", 91.8, 46.0);
    flare(&mut run, -1, 0);
    run.wait(0.1);
    assert!(!gone(&run, &bag), "through a shut bag");
    let mut steps = 0;
    while !gone(&run, &bag) {
        let off = at(&run, &bag)[0] - run.hare()[0];
        let shut = (at(&run, &bag)[0] - home[0]).abs() < 0.1;
        // Over it as it comes, and round.
        run.hold(Pad {
            x: if off > 0.0 { 1 } else { -1 },
            jump: !shut && steps % 40 < 16,
            flare: !shut && off.abs() < 1.8 && steps % 24 == 0,
            ..STILL
        });
        run.advance();
        steps += 1;
        assert!(steps < 60 * 10, "never warmed");
    }
}

#[test]
fn a_paper_bird_crackles_and_comes_down_where_somebody_was() {
    // Where the satchel does not get to.
    let mut run = there("school", 67.4, 46.0);
    let (bird, home) = nearest(&run, "paper");
    let mut told = 0;
    while home[1] - at(&run, &bird)[1] < 0.8 {
        run.advance();
        told += 1;
        assert!(told < 240, "it only hangs there");
    }
    assert!(told > 24, "it did not say so first: {told}");
    // It has made up its mind by then, and goes on past: in under it.
    let mut run = there("school", 67.4, 46.0);
    let mut low = home[1];
    for step in 0..told + 40 {
        run.hold(Pad {
            x: -i8::from(step + 5 > told && step < told + 12),
            ..STILL
        });
        run.advance();
        low = low.min(at(&run, &bird)[1]);
    }
    assert!(low < 47.6, "it never came down: {low}");
    assert!(!hurt(&run));
    // Whoever has not, is; or warms it as it comes.
    let mut run = there("school", 67.4, 46.0);
    run.wait(3.0);
    assert!(hurt(&run));
    let mut run = there("school", 67.4, 46.0);
    for _ in 0..240 {
        let [x, y] = at(&run, &bird);
        let [hare_x, hare_y] = run.hare();
        if (x - hare_x).hypot(y - hare_y) < 2.4 {
            flare(&mut run, if x > hare_x { 1 } else { -1 }, 1);
            run.wait(0.2);
            break;
        }
        run.advance();
    }
    assert!(
        gone(&run, &bird) && !hurt(&run),
        "{:?} {:?}",
        at(&run, &bird),
        run.hare()
    );
}
