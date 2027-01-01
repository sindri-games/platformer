//! The bridge under the road. It throws itself over, and somebody who has seen
//! that a few times can get across it, swing to what it holds on by, and help
//! it to the other side.
use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

fn at_the_bridge(x: f64, hook: bool) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        hook,
        ..Found::default()
    };
    let mut run = Run::open_area("gorge", [x, 28.43, 0.0, 0.0], found).unwrap();
    run.saved_before(&[("hearts", SaveValue::Number(6.0))]);
    run.wait(0.2);
    run
}
fn span(run: &Run, name: &str) -> f32 {
    run.board(&format!("Span.{name}"))
}

/// What somebody saw a moment ago.
#[derive(Clone, Copy)]
struct Seen {
    part: f32,
    across: bool,
    coming: bool,
    aim_x: f32,
    knot: Option<[f32; 2]>,
    wave: Option<(f32, f32)>,
    tied_to: f32,
    hand: [f32; 2],
}

fn sees(run: &Run) -> Seen {
    let on = |name: &str| span(run, name) > 0.5;
    Seen {
        part: span(run, "part"),
        across: on("across"),
        coming: on("aims") || on("flies"),
        aim_x: span(run, "aim_x"),
        knot: on("knot").then(|| [span(run, "knot_x"), span(run, "knot_y")]),
        wave: on("wave").then(|| (span(run, "wave_x"), span(run, "wave_way"))),
        tied_to: span(run, "tied_to"),
        hand: [span(run, "hand_x"), span(run, "hand_y")],
    }
}

fn toward(from: f32, to: f32) -> i8 {
    if (to - from).abs() < 0.2 {
        0
    } else if to > from {
        1
    } else {
        -1
    }
}

const LAMPS: [f32; 3] = [24.0, 33.0, 42.0];
const LEFT: f32 = 16.0;
const RIGHT: f32 = 50.0;

/// How somebody plays who has seen what it does, `slow` steps late.
#[allow(clippy::too_many_lines, clippy::cast_possible_truncation)]
fn plays(run: &mut Run, seconds: usize, slow: usize, until: f32) -> bool {
    let mut was = std::collections::VecDeque::new();
    let (mut jump, mut hook, mut flared, mut hung, mut reaching, mut flung) =
        (0u32, 0u32, 0, 0u32, 0, 0u32);
    for step in 0..seconds * 60 {
        if span(run, "part") >= until {
            return true;
        }
        if run.shared("falls") > 0.5 {
            return false;
        }
        was.push_back(sees(run));
        if was.len() > slow {
            was.pop_front();
        }
        let seen = was[0];
        let ([x, y], facing) = (run.hare(), run.shared("facing"));
        let grounded = run.shared("grounded") > 0.5;
        let on_it = x > LEFT + 0.2 && x < RIGHT - 0.2;
        let hanging = run.board("Hook.on") > 0.5;
        let mut pad = Pad::default();
        let near = |a: f32, b: f32| if (a - x).abs() < (b - x).abs() { a } else { b };
        if hanging {
            hung += 1;
            hook = 2;
            let (hx, way) = (run.board("Hook.x"), run.shared("vx"));
            // Along with it, whichever way it is going.
            pad.x = if way.abs() < 0.6 {
                if hung < 20 {
                    facing as i8
                } else {
                    toward(x, hx)
                }
            } else if way > 0.0 {
                1
            } else {
                -1
            };
            if let Some(knot) = seen.knot {
                pad.flare = (knot[0] - x).abs() < 1.6 && (knot[1] - y).abs() < 1.7;
                // Up and at it.
                if way * (knot[0] - hx) > 0.0
                    && (x - hx).abs() > 1.7
                    && (x - hx) * (knot[0] - hx) > 0.0
                    && way.abs() > 5.0
                {
                    hook = 0;
                    flung = 40;
                }
            } else if seen.part < 3.0 || !seen.across && (hx - seen.hand[0]).abs() > 1.0 {
                let goal = if seen.part >= 3.0 {
                    seen.hand[0]
                } else {
                    near(LEFT - 2.0, RIGHT + 2.0)
                };
                if way * (goal - hx) > 0.0
                    && (x - hx).abs() > 1.6
                    && (x - hx) * (goal - hx) > 0.0
                    && way.abs() > 5.0
                {
                    hook = 0;
                    flung = 24;
                }
            }
        } else {
            hung = 0;
            flung = flung.saturating_sub(1);
            if seen.coming && (seen.aim_x - x).abs() < 2.4 {
                let (low, high) = if x < 33.0 {
                    (LEFT - 7.5, LEFT - 0.6)
                } else {
                    (RIGHT + 0.6, RIGHT + 7.5)
                };
                let away = if seen.aim_x > x { low } else { high };
                pad.x = if (away - x).abs() < 1.0 {
                    toward(x, low + high - away)
                } else {
                    toward(x, away)
                };
            } else if let (Some(knot), true) = (seen.knot, seen.part < 1.5) {
                pad.x = toward(x, knot[0]);
                if (knot[0] - x).abs() < 1.7 {
                    pad.x = 0;
                    pad.flare = true;
                }
                if let Some((wave, way)) = seen.wave {
                    let ahead = (wave + way * 12.5 * f32::from(u8::try_from(slow).unwrap()) / 60.0
                        - x)
                        * -way;
                    if ahead > 0.0 && ahead < 4.6 && grounded {
                        jump = 24;
                    }
                }
            } else if let (Some(knot), true) = (seen.knot, seen.part < 2.5) {
                let lamp = LAMPS
                    .into_iter()
                    .min_by(|a, b| {
                        ((a - knot[0]).abs() + (a - x).abs() * 0.1)
                            .total_cmp(&((b - knot[0]).abs() + (b - x).abs() * 0.1))
                    })
                    .unwrap();
                pad.x = toward(x, if flung > 0 { knot[0] } else { lamp });
                pad.flare = (knot[0] - x).abs() < 1.6 && (knot[1] - y).abs() < 1.7;
                let hole = |x: f32| {
                    let i = ((x - LEFT) / 1.478).floor() as i32;
                    [1, 0, 6, 7].contains(&(i - 11).abs())
                };
                if grounded && ((lamp - x).abs() < 3.4 || hole(x + f32::from(pad.x) * 1.2)) {
                    jump = 40;
                }
            } else if seen.part > 2.5 && seen.hand[1] > 32.0 {
                let lamp = if seen.tied_to < 0.0 {
                    LAMPS[0]
                } else {
                    LAMPS[2]
                };
                let edge = if seen.tied_to < 0.0 {
                    LEFT - 0.4
                } else {
                    RIGHT + 0.4
                };
                pad.x = toward(x, if grounded { edge } else { lamp });
                if !grounded {
                    pad.x = toward(
                        x,
                        if flung > 0 {
                            seen.hand[0]
                        } else {
                            near(lamp, seen.hand[0])
                        },
                    );
                }
                if grounded && (edge - x).abs() < 0.3 {
                    jump = 60;
                    pad.x = toward(x, lamp);
                }
            } else if on_it || !grounded {
                pad.x = toward(x, near(LEFT - 2.0, RIGHT + 2.0));
                if !grounded && y < 32.0 && x > LEFT + 3.0 && x < RIGHT - 3.0 {
                    flung = 0;
                }
            }
        }
        // Up; let go; and hold the hook out.
        let wants = seen.part > 1.5
            && (seen.knot.is_some() || seen.part > 2.5 || x > LEFT + 2.0 && x < RIGHT - 2.0);
        if wants && !hanging && !grounded && (flung < 12 || y < 32.0) && run.shared("vy") < 5.0 {
            reaching += 1;
            hook = if reaching < 3 { 0 } else { 2 };
        } else {
            reaching = 0;
        }
        pad.jump = jump > 0;
        pad.hook = hook > 0;
        jump = jump.saturating_sub(1);
        hook = hook.saturating_sub(1);
        if pad.flare && !(step >= flared + 24 && run.shared("fire") >= 1.0) {
            pad.flare = false;
        }
        if pad.flare {
            flared = step;
        }
        run.hold(pad);
        run.advance();
    }
    false
}

/// Off it, and back on to the ledge.
fn wakes(run: &mut Run) {
    walk(run, 42.5);
    assert!(span(run, "on") > 0.5, "nothing woke");
    run.through_the_opening();
    walk(run, 52.0);
}

fn walk(run: &mut Run, x: f32) {
    for _ in 0..400 {
        if toward(run.hare()[0], x) == 0 {
            break;
        }
        run.hold(Pad {
            x: toward(run.hare()[0], x),
            ..Pad::default()
        });
        run.advance();
    }
    run.hold(Pad::default());
    run.advance();
}

#[test]
fn somebody_who_has_seen_it_gets_it_across() {
    let mut run = at_the_bridge(52.0, true);
    wakes(&mut run);
    let mut took = Vec::new();
    for part in [1.5, 2.5, 3.5] {
        let clock = run.shared("clock");
        assert!(
            plays(&mut run, 60, 9, part),
            "not past {part}: warmed {}, hurt {}, {took:?}",
            span(&run, "warmed"),
            run.shared("hurts")
        );
        took.push((run.shared("clock") - clock, run.shared("hurts")));
    }
    println!("{took:?}");
    assert!(run.flag("warmed_bridge"));
    run.hold(Pad::default());
    run.wait(3.5);
    assert!((run.shared("warmth") - run.shared("warmth_most")).abs() < 0.1);
    // It is only a bridge now. It can be stood on, and it stays where it is.
    walk(&mut run, 33.0);
    run.wait(6.0);
    let [x, y] = run.hare();
    assert!((x - 33.0).abs() < 0.6 && y > 25.0 && y < 29.0, "{x} {y}");
    walk(&mut run, 47.0);
    walk(&mut run, 19.0);
}

#[test]
fn it_is_found_on_the_road_again() {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        hook: true,
        ..Found::default()
    };
    let mut run = Run::open_area("road", [105.0, 12.43, 0.0, 0.0], found).unwrap();
    run.saved_before(&[("warmed_bridge", SaveValue::Flag(true))]);
    run.wait(3.0);
    // From one end to the other, on foot.
    walk(&mut run, 122.0);
    walk(&mut run, 77.0);
    let [x, y] = run.hare();
    assert!((x - 77.0).abs() < 0.5 && y > 12.0, "{x} {y}");
    // And down through it, for whoever still wants to.
    walk(&mut run, 105.0);
    run.hold(Pad {
        y: -1,
        jump: true,
        ..Pad::default()
    });
    run.wait(0.2);
    run.hold(Pad::default());
    run.until_in("gorge.scene");
}

#[test]
fn it_is_only_a_bridge_to_whoever_cannot_swing() {
    let mut run = at_the_bridge(52.0, false);
    walk(&mut run, 14.0);
    let [x, y] = run.hare();
    assert!((x - 14.0).abs() < 0.5 && (y - 28.43).abs() < 0.1, "{x} {y}");
    assert!(span(&run, "on") < 0.5);
}

#[test]
fn whoever_only_stands_there_is_taken_hold_of() {
    let mut run = at_the_bridge(52.0, true);
    wakes(&mut run);
    run.wait(4.5);
    assert!(run.shared("hurts") > 0.5, "nothing came");
}

#[test]
fn whoever_goes_away_leaves_a_bridge_behind() {
    let mut run = at_the_bridge(14.0, true);
    walk(&mut run, 24.0);
    run.through_the_opening();
    walk(&mut run, 14.0);
    run.wait(1.5);
    assert!(span(&run, "across") < 0.5);
    // Down to the stream.
    walk(&mut run, 5.5);
    run.wait(2.5);
    assert!(run.hare()[1] < 10.0, "{:?}", run.hare());
    assert!(span(&run, "on") < 0.5 && span(&run, "across") > 0.5);
}
