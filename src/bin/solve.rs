//! Finds a way through levels and writes it down for the tests to play.
//!
//! ```bash
//! cargo run --bin solve            # every level
//! cargo run --bin solve -- 3 5     # just these
//! ```

use platformer::{Run, project, sim::Level, solver};

fn main() {
    let wanted: Vec<String> = std::env::args().skip(1).collect();
    let mut stuck = false;
    std::thread::scope(|scope| {
        let mut going = Vec::new();
        for number in 1..=platformer::LEVELS {
            if !wanted.is_empty() && !wanted.contains(&number.to_string()) {
                continue;
            }
            going.push(scope.spawn(move || {
                let routes = project().join("tests/routes");
                let text = std::fs::read_to_string(routes.join(format!("level-{number}.json")))
                    .expect("run tools/build.py first");
                let level: Level = serde_json::from_str(&text).expect("a level");
                let mut run = Run::open_level(number).expect("the level");
                match solver::whole_level(&level, &mut run, 1_500_000) {
                    Ok(route) => {
                        let steps: u32 = route.iter().map(|r| r.0).sum();
                        std::fs::write(
                            routes.join(format!("level-{number}.txt")),
                            solver::write(&route),
                        )
                        .expect("writable");
                        println!(
                            "level {number}: home with every heart in {:.1} s",
                            f64::from(steps) / 60.0
                        );
                        true
                    }
                    Err(problem) => {
                        println!("level {number}: {problem}");
                        false
                    }
                }
            }));
        }
        for thread in going {
            stuck |= !thread.join().unwrap_or(false);
        }
    });
    if stuck {
        std::process::exit(1);
    }
}
