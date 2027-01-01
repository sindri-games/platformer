//! What is left when the hare burns out: its fire goes home, the hare gets up
//! without it, and the two have to find each other again.

use sindri_core::SaveValue;
use sindri_core::SaveValue::{Flag, Number};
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

fn found() -> Found {
    Found {
        flare: true,
        ..Found::default()
    }
}

fn state(run: &Run, name: &str) -> f32 {
    run.board(&format!("Ashes.{name}"))
}

fn place(run: &Run, name: &str) -> [f32; 2] {
    let it = run.find(name).unwrap_or_else(|| panic!("{name}"));
    run.position(it)
}

fn far(a: [f32; 2], b: [f32; 2]) -> f32 {
    (a[0] - b[0]).hypot(a[1] - b[1])
}

/// Pushes toward a place, once.
fn toward(run: &mut Run, to: [f32; 2]) {
    let [x, y] = run.hare();
    let push = |off: f32| {
        if off.abs() < 0.3 {
            0
        } else if off > 0.0 {
            1
        } else {
            -1
        }
    };
    run.hold(Pad {
        x: push(to[0] - x),
        y: push(to[1] - y),
        ..REST
    });
    run.advance();
}

/// To and fro over the icicles of First Frost until there is nothing left, last
/// rested at the brazier by tile 50; and then until the fire is home.
fn burnt_out_in_frost(saved: &[(&str, SaveValue)]) -> Run {
    let mut run = Run::open_area("frost", [48.0, 20.43, 0.0, 0.0], found()).unwrap();
    let mut before = vec![
        ("rest_area", Number(1.0)),
        ("rest_x", Number(50.5)),
        ("rest_y", Number(20.44)),
        ("brazier_1_0", Flag(true)),
    ];
    before.extend_from_slice(saved);
    run.saved_before(&before);
    run.wait(0.3);
    run.hold(Pad {
        x: -1,
        jump: true,
        ..REST
    });
    run.wait(0.2);
    let mut beat = 0;
    while run.shared("falls") < 0.5 {
        beat += 1;
        assert!(beat < 3000, "never burnt out");
        let x = if run.hare()[0] > 36.5 { -1 } else { 1 };
        let jump = beat % 30 < 12 && run.hare()[0] > 43.0;
        run.hold(Pad { x, jump, ..REST });
        run.advance();
    }
    run.hold(REST);
    run.wait(1.0);
    run
}

#[test]
fn it_is_a_flame_until_it_has_found_itself() {
    let mut run = burnt_out_in_frost(&[]);
    assert!(state(&run, "flame") > 0.5 && run.shared("out") > 0.5);
    assert!(far(run.hare(), [50.5, 20.44]) < 1.0, "{:?}", run.hare());

    // The hare is up without it, and goes over the last it did.
    let mut least = [f32::MAX; 2];
    let mut most = [f32::MIN; 2];
    for _ in 0..60 * 12 {
        run.advance();
        let [x, y] = place(&run, "cold-hare");
        if y > 0.0 {
            least = [least[0].min(x), least[1].min(y)];
            most = [most[0].max(x), most[1].max(y)];
        }
    }
    assert!(
        most[0] - least[0] > 1.5,
        "it only stood: {least:?} {most:?}"
    );
    assert!(least[0] > 30.0 && most[0] < 52.0, "{least:?} {most:?}");

    // Held for long enough, it is the hare again, there, and warm.
    let mut steps = 0;
    while state(&run, "flame") > 0.5 {
        steps += 1;
        assert!(steps < 60 * 60, "never warm: {}", state(&run, "warmed"));
        let cold = place(&run, "cold-hare");
        if cold[1] > 0.0 {
            toward(&mut run, [cold[0], cold[1]]);
        } else {
            run.hold(REST);
            run.advance();
        }
    }
    run.hold(REST);
    assert!(run.shared("out") < 0.5);
    assert!((run.shared("warmth") - run.shared("warmth_most")).abs() < 0.01);
    assert!(!run.flag("ashes"));
    let there = run.hare();
    run.wait(1.0);
    assert!(run.shared("hurts") < 4.5);
    assert!(far(run.hare(), there) < 1.0, "it fell: {there:?}");
    assert!(place(&run, "cold-hare")[1] < 0.0);
}

/// It gets up by the fire with half of its warmth. The rest is with what it
/// left, and a flare or three gets it back.
#[test]
fn it_may_leave_it_and_go_for_it_later() {
    let mut run = burnt_out_in_frost(&[]);
    run.hold(Pad { y: -1, ..REST });
    run.wait(1.2);
    run.hold(REST);
    assert!(state(&run, "flame") < 0.5 && run.shared("out") < 0.5);
    assert!(far(run.hare(), [50.5, 20.44]) < 0.3, "{:?}", run.hare());
    // Not even by a fire is it any warmer.
    run.wait(1.0);
    assert!((run.shared("warmth") - 2.0).abs() < 0.01);
    assert!((run.shared("warmth_most") - 2.0).abs() < 0.01);

    for step in 0..60 * 40 {
        if state(&run, "half") < 0.5 {
            break;
        }
        let ([x, _], cold) = (run.hare(), place(&run, "cold-hare"));
        let off = cold[0] - x;
        run.hold(Pad {
            // As near as the rim of the footprint, and then it waits for it.
            x: if cold[1] < 0.0 || x < 44.0 && off < 0.0 {
                0
            } else if off.abs() > 1.2 {
                i8::from(off > 0.0) * 2 - 1
            } else {
                0
            },
            flare: step % 24 < 4 && off.abs() < 2.4,
            ..REST
        });
        run.advance();
    }
    assert!(state(&run, "half") < 0.5, "{:?}", run.hare());
    assert!((run.shared("warmth_most") - 3.0).abs() < 0.01);
    assert!((run.shared("warmth") - 3.0).abs() < 0.01);
    assert!(place(&run, "cold-hare")[1] < 0.0);
}

/// Most of what it did last was in the air, over a pit it cannot stand in. It
/// is caught there all the same, and is set down where it last stood.
#[test]
fn it_is_caught_in_the_middle_of_a_jump() {
    for thrown in [false, true] {
        let mut run = Run::open_area("hollow", [68.0, 24.43, 0.0, 0.0], found()).unwrap();
        run.saved_before(&[
            ("rest_area", Number(3.0)),
            ("rest_x", Number(68.5)),
            ("rest_y", Number(24.44)),
        ]);
        let mut steps = 0;
        while run.shared("falls") < 0.5 {
            // Off the edge, every time; and once with nothing left to lose.
            if steps > 60 * 8 && run.hare()[0] > 76.0 && run.shared("warmth") > 1.0 {
                run.set_board("Run.warmth", 1.0);
            }
            let jump = run.hare()[0] > 71.5;
            run.hold(Pad { x: 1, jump, ..REST });
            run.advance();
            steps += 1;
            assert!(steps < 60 * 60, "never burnt out: {:?}", run.hare());
        }
        run.hold(REST);
        run.wait(1.0);
        // Out over the pit, where it comes by.
        let mut steps = 0;
        while state(&run, "flame") > 0.5 {
            let cold = place(&run, "cold-hare");
            let near = far(cold, run.hare());
            if cold[0] > 74.0 && (near < 6.0 || !thrown) {
                toward(&mut run, cold);
            } else {
                toward(&mut run, [75.0, 24.0]);
            }
            if thrown && near < 6.0 && cold[0] > 74.0 {
                run.hold(Pad {
                    jump: steps % 2 == 0,
                    ..REST
                });
                run.advance();
            }
            steps += 1;
            assert!(
                steps < 60 * 25,
                "{:?} {cold:?} {}",
                run.hare(),
                state(&run, "warmed")
            );
        }
        run.hold(REST);
        run.wait(0.8);
        assert!(run.shared("warmth") > 2.9 && run.shared("out") < 0.5);
        assert!((run.hare()[1] - 23.43).abs() < 0.1, "{:?}", run.hare());
    }
}

/// It goes out in the dark, is back at the last light, and lasts longer.
#[test]
fn a_flame_lives_on_what_has_been_lit() {
    let mut run = burnt_out_in_frost(&[]);
    run.wait(2.0);
    assert!(state(&run, "burn") > 0.99);
    let mut steps = 0;
    while state(&run, "patience") < 1.1 {
        // Off the other way, to and fro in the open.
        let x = if steps / 40 % 2 == 0 { 1 } else { -1 };
        let y = i8::from(run.hare()[1] < 27.0);
        run.hold(Pad { x, y, ..REST });
        run.advance();
        steps += 1;
        assert!(steps < 60 * 20, "it burns for ever");
    }
    assert!(steps > 60 * 8, "{steps} steps is no time at all");
    run.hold(REST);
    run.wait(1.0);
    assert!(far(run.hare(), [50.5, 21.0]) < 1.0, "{:?}", run.hare());
    assert!(state(&run, "burn") > 0.95);
}

#[test]
fn it_leaps_from_lamp_to_lamp_and_lights_a_dead_one() {
    let mut run = Run::open().unwrap();
    run.saved_before(&[
        ("one_world", Flag(true)),
        ("found_flare", Flag(true)),
        ("rest_area", Number(9.0)),
        ("rest_x", Number(124.5)),
        ("rest_y", Number(12.44)),
        ("brazier_9_0", Flag(true)),
        ("lamp_9_6", Flag(true)),
        // The game was left while it was only a flame.
        ("ashes", Flag(true)),
        ("ashes_area", Number(9.0)),
        ("ashes_x", Number(160.0)),
        ("ashes_y", Number(20.44)),
    ]);
    run.wait(0.2);
    run.press("play");
    run.until_in("road.scene");
    run.wait(1.0);
    assert!(state(&run, "flame") > 0.5);
    assert!(!run.flag("lamp_9_5"));
    run.hold(Pad { x: 1, ..REST });
    run.wait(0.12);
    run.hold(Pad {
        x: 1,
        jump: true,
        ..REST
    });
    run.wait(0.75);
    run.hold(REST);
    assert!((run.hare()[0] - 150.0).abs() < 4.0, "{:?}", run.hare());

    // The one by the fire it came from was dead. A flame is all it wants.
    assert!(run.flag("lamp_9_5"));
}

/// The way is kept from one place to the next.
#[test]
fn it_follows_its_own_prints_across_a_border() {
    let mut run = Run::open_area("crossing", [3.0, 40.44, 0.0, 0.0], found()).unwrap();
    run.saved_before(&[
        ("rest_area", Number(2.0)),
        ("rest_x", Number(24.5)),
        ("rest_y", Number(40.44)),
    ]);
    run.hold(Pad { x: -1, ..REST });
    for _ in 0..240 {
        run.advance();
        if run.scene() == "frost.scene" {
            break;
        }
    }
    run.wait(1.0);
    let way = run.session.saves().text("ashes_way", "").to_owned();
    assert!(way.len() >= 5 && way.starts_with('2'), "{way}");
}

/// What burnt it out keeps it, asleep, and lets the fire come for it: another
/// go is a matter of seconds.
#[test]
fn what_keeps_it_lets_it_go() {
    for (area, number, rest, floor, start) in [
        ("mill", 6.0, 18.0, 5.0, 26.0),
        ("undercroft", 13.0, 110.0, 26.0, 100.0),
        ("works", 5.0, 82.0, 4.0, 74.0),
        ("road", 9.0, 187.0, 24.0, 214.0),
    ] {
        let up = f64::from(floor) + 0.43;
        let with = Found {
            dash: area == "road",
            ..found()
        };
        let mut run = Run::open_area(area, [start, up, 0.0, 0.0], with).unwrap();
        run.saved_before(&[
            ("dug", Flag(true)),
            ("rest_area", Number(number)),
            ("rest_x", Number(rest)),
            ("rest_y", Number(up + 0.01)),
            // The snowman has met it before.
            ("snow_came_along", Flag(true)),
            ("woken", Flag(true)),
        ]);
        let mut steps = 0;
        while run.shared("falls") < 0.5 {
            // Nothing is done about anything, up and down the room.
            // But by the road, where standing about is what does it.
            let x = match steps / 150 % 2 {
                _ if area == "road" => 0,
                0 => -1,
                _ => 1,
            };
            run.hold(Pad { x, ..REST });
            run.advance();
            steps += 1;
            assert!(steps < 60 * 90, "{area}: nothing there would hurt it");
        }
        run.hold(REST);
        run.wait(1.0);
        assert!(state(&run, "kept") > 0.5, "{area}: left lying about");
        let mut steps = 0;
        while state(&run, "flame") > 0.5 {
            let cold = place(&run, "cold-hare");
            toward(&mut run, [cold[0], cold[1].max(floor + 1.0)]);
            steps += 1;
            assert!(steps < 60 * 8, "{area}: {:?} {cold:?}", run.hare());
        }
        run.hold(REST);
        let there = run.hare();
        run.wait(0.8);
        assert!(
            (run.hare()[1] - floor - 0.43).abs() < 0.1,
            "{area}: {there:?}"
        );
        assert!((run.shared("warmth") - 3.0).abs() < 0.01, "{area}");
    }
}

/// An area, where the hare lies down, the way its flame goes, the lamp at the
/// end of that, and where the hare walks over it.
type Place<'a> = (&'a str, [f64; 2], &'a [[f32; 2]], &'a str, [f32; 2]);

/// Asleep by its fire, at a place, with what is left of it awake.
fn asleep(area: &str, at: [f64; 2]) -> Run {
    let mut run = Run::open_area(area, [at[0], at[1], 0.0, 0.0], found()).unwrap();
    run.wait(1.0);
    assert!(state(&run, "flame") < 0.5);
    run.hold(Pad { y: -1, ..REST });
    run.wait(1.0);
    run.hold(REST);
    run.wait(0.3);
    assert!(
        state(&run, "flame") > 0.5 && state(&run, "asleep") > 0.5,
        "{area}"
    );
    run
}

/// By way of these, as straight as it can.
fn fly(run: &mut Run, by: &[[f32; 2]]) {
    for to in by {
        let mut steps = 0;
        while far(run.hare(), *to) > 0.7 {
            toward(run, *to);
            steps += 1;
            assert!(
                steps < 60 * 8,
                "stuck at {:?} on the way to {to:?}",
                run.hare()
            );
        }
    }
    run.hold(REST);
}

/// Down the chimney, through the crack, between the roots: it lights the lamp
/// there, and the door is open. Then it goes back the way it came, and is the
/// hare.
#[test]
fn it_sleeps_by_a_fire_and_its_flame_goes_where_a_hare_does_not_fit() {
    let places: [Place; 3] = [
        (
            "wick",
            [24.4, 34.43],
            &[[18.0, 36.0], [18.0, 28.0], [20.0, 22.0], [25.0, 20.8]],
            "wick_11_0",
            [18.0, 34.5],
        ),
        (
            "frost",
            [50.4, 20.43],
            &[[47.0, 21.6], [47.0, 17.0], [45.6, 14.8]],
            "wick_1_0",
            [47.0, 20.5],
        ),
        (
            "bells",
            [155.4, 24.43],
            &[[163.0, 25.0], [163.0, 18.0], [160.6, 14.8]],
            "wick_10_0",
            [163.0, 22.5],
        ),
    ];
    for (area, at, way, lamp, over) in places {
        let mut run = asleep(area, at);
        let lay = place(&run, "cold-hare");
        assert!(far(lay, run.hare()) < 3.5, "{lay:?}");
        assert!(!run.flag(lamp) && !run.flag("ashes"));
        fly(&mut run, way);
        run.wait(0.1);
        assert!(run.flag(lamp), "{area}: never lit");
        let back: Vec<_> = way[..way.len() - 1].iter().rev().copied().collect();
        fly(&mut run, &back);
        let mut steps = 0;
        while state(&run, "flame") > 0.5 {
            toward(&mut run, lay);
            steps += 1;
            assert!(steps < 60 * 8, "{area}: never woke, {:?}", run.hare());
        }
        run.hold(REST);
        run.wait(0.8);
        assert!(run.shared("out") < 0.5 && run.shared("falls") < 0.5);
        assert!((run.shared("warmth") - run.shared("warmth_most")).abs() < 0.01);
        assert!((f64::from(run.hare()[1]) - at[1]).abs() < 0.1);
        assert!(run.flag("told_sleep"));
        // And what let the flame through is ground, to a hare.
        let mut steps = 0;
        while (run.hare()[0] - over[0]).abs() > 0.2 {
            let x = if over[0] > run.hare()[0] { 1 } else { -1 };
            run.hold(Pad { x, ..REST });
            run.advance();
            steps += 1;
            assert!(steps < 60 * 5);
        }
        run.hold(REST);
        run.wait(0.5);
        assert!(
            (run.hare()[1] - over[1]).abs() < 0.5,
            "{area}: {:?}",
            run.hare()
        );
    }
}

/// It does not lie down away from a fire, nor with half of it out in the cold.
#[test]
fn it_sleeps_nowhere_else() {
    let mut run = Run::open_area("frost", [44.0, 22.43, 0.0, 0.0], found()).unwrap();
    run.saved_before(&[("brazier_1_0", Flag(true))]);
    run.wait(0.5);
    run.hold(Pad { y: -1, ..REST });
    run.wait(1.5);
    assert!(state(&run, "flame") < 0.5);

    let mut run = Run::open_area("frost", [50.4, 20.43, 0.0, 0.0], found()).unwrap();
    run.wait(0.5);
    run.set_board("Ashes.half", 1.0);
    run.hold(Pad { y: -1, ..REST });
    run.wait(1.5);
    assert!(state(&run, "flame") < 0.5);
}

/// Half way up the flue of the works it is shut. A flame lights the lamp by it,
/// and then there is nothing in the way.
#[test]
fn what_shuts_the_flue_opens_for_its_lamp() {
    let mut run = asleep("works", [110.4, 118.43]);
    assert!(!run.flag("wick_5_0"));
    // over the step that the gauges stand on
    fly(&mut run, &[[111.0, 121.0], [120.5, 121.0], [121.0, 119.0]]);
    run.wait(0.1);
    assert!(run.flag("wick_5_0"), "never lit");
    for lit in [false, true] {
        let mut run = Run::open_area("works", [127.0, 107.43, 0.0, 0.0], found()).unwrap();
        run.saved_before(&[("wick_5_0", Flag(lit))]);
        run.wait(2.5);
        let y = run.hare()[1];
        assert_eq!(y < 103.0, lit, "{y}");
    }
}
