//! What is far away stays where it is: however high the hare climbs, and
//! however much more is seen from there, the backdrop is not to swim.

use platformer::{Run, solver, solver::Visit};

/// The most the nearest strip moves over the screen in one step, sideways and
/// up and down, beyond what the camera's own moving gives it; and how far it
/// was ever from the middle.
fn sways(number: usize) -> [f32; 3] {
    let routes = platformer::project().join("tests/routes");
    let journey = std::fs::read_to_string(routes.join("journey.txt")).unwrap();
    let line = journey
        .lines()
        .filter(|l| !l.is_empty() && !l.starts_with("//"))
        .nth(number - 1)
        .unwrap();
    let route = std::fs::read_to_string(routes.join(format!("visit-{number}.txt"))).unwrap();
    let mut run: Run = Visit::read(line, &platformer::area).open().unwrap();
    let mut most = [0.0_f32; 3];
    let mut last: Option<([f32; 2], [f32; 2])> = None;
    // It is put where the camera was at the end of the step before.
    let mut camera = [0.0_f32; 2];
    for (step, pad) in solver::read(&route)
        .into_iter()
        .flat_map(|(steps, pad)| std::iter::repeat_n(pad, steps as usize))
        .enumerate()
    {
        let at = camera;
        run.hold(pad);
        run.advance();
        camera = run.position(run.find("camera").unwrap());
        if step < 40 {
            continue;
        }
        let near = run.position(run.find("near").unwrap());
        let strip = run.world.get(run.find("near").unwrap()).unwrap();
        let size = strip.transform_3d.unwrap().scale[0];
        let off = [(near[0] - at[0]) / size, (near[1] - at[1]) / size];
        if let Some((before, from)) = last {
            let moved = [at[0] - from[0], at[1] - from[1]];
            // Arriving somewhere else at once is not swaying.
            if moved[0].abs() < 1.0 && moved[1].abs() < 1.0 {
                let along = off[0] - before[0] + moved[0] * 0.38;
                let along = along - (along / 80.0).round() * 80.0;
                most[0] = most[0].max(along.abs());
                most[1] = most[1].max((off[1] - before[1]).abs());
            }
        }
        most[2] = most[2].max(off[1].abs());
        last = Some((off, at));
    }
    most
}

#[test]
fn a_climb_does_not_turn_the_country_over() {
    for visit in [5, 6, 38, 37, 39] {
        let [side, up, far] = sways(visit);
        println!("{visit}: {side:.3} {up:.3} {far:.2}");
        assert!(side < 0.02, "{visit}: slides along by {side}");
        assert!(up < 0.06, "{visit}: jumps by {up}");
        assert!(far < 2.2, "{visit}: {far} from the middle");
    }
}
