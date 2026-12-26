//! What is said to have happened can be seen to have: the mountain lies where
//! it lay down, the village is lit by its fires, and the end is watched.

use platformer::Run;
use platformer::sim::{Found, Pad};
use sindri_core::SaveValue::{self, Flag};

const ALL: Found = Found {
    flare: true,
    dash: true,
    claws: true,
    spark: true,
    coat: true,
    fires: false,
    lit: false,
};
const SEVEN: [&str; 7] = [
    "hearth_2",
    "hearth_3",
    "hearth_4",
    "hearth_5",
    "hearth_6",
    "hearth_11",
    "hearth_15",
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
        let mut run = Run::open_area("peak", [27.0, 106.44, 0.0, 0.0], ALL).unwrap();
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
                let high = place(&run, "looming")[1] - 107.9;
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
        assert_eq!(run.scene(), "ending.scene");
        assert!(run.flag("over"));
    }
}

#[test]
fn birds_go_when_they_are_come_near_and_stay_by_a_fire() {
    let mut run = Run::open_area("road", [45.0, 13.44, 0.0, 0.0], ALL).unwrap();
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
    let root = platformer::project();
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
