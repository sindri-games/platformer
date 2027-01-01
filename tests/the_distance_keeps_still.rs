//! What is far away stays where it is: however high the hare climbs, and
//! however much more is seen from there, the backdrop is not to swim.

use tinderfoot::sim::{Found, Pad};
use tinderfoot::{Run, solver, solver::Visit};

/// The most the nearest strip moves over the screen in one step, sideways and
/// up and down, beyond what the camera's own moving gives it; and how far it
/// was ever from the middle.
fn sways(number: usize) -> [f32; 3] {
    let routes = tinderfoot::project().join("tests/routes");
    let journey = std::fs::read_to_string(routes.join("journey.txt")).unwrap();
    let line = journey
        .lines()
        .filter(|l| !l.is_empty() && !l.starts_with("//"))
        .nth(number - 1)
        .unwrap();
    let route = std::fs::read_to_string(routes.join(format!("visit-{number}.txt"))).unwrap();
    let mut run: Run = Visit::read(line, &tinderfoot::area).open().unwrap();
    // As the routes were made: nothing there looks up at the hare.
    run.set_board("Small.asleep", 1.0);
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
    for visit in [7, 8, 10, 46, 45, 47] {
        let [side, up, far] = sways(visit);
        println!("{visit}: {side:.3} {up:.3} {far:.2}");
        assert!(side < 0.02, "{visit}: slides along by {side}");
        assert!(up < 0.06, "{visit}: jumps by {up}");
        assert!(far < 2.2, "{visit}: {far} from the middle");
    }
}

/// Where a sky is from the camera, however much is seen of it: some places are
/// looked at from further off.
fn seen(run: &Run, name: &str) -> [f32; 2] {
    let wide = (run.shared("seen") / 16.0).max(1.0);
    strip(run, name).map(|off| off / wide)
}

fn strip(run: &Run, name: &str) -> [f32; 2] {
    let [camera, thing] = ["camera", name].map(|n| run.position(run.find(n).expect(n)));
    [thing[0] - camera[0], thing[1] - camera[1]]
}

/// Over the border from one place into another that looks otherwise: what was
/// coming in from beyond is what there is on the other side, and the moon has
/// not moved.
#[test]
fn what_comes_in_from_beyond_is_what_is_there() {
    let all = Found {
        flare: true,
        dash: true,
        claws: true,
        spark: true,
        coat: true,
        blue: false,
        throw: false,
        great: false,
        hook: false,
        burrow: false,
        wicks: false,
        fires: true,
        lit: true,
        friends: true,
        woken: true,
    };
    // From, where, which of its borders; to, and which of its.
    for (from, at, i, to, j) in [
        ("road", [338.0, 30.43], 0, "bells", 0),
        ("bells", [200.0, 21.43], 1, "school", 0),
        ("still", [200.0, 14.43], 0, "mill", 0),
        ("mill", [150.0, 32.43], 1, "watch", 0),
        ("lay", [280.0, 26.43], 0, "frost", 0),
        ("crossing", [52.0, 68.43], 0, "peak", 0),
    ] {
        let mut run = Run::open_area(from, [at[0], at[1], 0.0, 0.0], all).unwrap();
        run.wait(1.5);
        run.hold(Pad {
            x: 1,
            ..Pad::default()
        });
        let mut before = None;
        for _ in 0..240 {
            let now = (
                seen(&run, &format!("beyond-{i}-sky")),
                seen(&run, "sky"),
                strip(&run, &format!("beyond-{i}-near")),
                run.position(run.find("camera").unwrap()),
            );
            run.advance();
            if run.scene().contains(to) {
                break;
            }
            before = Some(now);
        }
        assert!(run.scene().contains(to), "{to} is not where that goes");
        run.hold(Pad::default());
        run.wait(0.3);
        let (sky, own, near, camera) = before.unwrap();
        let wide = f32::from(u16::try_from(tinderfoot::area(from).width).unwrap());
        let gone = run.position(run.find("camera").unwrap())[0] + wide - camera[0];
        let same = |a: [f32; 2], b: [f32; 2]| (a[0] - b[0]).hypot(a[1] - b[1]);
        let [now, back] = ["sky", &format!("beyond-{j}-sky")].map(|n| seen(&run, n));
        let close = strip(&run, "near");
        println!("{from} to {to}: {sky:?} {now:?}, {own:?} {back:?}, {near:?} {close:?} {gone}");
        assert!(same(sky, now) < 0.3, "{from}: the sky of {to} jumps");
        assert!(same(own, back) < 0.3, "{from}: its own sky jumps");
        // The nearest strip goes by as far as the camera has gone on, and no more.
        let by = close[0] - near[0] + gone * 0.38;
        assert!(
            (by - (by / 80.0).round() * 80.0).abs() < 0.6,
            "{from}: what stands under it jumps by {by}"
        );
    }
}
