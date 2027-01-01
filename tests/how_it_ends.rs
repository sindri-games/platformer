//! There are three endings, and the night the fire was blown out comes back
//! before each of them. Nobody blows it out.

use sindri_core::SaveValue::{self, Flag, Number};
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

const KEEPS: [&str; 16] = [
    "keep_0", "keep_1", "keep_2", "keep_3", "keep_4", "keep_5", "keep_6", "keep_7", "keep_8",
    "keep_9", "keep_10", "keep_11", "keep_12", "keep_13", "keep_14", "keep_15",
];

fn flags(names: &[&'static str]) -> Vec<(&'static str, SaveValue)> {
    names.iter().map(|name| (*name, Flag(true))).collect()
}

/// How much of somebody is there, as the picture of them has it.
fn seen(run: &Run, name: &str) -> f64 {
    let id = run.find(name).expect(name);
    let parts = &run.world.get(id).unwrap().components;
    parts["sindri.sprite"]["shader_params"][3].as_f64().unwrap()
}

fn tint(run: &Run, name: &str) -> f64 {
    let id = run.find(name).expect(name);
    let parts = &run.world.get(id).unwrap().components;
    parts["sindri.sprite"]["tint"][3].as_f64().unwrap()
}

/// Up at the last hearth again, when it has been home to once already.
fn back_at_it(ended: f64, found: &[&'static str]) -> Run {
    let mut run = Run::open_area("peak", [150.0, 117.44, 0.0, 0.0], Found::default()).unwrap();
    run.saved_before(&flags(&["woken", "over", "hearth_7"]));
    run.saved_before(&[("ended", Number(ended))]);
    run.saved_before(&flags(found));
    run.wait(0.3);
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(0.7);
    run.hold(Pad::default());
    run
}

fn all_of_it() -> Vec<&'static str> {
    KEEPS.into_iter().chain(["known_white"]).collect()
}

#[test]
fn what_has_been_found_is_who_comes_home() {
    let all = all_of_it();
    let found: [(&[&'static str], f64, &str); 3] = [
        (&all[..16], 1.0, "ending.scene"), // nobody comes who is held on to yet
        (&["known_white", "keep_3"], 2.0, "ending-some.scene"),
        (&all, 3.0, "ending-all.scene"),
    ];
    for (found, which, page) in found {
        // With nothing seen of it yet, as far as what is saved knows.
        let mut run = back_at_it(0.0, found);
        while run.scene() == "peak.scene" {
            run.advance();
        }
        assert_eq!(run.scene(), "last-night.scene");
        assert!((run.number("ended") - which).abs() < 0.1, "{page}");
        // They have a face by now, and bend down to the fire, and it burns on.
        run.wait(9.6);
        assert!(seen(&run, "guest-1-1") > 0.9 && seen(&run, "guest-0-1") > 0.9);
        run.wait(3.4);
        assert!(seen(&run, "guest-4-0") > 0.9);
        run.wait(9.5);
        // And who is there then.
        let stays = seen(&run, "guest-4-0") > 0.9;
        assert_eq!(stays, which > 2.5, "{page}");
        let home = (0..21).filter(|i| {
            let name = format!("home-{i}");
            run.find(&name).is_some() && tint(&run, &name) > 0.9
        });
        assert_eq!(home.count(), if which > 1.5 { 21 } else { 0 }, "{page}");
        run.wait(14.0);
        assert_eq!(run.scene(), page);
    }
}

#[test]
fn the_last_night_can_be_left() {
    let mut run = back_at_it(1.0, &["known_white"]);
    while run.scene() == "peak.scene" {
        run.advance();
    }
    run.wait(3.0);
    run.hold(Pad {
        jump: true,
        ..Pad::default()
    });
    run.wait(0.1);
    run.hold(Pad::default());
    run.wait(2.5);
    assert_eq!(run.scene(), "ending-some.scene");
}

/// It is come home to once for each; and not again for as little as the last time.
#[test]
fn there_is_more_to_come_home_to_only_when_there_is() {
    for (ended, found, more) in [
        (1.0, vec![], false),
        (1.0, vec!["known_white"], true),
        (2.0, vec!["known_white"], false),
        (2.0, all_of_it(), true),
        (3.0, all_of_it(), false),
    ] {
        let run = back_at_it(ended, &found);
        assert_eq!(run.shared("home") > 0.5, more, "{ended} {found:?}");
    }
}
