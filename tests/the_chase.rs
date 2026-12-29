//! With the yard awake, the way from Still Water to the Long Watch.
use sindri_core::SaveValue::Flag;
use tinderfoot::sim::{Found, Pad};
use tinderfoot::{Run, area, solver};

fn mill(x: f64) -> Run {
    Run::open_area(
        "mill",
        [x, 32.43, 0.0, 0.0],
        Found {
            flare: true,
            ..Found::default()
        },
    )
    .unwrap()
}

fn dog(run: &Run) -> [f32; 2] {
    run.position(run.find("dog").unwrap())
}

#[test]
fn a_jump_is_enough_and_the_post_comes_up_short() {
    let visit = solver::Visit::read("mill from still with flare: exit:watch", &area);
    let mut run = Run::open_area("mill", visit.arrive, visit.found).unwrap();
    let mut started = None;
    // Use the ordinary ladder, with the real dog and the small enemies awake.
    'climb: for (steps, pad) in solver::read(include_str!("routes/visit-7.txt")) {
        assert!(!pad.dash && !pad.flare && !pad.hook);
        run.hold(pad);
        for _ in 0..steps {
            run.advance();
            if run.board("Yard.riding") > 0.5 {
                started.get_or_insert(run.shared("clock"));
            }
            if run.hare()[0] > 12.5 && run.hare()[1] > 32.0 {
                break 'climb;
            }
        }
    }
    assert!(
        run.hare()[1] > 32.0,
        "missed the ladder at {:?}",
        run.hare()
    );
    let mut jump = 0;
    let mut wheels = 0;
    let mut passed = false;
    for _ in 0..1200 {
        let [x, y] = run.hare();
        let [stone, high] = run.position(run.find("millstone").unwrap());
        let [nose, up] = dog(&run);
        if run.shared("grounded") > 0.5 && jump == 0 {
            if (0.0..4.9).contains(&(stone - x)) && (32.0..34.0).contains(&high) {
                wheels += 1;
                jump = 28;
            } else if x > 75.0 && (0.0..5.5).contains(&(nose - x)) && up < 32.1 {
                passed = true;
                jump = 28;
            }
        }
        run.hold(Pad {
            x: 1,
            jump: jump > 0,
            ..Pad::default()
        });
        jump = (jump - 1).max(0);
        run.advance();
        assert!(
            run.shared("hurts") < 0.5,
            "caught at {x} {y}, dog {nose} {up}, stone {stone} {high}"
        );
        if run.flag("escaped_dog") {
            break;
        }
    }
    assert!(passed && wheels == 6);
    assert!(run.flag("escaped_dog"));
    assert!(!run.flag("dog_loose") && !run.flag("warmed_dog"));
    let time = run.shared("clock") - started.unwrap();
    assert!((20.0..40.0).contains(&time), "took {time}s");
    run.hold(Pad::default());
    run.wait(0.2); // The chain is taut at the end of the last pull.
    assert!((run.board("Yard.post_x") - 135.0).abs() < 0.1);
    assert!((dog(&run)[0] - 142.5).abs() < 0.1);
    run.wait(2.0);
    assert!(dog(&run)[0] < 140.0);
    // Turn straight round and go back past it.
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    run.wait(5.0);
    assert!(run.hare()[0] < 100.0 && run.shared("hurts") < 0.5);
}

#[test]
fn a_stone_hangs_in_sight_before_it_rolls_and_leaves_a_run_up_on_retry() {
    let mut run = mill(20.0);
    let stone = run.find("millstone").unwrap();
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(0.25);
    let [at, high] = run.position(stone);
    assert!(at > run.hare()[0] + 8.0 && high > 36.0);
    run.wait(0.55);
    let [rolling, low] = run.position(stone);
    assert!(rolling < at && low < 33.1 && run.shared("hurts") < 0.5);
    run.wait(0.5);
    run.hold(Pad::default());
    run.wait(0.5);
    assert!((run.shared("hurts") - 1.0).abs() < 0.01);
    assert!((run.hare()[0] - 20.0).abs() < 0.5);
    assert!(run.position(stone)[0] > run.hare()[0] + 9.0);
}

#[test]
fn standing_still_costs_warmth_but_only_a_few_steps() {
    let mut run = mill(68.0);
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    run.wait(0.48);
    run.hold(Pad::default());
    let before = run.hare()[0];
    let warmth = run.shared("warmth");
    run.wait(0.5);
    assert!(run.shared("hurts") < 0.5, "time to hear it first");
    run.wait(2.4);
    assert!(run.shared("warmth") < warmth);
    assert!((2.0..10.0).contains(&(before - run.hare()[0])));
    assert!(run.hare()[1] > 32.0 && !run.flag("escaped_dog"));
    run.wait(8.0);
    assert!(run.shared("hurts") >= 3.0 && run.shared("warmth") >= 1.0);
    assert!(run.hare()[1] > 32.0 && run.shared("falls") < 0.5);
}

#[test]
fn no_second_run_and_no_chase_for_an_old_save_or_a_recorded_walk() {
    for flag in [
        "escaped_dog",
        "found_dash",
        "warmed_dog",
        "dog_loose",
        "asleep",
    ] {
        let mut run = mill(29.0);
        if flag == "asleep" {
            run.set_board("Small.asleep", 1.0);
        } else {
            run.saved_before(&[(flag, Flag(true))]);
        }
        run.wait(3.0);
        assert!(
            run.board("Yard.riding") < 0.5 && run.shared("hurts") < 0.5,
            "{flag}"
        );
    }
}

#[test]
fn the_fight_down_below_still_starts_tied() {
    let mut run = Run::open_area(
        "mill",
        [25.0, 5.43, 0.0, 0.0],
        Found {
            flare: true,
            dash: true,
            ..Found::default()
        },
    )
    .unwrap();
    run.saved_before(&[("escaped_dog", Flag(true)), ("found_dash", Flag(true))]);
    run.wait(2.0);
    assert!(run.shared("fought") > 0.5 && run.board("Yard.riding") < 0.5);
    assert!(run.board("Yard.broken") < 0.5 && !run.flag("dog_loose"));
    assert!((run.board("Yard.part") - 1.0).abs() < 0.01);
    assert!((run.board("Yard.post_x") - 29.5).abs() < 0.01);
}
