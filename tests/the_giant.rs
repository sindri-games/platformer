//! What holds up the lake, met by somebody who has understood it: its knees,
//! then its hands, then its heart; and whoever falls is caught.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const FIRES: [&str; 5] = ["hearth_2", "hearth_3", "hearth_4", "hearth_5", "hearth_6"];

fn in_the_drip(x: f64, y: f64, before: &[&str]) -> Run {
    on_the_way_up(x, y, 0.0, before)
}

fn on_the_way_up(x: f64, y: f64, vy: f64, before: &[&str]) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        spark: true,
        hook: true,
        coat: true,
        ..Found::default()
    };
    let mut run = Run::open_area("drip", [x, y, 0.0, vy], found).unwrap();
    run.saved_before(&[("hearts", SaveValue::Number(24.0))]);
    for flag in before {
        run.saved_before(&[(flag, SaveValue::Flag(true))]);
    }
    run.wait(0.2);
    run
}

fn giant(run: &Run, name: &str) -> f32 {
    run.board(&format!("Giant.{name}"))
}

fn part(run: &Run) -> u32 {
    giant(run, "part").to_string().parse().unwrap()
}

/// What is about to come down near `x`: where, and how near is too near.
fn falling(run: &Run) -> Vec<(f32, f32)> {
    let hands = [0, 1].into_iter().filter_map(|side| {
        let doing = giant(run, &format!("doing_{side}"));
        (1.5..3.5)
            .contains(&doing)
            .then(|| (giant(run, &format!("x_{side}")), 3.0))
    });
    let ice = (0..4).filter_map(|i| {
        let [at, y] = run.position(run.find(&format!("giant-ice-{i}")).unwrap());
        let up = y - run.hare()[1];
        (up > -1.0 && y < 103.9 && up < 20.0).then_some((at, 1.2))
    });
    hands.chain(ice).collect()
}

/// Which way to the nearest place on a knee that nothing is about to come
/// down on, if this is not one.
fn out_of_it(run: &Run, knee: f32) -> Option<i8> {
    let x = run.hare()[0];
    let falls = falling(run);
    let clear = |x: f32| falls.iter().all(|(at, near)| (at - x).abs() > *near);
    if clear(x) {
        return None;
    }
    let near = (-32i8..=32)
        .map(|k| knee + f32::from(k) * 0.1)
        .filter(|x| clear(*x))
        .min_by(|a, b| (a - x).abs().total_cmp(&(b - x).abs()))?;
    Some(if near > x { 1 } else { -1 })
}

struct Plays {
    jumping: u32,
    rest: u32,
    second: bool,
    was: f32,
}

impl Plays {
    /// To a place, by jumping as often as it takes.
    fn to(&mut self, run: &Run, x: f32, y: f32) -> Pad {
        let [at, up] = run.hare();
        let mut pad = Pad::default();
        if (x - at).abs() > 0.4 {
            pad.x = if x > at { 1 } else { -1 };
        }
        let grounded = run.shared("grounded") > 0.5;
        // Against the rock, a jump is a jump again.
        let clings = !grounded && (at - self.was).abs() < 0.01 && pad.x != 0;
        self.was = at;
        if grounded || clings && run.shared("vy") < 1.0 {
            self.second = false;
        }
        let gap = (x - at).abs() > 3.0 || y > up + 0.8;
        if self.jumping == 0 && self.rest == 0 && gap {
            if grounded {
                self.jumping = 26;
            } else if !self.second && run.shared("vy") < 1.0 && (y > up - 1.0) {
                self.second = true;
                self.jumping = 26;
            }
        }
        self.jumps(&mut pad);
        pad
    }

    fn jumps(&mut self, pad: &mut Pad) {
        if self.jumping > 0 {
            self.jumping -= 1;
            pad.jump = self.jumping > 2;
            if self.jumping == 0 {
                self.rest = 3;
            }
        }
        self.rest = self.rest.saturating_sub(1);
    }
}

fn knees(run: &Run, plays: &mut Plays, step: u32) -> Pad {
    let [x, y] = run.hare();
    let (knee, floor) = if giant(run, "left_knee") < 3.9 {
        (39.5, 77.43)
    } else {
        (62.8, 70.43)
    };
    if (x - knee).abs() > 3.9 || (y - floor).abs() > 4.5 {
        return plays.to(run, knee, floor);
    }
    let mut pad = Pad::default();
    if let Some(way) = out_of_it(run, knee) {
        pad.x = way;
    } else if (x - knee).abs() > 3.0 {
        pad.x = if knee > x { 1 } else { -1 };
    } else {
        pad.flare = step.is_multiple_of(30);
    }
    plays.jumps(&mut pad);
    pad
}

fn hands(run: &Run, plays: &mut Plays, step: u32) -> Pad {
    let [x, y] = run.hare();
    for side in 0..2 {
        let [doing, at, up, warm] =
            ["doing", "x", "y", "warm"].map(|n| giant(run, &format!("{n}_{side}")));
        // Flat out at either side, and then together: over the top.
        if (5.5..6.5).contains(&doing) && plays.jumping == 0 && run.shared("vy") < 2.0 {
            plays.jumping = 26;
        }
        if (3.5..4.5).contains(&doing) && warm < 2.9 && (at - x).abs() < 7.0 && (up - y).abs() < 3.0
        {
            let mut pad = Pad::default();
            let off = at - x;
            if off.abs() > 2.6 || off * run.shared("facing") < 0.0 {
                pad.x = if off > 0.0 { 1 } else { -1 };
            } else {
                pad.flare = step.is_multiple_of(12);
            }
            plays.jumps(&mut pad);
            return pad;
        }
    }
    let mut pad = Pad::default();
    if (x - 39.5).abs() > 3.4 || (y - 77.4).abs() > 4.5 {
        return plays.to(run, 39.5, 77.43);
    }
    if let Some(way) = out_of_it(run, 39.5) {
        pad.x = way;
    }
    plays.jumps(&mut pad);
    pad
}

fn heart(run: &Run, plays: &mut Plays, step: u32) -> Pad {
    let [x, y] = run.hare();
    // Up by the one that is held out on the left, and from there to it.
    let [at, up] = run.position(run.find("giant-palm-0").unwrap());
    let down = giant(run, "down");
    let mut pad = if y > 88.0 {
        plays.to(run, 51.0, 98.0 - down)
    } else if (x - at).abs() < 3.0 && (y - up).abs() < 1.2 {
        // As high as it goes.
        let mut pad = Pad::default();
        if up > 90.0 {
            pad = plays.to(run, 51.0, 98.0 - down);
        }
        pad
    } else if y > 82.0 && x < 41.0 {
        plays.to(run, at, up + 0.5)
    } else {
        // From the knee, once it is low enough.
        if up < 82.5 && (x - 41.5).abs() < 1.2 && y > 77.0 {
            plays.to(run, at - 1.0, up + 1.0)
        } else if run.shared("grounded") > 0.5 && y < 78.0 && !falling(run).is_empty() {
            Pad {
                x: out_of_it(run, 39.5).unwrap_or(0),
                ..Pad::default()
            }
        } else {
            plays.to(run, 41.5, 77.43)
        }
    };
    if (x - 51.0).abs() < 3.4 && y > 98.6 - down - 3.4 {
        pad.flare = step % 14 < 2;
        pad.y = 1;
    }
    pad
}

#[test]
fn it_is_warmed_from_the_knees_up_and_puts_the_lake_down() {
    let mut run = in_the_drip(39.5, 77.43, &FIRES);
    let mut plays = Plays {
        jumping: 0,
        rest: 0,
        second: false,
        was: 0.0,
    };
    let (mut caught, mut held) = (0, false);
    let mut reached = [0u32; 5];
    for step in 0..60 * 220u32 {
        let now = part(&run);
        let hurts = run.shared("hurts");
        reached[now as usize] = reached[now as usize].max(step);
        let pad = if giant(&run, "catching") > 0.5 || step < 60 * 5 {
            Pad::default()
        } else {
            match now {
                1 => knees(&run, &mut plays, step),
                2 => hands(&run, &mut plays, step),
                3 => heart(&run, &mut plays, step),
                _ => Pad::default(),
            }
        };
        run.hold(pad);
        run.advance();
        assert!(
            run.find("giant").is_some(),
            "out of it at {} s in {}: hurt {hurts}, caught {caught}, {reached:?}",
            step / 60,
            run.scene()
        );
        let holds = giant(&run, "catching") > 0.5;
        caught += u32::from(holds && !held);
        held = holds;
        if run.flag("warmed_giant") {
            println!(
                "{} s, hurt {hurts}, caught {caught}, {reached:?}",
                step / 60
            );
            assert!(step > 60 * 45, "over in {}", step / 60);
            assert!(hurts <= 5.0, "{hurts}");
            // And what it held is down, with the hare still on its feet.
            run.wait(8.0);
            for (i, rest) in RESTS.iter().enumerate() {
                assert!((slab(&run, i) - rest).abs() < 0.4, "{i}: {}", slab(&run, i));
            }
            assert!(run.shared("out") < 0.5 && run.hare()[1] > 14.0);
            return;
        }
    }
    panic!(
        "part {} at {:?}: knees {} {}, hands {} {}, heart {}; caught {caught}, {reached:?}",
        part(&run),
        run.hare(),
        giant(&run, "left_knee"),
        giant(&run, "right_knee"),
        giant(&run, "warm_0"),
        giant(&run, "warm_1"),
        giant(&run, "warm")
    );
}

/// Where each piece of the floor of the lake comes to lie.
const RESTS: [f32; 10] = [64.0, 55.0, 52.0, 92.5, 91.5, 41.0, 14.4, 14.4, 14.4, 97.6];

fn slab(run: &Run, i: usize) -> f32 {
    run.position(run.find(&format!("giant-slab-{i}")).unwrap())[1]
}

#[test]
fn a_hand_that_is_warm_does_not_come_again() {
    let mut run = in_the_drip(39.5, 77.43, &FIRES);
    let mut plays = Plays {
        jumping: 0,
        rest: 0,
        second: false,
        was: 0.0,
    };
    let (mut warm, mut lifted, mut other) = ([None::<u32>; 2], false, false);
    for step in 0..60 * 200u32 {
        let now = part(&run);
        let pad = if giant(&run, "catching") > 0.5 || step < 60 * 5 {
            Pad::default()
        } else if now == 1 {
            knees(&run, &mut plays, step)
        } else if warm.iter().all(Option::is_none) {
            hands(&run, &mut plays, step)
        } else {
            // One is enough: only out of the way of the other from here.
            let mut pad = Pad {
                x: out_of_it(&run, 39.5).unwrap_or(0),
                ..Pad::default()
            };
            if (run.hare()[0] - 39.5).abs() > 3.4 {
                pad = plays.to(&run, 39.5, 77.43);
            }
            pad
        };
        run.hold(pad);
        run.advance();
        for (side, warm) in warm.iter_mut().enumerate() {
            let doing = giant(&run, &format!("doing_{side}"));
            if let Some(since) = *warm {
                // It lies there, and goes; and after that it is only ever away.
                assert!(
                    !(0.5..=7.5).contains(&doing) || step - since < 20,
                    "{side} does {doing}, {} s after",
                    (step - since) / 60
                );
                lifted |= doing < 0.5;
                other |= lifted && giant(&run, &format!("doing_{}", 1 - side)) > 0.5;
                if other && step - since > 60 * 20 {
                    assert!(now == 2, "it went on with one hand cold");
                    return;
                }
            } else if giant(&run, &format!("warm_{side}")) > 2.9 {
                *warm = Some(step);
            }
        }
    }
    panic!(
        "part {}: {warm:?}, lifted {lifted}, other {other}",
        part(&run)
    );
}

#[test]
fn what_it_held_can_be_stood_on_and_got_through_both_ways() {
    let mut before = FIRES.to_vec();
    before.push("warmed_giant");
    for (x, top) in [
        (51.6f32, 64.0f32),
        (71.0, 55.0),
        (32.6, 52.0),
        (68.0, 92.5),
        (34.5, 91.5),
        (51.6, 41.0),
        (45.0, 97.6),
    ] {
        let mut run = in_the_drip(f64::from(x), f64::from(top) + 1.5, &before);
        run.wait(1.5);
        let stands = run.hare()[1];
        assert!((stands - top - 0.43).abs() < 0.3, "{x} {top}: {stands}");
        // Down through it,
        run.hold(Pad {
            y: -1,
            ..Pad::default()
        });
        run.wait(0.1);
        run.hold(Pad {
            y: -1,
            jump: true,
            ..Pad::default()
        });
        run.wait(0.3);
        assert!(run.hare()[1] < top - 0.5, "{x} {top}: {}", run.hare()[1]);
        // and up through it.
        let mut run = on_the_way_up(f64::from(x), f64::from(top) - 1.2, 16.0, &before);
        run.wait(1.5);
        assert!(
            (run.hare()[1] - stands).abs() < 0.3,
            "{x} {top}: only {}",
            run.hare()[1]
        );
    }
    // And there is something to stand on where there was only water.
    for x in [21.6, 30.0, 51.6] {
        let mut run = in_the_drip(x, 16.0, &before);
        run.wait(4.0);
        assert!(
            run.hare()[1] > 14.0 && run.shared("hurts") < 0.5,
            "{x}: {:?}",
            run.hare()
        );
    }
}

#[test]
fn whoever_falls_is_caught_and_put_back() {
    let mut run = in_the_drip(39.5, 77.43, &FIRES);
    run.wait(4.5);
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(0.9);
    run.hold(Pad::default());
    let mut lowest = 100.0f32;
    for _ in 0..60 * 9 {
        run.advance();
        lowest = lowest.min(run.hare()[1]);
    }
    assert!(lowest < 63.0, "it never fell: {lowest}");
    assert!(lowest > 45.0, "nobody caught it: {lowest}");
    assert!(run.hare()[1] > 69.0, "it is at {:?}", run.hare());
}

/// Down the side of a pillar, holding on to it all the way: that is falling too. (On
/// the left of the right one the hand is there before the rock is.)
#[test]
fn whoever_slides_down_a_wall_is_caught_as_well() {
    let mut slid = Vec::new();
    for (knee, floor, out, far) in [
        (39.5, 77.43, 1i8, 0.62),
        (39.5, 77.43, -1, 0.62),
        (62.8, 70.43, 1, 0.7),
    ] {
        let mut run = in_the_drip(knee, floor, &FIRES);
        run.wait(0.6);
        run.through_the_opening();
        let push = |x| Pad {
            x,
            ..Pad::default()
        };
        run.hold(push(out));
        run.wait(far);
        let (mut lowest, mut clung, mut caught) = (100.0f32, 0, false);
        for _ in 0..60 * 9 {
            // Back against the rock, and still at it all the way up.
            caught |= giant(&run, "catching") > 0.5;
            let up = caught && f64::from(run.hare()[1]) > floor - 0.5;
            run.hold(push(if up { 0 } else { -out }));
            run.advance();
            lowest = lowest.min(run.hare()[1]);
            clung += u32::from((run.shared("vy") + 3.0).abs() < 0.2);
        }
        slid.push((knee, out, lowest, clung, run.hare()));
    }
    println!("{slid:?}");
    for (knee, out, lowest, clung, hare) in &slid {
        assert!(
            *lowest < 63.0 && *clung > 10,
            "{knee} {out} did not slide: {slid:?}"
        );
        assert!(hare[1] > 69.0, "{knee} {out} was left there: {slid:?}");
    }
}

#[test]
fn it_sleeps_until_there_is_fire_enough() {
    let mut run = in_the_drip(39.5, 77.43, &FIRES[..4]);
    run.wait(3.0);
    assert!(part(&run) == 0 && giant(&run, "on") < 0.5);
}

#[test]
fn after_that_its_hand_goes_up_from_the_bottom_of_it_all() {
    let mut before = FIRES.to_vec();
    before.push("warmed_giant");
    let mut run = in_the_drip(14.0, 27.43, &before);
    // It comes down for whoever is there.
    run.wait(12.0);
    let hand = run.find("giant-palm-0").unwrap();
    assert!(run.position(hand)[1] < 26.0, "{:?}", run.position(hand));
    let mut plays = Plays {
        jumping: 0,
        rest: 0,
        second: false,
        was: 0.0,
    };
    for _ in 0..60 * 20 {
        let pad = if run.position(hand)[1] > 27.0 {
            Pad::default()
        } else {
            plays.to(&run, 24.0, 25.4)
        };
        run.hold(pad);
        run.advance();
        if run.hare()[1] > 84.0 {
            return;
        }
    }
    panic!("no further than {:?}", run.hare());
}
