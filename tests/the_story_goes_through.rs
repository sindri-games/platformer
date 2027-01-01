//! The opening, played as one: from the title, by the ways `cargo run --bin
//! solve` found, up to the watch, over its edge into the north, home
//! through the ice and down the well; and on from there to where the world opens. And what comes of
//! the seven hearths, and of saves from when there were two games here.

use sindri_core::SaveValue::{Flag, Number};
use tinderfoot::sim::Found;
use tinderfoot::{Run, area, project, solver::Visit};

/// Visits 1 to 17 of `tests/routes/journey.txt`, and where each is.
const OPENING: [&str; 17] = [
    "keeper", "road", "bells", "school", "wick", "still", "mill", "watch", "lay", "frost",
    "crossing", "frost", "lay", "watch", "mill", "still", "wick",
];

fn number(run: &Run, name: &str) -> f64 {
    run.session.saves().number(name, 0.0)
}

#[test]
fn the_opening_goes_from_waking_to_the_bottom_of_the_well() {
    let mut run = Run::open().unwrap();
    run.wait(0.2);
    run.press("play");
    for (i, area) in OPENING.iter().enumerate() {
        if i == 14 {
            // The way home is through the miller's yard. The dog there is not
            // met here, but in tests/the_dog.rs.
            run.saved_before(&[("warmed_dog", Flag(true))]);
        }
        run.until_in(&format!("{area}.scene"));
        run.play(i + 1);
        if i == 7 {
            for keepsake in 0..6 {
                assert!(run.flag(&format!("keep_{keepsake}")), "{keepsake}");
            }
            assert!(run.flag("hearth_11") && run.found().dash);
            assert!(!run.found().throw, "that is on the way round");
            assert!(!run.flag("woken"), "not until it has been seen");
            // The mountain gets up and comes over, which is only watched, and
            // then it is a long way down.
            run.wait(38.0);
        }
    }
    assert!(run.flag("woken"));
    let found = run.found();
    assert!(found.dash && !found.claws && !found.spark && !found.coat);
    run.until_in("undercroft.scene");
    assert!((f64::from(run.shared("hearts")) - number(&run, "hearts")).abs() < 0.01);
    assert!(number(&run, "hearts") > 4.5, "{}", number(&run, "hearts"));
    assert!(run.shared("warmth_most") > 3.5);
}

#[test]
fn the_floor_ends_under_the_village_and_the_world_opens() {
    let journey = std::fs::read_to_string(project().join("tests/routes/journey.txt")).unwrap();
    let line = journey
        .lines()
        .filter(|l| !l.is_empty() && !l.starts_with("//"))
        .nth(21)
        .unwrap();
    let mut run = Visit::read(line, &area).open().unwrap();
    run.play(22);
    run.until_in("drip.scene");
    run.play(23);
    run.until_in("works.scene");
}

#[test]
fn the_last_of_seven_fires_brings_the_mountain_down_to_the_crossing() {
    let all = Found {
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
    let mut run = Run::open_area("crossing", [30.5, 40.44, 0.0, 0.0], all).unwrap();
    let lit = ["hearth_11", "hearth_3", "hearth_4", "hearth_5", "hearth_6"];
    let mut before: Vec<_> = lit.iter().map(|key| (*key, Flag(true))).collect();
    before.push(("woken", Flag(true)));
    // They came at the fourth: see `the_night_they_come.rs`.
    before.push(("shushed", Flag(true)));
    run.saved_before(&before);
    run.wait(0.3);
    let to_the_hearth = |run: &mut Run| {
        run.hold(tinderfoot::sim::Pad {
            x: -1,
            ..Default::default()
        });
        while run.hare()[0] > 24.6 {
            run.advance();
        }
        run.hold(tinderfoot::sim::Pad::default());
        run.wait(0.3);
    };
    to_the_hearth(&mut run);
    assert!(
        run.flag("hearth_2") && !run.flag("called"),
        "six is not seven"
    );
    assert!(run.shared("called") < 0.5);

    let mut run = Run::open_area("crossing", [30.5, 40.44, 0.0, 0.0], all).unwrap();
    before.push(("hearth_16", Flag(true)));
    run.saved_before(&before);
    run.wait(0.3);
    assert!(run.shared("called") < 0.5);
    to_the_hearth(&mut run);
    assert!(run.flag("called") && run.shared("called") > 0.5);
}

#[test]
fn the_fire_it_woke_by_waits_for_the_one_under_the_house() {
    let up_to_it = |before: bool| {
        let mut run = Run::open_area("keeper", [17.5, 5.44, 0.0, 0.0], Found::default()).unwrap();
        run.saved_before(&[("hearth_16", Flag(before))]);
        run.hold(tinderfoot::sim::Pad {
            x: -1,
            ..Default::default()
        });
        run.wait(0.6);
        run.flag("fire_5")
    };
    assert!(!up_to_it(false));
    assert!(up_to_it(true));
}

#[test]
fn a_save_of_the_story_from_before_goes_on_in_the_one_world() {
    let mut run = Run::open().unwrap();
    run.saved_before(&[
        ("story_over", Flag(true)),
        ("story_fire_4", Flag(true)),
        ("story_keep_3", Flag(true)),
        ("story_lamp_9_14", Flag(true)),
        ("story_rest_area", Number(11.0)),
        ("story_rest_x", Number(208.5)),
        ("story_rest_y", Number(34.44)),
        ("story_time", Number(1200.0)),
    ]);
    run.wait(0.2);
    for flag in ["fire_4", "hearth_11", "keep_3", "lamp_9_14"] {
        assert!(run.flag(flag), "{flag}");
    }
    run.press("play");
    run.until_in("wick.scene");
    assert!(number(&run, "time") > 1199.0);
}

#[test]
fn a_save_of_the_first_game_stays_where_it_was_and_keeps_what_it_found() {
    let mut run = Run::open().unwrap();
    run.saved_before(&[
        ("rest_area", Number(3.0)),
        ("rest_x", Number(10.5)),
        ("rest_y", Number(31.44)),
        ("found_dash", Flag(true)),
        ("found_claws", Flag(true)),
        ("hearth_2", Flag(true)),
        ("hearts", Number(3.0)),
        ("story_rest_area", Number(9.0)),
        ("story_keep_0", Flag(true)),
    ]);
    run.wait(0.2);
    run.press("play");
    run.until_in("hollow.scene");
    run.wait(0.2);
    let found = run.found();
    assert!(found.dash && found.claws && !found.spark);
    assert!(run.flag("keep_0") && run.flag("hearth_2"));
    assert!((run.shared("warmth_most") - 4.0).abs() < 0.01);
}
