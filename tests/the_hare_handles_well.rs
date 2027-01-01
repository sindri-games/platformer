//! What a player feels in their thumbs, measured on the game itself: how a
//! jump answers, what is forgiven, and what each thing found adds.
//!
//! Most of it is tried in First Frost, in the yard of the house, by tiles 98 to 105.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const REST: Pad = Pad {
    x: 0,
    y: 0,
    jump: false,
    dash: false,
    flare: false,
    lantern: false,
    hook: false,
};
const RIGHT: Pad = Pad { x: 1, ..REST };
const LEFT: Pad = Pad { x: -1, ..REST };
const JUMP: Pad = Pad { jump: true, ..REST };

fn all() -> Found {
    Found {
        flare: true,
        dash: true,
        claws: true,
        spark: true,
        coat: true,
        blue: false,
        throw: false,
        great: false,
        hook: false,
        burrow: false,
        wicks: false,
        fires: true,
        lit: true,
        friends: false,
        woken: false,
    }
}

/// At the foot of the well under Hearthwick, by its wall.
fn well(found: Found) -> Run {
    let mut run = Run::open_area("undercroft", [4.6, 8.43, 0.0, 0.0], found).unwrap();
    hold(&mut run, REST, 1);
    run
}

fn frost(x: f64, y: f64, found: Found) -> Run {
    let mut run = Run::open_area("frost", [x, y, 0.0, 0.0], found).unwrap();
    hold(&mut run, REST, 20);
    run
}

/// A flare, aimed.
fn flare(x: i8, y: i8) -> Pad {
    Pad {
        x,
        y,
        flare: true,
        ..REST
    }
}

fn hold(run: &mut Run, pad: Pad, steps: u32) {
    for _ in 0..steps {
        run.hold(pad);
        run.advance();
    }
}

fn grounded(run: &Run) -> bool {
    run.shared("grounded") > 0.5
}

/// Holds a pad until something is so.
fn until(run: &mut Run, pad: Pad, what: &str, so: impl Fn(&Run) -> bool) -> u32 {
    for steps in 0..240 {
        if so(run) {
            return steps;
        }
        hold(run, pad, 1);
    }
    panic!("never {what}");
}

/// The most height a run gains while something is held.
fn rise(run: &mut Run, steps: u32, pad: impl Fn(u32) -> Pad) -> f32 {
    let from = run.hare()[1];
    let mut top = from;
    for i in 0..steps {
        hold(run, pad(i), 1);
        top = top.max(run.hare()[1]);
    }
    top - from
}

#[test]
fn a_jump_answers_the_step_after_the_press() {
    let mut run = frost(98.0, 21.43, Found::default());
    let from = run.hare()[1];
    hold(&mut run, JUMP, 2);
    assert!(run.hare()[1] > from + 0.1);
}

#[test]
fn a_tap_is_a_hop_and_a_held_jump_is_a_leap() {
    let hop = rise(&mut frost(98.0, 21.43, Found::default()), 60, |i| {
        if i < 3 { JUMP } else { REST }
    });
    let leap = rise(&mut frost(98.0, 21.43, Found::default()), 60, |_| JUMP);
    assert!((0.5..1.6).contains(&hop), "a hop of {hop}");
    assert!((3.2..3.9).contains(&leap), "a leap of {leap}");
}

#[test]
fn it_is_at_full_speed_in_a_tenth_of_a_second_and_stops_in_as_little() {
    let mut run = frost(99.0, 21.43, Found::default());
    let to_speed = until(&mut run, RIGHT, "at a run", |r| r.shared("vx") > 7.9);
    let to_rest = until(&mut run, REST, "stopped", |r| r.shared("vx") < 0.1);
    assert!(
        to_speed <= 7 && to_rest <= 8,
        "{to_speed} and {to_rest} steps"
    );
}

#[test]
fn a_jump_just_after_the_edge_still_counts_but_not_long_after() {
    // Off the rim of the first footprint, at tile 34.
    let late = |steps: u32| {
        let mut run = frost(32.4, 26.43, Found::default());
        until(&mut run, RIGHT, "off the edge", |r| !grounded(r));
        hold(&mut run, RIGHT, steps);
        let before = run.shared("vy");
        hold(
            &mut run,
            Pad {
                jump: true,
                ..RIGHT
            },
            2,
        );
        before <= 0.0 && run.shared("vy") > 10.0
    };
    assert!(late(0) && late(3), "within the grace");
    assert!(!late(9), "and no more than that");
}

#[test]
fn a_jump_pressed_just_before_landing_is_kept() {
    let mut run = frost(98.0, 21.43, Found::default());
    hold(&mut run, JUMP, 20);
    // Let go, fall, and press again a little above the ground.
    until(&mut run, REST, "nearly down", |r| {
        r.hare()[1] < 22.4 && r.shared("vy") < 0.0
    });
    assert!(!grounded(&run));
    until(&mut run, JUMP, "up again", |r| r.shared("vy") > 10.0);
}

#[test]
fn there_is_no_dash_until_it_is_found() {
    let dash = Pad {
        dash: true,
        ..RIGHT
    };
    let mut without = frost(99.0, 21.43, Found::default());
    hold(&mut without, dash, 6);
    assert!(without.shared("vx") < 8.1);
    let mut with = frost(99.0, 21.43, all());
    hold(&mut with, dash, 6);
    assert!(with.shared("vx") > 19.0);
}

#[test]
fn a_dash_is_spent_in_the_air_and_back_on_the_ground() {
    // Well away from any wall, which would bring it back.
    let mut run = frost(102.5, 21.43, all());
    hold(&mut run, JUMP, 12);
    hold(&mut run, REST, 1);
    let up = Pad {
        y: 1,
        dash: true,
        ..REST
    };
    hold(&mut run, up, 3);
    assert!(run.shared("dash_ready") < 0.5, "spent");
    hold(&mut run, REST, 20);
    assert!(run.shared("dash_ready") < 0.5, "and not back in the air");
    until(&mut run, REST, "landed", grounded);
    hold(&mut run, REST, 2);
    assert!(run.shared("dash_ready") > 0.5, "back on the ground");
}

#[test]
fn a_wall_brings_the_dash_back_only_with_claws() {
    let on_a_wall = |claws: bool| {
        let mut run = well(Found { claws, ..all() });
        let up = Pad {
            y: 1,
            dash: true,
            ..REST
        };
        let left = Pad { x: -1, ..REST };
        hold(&mut run, JUMP, 8);
        hold(&mut run, REST, 1);
        hold(&mut run, up, 3);
        assert!(run.shared("dash_ready") < 0.5, "spent");
        // Longer than a dash has to rest, and still off the ground.
        hold(&mut run, left, 24);
        assert!(run.shared("grounded") < 0.5);
        run.shared("dash_ready") > 0.5
    };
    assert!(on_a_wall(true));
    assert!(!on_a_wall(false));
}

#[test]
fn a_coal_is_caught_in_the_middle_of_a_dash() {
    // Level with the first coal of Glass Hollow, and flying at it.
    let mut run = Run::open_area("hollow", [91.0, 24.6, 0.0, 0.0], all()).unwrap();
    let dash = Pad {
        x: -1,
        dash: true,
        ..REST
    };
    until(&mut run, dash, "spent the dash", |run| {
        run.shared("dashing") > 0.5 && run.shared("dash_ready") < 0.5
    });
    until(&mut run, dash, "caught the coal", |run| {
        run.shared("dash_ready") > 0.5
    });
    assert!(run.shared("dashing") > 0.5, "while still dashing");
}

/// Hops up the wall of the well, which has nothing across from it, for five seconds.
fn climb(found: Found) -> f32 {
    let mut run = well(found);
    rise(&mut run, 300, |i| Pad {
        x: -1,
        jump: i % 24 < 16,
        ..REST
    })
}

#[test]
fn one_wall_alone_is_a_way_up_only_with_claws() {
    let without = climb(Found::default());
    let with = climb(Found {
        claws: true,
        ..Found::default()
    });
    assert!(without < 8.0, "{without} without");
    assert!(with > 14.0, "{with} with");
}

#[test]
fn the_second_spark_is_one_more_jump_in_the_air() {
    let twice = |found| {
        rise(&mut frost(98.0, 21.43, found), 90, |i| {
            if i % 22 < 20 { JUMP } else { REST }
        })
    };
    let spark = Found {
        spark: true,
        ..Found::default()
    };
    let (once, both) = (twice(Found::default()), twice(spark));
    assert!(
        both > once + 2.0 && both < once + 3.6,
        "{once}, then {both}"
    );
}

#[test]
fn icicles_cost_warmth_and_give_back_firm_ground() {
    // Off the rim, and into the icicles at tile 35.
    let mut run = frost(32.4, 26.43, Found::default());
    let warm = run.shared("warmth");
    until(&mut run, RIGHT, "hurt", |r| r.shared("out") > 0.5);
    assert!((run.shared("warmth") - (warm - 1.0)).abs() < 0.01);
    let steps = until(&mut run, REST, "back", |r| r.shared("out") < 0.5);
    assert!(steps < 30, "back in {steps} steps");
    let [x, _] = run.hare();
    assert!((31.0..35.0).contains(&x), "at {x}");
    hold(&mut run, REST, 60);
    assert!(
        (run.shared("warmth") - (warm - 1.0)).abs() < 0.01,
        "only once"
    );
}

#[test]
fn out_of_warmth_it_gets_up_at_the_last_fire() {
    let mut run = frost(48.0, 20.43, Found::default());
    // Light the brazier at tile 50, then walk back to the icicles.
    hold(&mut run, RIGHT, 14);
    let hits = run.shared("warmth").round();
    until(&mut run, Pad { jump: true, ..LEFT }, "in the air", |r| {
        !grounded(r)
    });
    let mut beat = 0;
    while run.shared("falls") < 0.5 {
        beat += 1;
        assert!(beat < 3000, "never burnt out");
        // Up out of the footprint, then to and fro across the icicles.
        let x = if run.hare()[0] > 36.5 { -1 } else { 1 };
        let jump = beat % 30 < 12 && run.hare()[0] > 43.0;
        hold(&mut run, Pad { x, jump, ..REST }, 1);
    }
    assert!((run.shared("hurts") - hits).abs() < 0.01);
    until(&mut run, REST, "up again", |r| r.shared("leaving") < 0.5);
    hold(&mut run, REST, 10);
    assert!((run.hare()[0] - 50.5).abs() < 0.2, "{:?}", run.hare());
    assert!((run.shared("warmth") - run.shared("warmth_most")).abs() < 0.01);
}

#[test]
fn a_flare_lights_a_fire_from_further_off_than_it_is_lit_by_touch() {
    // The brazier in the yard is at 100; this is the door.
    let lit = |found: Found| {
        let mut run = frost(97.9, 21.43, found);
        hold(&mut run, flare(1, 0), 6);
        run.flag("brazier_1_1")
    };
    let mut without = all();
    without.flare = false;
    assert!(lit(all()) && !lit(without));
}

#[test]
fn ice_only_steams_at_a_flare_and_gives_way_to_a_dash() {
    // The block in the works, at 20.
    let through = |pad: Pad| {
        let mut run = Run::open_area("works", [18.6, 24.43, 0.0, 0.0], all()).unwrap();
        hold(&mut run, REST, 10);
        hold(&mut run, pad, 4);
        hold(&mut run, RIGHT, 24);
        run.hare()[0] > 20.5
    };
    assert!(!through(flare(1, 0)));
    assert!(through(Pad {
        x: 1,
        dash: true,
        ..REST
    }));
}

#[test]
fn a_dash_into_a_foe_warms_nobody() {
    let mill = tinderfoot::area("mill");
    let foe = mill.foes.iter().find(|f| f.walks).expect("a frostling");
    let [x, y] = foe.at(0.5);
    let hurts = |found: Found| {
        let mut run = Run::open_area("mill", [x - 1.6, y, 0.0, 0.0], found).unwrap();
        hold(&mut run, REST, 20);
        let dash = Pad {
            x: 1,
            dash: true,
            ..REST
        };
        // As far as past it, and no further: it is not the only one there.
        hold(&mut run, dash, 11);
        run.shared("hurts") > 0.5
    };
    assert!(hurts(all()));
    // But one that is nothing but fire goes straight by.
    assert!(!hurts(Found {
        blue: true,
        ..all()
    }));
}

#[test]
fn a_flare_aimed_below_at_a_foe_throws_the_hare_up() {
    // One of the frostlings of the mill, and the hare falling at it.
    let mill = tinderfoot::area("mill");
    let foe = mill.foes.iter().find(|f| f.walks).expect("a frostling");
    let [x, y] = foe.at(0.3);
    let mut run = Run::open_area("mill", [x, y + 3.2, 0.0, 0.0], all()).unwrap();
    hold(&mut run, REST, 1);
    until(&mut run, REST, "near", |r| f64::from(r.hare()[1]) < y + 2.0);
    assert!(run.shared("vy") < -5.0);
    until(&mut run, flare(0, -1), "thrown", |r| r.shared("vy") > 9.0);
    assert!(run.shared("hurts") < 0.5);
}

#[test]
fn a_flare_does_not_move_the_hare_or_come_twice_at_once() {
    let mut run = frost(98.0, 21.43, all());
    let from = run.hare();
    let before = run.shared("flares");
    for i in 0..30 {
        // Pressed again and again, as fast as anyone could.
        hold(&mut run, if i % 2 == 0 { flare(0, 0) } else { REST }, 1);
    }
    assert!((run.shared("flares") - before - 2.0).abs() < 0.1);
    assert!((run.hare()[0] - from[0]).abs() < 0.01);
}

#[test]
fn the_first_fire_out_of_doors_gives_the_flare_and_an_old_save_has_it() {
    let mut run = Run::open_area("road", [122.0, 12.43, 0.0, 0.0], Found::default()).unwrap();
    hold(&mut run, REST, 10);
    assert!(run.shared("can_flare") < 0.5);
    until(&mut run, RIGHT, "lit", |r| r.shared("can_flare") > 0.5);
    assert!(run.flag("found_flare"));
    let mut old = Run::open_area("frost", [98.0, 21.43, 0.0, 0.0], Found::default()).unwrap();
    old.saved_before(&[("found_dash", sindri_core::SaveValue::Flag(true))]);
    old.wait(0.1);
    assert!(old.shared("can_flare") > 0.5);
}

#[test]
fn a_slide_down_a_tall_wall_never_hangs_on_it() {
    // The outside of the bell tower: twenty-six tiles of one wall, which a
    // body pressed against it used to creep into, and then could not move.
    for start in 0..8 {
        let at = [158.35, 62.0 - f64::from(start) * 0.013, 0.0, 0.0];
        let mut run = Run::open_area("wick", at, Found::default()).unwrap();
        run.advance();
        run.hold(Pad {
            x: -1,
            ..Pad::default()
        });
        let mut last = run.hare()[1];
        let mut still = 0;
        while run.hare()[1] > 38.0 {
            run.advance();
            still = if run.hare()[1] < last { 0 } else { still + 1 };
            last = run.hare()[1];
            assert!(still < 6, "from {at:?} it hangs at {:?}", run.hare());
        }
    }
}

#[test]
fn nothing_can_hold_on_to_a_frozen_fall() {
    // By the house, where the world ends in a cliff.
    let start = [5.0, 41.43, 0.0, 0.0];
    let claws = Found {
        claws: true,
        ..Found::default()
    };
    let mut run = Run::open_area("keeper", start, claws).unwrap();
    hold(&mut run, LEFT, 40);
    let [x, floor] = run.hare();
    assert!(x > 4.0 && grounded(&run), "stopped by the cliff, at {x}");
    let high = rise(&mut run, 400, |i| Pad {
        x: -1,
        jump: i % 24 < 16,
        ..REST
    });
    assert!(high < 5.0, "{high} up it from {floor}");
}

#[test]
fn over_open_country_there_is_no_wall() {
    // Out of the wood toward the school, from well over the way out.
    let mut run = Run::open_area("bells", [202.0, 35.0, 8.0, 0.0], all()).unwrap();
    for _ in 0..240 {
        run.hold(RIGHT);
        run.advance();
        if run.scene().contains("school") {
            break;
        }
    }
    assert!(run.scene().contains("school"), "still in {}", run.scene());
    hold(&mut run, REST, 2);
    let [_, y] = run.hare();
    assert!(y > 27.0, "as high up as it left, not at {y}");
}

/// The step on the road is a way down, until the dash is a way across. With
/// icicles laid over the shaft, there is only straight over.
#[test]
fn the_step_on_the_road_is_not_jumped_before_the_dash() {
    use tinderfoot::solver::{Goal, reach};
    let mut level = tinderfoot::area("road");
    level
        .hazards
        .push(tinderfoot::sim::Rect(154.0, 16.0, 6.0, 0.5));
    let over = |dash: bool, most: usize| {
        let found = Found {
            flare: true,
            dash,
            ..Found::default()
        };
        let from = level.begin([152.0, 20.43, 0.0, 0.0], found);
        reach(&level, &from, &Goal::Place([165.5, 24.5]), most).is_ok()
    };
    assert!(!over(false, 60_000));
    assert!(over(true, 60_000));
}

/// Down, and dash: what is asked of ice by somebody standing on it.
const DOWN: Pad = Pad {
    x: 0,
    y: -1,
    jump: false,
    dash: true,
    flare: false,
    lantern: false,
    hook: false,
};

#[test]
fn a_dash_down_goes_through_the_ice_it_is_stood_on() {
    // Every block of it that has nothing on top, and room underneath.
    for (area, x, top) in [
        ("still", 81.0, 4.0),
        ("undercroft", 52.0, 26.0),
        ("wick", 174.0, 33.0),
        ("works", 90.0, 24.0),
    ] {
        let mut run = Run::open_area(area, [x, top + 0.43, 0.0, 0.0], all()).unwrap();
        // The mountain has walked: until then there is a lid on the well.
        run.saved_before(&[("woken", SaveValue::Flag(true))]);
        hold(&mut run, REST, 10);
        assert!(run.shared("grounded") > 0.5, "{area} {x}");
        hold(&mut run, DOWN, 20);
        assert!(
            f64::from(run.hare()[1]) < top - 1.0,
            "{area} {x}: {:?}",
            run.hare()
        );
    }
}

#[test]
fn a_gate_is_not_ice_and_says_what_it_waits_for() {
    // The hatch at the top of the works, before the furnace is lit.
    let mut run = Run::open_area("works", [127.0, 69.43, 0.0, 0.0], all()).unwrap();
    // It is told by waiting there, and again by dashing at it.
    hold(&mut run, REST, 60 * 7);
    let told = run.shared("told_at");
    assert!(told > 0.0 && run.shared("clock") - told > 6.0, "{told}");
    hold(&mut run, DOWN, 20);
    assert!(f64::from(run.hare()[1]) > 69.0, "{:?}", run.hare());
    assert!(run.shared("told_at") > told);
    // Nor does it give the dash back, as ice does: in the air, one is all.
    hold(&mut run, REST, 30);
    let up = Pad {
        jump: true,
        ..Pad::default()
    };
    hold(&mut run, up, 4);
    hold(&mut run, REST, 1);
    hold(&mut run, DOWN, 2);
    assert!(run.shared("dash_ready") < 0.5);
}

#[test]
fn a_stick_goes_the_way_it_is_pushed() {
    // Up and down used to be the wrong way about, on every pad there is.
    let dashed = |x: f32, up: f32| {
        let mut run = frost(100.0, 21.43, all());
        run.stick(x, up);
        hold(&mut run, REST, 1);
        let [from, floor] = run.hare();
        hold(&mut run, Pad { dash: true, ..REST }, 8);
        let [to, y] = run.hare();
        [to - from, y - floor]
    };
    let up = dashed(0.0, 1.0);
    assert!(up[1] > 1.0 && up[0].abs() < 0.3, "up went {up:?}");
    let down = dashed(0.0, -1.0);
    assert!(down[1] < 0.1, "down went {down:?}");
    let right = dashed(1.0, 0.0);
    assert!(right[0] > 1.0 && right[1] < 0.3, "right went {right:?}");
    let left = dashed(-1.0, 0.0);
    assert!(left[0] < -1.0, "left went {left:?}");
}

/// A bell throws whoever comes down on any of it, but not whoever goes by.
#[test]
fn a_bell_is_hit_by_its_edge_as_well() {
    let thrown = |off: f64| {
        let mut run = Run::open_area("bells", [61.5 + off, 36.0, 0.0, 0.0], all()).unwrap();
        (0..60).any(|_| {
            hold(&mut run, REST, 1);
            run.shared("vy") > 10.0
        })
    };
    for off in [-1.0, -0.8, 0.0, 0.8, 1.0] {
        assert!(thrown(off), "{off}");
    }
    assert!(!thrown(-1.5) && !thrown(1.5));
}
