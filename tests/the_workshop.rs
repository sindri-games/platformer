//! The way in for whoever makes the game: behind the title, to any of the
//! fights and the late places.

use sindri_core::SaveValue;
use sindri_platform::{InputEvent, Key, MouseButton};
use tinderfoot::{AREAS, Run, project};

const NAME: [f32; 2] = [480.0, 130.0];

fn tap(run: &mut Run, at: [f32; 2]) {
    run.input
        .apply(InputEvent::PointerMoved { x: at[0], y: at[1] });
    for event in [
        InputEvent::ButtonPressed(MouseButton::Left),
        InputEvent::ButtonReleased(MouseButton::Left),
    ] {
        run.input.apply(event);
        run.wait(0.05);
    }
}

fn types_hare(run: &mut Run) {
    for key in [Key::H, Key::A, Key::R, Key::E] {
        run.key(key, true);
        run.wait(0.05);
        run.key(key, false);
        run.wait(0.05);
    }
}

fn workshop(before: &[(&str, SaveValue)]) -> Run {
    let mut run = Run::open().unwrap();
    run.saved_before(before);
    run.wait(0.3);
    types_hare(&mut run);
    run.wait(0.2);
    assert_eq!(run.scene(), "workshop.scene");
    run
}

#[test]
fn five_quick_taps_on_the_name_and_no_fewer() {
    let mut run = Run::open().unwrap();
    run.wait(0.3);
    for _ in 0..4 {
        tap(&mut run, NAME);
    }
    run.wait(1.0);
    tap(&mut run, NAME);
    run.wait(0.2);
    assert_eq!(run.scene(), "title.scene", "that was four, and then one");
    for _ in 0..4 {
        tap(&mut run, NAME);
    }
    run.wait(0.2);
    assert_eq!(run.scene(), "workshop.scene");
    run.press("back");
    run.wait(0.2);
    assert_eq!(run.scene(), "title.scene");
}

/// Where each leaves the hare, how many gifts it has there and how many hearts.
const STARTS: [(&str, usize, usize); 24] = [
    ("road", 0, 1),
    ("bells", 1, 1),
    ("bells", 1, 1),
    ("watch", 1, 6),
    ("mill", 1, 6),
    ("undercroft", 1, 6),
    ("road", 1, 6),
    ("school", 2, 9),
    ("gorge", 3, 9),
    ("drip", 4, 12),
    ("hollow", 5, 12),
    ("works", 5, 15),
    ("works", 6, 15),
    ("gorge", 8, 21),
    ("buried", 8, 21),
    ("buried", 8, 21),
    ("drip", 8, 24),
    ("core", 9, 30),
    ("harbour", 9, 30),
    ("harbour", 9, 30),
    ("under", 9, 30),
    ("under", 9, 30),
    ("peak", 9, 30),
    ("peak", 9, 30),
];

/// The button of the first of them that is there.
fn start_at(place: &str) -> String {
    let i = STARTS.iter().position(|(at, ..)| *at == place).unwrap();
    format!("start-{i}")
}

fn starts(range: std::ops::Range<usize>) {
    for i in range {
        let (place, gifts, hearts) = STARTS[i];
        let mut run = workshop(&[]);
        run.press(&format!("start-{i}"));
        run.until_in(&format!("{place}.scene"));
        run.wait(1.0);
        let at = run.hare();
        assert!(run.shared("grounded") > 0.5, "{i}: {place} {at:?}");
        assert!(run.shared("hurts") < 0.5, "{i}: {place} {at:?}");
        let found = run.found();
        assert!(found.flare, "{i}");
        let can = [
            found.dash,
            found.claws,
            found.hook,
            found.great,
            found.coat,
            found.spark,
            found.blue,
            found.throw,
            found.burrow,
        ];
        for (n, can) in can.into_iter().enumerate() {
            // The throw is come by on the way round, once the mountain has walked.
            let too = n == 7 && i >= 4;
            assert_eq!(can, n < gifts || too, "{i}: {n}");
        }
        // Hearts there are, and as many as it says.
        let there = AREAS
            .iter()
            .enumerate()
            .flat_map(|(i, slug)| {
                let scene = project().join(format!("assets/{slug}.scene"));
                let scene = std::fs::read_to_string(scene).unwrap();
                (0..12)
                    .map(move |h| format!("heart_{}_{h}", i + 1))
                    .filter(move |key| scene.contains(&format!("\"{key}\"")))
            })
            .filter(|key| run.flag(key))
            .count();
        assert_eq!(there, hearts, "{i}");
        assert!((run.shared("hearts") - f32::from(u8::try_from(hearts).unwrap())).abs() < 0.01);
    }
}

#[test]
fn it_starts_at_each_of_the_early_ones() {
    starts(0..5);
}

#[test]
fn it_starts_at_each_of_the_middle_ones() {
    starts(5..10);
}

#[test]
fn it_starts_at_each_of_the_late_ones() {
    starts(10..15);
}

#[test]
fn it_starts_at_each_of_the_last_ones() {
    starts(15..STARTS.len());
}

#[test]
fn the_bridge_wakes_for_whoever_starts_there() {
    let mut run = workshop(&[]);
    run.press(&start_at("gorge"));
    run.until_in("gorge.scene");
    for _ in 0..10 * 60 {
        run.hold(tinderfoot::sim::Pad {
            x: -1,
            ..Default::default()
        });
        run.advance();
        if run.board("Span.on") > 0.5 {
            return;
        }
    }
    panic!("nothing woke: {:?}", run.hare());
}

#[test]
fn a_game_that_was_played_is_asked_about_first() {
    let mut run = workshop(&[
        ("one_world", SaveValue::Flag(true)),
        ("rest_area", SaveValue::Number(8.0)),
        ("heart_8_0", SaveValue::Flag(true)),
    ]);
    run.press(&start_at("mill"));
    run.wait(0.3);
    assert_eq!(run.scene(), "workshop.scene");
    assert!(run.flag("heart_8_0"));
    run.press(&start_at("mill"));
    run.until_in("mill.scene");
}

#[test]
fn from_the_pause_screen_it_gives_and_takes_and_nothing_hurts() {
    let mut run = workshop(&[]);
    run.press(&start_at("gorge"));
    run.until_in("gorge.scene");
    run.wait(0.5);
    let pause = |run: &mut Run| {
        run.key(Key::Escape, true);
        run.wait(0.05);
        run.key(Key::Escape, false);
        run.wait(0.2);
        assert_eq!(run.scene(), "pause.scene");
        types_hare(run);
        run.wait(0.2);
        assert_eq!(run.scene(), "workshop.scene");
    };
    let back = |run: &mut Run| {
        run.press("back");
        run.wait(0.2);
        run.press("resume");
        run.wait(0.2);
        assert_eq!(run.scene(), "gorge.scene");
    };
    pause(&mut run);
    run.press("gift-3");
    run.press("gift-0");
    run.press("safe");
    back(&mut run);
    assert!(run.found().coat && !run.found().dash);
    // Out on the bridge, which minds.
    let warmth = run.shared("warmth");
    for _ in 0..60 * 60 {
        // As far as the middle, and there it stands.
        run.hold(tinderfoot::sim::Pad {
            x: -i8::from(run.hare()[0] > 42.5),
            ..Default::default()
        });
        run.advance();
        if run.shared("hurts") > 0.5 {
            break;
        }
    }
    assert!(run.shared("hurts") > 0.5, "{:?}", run.hare());
    assert!((run.shared("warmth") - warmth).abs() < 0.01);
}
