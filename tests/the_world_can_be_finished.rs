//! The whole game is played, for real: every heart, every hearth and every
//! gift, by the way through that `cargo run --bin solve` found, key by key.
//!
//! The way holds as long as the rules and the areas do. When one of these
//! fails after a change to `hare.decay` or to an area, solve again: a way will
//! be found, or the game can no longer be finished.

use platformer::{AREAS, Run, area, project, solver, solver::Visit};

fn journey() -> Vec<Visit> {
    let text = std::fs::read_to_string(project().join("tests/routes/journey.txt")).unwrap();
    text.lines()
        .filter(|l| !l.is_empty() && !l.starts_with("//"))
        .map(|line| Visit::read(line, &area))
        .collect()
}

/// Plays one visit's route from wherever the run has just arrived.
fn play(run: &mut Run, number: usize) {
    let path = project().join(format!("tests/routes/visit-{number}.txt"));
    for (steps, pad) in solver::read(&std::fs::read_to_string(path).expect("a route")) {
        for _ in 0..steps {
            run.hold(pad);
            run.advance();
            let [x, y] = run.hare();
            assert!(
                run.shared("hurts") < 0.5,
                "visit {number}: hurt at {x:.2}, {y:.2}"
            );
        }
    }
}

/// How many of an area's hearts a run has.
fn hearts(run: &Run, area: usize) -> usize {
    (0..3)
        .filter(|i| {
            run.session
                .saves()
                .flag(&format!("heart_{area}_{i}"), false)
        })
        .count()
}

#[test]
fn every_visit_goes_as_planned_and_between_them_they_find_everything() {
    let journey = journey();
    std::thread::scope(|scope| {
        let playing: Vec<_> = journey
            .iter()
            .enumerate()
            .map(|(i, visit)| {
                scope.spawn(move || {
                    let mut run = visit.open().unwrap();
                    play(&mut run, i + 1);
                    let area = AREAS.iter().position(|a| *a == visit.area).unwrap() + 1;
                    let kept: Vec<String> = (0..3)
                        .map(|h| format!("heart_{area}_{h}"))
                        .chain([format!("hearth_{area}")])
                        .chain(["dash", "claws", "spark", "coat"].map(|g| format!("found_{g}")))
                        .filter(|key| run.session.saves().flag(key, false))
                        .collect();
                    kept
                })
            })
            .collect();
        let kept: std::collections::BTreeSet<String> = playing
            .into_iter()
            .flat_map(|thread| thread.join().expect("a visit"))
            .collect();
        // Seven areas of three hearts, six hearths, four gifts.
        assert_eq!(kept.len(), 21 + 6 + 4, "{kept:?}");
    });
}

#[test]
fn a_new_game_runs_on_from_area_to_area() {
    let mut run = Run::open().unwrap();
    run.wait(0.2);
    run.press("play");
    for (i, visit) in journey().iter().take(7).enumerate() {
        run.until_in(&format!("{}.scene", visit.area));
        play(&mut run, i + 1);
    }
    run.until_in("hollow.scene");
    assert_eq!(hearts(&run, 1), 2, "the frostwood");
    assert_eq!(hearts(&run, 2), 2, "the crossing");
    assert_eq!(hearts(&run, 6), 3, "the mill");
    assert!((run.shared("hearts") - 13.0).abs() < 0.01);
    assert!((run.shared("warmth_most") - 7.0).abs() < 0.01);
    let found = run.found();
    assert!(found.dash && found.claws && found.spark && !found.coat);
}
