//! The whole game is played, for real: every heart, every hearth and every
//! gift, by the way through that `cargo run --bin solve` found, key by key.
//!
//! The way holds as long as the rules and the areas do. When one of these
//! fails after a change to `hare.decay` or to an area, solve again: a way will
//! be found, or the game can no longer be finished.

use tinderfoot::{AREAS, area, project, solver::Visit};

fn journey() -> Vec<Visit> {
    let text = std::fs::read_to_string(project().join("tests/routes/journey.txt")).unwrap();
    text.lines()
        .filter(|l| !l.is_empty() && !l.starts_with("//"))
        .map(|line| Visit::read(line, &area))
        .collect()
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
                    run.play(i + 1);
                    let area = AREAS.iter().position(|a| *a == visit.area).unwrap() + 1;
                    let kept: Vec<String> = (0..9)
                        .map(|h| format!("heart_{area}_{h}"))
                        .chain([format!("hearth_{area}")])
                        .chain((0..16).map(|k| format!("keep_{k}")))
                        .chain([1, 2, 3, 4, 6, 7].map(|h| format!("fire_{h}")))
                        .chain(
                            ["dash", "claws", "spark", "coat", "throw", "great", "burrow"]
                                .map(|g| format!("found_{g}")),
                        )
                        .chain([0, 1].map(|o| format!("oil_{area}_{o}")))
                        .filter(|key| run.flag(key))
                        .collect();
                    kept
                })
            })
            .collect();
        let kept: std::collections::BTreeSet<String> = playing
            .into_iter()
            .flat_map(|thread| thread.join().expect("a visit"))
            .collect();
        let count = |what: &str| kept.iter().filter(|key| key.starts_with(what)).count();
        // All but the three that come over on a line, which `the_inner_fire` sends for.
        assert_eq!(count("heart_"), 67, "{kept:?}");
        // The seven, and the last.
        assert_eq!(count("hearth_"), 8, "{kept:?}");
        assert_eq!(count("found_"), 7, "{kept:?}");
        assert_eq!(count("keep_"), 16, "{kept:?}");
        assert_eq!(count("oil_"), 8, "{kept:?}");
        // Hearthwick's, the stove under it, and the furnace of the works.
        assert_eq!(count("fire_"), 6, "{kept:?}");
    });
}
