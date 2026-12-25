//! The story, played as one: from the title to where the first chapter ends,
//! by the ways `cargo run --bin solve` found, beside a first game that it must
//! leave alone.

use platformer::sim::Pad;
use platformer::{Run, project, solver};

/// Visits 14 to 18 of `tests/routes/journey.txt`, and where each leads.
const VISITS: [(usize, &str); 5] = [
    (14, "keeper"),
    (15, "road"),
    (16, "bells"),
    (17, "wick"),
    (18, "watch"),
];

fn play(run: &mut Run, number: usize) {
    let path = project().join(format!("tests/routes/visit-{number}.txt"));
    for (steps, pad) in solver::read(&std::fs::read_to_string(path).expect("a route")) {
        for _ in 0..steps {
            run.hold(pad);
            run.advance();
            assert!(run.shared("hurts") < 0.5, "visit {number}: hurt");
        }
    }
    run.hold(Pad::default());
}

fn flag(run: &Run, name: &str) -> bool {
    run.session.saves().flag(name, false)
}

#[test]
fn the_first_chapter_goes_from_waking_to_its_end() {
    let mut run = Run::open().unwrap();
    run.wait(0.2);
    // A first game, under way as far as its first fire.
    run.press("play");
    run.until_in("frost.scene");
    let route = std::fs::read_to_string(project().join("tests/routes/visit-1.txt")).unwrap();
    'play: for (steps, pad) in solver::read(&route) {
        for _ in 0..steps {
            run.hold(pad);
            run.advance();
            if run.session.saves().number("rest_area", 0.0) > 0.5 {
                break 'play;
            }
        }
    }
    run.hold(Pad::default());
    run.wait(0.5);
    run.key(sindri_platform::Key::Escape, true);
    run.wait(0.05);
    run.key(sindri_platform::Key::Escape, false);
    run.wait(0.05);
    run.press("leave");
    run.wait(0.2);
    let first = run.session.saves().number("time", -1.0);
    assert!(first > 0.0);

    run.press("story");
    run.wait(0.2);
    assert_eq!(run.scene(), "story.scene");
    run.press("begin");
    for (number, area) in VISITS {
        run.until_in(&format!("{area}.scene"));
        play(&mut run, number);
    }
    for i in 0..6 {
        assert!(flag(&run, &format!("story_keep_{i}")), "keepsake {i}");
    }
    for house in 1..5 {
        assert!(flag(&run, &format!("story_fire_{house}")), "fire {house}");
    }
    assert!(!flag(&run, "story_over"), "not until it has been seen");
    // The last of it is only watched.
    run.wait(30.0);
    assert_eq!(run.scene(), "chapter-end.scene");
    assert!(flag(&run, "story_over"));
    run.wait(1.2);
    run.press("title");
    run.wait(0.2);
    assert_eq!(run.scene(), "story.scene");

    // Neither game touches the other's save, nor does starting one of them over.
    let saves = run.session.saves();
    assert!((saves.number("time", -1.0) - first).abs() < 0.01);
    assert!(!saves.flag("heart_8_0", false) && !saves.flag("found_dash", false));
    run.press("back");
    run.wait(0.2);
    assert_eq!(run.scene(), "title.scene");
    run.press("new");
    run.press("new");
    run.until_in("frost.scene");
    assert!(flag(&run, "story_over") && flag(&run, "story_keep_5"));
    assert!((run.session.saves().number("story_rest_area", 0.0) - 12.0).abs() < 0.1);
}

#[test]
fn starting_the_story_over_asks_twice_and_puts_every_fire_out() {
    let mut run = Run::open_scene("keeper.scene").unwrap();
    run.wait(0.3);
    play(&mut run, 14);
    run.until_in("road.scene");
    run.wait(1.0);
    assert!(flag(&run, "story_keep_0") && flag(&run, "story_brazier_8_0"));
    run.key(sindri_platform::Key::Escape, true);
    run.wait(0.05);
    run.key(sindri_platform::Key::Escape, false);
    run.wait(0.05);
    run.press("leave");
    run.wait(0.2);
    assert_eq!(run.scene(), "story.scene");
    run.press("again");
    assert_eq!(run.scene(), "story.scene", "asked first");
    run.press("again");
    run.until_in("keeper.scene");
    run.wait(0.2);
    assert!(!flag(&run, "story_keep_0") && !flag(&run, "story_brazier_8_0"));
    assert!((run.hare()[0] - 14.5).abs() < 0.3, "{:?}", run.hare());
}
