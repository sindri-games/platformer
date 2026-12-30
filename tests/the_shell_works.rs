//! What lies round the areas, used as a person uses it: by pressing the
//! buttons that are drawn.

use sindri_core::SaveValue;
use sindri_platform::Key;
use tinderfoot::sim::{Found, Pad};
use tinderfoot::{AREAS, Run};

fn tap(run: &mut Run, key: Key) {
    run.key(key, true);
    run.wait(0.05);
    run.key(key, false);
    run.wait(0.05);
}

fn new_game() -> Run {
    let mut run = Run::open().unwrap();
    run.wait(0.2);
    run.press("play");
    run.until_in("keeper.scene");
    run
}

#[test]
fn play_starts_the_game_and_pausing_finds_it_as_it_was() {
    let mut run = new_game();
    run.wait(0.5);
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(0.4);
    run.hold(Pad::default());
    run.wait(0.3);
    let at = run.hare();
    tap(&mut run, Key::Escape);
    assert_eq!(run.scene(), "pause.scene");
    run.wait(1.0);
    run.press("resume");
    run.wait(0.1);
    assert_eq!(run.scene(), "keeper.scene");
    let back = run.hare();
    assert!((at[0] - back[0]).abs() < 0.01 && (at[1] - back[1]).abs() < 0.01);
}

#[test]
fn every_area_can_be_left_for_the_pause_screen_and_come_back_to() {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        ..Found::default()
    };
    for slug in AREAS {
        let level = tinderfoot::area(slug);
        // By a fire, and in the peak not where the last of it is.
        let [x, y] = match slug {
            "peak" => [92.5, 25.5],
            "gorge" => [14.0, 28.0],
            "buried" => [26.5, 17.5],
            "core" => [77.5, 15.5],
            "harbour" => [234.5, 32.5],
            "road" => [124.5, 12.5],
            "bells" => [20.5, 19.5],
            "watch" => [50.5, 49.5],
            "undercroft" => [24.5, 8.5],
            "lay" => [70.5, 36.5],
            "still" => [8.5, 10.5],
            "school" => [38.5, 30.5],
            _ => level.start.or(level.hearth).expect(slug),
        };
        let mut run = Run::open_area(slug, [x, y.floor() + 0.43, 0.0, 0.0], found).unwrap();
        run.wait(0.5);
        for _ in 0..2 {
            tap(&mut run, Key::Escape);
            assert_eq!(run.scene(), "pause.scene", "{slug}");
            run.press("resume");
            run.wait(0.5);
            assert_eq!(run.scene(), format!("{slug}.scene"));
        }
    }
}

#[test]
fn a_fight_goes_on_where_it_was_paused() {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        hook: true,
        ..Found::default()
    };
    // The school's, and the bridge's: once on, and a while into it.
    for (slug, x, y, to, before, on) in [
        (
            "school",
            70.0,
            32.43,
            70.0,
            ["wick_17_0", "bell_let_down"],
            "Class.on",
        ),
        ("gorge", 52.0, 28.43, 42.5, ["dug", "woken"], "Span.on"),
    ] {
        let mut run = Run::open_area(slug, [x, y, 0.0, 0.0], found).unwrap();
        run.saved_before(&before.map(|name| (name, SaveValue::Flag(true))));
        for _ in 0..40 * 60 {
            run.hold(Pad {
                x: -i8::from(run.hare()[0] > to + 0.3),
                ..Pad::default()
            });
            run.advance();
            if run.board(on) > 0.5 {
                break;
            }
        }
        assert!(run.board(on) > 0.5, "{slug}: it never began");
        run.hold(Pad::default());
        run.wait(1.0);
        let clock = run.shared("clock");
        for (key, screen) in [(Key::Escape, "pause.scene"), (Key::M, "map.scene")] {
            tap(&mut run, key);
            assert_eq!(run.scene(), screen);
            run.wait(1.0);
            tap(&mut run, Key::Escape);
            assert_eq!(run.scene(), format!("{slug}.scene"));
            assert!(run.board(on) > 0.5, "{slug}: it began again");
        }
        let since = run.shared("clock") - clock;
        assert!(since > 0.0 && since < 1.0, "{slug}: {since}");
    }
}

#[test]
fn the_map_opens_from_play_and_from_the_pause_screen() {
    let mut run = new_game();
    run.wait(0.5);
    tap(&mut run, Key::M);
    assert_eq!(run.scene(), "map.scene");
    tap(&mut run, Key::Escape);
    assert_eq!(run.scene(), "keeper.scene");
    tap(&mut run, Key::Escape);
    run.press("map");
    assert_eq!(run.scene(), "map.scene");
    run.press("back");
    assert_eq!(run.scene(), "keeper.scene");
}

#[test]
fn settings_are_kept() {
    let mut run = Run::open().unwrap();
    run.wait(0.2);
    run.press("settings");
    run.wait(0.1);
    run.press("motion");
    assert!(run.session.saves().flag("reduced_motion", false));
    run.press("back");
    run.wait(0.1);
    assert_eq!(run.scene(), "title.scene");
}

#[test]
fn a_game_left_is_taken_up_at_its_last_fire_and_a_new_one_asks_twice() {
    let rested = |run: &Run| run.session.saves().number("rest_area", 0.0);
    // Through the house, to the first brazier of all.
    let route = std::fs::read_to_string(tinderfoot::project().join("tests/routes/visit-1.txt"));
    let mut run = new_game();
    assert!(rested(&run) < 0.5, "nothing rested at yet");
    'play: for (steps, pad) in tinderfoot::solver::read(&route.unwrap()) {
        for _ in 0..steps {
            run.hold(pad);
            run.advance();
            if rested(&run) > 0.5 {
                break 'play;
            }
        }
    }
    assert!(run.flag("keep_0") && run.flag("brazier_8_0"));
    // Everything so far was seen before the first rest, so it is on the map.
    let saves = run.session.saves();
    assert!((saves.number("rests", 0.0) - 1.0).abs() < 0.1);
    assert!(saves.number("seen_8_0_0", 9.0) < 0.5 && saves.number("named_8", 9.0) < 0.5);
    run.hold(Pad::default());
    run.wait(0.5);
    tap(&mut run, Key::Escape);
    run.press("leave");
    run.wait(0.2);
    assert_eq!(run.scene(), "title.scene");
    run.press("play");
    run.until_in("keeper.scene");
    run.wait(0.1);
    assert!((run.hare()[0] - 88.5).abs() < 0.2, "{:?}", run.hare());
    tap(&mut run, Key::Escape);
    run.press("leave");
    run.wait(0.2);
    run.press("new");
    assert_eq!(run.scene(), "title.scene", "asked first");
    run.press("new");
    run.until_in("keeper.scene");
    run.wait(0.1);
    assert!(!run.flag("keep_0") && !run.flag("brazier_8_0"));
    assert!((run.hare()[0] - 14.5).abs() < 0.2, "{:?}", run.hare());
}

#[test]
fn a_lit_hearth_is_a_way_to_any_other() {
    let found = Found {
        dash: true,
        ..Found::default()
    };
    // Light the crossing's, then the hollow's, in one game.
    let mut run = Run::open_area("crossing", [24.5, 40.44, 0.0, 0.0], found).unwrap();
    run.wait(0.5);
    run.set_board("Run.next", 3.0);
    for (name, value) in [
        ("arrive_x", 10.5),
        ("arrive_y", 31.44),
        ("arrive_vy", 0.0),
        ("arrive_vx", 0.0),
        ("arrive", 1.0),
        ("leaving", 1.0),
    ] {
        run.set_board(&format!("Run.{name}"), value);
    }
    run.until_in("hollow.scene");
    run.wait(0.6);
    run.hold(Pad {
        y: 1,
        ..Pad::default()
    });
    run.wait(0.4);
    run.hold(Pad::default());
    run.wait(0.1);
    assert_eq!(run.scene(), "map.scene");
    run.press("go-2");
    run.until_in("crossing.scene");
    run.wait(0.2);
    assert!((run.hare()[0] - 24.5).abs() < 0.2, "{:?}", run.hare());
}
