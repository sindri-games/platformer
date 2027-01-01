//! Finds a way through the whole game and writes it down for the tests to play.
//!
//! ```bash
//! cargo run --bin solve            # every visit of tests/routes/journey.txt
//! cargo run --bin solve -- 3 5     # just these, counting from one
//! cargo run --bin solve -- gates   # that tests/routes/gates.txt stay shut
//! cargo run --bin solve -- gates 1/2  # the first of two halves of them
//! cargo run --bin solve -- tops    # where the hare gets out over the top of an area
//! ```

use tinderfoot::{AREAS, area, project, sim::Found, solver, solver::Visit};

/// Moments a search may try before it gives up on finding a way.
const MOST: usize = 1_200_000;
/// And before a gate is taken to be shut.
const SHUT: usize = 500_000;

/// And before a top is taken to be out of reach.
const OVER: usize = 60_000;

fn main() {
    let wanted: Vec<String> = std::env::args().skip(1).collect();
    if wanted.first().is_some_and(|w| w == "tops") {
        tops(&wanted[1..]);
        return;
    }
    let gates = wanted.first().is_some_and(|w| w == "gates");
    let routes = project().join("tests/routes");
    let file = if gates { "gates.txt" } else { "journey.txt" };
    let text = std::fs::read_to_string(routes.join(file)).expect("a list of visits");
    let lines: Vec<(usize, &str)> = text
        .lines()
        .filter(|l| !l.is_empty() && !l.starts_with("//"))
        .enumerate()
        .map(|(i, line)| (i + 1, line))
        .filter(|(i, _)| {
            let rest = &wanted[usize::from(gates)..];
            rest.is_empty() || rest.iter().any(|w| asked_for(w, *i))
        })
        .collect();
    let next = std::sync::Mutex::new(lines.into_iter());
    let stuck = std::sync::atomic::AtomicBool::new(false);
    let hands = std::thread::available_parallelism().map_or(2, usize::from);
    std::thread::scope(|scope| {
        for _ in 0..hands {
            scope.spawn(|| {
                loop {
                    let Some((number, line)) = next.lock().expect("the list").next() else {
                        return;
                    };
                    let visit = Visit::read(line, &area);
                    let level = area(&visit.area);
                    let good = if gates {
                        let from = level.begin(visit.arrive, visit.found);
                        let way = solver::reach(&level, &from, &visit.goals[0], SHUT);
                        match &way {
                            Ok((route, _)) => println!(
                                "OPEN {number}: {line}: by {:.0?}",
                                solver::places(&level, from.clone(), route)
                            ),
                            Err(problem) => println!("shut {number}: {line}: {problem}"),
                        }
                        way.is_err()
                    } else {
                        match solver::solve(&level, &visit, MOST) {
                            Ok(route) => {
                                std::fs::write(
                                    routes.join(format!("visit-{number}.txt")),
                                    solver::write(&route),
                                )
                                .expect("writable");
                                let steps: u32 = route.iter().map(|r| r.0).sum();
                                println!(
                                    "{number} {}: {:.1} s",
                                    visit.area,
                                    f64::from(steps) / 60.0
                                );
                                true
                            }
                            Err(problem) => {
                                println!("{number} {}: {problem}", visit.area);
                                false
                            }
                        }
                    };
                    if !good {
                        stuck.store(true, std::sync::atomic::Ordering::Relaxed);
                    }
                }
            });
        }
    });
    if stuck.into_inner() {
        std::process::exit(1);
    }
}

/// Whether `5`, or `1/2` for every second one from the first, means this one.
fn asked_for(wanted: &str, number: usize) -> bool {
    let read = |text: &str| -> usize { text.parse().expect("a number, or a part like 1/2") };
    match wanted.split_once('/') {
        Some((part, parts)) => {
            let (part, parts) = (read(part), read(parts));
            assert!((1..=parts).contains(&part), "there is no part {wanted}");
            number % parts == part % parts
        }
        None => read(wanted) == number,
    }
}

/// With everything found, tries to climb up out of sight, all along each area.
#[allow(clippy::cast_precision_loss)]
fn tops(only: &[String]) {
    let found = Found {
        flare: true,
        dash: true,
        claws: true,
        spark: true,
        coat: true,
        blue: true,
        throw: false,
        great: false,
        hook: true,
        burrow: true,
        wicks: false,
        fires: true,
        lit: true,
        woken: true,
        friends: true,
    };
    let mut tries = Vec::new();
    for name in AREAS {
        if !only.is_empty() && !only.iter().any(|o| o == name) {
            continue;
        }
        let level = area(name);
        let over = level.height as f64 + 2.5;
        for way in &level.exits {
            for column in (4..level.width).step_by(16) {
                let x = column as f64 + 0.5;
                let up = |e: &tinderfoot::sim::Exit| {
                    e.side == "top" && x > e.low - 3.0 && x < e.high + 3.0
                };
                if !level.exits.iter().any(up) {
                    tries.push((level.clone(), way.to.clone(), way.arrive, [x, over]));
                }
            }
        }
    }
    let next = std::sync::Mutex::new(tries.into_iter());
    let hands = std::thread::available_parallelism().map_or(2, usize::from);
    std::thread::scope(|scope| {
        for _ in 0..hands {
            scope.spawn(|| {
                loop {
                    let Some((level, from, arrive, goal)) = next.lock().expect("the list").next()
                    else {
                        return;
                    };
                    let start = level.begin(arrive, found);
                    if let Ok((route, _)) =
                        solver::reach(&level, &start, &solver::Goal::Place(goal), OVER)
                    {
                        println!(
                            "OVER {} from {from} at {goal:?}: by {:.0?}",
                            level.name,
                            solver::places(&level, start, &route)
                        );
                    }
                }
            });
        }
    });
}
