//! The stoker of the old works, met by somebody who watches it: it throws dead
//! coal, and what is lit goes back in at its door.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

/// The furnace room, from the shaft at its far end to the way in.
const ROOM: [f32; 2] = [46.0, 86.0];
const FLOOR: f32 = 4.0;

fn found() -> Found {
    Found {
        flare: true,
        dash: true,
        claws: true,
        ..Found::default()
    }
}

fn in_the_works(x: f64, y: f64) -> Run {
    Run::open_area("works", [x, y + 0.43, 0.0, 0.0], found()).unwrap()
}

fn place(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).expect(name))
}

fn towards(from: f32, to: f32) -> i8 {
    if to > from { 1 } else { -1 }
}

/// Somebody at their first shift: what they saw last, and what they are at.
#[derive(Default)]
struct Hand {
    was: [[f32; 2]; 9],
    jump_for: u32,
    rest: u32,
    on: usize,
}

impl Hand {
    /// What is coming down, or running along the floor, or being poured, is
    /// dealt with first; then whatever is lying about, or the open door.
    fn shift(&mut self, run: &Run) -> Pad {
        let [x, y] = run.hare();
        let it = place(run, "stoker")[0];
        let off = (it - x).abs();
        let away = -towards(x, it);
        let mut pad = Pad::default();
        self.rest = self.rest.saturating_sub(1);
        if off < 7.0 {
            pad.x = away;
        } else if off > 10.0 {
            pad.x = -away;
        }
        if run.board("Shift.stunned") > 0.5 && self.jump_for == 0 {
            // Its door is open, and it is not looking.
            pad.x = if off > 2.6 { -away } else { 0 };
            pad.flare = off < 3.2 && self.rest == 0;
        } else {
            self.stoop(run, &mut pad, it);
        }
        for i in 0..2 {
            let at = place(run, &format!("ash-run-{i}"));
            if at[1] > 0.0 && (at[0] - x).abs() < 2.4 && self.jump_for == 0 && y < FLOOR + 0.6 {
                self.jump_for = 20;
            }
        }
        if run.board("Shift.ploughs") > 0.5 && self.jump_for == 0 && off < 6.5 {
            self.jump_for = 26;
        }
        if run.board("Shift.ploughs") > 0.5 && off < 7.0 {
            pad.x = -away;
        }
        if run.board("Shift.draws") > 0.5 || run.board("Shift.warns") > 0.5 && off < 9.0 {
            pad.x = away;
        }
        let pour = run.board("Shift.pours_x") - x;
        if run.board("Shift.pours_until") > run.shared("clock") && pour.abs() < 2.2 {
            pad.x = -towards(0.0, pour);
        }
        if x > ROOM[1] - 1.2 && pad.x > 0 || x < ROOM[0] + 1.2 && pad.x < 0 {
            pad.x = 0;
            // Cornered, it is better to go over.
            if off < 4.5 && self.jump_for == 0 {
                self.jump_for = 30;
            }
        }
        if self.jump_for > 0 {
            self.jump_for -= 1;
            pad.jump = self.jump_for > 0;
            if off < 5.0 {
                pad.x = -away;
            }
        }
        pad
    }

    /// Lights what is in the air above, and what is lying on the floor.
    fn stoop(&mut self, run: &Run, pad: &mut Pad, it: f32) {
        let [x, y] = run.hare();
        for i in 0..9 {
            let at = place(run, &format!("dead-coal-{i}"));
            let falls = at[1] < self.was[i][1];
            self.was[i] = at;
            let (dx, dy) = (at[0] - x, at[1] - y);
            if at[1] > FLOOR && falls && dx.abs() < 2.2 && dy < 2.6 && self.rest == 0 {
                pad.y = i8::from(dy > 1.0);
                pad.x = if dx.abs() > 0.5 || dy < 1.0 {
                    towards(0.0, dx)
                } else {
                    0
                };
                pad.flare = true;
            }
        }
        if pad.flare {
            self.rest = 20;
            return;
        }
        let heap = (0..5)
            .map(|i| place(run, &format!("heap-{i}")))
            // Not one that it is standing over.
            .filter(|at| at[1] > 0.0 && (2.6..9.0).contains(&(at[0] - it).abs()))
            .map(|at| at[0] - x)
            .min_by(|a, b| a.abs().total_cmp(&b.abs()));
        if let Some(dx) = heap
            && dx.abs() < 9.0
        {
            pad.x = towards(0.0, dx);
            if dx.abs() < 1.9 && self.rest == 0 && y < FLOOR + 1.0 {
                pad.flare = true;
                self.rest = 30;
            }
        }
    }

    /// Up through the grates, from bed to bed, and past what comes down.
    fn climb(&mut self, run: &Run) -> Pad {
        let [x, y] = run.hare();
        let mut pad = Pad::default();
        self.rest = self.rest.saturating_sub(1);
        // What is thrown up after them goes back the way it came.
        for i in 0..9 {
            let at = place(run, &format!("dead-coal-{i}"));
            let (dx, dy) = (at[0] - x, at[1] - y);
            if at[1] > 0.0 && dx.abs() < 1.9 && dy.abs() < 1.9 && self.rest == 0 {
                pad.y = if dy > 0.9 {
                    1
                } else if dy < -0.9 {
                    -1
                } else {
                    0
                };
                pad.x = if dx.abs() > 0.5 { towards(0.0, dx) } else { 0 };
                pad.flare = true;
                self.rest = 20;
                return pad;
            }
        }
        // The ledges there are, by their tops, and where to be on each.
        let way = [
            (25.0, 119.0),
            (28.0, 112.6),
            (31.0, 117.4),
            (34.0, 112.6),
            (37.0, 117.4),
            (40.0, 114.0),
        ];
        let lit = run.board("Shift.lit");
        let bed = [(25.0, 120.5), (31.0, 119.5), (34.0, 110.0), (40.0, 113.5)]
            [[0.5, 1.5, 2.5].iter().filter(|n| lit > **n).count()];
        let grounded = run.shared("grounded") > 0.5;
        if grounded {
            self.on = way.iter().rposition(|l| y > l.0 + 0.2).unwrap_or(0);
        }
        let on = self.on;
        if (y - 0.43 - bed.0).abs() < 0.6 && grounded {
            if (bed.1 - x).abs() > 1.6 {
                pad.x = towards(x, bed.1);
            } else if self.rest == 0 {
                pad.flare = true;
                self.rest = 24;
            }
            return pad;
        }
        if on + 1 < way.len() {
            let to = way[on + 1].1;
            pad.x = if (to - x).abs() > 0.4 {
                towards(x, to)
            } else {
                0
            };
            // From the edge of what it is on, and not into what is coming down.
            let edge = if to > x { 113.3 } else { 116.7 };
            let beat = run.board("Shift.clock") / 0.27 % 12.0;
            let ash = beat > 0.4 && beat < 8.0;
            let there = on.is_multiple_of(2) && x > 116.3 || on % 2 == 1 && x < 113.7;
            if grounded && there && (x - edge).abs() < 0.4 {
                if ash {
                    pad.x = 0;
                } else if self.jump_for == 0 {
                    self.jump_for = 26;
                }
            } else if grounded && !there {
                // The wrong side of it, on the floor.
                let side = if on.is_multiple_of(2) { 1 } else { -1 };
                pad.x = if ash && (x - 115.0).abs() > 1.2 {
                    0
                } else {
                    side
                };
            }
        }
        if self.jump_for > 0 {
            self.jump_for -= 1;
            pad.jump = self.jump_for > 2;
        }
        pad
    }
}

/// Which part of it they got to: five is out at the other end.
fn work_the_shift(run: &mut Run, seconds: u32) -> f32 {
    let mut hand = Hand::default();
    for _ in 0..seconds * 60 {
        if run.board("Shift.part") > 3.5 {
            return 5.0;
        }
        if run.shared("falls") > 0.5 {
            break;
        }
        // While everything stands still, so does whoever plays.
        if run.board("Blow.hold") > 0.0 {
            run.advance();
            continue;
        }
        let pad = if run.board("Shift.inside") < 0.5 {
            hand.shift(run)
        } else if run.board("Shift.lit") < 3.5 {
            hand.climb(run)
        } else {
            leave(run)
        };
        run.hold(pad);
        run.advance();
    }
    run.board("Shift.part")
}

/// With what the last of it left; down, and out by the way nobody goes.
fn leave(run: &Run) -> Pad {
    let [x, y] = run.hare();
    if run.shared("reading") > 0.5 {
        return Pad {
            jump: (run.shared("clock") * 4.0) % 2.0 < 1.0,
            ..Pad::default()
        };
    }
    if !run.flag("found_blue") {
        return Pad {
            x: towards(x, 116.5),
            ..Pad::default()
        };
    }
    if y > 26.0 {
        return Pad {
            x: if y <= 39.0 { 0 } else { towards(x, 109.0) },
            y: -1,
            jump: (run.shared("clock") * 4.0) % 2.0 < 1.0,
            ..Pad::default()
        };
    }
    Pad {
        x: -1,
        dash: x < 109.0,
        ..Pad::default()
    }
}

#[test]
fn it_can_be_given_a_light_and_goes_back_to_its_place() {
    let mut run = in_the_works(70.0, 4.0);
    run.wait(0.3);
    let got_to = work_the_shift(&mut run, 200);
    assert!(
        got_to > 4.5,
        "{got_to}: {:?} {}",
        run.hare(),
        run.board("Shift.warm")
    );
    assert!(run.flag("found_blue") && run.flag("belts_on"));
    run.hold(Pad::default());
    run.wait(14.0);
    assert!(run.flag("warmed_stoker"));
    assert!((place(&run, "stoker")[0] - 49.0).abs() < 0.1);
    assert!(place(&run, "rime-0")[1] < FLOOR);
    assert!(!run.flag("fire_7"), "that is for the hare to do");
}

#[test]
fn a_flare_on_iron_is_only_a_noise() {
    let mut run = in_the_works(70.0, 4.0);
    // Close to, facing it, and nothing but flares.
    for step in 0..60 * 8 {
        let it = place(&run, "stoker")[0];
        let x = run.hare()[0];
        run.hold(Pad {
            x: if (it - x).abs() > 2.6 {
                towards(x, it)
            } else {
                0
            },
            flare: step % 24 < 4,
            ..Pad::default()
        });
        run.advance();
    }
    assert!(!run.flag("warmed_stoker"));
}

#[test]
fn it_goes_back_to_its_shovelling_when_nobody_is_left() {
    let mut run = in_the_works(64.0, 4.0);
    run.saved_before(&[
        ("rest_area", SaveValue::Number(5.0)),
        ("rest_x", SaveValue::Number(98.5)),
        ("rest_y", SaveValue::Number(4.44)),
        ("dug", SaveValue::Flag(true)),
    ]);
    for _ in 0..60 * 60 {
        run.advance();
        if run.shared("falls") > 0.5 {
            break;
        }
    }
    assert!(run.shared("falls") > 0.5, "never out of warmth");
    run.wait(1.5);
    assert!((run.hare()[0] - 98.5).abs() < 0.3, "{:?}", run.hare());
    assert!((place(&run, "stoker")[0] - 49.0).abs() < 0.1);
}

#[test]
fn the_furnace_waits_for_it_and_then_the_works_run_warm() {
    let mut run = in_the_works(56.0, 4.0);
    run.saved_before(&[("warmed_stoker", SaveValue::Flag(true))]);
    run.wait(2.0);
    let crane = place(&run, "slab-0")[0];
    run.wait(1.0);
    assert!(
        (place(&run, "slab-0")[0] - crane).abs() < 0.01,
        "the crane is stopped"
    );
    assert!(!run.flag("fire_7"));
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    run.wait(0.9);
    run.hold(Pad::default());
    assert!(run.flag("fire_7"), "{:?}", run.hare());
    run.wait(2.0);
    assert!((place(&run, "slab-0")[0] - crane).abs() > 0.5);
    for i in 0..4 {
        assert!(place(&run, &format!("door-{i}"))[1] < 0.0, "door {i}");
    }
    // And what blew cold carries the hare up, out of the furnace room.
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    for _ in 0..200 {
        run.advance();
        if run.hare()[0] < 42.0 {
            break;
        }
    }
    run.hold(Pad::default());
    run.wait(3.0);
    assert!(run.hare()[1] > 25.0, "{:?}", run.hare());
}

#[test]
fn an_old_rest_in_the_works_is_not_in_the_rock() {
    let mut run = Run::open().unwrap();
    run.saved_before(&[
        ("one_world", SaveValue::Flag(true)),
        ("rest_area", SaveValue::Number(5.0)),
        ("rest_x", SaveValue::Number(149.5)),
        ("rest_y", SaveValue::Number(22.44)),
    ]);
    run.wait(0.2);
    run.press("play");
    run.wait(1.5);
    assert_eq!(run.scene(), "drip.scene");
}
