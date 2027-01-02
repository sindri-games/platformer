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
/// Where it is, and how many gifts and hearts there are by then.
type Start = (&'static str, usize, usize);

/// Each page, and what there is on it: where that is, and how much is found by then.
#[rustfmt::skip]
const PAGES: [(&str, &[Start]); 4] = [
    ("above", &[
        ("keeper", 0, 0),
        ("road", 0, 1),
        ("bells", 0, 1),
        ("wick", 1, 3),
        ("still", 1, 4),
        ("mill", 1, 6),
        ("watch", 1, 6),
        ("lay", 1, 6),
        ("frost", 1, 6),
        ("crossing", 1, 6),
        ("school", 2, 9),
        ("peak", 9, 30),
    ]),
    ("below", &[
        ("undercroft", 1, 6),
        ("gorge", 3, 9),
        ("drip", 4, 12),
        ("hollow", 5, 12),
        ("works", 5, 15),
        ("lakebed", 8, 21),
        ("buried", 8, 21),
        ("core", 9, 30),
        ("harbour", 9, 30),
        ("under", 9, 30),
    ]),
    ("bosses", &[
        ("mill", 1, 6),
        ("mill", 1, 6),
        ("undercroft", 1, 6),
        ("road", 1, 6),
        ("school", 2, 9),
        ("gorge", 3, 9),
        ("hollow", 5, 12),
        ("works", 6, 15),
        ("buried", 8, 21),
        ("drip", 8, 24),
        ("harbour", 9, 30),
        ("under", 9, 30),
    ]),
    ("moments", &[
        ("bells", 1, 1),
        ("bells", 1, 1),
        ("watch", 1, 6),
        ("gorge", 8, 21),
        ("peak", 9, 30),
        ("peak", 9, 30),
        ("peak", 9, 30),
    ]),
];

/// From the first page to one of the others, and the button that says so there.
fn start(run: &mut Run, page: &str, i: usize) {
    run.press(&format!("to-{page}"));
    assert_eq!(run.scene(), format!("workshop-{page}.scene"));
    run.wait(0.1);
    run.press(&format!("start-{i}"));
}

fn starts(page: &str) {
    let (_, all) = PAGES.iter().find(|(name, _)| *name == page).unwrap();
    for (i, (place, gifts, hearts)) in all.iter().enumerate() {
        let (gifts, hearts) = (*gifts, *hearts);
        let mut run = workshop(&[]);
        start(&mut run, page, i);
        run.until_in(&format!("{place}.scene"));
        run.wait(1.0);
        let at = run.hare();
        assert!(run.shared("grounded") > 0.5, "{page} {i}: {place} {at:?}");
        assert!(run.shared("hurts") < 0.5, "{page} {i}: {place} {at:?}");
        let found = run.found();
        assert!(found.flare, "{page} {i}");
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
            let too = n == 7 && run.flag("woken");
            assert_eq!(can, n < gifts || too, "{page} {i}: {n}");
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
        assert_eq!(there, hearts, "{page} {i}");
        assert!((run.shared("hearts") - f32::from(u8::try_from(hearts).unwrap())).abs() < 0.01);
    }
}

#[test]
fn it_starts_at_each_of_the_places_in_the_snow() {
    starts("above");
}

#[test]
fn it_starts_at_each_of_the_places_down_below() {
    starts("below");
}

#[test]
fn it_starts_at_each_of_the_fights() {
    starts("bosses");
}

#[test]
fn it_starts_at_each_of_the_moments() {
    starts("moments");
}

/// Each of them has begun, a moment after its button was pressed.
#[test]
fn every_fight_is_begun_right_where_it_begins() {
    let begun = [
        "met_husk",
        "met_dog",
        "met_quilt",
        "met_snowman",
        "met_school",
        "met_bridge",
        "",
        "met_stoker",
        "met_digger",
        "met_giant",
        "met_light",
        "met_hand",
    ];
    let mut not_yet = Vec::new();
    for (i, met) in begun.into_iter().enumerate() {
        let mut run = workshop(&[]);
        start(&mut run, "bosses", i);
        run.until_in(&format!("{}.scene", PAGES[2].1[i].0));
        run.wait(1.0);
        // Two of them come to a fire, and somebody has to light it.
        if i == 6 || i == 11 {
            run.hold(tinderfoot::sim::Pad {
                flare: true,
                ..Default::default()
            });
            run.wait(0.1);
            run.hold(tinderfoot::sim::Pad::default());
        }
        run.wait(7.0);
        let on = if i == 6 {
            run.board("Vigil.on") > 0.5
        } else {
            run.flag(met)
        };
        if !on {
            not_yet.push((i, PAGES[2].1[i].0, run.hare()));
        }
    }
    assert!(not_yet.is_empty(), "{not_yet:?}");
}

/// And so has what else happens by itself.
#[test]
fn what_happens_does_where_it_is_said_to() {
    let mut run = workshop(&[]);
    start(&mut run, "moments", 1);
    run.until_in("bells.scene");
    run.wait(2.0);
    assert!(run.board("Going.since") > 0.0, "{:?}", run.hare());
    let mut run = workshop(&[]);
    start(&mut run, "moments", 2);
    run.until_in("watch.scene");
    run.wait(36.0);
    assert!(run.flag("woken"), "{:?}", run.hare());
}

#[test]
fn a_game_that_was_played_is_asked_about_first() {
    let mut run = workshop(&[
        ("one_world", SaveValue::Flag(true)),
        ("rest_area", SaveValue::Number(8.0)),
        ("heart_8_0", SaveValue::Flag(true)),
    ]);
    start(&mut run, "above", 5);
    run.wait(0.3);
    assert_eq!(run.scene(), "workshop-above.scene");
    assert!(run.flag("heart_8_0"));
    run.press("start-5");
    run.until_in("mill.scene");
}

#[test]
fn from_the_pause_screen_it_gives_and_takes_and_nothing_hurts() {
    let mut run = workshop(&[]);
    start(&mut run, "bosses", 5);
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
        assert_eq!(run.scene(), "workshop.scene");
        run.press("back");
        run.wait(0.2);
        run.press("resume");
        run.wait(0.2);
        assert_eq!(run.scene(), "gorge.scene");
    };
    pause(&mut run);
    run.press("to-gifts");
    assert_eq!(run.scene(), "workshop-gifts.scene");
    run.wait(0.1);
    run.press("none");
    assert!(!run.found().dash && !run.found().hook);
    run.press("all");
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
