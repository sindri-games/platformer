//! What is said to have happened can be seen to have: the mountain lies where
//! it lay down, the village is lit by its fires, and the end is watched.

use sindri_core::SaveValue::{self, Flag};
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const ALL: Found = Found {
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
    fires: false,
    lit: false,
    friends: false,
    woken: false,
};
const SEVEN: [&str; 7] = [
    "hearth_2",
    "hearth_3",
    "hearth_4",
    "hearth_5",
    "hearth_6",
    "hearth_11",
    "hearth_16",
];

fn place(run: &Run, name: &str) -> [f32; 2] {
    run.position(run.find(name).expect(name))
}

fn flags(names: &[&'static str]) -> Vec<(&'static str, SaveValue)> {
    names.iter().map(|name| (*name, Flag(true))).collect()
}

fn walk(run: &mut Run, x: i32, seconds: f32) {
    run.hold(Pad {
        x: x.try_into().unwrap(),
        ..Pad::default()
    });
    run.wait(seconds);
    run.hold(Pad::default());
}

#[test]
fn the_mountain_is_by_the_crossing_once_it_is_said_to_be() {
    let open = |lit: &[&'static str]| {
        let mut run = Run::open_area("crossing", [30.5, 40.44, 0.0, 0.0], ALL).unwrap();
        run.saved_before(&flags(lit));
        // They came at the fourth: see `the_night_they_come.rs`.
        run.saved_before(&flags(&["shushed"]));
        run.wait(0.5);
        run
    };
    let run = open(&SEVEN);
    assert!((place(&run, "resting")[1] - 39.7).abs() < 0.1);
    // With one to go, it is not there; and it comes when that one is lit.
    let mut run = open(&SEVEN[1..]);
    assert!(place(&run, "resting")[1] < -300.0);
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    while run.shared("called") < 0.5 {
        run.advance();
    }
    run.hold(Pad::default());
    run.wait(1.0);
    assert!(place(&run, "resting")[1] < 30.0);
    run.wait(9.0);
    assert!((place(&run, "resting")[1] - 39.7).abs() < 0.1);
}

#[test]
fn the_end_is_seen_out_and_can_be_left() {
    for (leaves, least, most) in [(false, 20.0, 26.0), (true, 4.0, 8.0)] {
        let mut run = Run::open_area("peak", [149.0, 117.44, 0.0, 0.0], ALL).unwrap();
        run.saved_before(&flags(&SEVEN));
        run.wait(0.3);
        run.hold(Pad {
            x: 1,
            ..Pad::default()
        });
        while run.shared("home") < 0.5 {
            run.advance();
        }
        run.hold(Pad::default());
        let mut watched = 0.0;
        while run.scene() == "peak.scene" {
            assert!(watched < most, "still there: {watched} {leaves}");
            if !leaves && (9.0..9.05).contains(&watched) {
                let high = place(&run, "looming")[1] - 118.9;
                assert!(high.abs() < 0.5, "it has come up to see: {high}");
            }
            run.hold(Pad {
                jump: leaves && (4.0..4.2).contains(&watched),
                ..Pad::default()
            });
            run.wait(0.05);
            watched += 0.05;
        }
        assert!(watched > least, "{watched}");
        run.wait(1.0);
        // What comes after it is in `how_it_ends.rs`.
        assert_eq!(run.scene(), "last-night.scene");
        assert!(run.flag("over"));
    }
}

/// It rested at the last fire, so that is where it gets up when the game is gone
/// on with. It has come home already; and does not do that all over again.
#[test]
fn after_the_end_it_gets_up_by_its_fire_and_goes_where_it_likes() {
    let mut run = Run::open_area("peak", [153.5, 117.44, 0.0, 0.0], ALL).unwrap();
    run.saved_before(&flags(&["woken", "over", "hearth_7"]));
    run.wait(12.0);
    assert!(run.shared("home") < 0.5);
    assert_eq!(run.scene(), "peak.scene");
    // The mountain has not gone anywhere either.
    let chin = place(&run, "looming")[1] - 115.5;
    assert!(chin.abs() < 0.5, "it is there yet: {chin}");
    walk(&mut run, -1, 1.0);
    assert!(run.hare()[0] < 149.5, "{:?}", run.hare());
    // Nor is it lit again by whoever comes back to it.
    walk(&mut run, 1, 1.2);
    run.wait(1.0);
    assert!(run.shared("home") < 0.5);
}

/// The keepsake each of those round the last fire left behind.
const WHOSE: [u8; 10] = [1, 3, 0, 4, 8, 5, 2, 9, 7, 6];

/// The last hearth, five seconds after it is lit, with these things found.
fn lit_with(found: &[&'static str]) -> Run {
    let mut run = Run::open_area("peak", [149.0, 117.44, 0.0, 0.0], ALL).unwrap();
    run.saved_before(&flags(found));
    run.wait(0.3);
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    while run.shared("home") < 0.5 {
        run.advance();
    }
    run.hold(Pad::default());
    run.wait(5.0);
    run
}

#[test]
fn who_is_round_the_last_fire_is_whose_things_were_found() {
    for found in [&[][..], &["keep_0", "keep_4"]] {
        let run = lit_with(found);
        for (i, whose) in WHOSE.iter().enumerate() {
            let here = place(&run, &format!("gathered-{i}"))[1] > 0.0;
            let key = format!("keep_{whose}");
            assert_eq!(here, found.contains(&key.as_str()), "{key}");
        }
    }
}

#[test]
fn it_dreams_where_it_dreams_and_leaves_off_above() {
    let cold = |run: &Run| place(run, "cold-0")[1];
    // Below it, and above it, there is none.
    for at in [[95.0, 25.44], [32.0, 70.44]] {
        let mut run = Run::open_area("peak", [at[0], at[1], 0.0, 0.0], ALL).unwrap();
        run.wait(2.0);
        assert!(cold(&run) < -100.0, "{at:?}");
    }
    // Stood still in, it comes up, and is too much; and at the fire it is gone.
    let mut run = Run::open_area("peak", [83.0, 56.44, 0.0, 0.0], ALL).unwrap();
    run.wait(1.0);
    let first = cold(&run);
    assert!((40.0..56.0).contains(&first), "{first}");
    run.wait(2.0);
    assert!(cold(&run) > first + 1.5);
    let mut waited = 0.0;
    while run.shared("out") < 0.5 {
        run.wait(0.1);
        waited += 0.1;
        assert!(waited < 14.0, "it never came up as far as the hare");
    }
    run.wait(3.0);
    assert!(cold(&run) < -100.0 || run.hare()[1] > 48.0);
}

#[test]
fn whoever_was_warmed_has_come_up_the_mountain() {
    // What the quilt lies over, and what the stoker blows up.
    for warm in [true, false] {
        let open = |at: [f64; 2]| {
            let mut run = Run::open_area("peak", [at[0], at[1], 0.0, 0.0], ALL).unwrap();
            if warm {
                run.saved_before(&flags(&[
                    "warmed_dog",
                    "warmed_quilt",
                    "warmed_stoker",
                    "warmed_snowman",
                ]));
            }
            run.wait(1.6);
            run
        };
        let run = open([65.0, 77.5]);
        assert_eq!(run.hare()[1] > 76.0 && run.shared("hurts") < 0.5, warm);
        assert_eq!(place(&run, "guide")[1] > 0.0, warm);
        assert_eq!(place(&run, "snowed")[1] > 0.0, warm);
        let run = open([98.0, 79.0]);
        assert_eq!(run.hare()[1] > 86.0, warm, "{:?}", run.hare());
    }
}

#[test]
fn the_ground_there_rises_as_it_breathes_out() {
    let mut run = Run::open_area("peak", [34.0, 13.5, 0.0, 0.0], ALL).unwrap();
    let (mut low, mut high) = (f32::MAX, f32::MIN);
    for _ in 0..70 {
        run.wait(0.1);
        let at = place(&run, "slab-0")[1];
        (low, high) = (low.min(at), high.max(at));
        assert!((run.hare()[1] - at).abs() < 7.0);
    }
    assert!(high - low > 4.5, "{low} {high}");
}

#[test]
fn what_the_great_bell_wakes_goes_over_the_wood_and_only_its_legs_are_seen() {
    let mut run = Run::open_area("bells", [106.0, 46.6, 0.0, 0.0], ALL).unwrap();
    run.wait(1.0);
    assert!(!run.flag("answered"));
    walk(&mut run, 1, 0.5);
    run.wait(6.0);
    assert!(run.flag("answered"), "the bell is answered");

    // And by the way out of the wood, once that has been heard, it comes.
    let by_the_way_out = |flags: &[(&'static str, SaveValue)]| {
        let mut run = Run::open_area("bells", [169.0, 22.6, 0.0, 0.0], ALL).unwrap();
        run.saved_before(flags);
        run.wait(1.0);
        run
    };
    let leg = |run: &Run, i: usize| place(run, &format!("goes-by-{i}"));
    let mut run = by_the_way_out(&[("answered", Flag(true))]);
    let (mut over_it, mut landed) = (0.0, [false; 4]);
    for _ in 0..42 * 10 {
        run.wait(0.1);
        for (i, landed) in landed.iter_mut().enumerate() {
            let [x, y] = leg(&run, i);
            *landed |= (y - 20.8).abs() < 0.1;
            // It is held up over the hare a while, and put down somewhere else.
            if (x - run.hare()[0]).abs() < 1.5 && (24.0..27.0).contains(&y) {
                over_it += 0.1;
            }
        }
    }
    assert_eq!(landed, [true; 4], "each of them is put down");
    assert!(over_it > 1.5, "{over_it}");
    assert!((0..4).all(|i| leg(&run, i)[1] < -800.0), "it has gone over");
    assert!(run.shared("hurts") < 0.5, "it knows where the hare is");
    assert!(run.flag("gone_by"));

    // Whoever only runs sees it as well: it comes down before them, and they stop.
    let mut run = Run::open_area("bells", [151.0, 24.6, 0.0, 0.0], ALL).unwrap();
    run.saved_before(&[("answered", Flag(true))]);
    walk(&mut run, 1, 4.6);
    let [x, _] = run.hare();
    let foot = leg(&run, 0);
    assert_eq!(run.scene(), "bells.scene");
    assert!((foot[1] - 20.8).abs() < 0.1, "{foot:?}");
    assert!((4.0..12.0).contains(&(foot[0] - x)), "{x} {foot:?}");
    // And whoever is gone before it was over them has not seen it yet.
    assert!(!run.flag("gone_by"));

    // Not before it was rung for, and not a second time.
    for flags in [
        &[][..],
        &[("answered", Flag(true)), ("gone_by", Flag(true))],
        &[("answered", Flag(true)), ("woken", Flag(true))],
    ] {
        let mut run = by_the_way_out(flags);
        run.wait(9.0);
        assert!(leg(&run, 0)[1] < -800.0);
    }
}

#[test]
fn the_mountain_gets_up_out_of_what_lay_on_it() {
    let mut run = Run::open_area("watch", [92.0, 96.44, 0.0, 0.0], ALL).unwrap();
    let open = |run: &Run| {
        let eye = run.find("up-eye-0").unwrap();
        run.world.get(eye).unwrap().components["sindri.sprite"]["tint"][3]
            .as_f64()
            .unwrap()
    };
    run.wait(11.0);
    let mountain = place(&run, "mountain");
    assert!(place(&run, "got-up")[1] < -800.0);
    run.wait(3.0);
    // First its head, with its eyes shut, and only then does it look.
    assert!(open(&run) < 0.01);
    run.wait(1.6);
    assert!(open(&run) > 0.99);
    let lies = place(&run, "got-up");
    let still = place(&run, "mountain");
    assert!(
        (still[1] - mountain[1]).abs() < 1.0,
        "nothing has moved yet"
    );
    run.wait(5.4);
    let (snow, it) = (place(&run, "mountain")[1], place(&run, "got-up"));
    assert!(
        snow < still[1] - 25.0,
        "what lay on it has slid off: {snow}"
    );
    // It is the same mountain, that stands up from where it lay.
    assert!((it[0] - lies[0]).abs() < 1.0, "{} and {}", it[0], lies[0]);
    assert!(it[1] > lies[1] - 1.0, "and it stands there: {}", it[1]);
    run.wait(3.0);
    let gone = place(&run, "got-up")[1];
    assert!(gone < it[1] - 30.0, "and then it goes under: {gone}");
}

#[test]
fn the_ice_on_the_hall_says_which_houses_are_cold() {
    let says = |lit: &[&'static str]| {
        let mut run = Run::open_area("wick", [180.0, 34.44, 0.0, 0.0], ALL).unwrap();
        run.saved_before(&flags(lit));
        run.wait(0.3);
        walk(&mut run, 1, 1.0);
        run.wait(0.6);
        let ice = run.hare()[0] < 184.0;
        let text = |i| {
            let line = run.find(&format!("voice-{i}")).unwrap();
            run.world.get(line).unwrap().components["sindri.text"]["text"].clone()
        };
        (ice, text(0), text(1))
    };
    let (ice, first, second) = says(&[]);
    assert!(ice);
    assert_eq!(first, "THREE HEARTHS ARE STILL COLD:");
    assert_eq!(second, "THE BAKERY, THE SCHOOL AND THE BELL TOWER.");
    let (ice, first, second) = says(&["fire_1", "fire_2"]);
    assert!(ice);
    assert_eq!(first, "ONE HEARTH IS STILL COLD:");
    assert_eq!(second, "THE BELL TOWER.");
    assert!(!says(&["fire_1", "fire_2", "fire_3"]).0);
}

#[test]
fn birds_go_when_they_are_come_near_and_stay_by_a_fire() {
    let mut run = Run::open_area("road", [41.7, 19.44, 0.0, 0.0], ALL).unwrap();
    run.wait(1.0);
    let sat = place(&run, "bird-0");
    walk(&mut run, -1, 0.9);
    run.wait(1.0);
    assert!(place(&run, "bird-0")[1] > sat[1] + 3.0);

    let mut run = Run::open_area("crossing", [27.5, 40.44, 0.0, 0.0], ALL).unwrap();
    run.saved_before(&flags(&["hearth_2"]));
    run.wait(2.0);
    assert!((place(&run, "bird-2")[1] - 40.0).abs() < 0.1);
}

#[test]
fn a_hare_left_by_a_fire_falls_asleep_and_wakes_to_run() {
    let mut run = Run::open_area("crossing", [25.5, 40.44, 0.0, 0.0], ALL).unwrap();
    run.saved_before(&flags(&["hearth_2"]));
    run.wait(5.0);
    assert!(run.shared("asleep") < 0.5);
    run.wait(6.0);
    assert!(run.shared("asleep") > 0.5);
    walk(&mut run, 1, 0.3);
    assert!(run.shared("asleep") < 0.5);
}

/// A sound is played by its name, which nothing follows: one that `sindri.toml`
/// does not list is heard here and is silent once it is shipped.
#[test]
fn every_sound_there_is_ships() {
    let root = tinderfoot::project();
    let listed = std::fs::read_to_string(root.join("sindri.toml")).unwrap();
    let mut listed: Vec<_> = listed
        .split('"')
        .filter_map(|word| word.strip_prefix("audio/"))
        .collect();
    listed.sort_unstable();
    let mut made: Vec<_> = std::fs::read_dir(root.join("assets/audio"))
        .unwrap()
        .map(|file| file.unwrap().file_name().into_string().unwrap())
        .collect();
    made.sort_unstable();
    assert_eq!(listed, made);
}

#[test]
fn the_mountain_is_still_going_when_it_is_come_down_after_and_not_later() {
    let felt = |been: bool| {
        let mut run = Run::open_area("frost", [10.0, 20.44, 0.0, 0.0], Found::default()).unwrap();
        run.saved_before(&[("woken", Flag(true)), ("been_2", Flag(been))]);
        let mut steps = 0;
        for _ in 0..60 * 15 {
            let before = run.shared("shake");
            run.advance();
            steps += u32::from(run.shared("shake") > before + 0.03);
        }
        steps
    };
    assert!((3..=6).contains(&felt(false)), "{}", felt(false));
    assert_eq!(felt(true), 0);
}

/// Nobody is told anything for going past. Whoever stops, and looks up at what
/// glints, gets a page, turns it, and goes on.
#[test]
fn what_there_is_to_know_is_only_for_whoever_looks() {
    let page = |run: &Run| {
        let line = run.find("read-0").unwrap();
        run.world.get(line).unwrap().components["sindri.text"]["text"].clone()
    };
    let mut run = Run::open_area("road", [43.7, 17.44, 0.0, 0.0], ALL).unwrap();
    run.wait(0.3);
    walk(&mut run, -1, 0.3);
    run.wait(1.5);
    assert_eq!(page(&run), "");
    let look = |run: &mut Run| {
        run.hold(Pad {
            y: 1,
            ..Pad::default()
        });
        run.wait(0.1);
        run.hold(Pad::default());
        run.wait(0.6);
    };
    let turn = |run: &mut Run| {
        run.hold(Pad {
            jump: true,
            ..Pad::default()
        });
        run.wait(0.1);
        run.hold(Pad::default());
        run.wait(0.6);
    };
    look(&mut run);
    assert_eq!(page(&run), "THEY CAME PAST THE HOUSE ALL NIGHT.");
    assert!(run.shared("reading") > 0.5);
    turn(&mut run);
    assert_eq!(page(&run), "THE SMALL ONE ASKS IF IT IS FAR.");
    let stood = run.hare();
    turn(&mut run);
    assert!(run.shared("reading") < 0.5);
    assert!((run.hare()[1] - stood[1]).abs() < 0.05, "it jumped");
    // Again, for whoever wants it again.
    look(&mut run);
    assert_eq!(page(&run), "THEY CAME PAST THE HOUSE ALL NIGHT.");
}

/// The breath that was left under the ice goes home, takes the hare along, and
/// is not shut in again.
#[test]
fn what_was_shut_in_behind_the_ice_carries_the_hare_home() {
    let found = Found { dash: true, ..ALL };
    let mut run = Run::open_area("lay", [287.4, 36.43, 0.0, 0.0], found).unwrap();
    run.set_board("Small.asleep", 1.0);
    run.wait(1.0);
    assert!(run.hare()[0] > 287.0, "nothing blows yet");
    run.hold(Pad {
        x: 1,
        dash: true,
        ..Pad::default()
    });
    run.wait(0.2);
    run.hold(Pad::default());
    let mut steps = 0;
    while run.hare()[0] > 90.0 {
        run.advance();
        steps += 1;
        assert!(steps < 60 * 14, "still at {:?}", run.hare());
    }
    run.wait(2.0);
    let [x, y] = run.hare();
    assert!(
        x > 70.0 && (36.0..37.5).contains(&y),
        "on the shelf: {x} {y}"
    );
    assert!(run.flag("stream_14_0"));
}
