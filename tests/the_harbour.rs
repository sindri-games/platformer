//! The cold light goes round: it freezes the sea, and empties the lantern.
use sindri_core::SaveValue;
use tinderfoot::{
    Run,
    sim::{Found, Pad},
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

fn there(x: f64, y: f64) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        ..Found::default()
    };
    let mut run = Run::open_area("harbour", [x, y + 0.43, 0.0, 0.0], found).unwrap();
    run.hold(STILL);
    run.wait(0.2);
    run
}

#[test]
fn it_empties_the_lantern_and_then_it_is_cold() {
    // On the deck of the last ship, beside the cabin's door, once round.
    let mut run = there(151.0, 34.0);
    let (full, warm) = (run.shared("fire"), run.shared("warmth"));
    run.wait(11.0);
    assert!(run.shared("fire") < full - 3.0, "{}", run.shared("fire"));
    assert!((run.shared("warmth") - warm).abs() < 0.01);
    // Nothing gives any back, so it is the hare's own that goes in the end.
    run.wait(33.0);
    assert!(run.shared("warmth") < warm);
}

#[test]
fn behind_the_cabin_there_is_shadow() {
    let mut run = there(159.5, 34.0);
    let full = run.shared("fire");
    run.wait(24.0);
    assert!((run.shared("fire") - full).abs() < 0.01);
    assert!((run.hare()[0] - 159.5).abs() < 0.5);
}

/// Water, then ice for a while, and then water again.
#[test]
fn the_sea_is_ice_for_as_long_as_it_says() {
    let mut run = there(159.5, 34.0);
    let floe = run.find("floe-20").unwrap();
    let mut was = run.position(floe)[1] > 0.0;
    let (mut turns, mut iced) = (0, 0);
    for _ in 0..(22 * 60) {
        run.advance();
        let is = run.position(floe)[1] > 0.0;
        turns += i32::from(is != was);
        iced += i32::from(is);
        was = is;
    }
    assert_eq!(turns, 4);
    let held = f64::from(iced) / 60.0 / 2.0;
    assert!((held - 6.8).abs() < 0.1, "{held}");
}

fn light(run: &Run, name: &str) -> f32 {
    run.board(&format!("Light.{name}"))
}

fn by_the_lamp(fed: bool) -> Run {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        spark: true,
        hook: true,
        coat: true,
        ..Found::default()
    };
    let mut run = Run::open_area("harbour", [31.0, 108.5, 0.0, 0.0], found).unwrap();
    run.saved_before(&[
        ("hearts", SaveValue::Number(24.0)),
        ("fed_the_light", SaveValue::Flag(fed)),
    ]);
    run.wait(0.2);
    run
}

/// Up the ledges to the one under the lamp, and flares at it from there.
struct Climbs {
    jumping: u32,
    second: bool,
    clock: u32,
}

impl Climbs {
    fn pad(&mut self, run: &Run) -> Pad {
        let [x, y] = run.hare();
        self.clock += 1;
        let grounded = run.shared("grounded") > 0.5;
        let to = if y < 111.5 {
            21.5
        } else if y < 115.5 {
            25.5
        } else {
            31.0
        };
        let mut pad = STILL;
        if (to - x).abs() > 0.4 {
            pad.x = if to > x { 1 } else { -1 };
        }
        if y > 117.0 && (x - 31.0).abs() < 1.6 {
            pad.y = 1;
            pad.flare = self.clock % 24 < 3;
            return pad;
        }
        if grounded {
            self.second = false;
        }
        if self.jumping > 0 {
            self.jumping -= 1;
            pad.jump = self.jumping > 2;
        } else if grounded && ((to - x).abs() < 4.6) {
            self.jumping = 26;
        } else if !grounded && !self.second && run.shared("vy") < 0.5 {
            self.second = true;
            self.jumping = 26;
        }
        pad
    }
}

#[test]
fn it_stops_and_looks_and_can_be_fed() {
    let mut run = by_the_lamp(false);
    run.wait(1.0);
    run.through_the_opening();
    run.wait(0.6);
    assert_eq!(light(&run, "looks").to_string(), "1");
    let mut climbs = Climbs {
        jumping: 0,
        second: false,
        clock: 0,
    };
    let mut panes = vec!["3".to_owned()];
    let mut steps = 0;
    while light(&run, "warm") < 0.5 {
        let pad = climbs.pad(&run);
        run.hold(pad);
        run.advance();
        steps += 1;
        assert!(steps < 150 * 60, "{:?} after {panes:?}", run.hare());
        assert!(run.shared("out") < 0.5, "it went out, after {panes:?}");
        let left = light(&run, "panes").to_string();
        if panes.last() != Some(&left) {
            panes.push(left);
        }
    }
    assert_eq!(panes, ["3", "2", "1", "0"]);
    run.hold(STILL);
    run.wait(10.0);
    // It goes round again, and it is warm.
    assert_eq!(light(&run, "looks").to_string(), "0");
    assert_eq!(light(&run, "warm").to_string(), "1");
}

#[test]
fn whoever_stays_in_the_light_pays_for_it_and_who_goes_down_is_let_go() {
    let mut run = by_the_lamp(false);
    run.wait(1.0);
    run.through_the_opening();
    run.wait(5.0);
    assert!(run.shared("fire") < 1.0);
    assert!(run.shared("warmth") < run.shared("warmth_most"));
    run.hold(Pad {
        y: -1,
        jump: true,
        ..STILL
    });
    run.wait(0.3);
    run.hold(STILL);
    run.wait(1.0);
    // Down through the floor, and down the ledges after that.
    for _ in 0..14 {
        let [x, y] = run.hare();
        let to = if (x - 31.0).abs() < 1.0 {
            0
        } else if x < 31.0 {
            1
        } else {
            -1
        };
        run.hold(Pad {
            y: -1,
            jump: true,
            x: if y > 107.0 { to } else { 1 },
            ..STILL
        });
        run.wait(0.2);
        run.hold(STILL);
        run.wait(0.6);
    }
    assert_eq!(light(&run, "looks").to_string(), "0", "{:?}", run.hare());
}

/// Afterwards nothing freezes and nothing thaws, and what falls on the hare is a gift.
#[test]
fn once_it_is_fed_the_sea_is_open_and_the_light_gives() {
    let mut run = by_the_lamp(true);
    run.wait(1.0);
    assert_eq!(light(&run, "looks").to_string(), "0");
    for name in ["floe-0", "floe-10", "floe-20"] {
        let floe = run.find(name).unwrap();
        assert!(run.position(floe)[1] > 0.0);
    }
}
