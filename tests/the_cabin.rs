//! How to go up between two walls is shown in the house it all begins in, by the
//! hare itself when it was very small, and nothing is said about it.

use tinderfoot::Run;
use tinderfoot::sim::Found;

/// The walls it goes up between, and the floors under and over them.
const WALLS: [f32; 2] = [11.0, 15.0];
const FLOOR: f32 = 16.0;
const TOP: f32 = 27.0;

fn in_the_cabin(x: f64, floor: f32) -> Run {
    let at = [x, f64::from(floor) + 0.43, 0.0, 0.0];
    let mut run = Run::open_area("keeper", at, Found::default()).unwrap();
    run.wait(0.2);
    run
}

/// How plainly it is seen.
fn seen(run: &Run) -> f64 {
    let small = run.world.get(run.find("leveret-0").unwrap()).unwrap();
    let sprite = &small.components["sindri.sprite"];
    sprite["shader_params"][3].as_f64().unwrap()
}

#[test]
fn a_small_one_goes_from_wall_to_wall_until_it_is_up() {
    let mut run = in_the_cabin(18.0, FLOOR);
    let small = run.find("leveret-0").unwrap();
    let (mut at_left, mut at_right, mut up) = (0, 0, false);
    for _ in 0..60 * 7 {
        run.advance();
        let [x, y] = run.position(small);
        if y > FLOOR + 3.5 && y < TOP - 3.0 {
            assert!(x > WALLS[0] && x < WALLS[1], "in the wall at {x} {y}");
            at_left += i32::from(x < WALLS[0] + 0.5);
            at_right += i32::from(x > WALLS[1] - 0.5);
        }
        up |= (y - TOP).abs() < 0.01 && x > WALLS[1];
    }
    assert!(up && at_left > 10 && at_right > 10, "{at_left} {at_right}");
    assert!(seen(&run) > 0.5);
}

#[test]
fn it_is_not_needed_by_whoever_has_been_up_there() {
    let mut run = in_the_cabin(18.0, TOP);
    run.wait(1.5);
    assert!(run.flag("up_the_wall") && seen(&run) < 0.05);
}
