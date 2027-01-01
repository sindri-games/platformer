//! The quilt under Hearthwick, met by somebody who watches it: what it does is
//! told by how it hangs, and can be got out from under by moving and jumping.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

/// The dormitory, from the door the stove opens to the ice at the way in.
const ROOM: [f32; 2] = [66.0, 120.0];
const FLOOR: f32 = 26.0;

fn found() -> Found {
    Found {
        flare: true,
        dash: true,
        ..Found::default()
    }
}

fn in_the_dormitory(x: f64) -> Run {
    Run::open_area("undercroft", [x, 26.43, 0.0, 0.0], found()).unwrap()
}

fn place(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).expect(name))
}

fn towards(from: f32, to: f32) -> i8 {
    if to > from { 1 } else { -1 }
}

fn bed(run: &Run, name: &str) -> f32 {
    run.board(&format!("Bed.{name}"))
}

/// How quick somebody is at the flare, and how near they like to be to a thing
/// before they jump it.
#[derive(Clone, Copy)]
struct Hands {
    pause: u32,
    jumps_at: f32,
}

const CAREFUL: Hands = Hands {
    pause: 28,
    jumps_at: 3.6,
};

/// Every thread that is there, or is about to be: from where, to where.
fn threads(run: &Run) -> Vec<[f32; 4]> {
    (0..6)
        .filter_map(|i| {
            let id = run.find(&format!("seam-{i}"))?;
            let at = &run.world.get(id)?.transform_3d?;
            let [x, y] = [at.position[0], at.position[1]];
            if y < 0.0 {
                return None;
            }
            let (sin, cos) = run_turn(run, id).sin_cos();
            let half = at.scale[0] / 2.0;
            Some([
                x - cos * half,
                y - sin * half,
                x + cos * half,
                y + sin * half,
            ])
        })
        .collect()
}

fn run_turn(run: &Run, id: sindri_core::EntityId) -> f32 {
    let [.., z, w] = run.world.get(id).unwrap().transform_3d.unwrap().rotation;
    2.0 * z.atan2(w)
}

/// The nearest there is of a thread to somewhere.
fn nearest_of(thread: [f32; 4], [x, y]: [f32; 2]) -> [f32; 2] {
    let [ax, ay, bx, by] = thread;
    let (dx, dy) = (bx - ax, by - ay);
    let along = ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy).max(0.01);
    let along = along.clamp(0.0, 1.0);
    [ax + dx * along, ay + dy * along]
}

/// The loose stitch, and not where the needle is coming. What there is to flare.
fn under_it(run: &Run, pad: &mut Pad, jump_for: &mut u32) -> Option<[f32; 2]> {
    let [x, y] = run.hare();
    let grounded = run.shared("grounded") > 0.5;
    let mut target = None;

    let stitch = (0..3)
        .map(|i| place(run, &format!("stitch-{i}")))
        .filter(|at| at[1] > 0.0)
        .min_by(|a, b| (a[0] - x).abs().total_cmp(&(b[0] - x).abs()));
    if let Some([sx, sy]) = stitch {
        if (sx - x).abs() > 0.4 {
            pad.x = towards(x, sx);
        } else {
            pad.y = 1;
            if sy - y > 1.9 && grounded && *jump_for == 0 {
                *jump_for = 14;
            }
        }
        if (sx - x).abs() < 0.6 && sy - y < 2.1 {
            target = Some([x, sy]);
        }
    }
    let dent = place(run, "dent");
    if dent[1] > 0.0 && (dent[0] - x).abs() < 1.0 {
        pad.x = if dent[0] > x { -1 } else { 1 };
        if (x - bed(run, "cover_x")).abs() > 6.0 {
            pad.x = towards(x, bed(run, "cover_x"));
        }
    }
    target
}

fn a_thread_close_by(run: &Run, stance: u8, pad: &mut Pad) -> Option<[f32; 2]> {
    let [x, y] = run.hare();
    let mut found = None;
    for thread in threads(run) {
        let near = nearest_of(thread, [x, y]);
        let far = (near[0] - x).hypot(near[1] - y);
        if far < 1.9 {
            found = Some(near);
            if far < 0.9 && !matches!(stance, 2 | 6 | 7) && (near[0] - x).abs() > 0.2 {
                pad.x = -towards(x, near[0]);
            }
        }
    }
    found
}

/// What is shaken out comes straight down.
fn step_out_from_under_ice(run: &Run, pad: &mut Pad) {
    let [x, _] = run.hare();
    for i in 0..8 {
        let [needle_x, needle_y] = place(run, &format!("needle-{i}"));
        if needle_y > FLOOR && (needle_x - x).abs() < 0.9 {
            pad.x = -towards(x, needle_x);
        }
    }
}

/// Whoever is in the air already is not thrown.
fn a_swell_is_near(run: &Run) -> bool {
    ["swell_0", "swell_1"].iter().any(|name| {
        let off = bed(run, name) - run.hare()[0];
        off * bed(run, "way") < 0.0 && off.abs() < 3.4
    })
}

/// Somebody who watches it and answers what they see. Gives up when the hare
/// goes home, or at the end of a part, if they were only asked to play so far.
fn play_the_room(run: &mut Run, seconds: u32, until: f32, hands: Hands) -> bool {
    let mut was = place(run, "quilt");
    let (mut jump_for, mut flared, mut from_under) = (0, 0, 0);
    let middle = f32::midpoint(ROOM[0], ROOM[1]);
    for step in 0..seconds * 60 {
        if run.flag("warmed_quilt") || bed(run, "part") >= until {
            return true;
        }
        let [x, y] = run.hare();
        let up = y - FLOOR - 0.43;
        let grounded = run.shared("grounded") > 0.5;
        let quilt = place(run, "quilt");
        let speed = (quilt[0] - was[0]) * 60.0;
        was = quilt;
        let stance = (0..15_u8)
            .find(|n| (f32::from(*n) - bed(run, "stance")).abs() < 0.5)
            .unwrap_or(0);
        let (flock, way, hurts) = (bed(run, "x"), bed(run, "way"), bed(run, "hurts") > 0.5);
        let mut pad = Pad::default();
        // What is worth a flare, if it can be got at.
        let mut target = None;
        if stance != 2 && stance != 6 && stance != 7 {
            from_under = 0;
        }
        match stance {
            // About on its own feet, or lying where it fell.
            1 => {
                let off = quilt[0] - x;
                if off.abs() > 3.0 {
                    pad.x = towards(x, quilt[0]);
                } else if off.abs() < 2.2 {
                    pad.x = -towards(x, quilt[0]);
                }
                target = Some([quilt[0], y]).filter(|_| off.abs() < 4.2);
            }
            // Overhead, whatever it is, go one way and keep going.
            2 | 6 | 7 => {
                if from_under == 0 {
                    from_under = towards(x, middle);
                }
                pad.x = from_under;
            }
            // Rolling: over it.
            3 => {
                let off = quilt[0] - x;
                if speed * off < 0.0 && off.abs() < 6.0 {
                    if off.abs() < hands.jumps_at && jump_for == 0 && grounded {
                        jump_for = 24;
                    }
                    pad.x = towards(x, quilt[0]);
                }
            }
            // Under it: the loose stitch, and not where the needle is coming.
            4 => target = under_it(run, &mut pad, &mut jump_for),
            // Spent: now.
            8 => {
                if (flock - x).abs() > 1.9 {
                    pad.x = towards(x, flock);
                }
                target = Some([flock, y]).filter(|_| (flock - x).abs() < 3.4 && up < 1.5);
            }
            // A wave to be jumped, a wall with a way through it higher up.
            9 | 11 => {
                let off = flock - x;
                let low_way = stance == 11 && bed(run, "gap") < 1.0;
                if hurts && off * way < 0.0 && off.abs() < hands.jumps_at + 1.6 && !low_way {
                    if jump_for == 0 && grounded {
                        jump_for = 30;
                    }
                    pad.x = towards(x, flock);
                }
            }
            13 if grounded && jump_for == 0 && a_swell_is_near(run) => jump_for = 8,
            _ => {}
        }
        // A thread close by is burnt through, whatever else there is.
        let thread = a_thread_close_by(run, stance, &mut pad);
        let look_up = thread.is_some_and(|near| near[1] - y > 0.9 && (near[0] - x).abs() < 0.9);
        target = thread.or(target);
        step_out_from_under_ice(run, &mut pad);
        if x < ROOM[0] + 0.8 && pad.x < 0 || x > ROOM[1] - 0.8 && pad.x > 0 {
            pad.x = 0;
        }
        if jump_for > 0 {
            jump_for -= 1;
            pad.jump = jump_for > 0;
        }
        if let Some([tx, _]) = target
            && step >= flared + hands.pause
        {
            flared = step;
            pad.flare = true;
            if look_up {
                pad.y = 1;
            } else if pad.y == 0 {
                pad.x = towards(x, tx);
            }
        }
        // Nothing to do and nothing coming: what there is in the lantern.
        let hurt = run.shared("warmth") < run.shared("warmth_most");
        if hurt && target.is_none() && grounded && !hurts && pad == Pad::default() {
            pad.lantern = true;
        }
        run.hold(pad);
        run.advance();
        if run.shared("leaving") > 0.5 || run.shared("falls") > 0.5 {
            return false;
        }
    }
    false
}

/// Far enough on that it is in pieces, or sewn to the room, when it gets up.
fn once_it_has_come_to(part: f32, warm: f32) -> Run {
    let mut run = in_the_dormitory(97.0);
    run.set_board("Bed.part", part);
    run.set_board("Bed.warm", warm);
    run
}

/// How many of the steps that warm patches make are there to be stood on.
fn steps(run: &Run) -> usize {
    (0..8)
        .filter(|i| place(run, &format!("patch-step-{i}"))[1] > FLOOR)
        .count()
}

/// It is behind whoever comes, on the roof, and goes as long as they go; and what
/// they have lit goes out behind them. The last of it, and it is down.
#[test]
fn it_comes_after_them_along_the_roof_and_then_down() {
    let mut run = in_the_dormitory(118.0);
    let lit = |run: &Run, i: usize| {
        let lamp = run.find(&format!("night-lamp-{i}")).unwrap();
        let parts = &run.world.get(lamp).unwrap().components;
        parts["sindri.animation.sprite"]["playing"] == "lit"
    };
    let goes = |run: &mut Run, to: f32| {
        while run.hare()[0] > to {
            run.hold(Pad {
                x: -1,
                ..Pad::default()
            });
            run.advance();
        }
        run.hold(Pad::default());
    };
    run.wait(0.2);
    goes(&mut run, 110.0);
    run.wait(1.0);
    let at = bed(&run, "on_roof_x");
    assert!((4.0..12.0).contains(&(at - run.hare()[0])), "{at}");
    // It is as quiet as they are.
    run.wait(2.0);
    assert!((bed(&run, "on_roof_x") - at).abs() < 0.1);
    assert!(place(&run, "quilt")[1] > FLOOR + 6.0);
    assert!(lit(&run, 1));
    goes(&mut run, 102.0);
    run.wait(1.0);
    assert!(bed(&run, "on_roof_x") < at - 3.0);
    assert!(!lit(&run, 0) && run.shared("hurts") < 0.5);
    assert!(run.board("Opening.since") < 0.0);
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    for _ in 0..60 {
        run.advance();
        if run.board("Opening.since") >= 0.0 {
            break;
        }
    }
    assert!(run.board("Opening.since") >= 0.0, "{:?}", run.hare());
    run.through_the_opening();
    assert!((0..3).all(|i| !lit(&run, i)));
    assert!(place(&run, "quilt")[1] < FLOOR + 6.0);
    assert!(run.flag("met_quilt") && run.shared("hurts") < 0.5);
}

/// The first anybody sees of it is the washing; and then there is only the line.
#[test]
fn it_is_on_the_line_only_until_nobody_looks() {
    let mut run = Run::open_area("undercroft", [80.3, 10.43, 0.0, 0.0], found()).unwrap();
    run.wait(1.0);
    assert!(place(&run, "hung-quilt-0")[1] > 0.0, "{:?}", run.hare());
    assert!(!run.flag("quilt_off_the_line"));
    let mut run = Run::open_area("undercroft", [80.3, 10.43, 0.0, 0.0], found()).unwrap();
    run.saved_before(&[("quilt_off_the_line", SaveValue::Flag(true))]);
    run.wait(1.0);
    assert!(place(&run, "hung-quilt-0")[1] < 0.0);
}

#[test]
fn it_can_be_warmed_and_goes_round_everybody() {
    let mut run = in_the_dormitory(97.0);
    run.wait(0.3);
    run.through_the_opening();
    assert!(play_the_room(&mut run, 60, 2.0, CAREFUL), "still whole");
    assert!(place(&run, "rime-0")[1] > FLOOR);
    assert!(play_the_room(&mut run, 120, 3.0, CAREFUL), "in pieces");
    assert!(run.flag("quilt_apart"));
    assert!(steps(&run) >= 5, "{} steps", steps(&run));
    assert!(play_the_room(&mut run, 180, 9.0, CAREFUL), "sewn in");
    run.hold(Pad::default());
    // Over the hare first, then over all of them, and then it is a quilt.
    let mut round = 0.0_f32;
    for _ in 0..22 * 60 {
        run.advance();
        round = round.max(bed(&run, "round"));
    }
    assert!(round > 0.9);
    assert!(run.flag("tucked_in"));
    assert_eq!(steps(&run), 0);
    let [x, y] = place(&run, "quilt");
    assert!(
        (x - 92.0).abs() < 0.1 && (y - FLOOR).abs() < 0.1,
        "{x}, {y}"
    );
    assert!(place(&run, "rime-0")[1] < FLOOR);
    // And whoever stands by it is let in, and rests there.
    run.hold(Pad {
        x: towards(run.hare()[0], 93.0),
        ..Pad::default()
    });
    for _ in 0..600 {
        run.advance();
        if (run.hare()[0] - 93.0).abs() < 0.4 {
            break;
        }
    }
    run.hold(Pad::default());
    run.wait(1.5);
    assert!((run.number("rest_x") - 93.0).abs() < 1.5);
}

/// Until the hare has none left, and the fire is home.
fn stand_there_until_it_is_over(run: &mut Run) {
    run.saved_before(&[
        ("rest_area", SaveValue::Number(13.0)),
        ("rest_x", SaveValue::Number(125.5)),
        ("rest_y", SaveValue::Number(26.44)),
    ]);
    for _ in 0..90 * 60 {
        run.advance();
        if run.shared("falls") > 0.5 {
            break;
        }
    }
    assert!(run.shared("falls") > 0.5, "never out of warmth");
    run.wait(4.0);
}

#[test]
fn it_has_the_better_of_whoever_does_nothing_and_lies_down_again() {
    let mut run = in_the_dormitory(97.0);
    stand_there_until_it_is_over(&mut run);
    assert!((run.hare()[0] - 125.5).abs() < 0.3, "{:?}", run.hare());
    assert!((place(&run, "quilt")[0] - 92.0).abs() < 0.1);
    assert!(bed(&run, "warm") < 0.1 && bed(&run, "covered") < 0.1);
    assert!(!run.flag("warmed_quilt"));
}

#[test]
fn what_has_come_apart_stays_so() {
    let mut run = once_it_has_come_to(3.0, 22.0);
    run.saved_before(&[("quilt_apart", SaveValue::Flag(true))]);
    stand_there_until_it_is_over(&mut run);
    assert!((bed(&run, "part") - 2.0).abs() < 0.1);
    assert!((bed(&run, "warm") - 10.0).abs() < 0.1);
    assert!((bed(&run, "cold") - 40.0).abs() < 0.1);
    assert!(bed(&run, "lined") < 0.1);
    assert!((0..6).all(|i| place(&run, &format!("seam-{i}"))[1] < 0.0));
}

#[test]
fn under_it_there_is_a_loose_stitch_and_it_gets_cold() {
    let under = || {
        let mut run = in_the_dormitory(97.0);
        for _ in 0..20 * 60 {
            run.advance();
            if bed(&run, "covered") > 0.9 {
                return run;
            }
        }
        panic!("it never came down on them");
    };
    // Coming down on somebody does them no harm: staying there does.
    let mut run = under();
    assert!(run.shared("hurts") < 0.5);
    let warm = bed(&run, "warm");
    let (left, right) = (bed(&run, "cover_x") - 7.0, bed(&run, "cover_x") + 7.0);
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(1.8);
    assert!((left..right).contains(&run.hare()[0]), "{:?}", run.hare());
    run.hold(Pad::default());
    run.wait(12.0);
    assert!(run.shared("hurts") > 0.5);
    assert!(bed(&run, "covered") > 0.9);

    let mut run = under();
    for _ in 0..12 * 60 {
        play_the_room_a_moment(&mut run);
        if bed(&run, "covered") < 0.1 {
            break;
        }
    }
    assert!(bed(&run, "covered") < 0.1, "still under it");
    assert!(bed(&run, "warm") > warm + 1.5);
}

/// Straight for the stitch, and flares under it.
fn play_the_room_a_moment(run: &mut Run) {
    let [x, y] = run.hare();
    let [sx, sy] = place(run, "stitch-0");
    let mut pad = Pad::default();
    if sy > 0.0 {
        if (sx - x).abs() > 0.4 {
            pad.x = towards(x, sx);
        } else {
            pad.y = 1;
            pad.jump = sy - y > 1.9;
            pad.flare = run.shared("clock") % 0.6 < 0.1;
        }
    }
    run.hold(pad);
    run.advance();
}

#[test]
fn the_stove_waits_for_it_and_then_thaws_the_place() {
    // Not while it is still about, however near the stove is.
    let mut run = in_the_dormitory(67.5);
    run.wait(0.5);
    assert!(!run.flag("fire_6"));
    let hoist = place(&run, "slab-0")[1];

    let mut run = in_the_dormitory(73.0);
    run.saved_before(&[("warmed_quilt", SaveValue::Flag(true))]);
    run.wait(3.0);
    assert!((place(&run, "slab-0")[1] - hoist).abs() < 0.01);
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    run.wait(0.8);
    run.hold(Pad::default());
    run.wait(3.0);
    assert!(run.flag("fire_6"));
    // The door is out of the way, so is the ice on the water, and the hoist runs.
    for i in 0..4 {
        assert!(place(&run, &format!("door-{i}"))[1] < 0.0, "door {i}");
    }
    assert!(place(&run, "slab-0")[1] > hoist + 1.0);
}

#[test]
fn a_moth_leaves_off_once_its_lamp_is_lit() {
    let mut run = Run::open_area("undercroft", [205.0, 31.43, 0.0, 0.0], found()).unwrap();
    run.wait(1.0);
    let far = |run: &Run| {
        (0..2)
            .filter_map(|i| run.find(&format!("moth-{i}")))
            .map(|id| run.position(id))
            .map(|[x, y]| (x - 205.0).hypot(y - 34.4))
            .fold(0.0, f32::max)
    };
    assert!(far(&run) > 1.5);
    run.hold(Pad {
        y: 1,
        flare: true,
        jump: true,
        ..Pad::default()
    });
    run.wait(0.4);
    run.hold(Pad {
        y: 1,
        flare: false,
        ..Pad::default()
    });
    run.wait(2.0);
    // One may have been warmed by the flare itself, and be off.
    assert!((0..2).any(|i| run.find(&format!("moth-{i}")).is_some()));
    assert!(far(&run) < 1.2, "{}", far(&run));
}

#[test]
fn the_hoist_goes_up_the_well_and_the_hare_with_it() {
    let mut run = Run::open_area("undercroft", [10.5, 21.0, 0.0, 0.0], found()).unwrap();
    run.saved_before(&[
        ("warmed_quilt", SaveValue::Flag(true)),
        ("fire_6", SaveValue::Flag(true)),
    ]);
    run.wait(7.5);
    assert!(run.hare()[1] > 53.0, "{:?}", run.hare());
}
