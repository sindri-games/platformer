//! The miller's dog, met by somebody who watches it: every attack is told
//! before it comes, and can be got out of the way of by moving and jumping.

use sindri_core::SaveValue;
use tinderfoot::Run;
use tinderfoot::sim::{Found, Pad};

/// The yard's floor, from the ice at the way in to the edge of the pond.
const YARD: [f32; 2] = [17.0, 42.0];

fn found() -> Found {
    Found {
        flare: true,
        dash: true,
        ..Found::default()
    }
}

fn at_the_yard(x: f64) -> Run {
    Run::open_area("mill", [x, 5.43, 0.0, 0.0], found()).unwrap()
}

/// With so many hearts: six have been found by the time anybody gets there.
fn come_to_the_yard(x: f64, hearts: f64) -> Run {
    let mut run = at_the_yard(x);
    run.saved_before(&[("hearts", SaveValue::Number(hearts))]);
    run.wait(0.3);
    run
}

fn dog(run: &Run) -> [f32; 2] {
    let dog = run.find("dog").expect("a dog");
    let [x, y] = run.position(dog);
    // Knocked back by a flare is not coming or going.
    [x - run.board("Blow.gave"), y]
}

fn towards(from: f32, to: f32) -> i8 {
    if to > from { 1 } else { -1 }
}

/// How somebody plays: steps between flares, how near the dog may come before
/// they jump it, and how near they like to stand.
#[derive(Clone, Copy)]
struct Hands {
    pause: u32,
    jump_at: f32,
    stand_off: f32,
}

const CAREFUL: Hands = Hands {
    pause: 30,
    jump_at: 4.6,
    stand_off: 6.5,
};

/// What is known of the yard besides where things are: how the dog stands,
/// how the chain is swung.
fn yard(run: &Run, name: &str) -> f32 {
    run.board(&format!("Yard.{name}"))
}

/// Plays as a careful person would, on nothing but what can be seen: keeps a
/// little way off, jumps what comes along the ground, walks out from under
/// what comes from above, and flares when the dog has missed.
fn play_the_yard(run: &mut Run, seconds: u32, hands: Hands) -> bool {
    play_part_of_it(run, seconds, hands, 9.0)
}

/// The same, but no further than past this part of the fight.
fn play_part_of_it(run: &mut Run, seconds: u32, hands: Hands, part: f32) -> bool {
    play_and_watch(run, seconds, hands, part, &mut |_| {})
}

/// The same, and every step of it is looked at.
fn play_and_watch(
    run: &mut Run,
    seconds: u32,
    hands: Hands,
    part: f32,
    watch: &mut dyn FnMut(&Run),
) -> bool {
    let mut was = dog(run);
    let mut jump_for = 0;
    let mut flared = 0;
    for step in 0..seconds * 60 {
        if run.flag("warmed_dog") || yard(run, "part") > part {
            return true;
        }
        watch(run);
        // While everything stands still, so does whoever plays.
        if run.board("Blow.hold") > 0.0 {
            run.advance();
            was = dog(run);
            continue;
        }
        if yard(run, "out") > 0.5 {
            stand_up_to_what_is_out(run, hands, &mut jump_for, step, &mut flared);
            was = dog(run);
            continue;
        }
        let [x, y] = run.hare();
        let [dog_x, dog_y] = dog(run);
        let speed = (dog_x - was[0]) * 60.0;
        was = [dog_x, dog_y];
        let off = dog_x - x;
        let stands = run.shared("grounded") > 0.5;
        let high = dog_y > 5.1;
        let to_it = towards(x, dog_x);
        let mut pad = Pad::default();
        let mut jump = 0;
        let keep = |near: f32, pad: &mut Pad| {
            if off.abs() > near + 0.4 {
                pad.x = to_it;
            } else if off.abs() < near - 0.4 {
                pad.x = -to_it;
            }
        };
        match yard(run, "stance").to_string().as_str() {
            // Along the ground, and out of the white.
            "1" | "9" => {
                if speed * off < -3.0 && off.abs() < 6.5 {
                    if off.abs() < hands.jump_at {
                        jump = 22;
                    }
                    pad.x = to_it;
                } else {
                    keep(hands.stand_off, &mut pad);
                }
            }
            // From above: under it, and past.
            "2" if high => pad.x = -towards(0.0, speed),
            "7" => pad.x = to_it,
            "10" => pad.x = if x > 29.5 { -1 } else { 1 },
            // Over it: not where it comes down, nor up in its way.
            "3" => {
                let lands = if dog_x > 29.5 { 22.9 } else { 36.1 };
                pad.x = if yard(run, "swing_for") < 1.2 && yard(run, "swing") > 0.5 {
                    towards(lands, x)
                } else {
                    0
                };
            }
            // The chain, along the ground or round about.
            "4" => {
                if off.abs() < 5.2 && yard(run, "swing") > 0.5 {
                    jump = 20;
                }
                pad.x = -to_it;
            }
            "8" => keep(2.2, &mut pad),
            _ => keep(hands.stand_off, &mut pad),
        }
        if (yard(run, "swing") - 1.0).abs() < 0.1 && yard(run, "swing_for") > 0.86 {
            jump = 20;
        }
        if frost_is_near(run, x) {
            jump = 18;
        }
        // Not into the ice at either end.
        if x < YARD[0] + 0.6 && pad.x < 0 || x > YARD[1] - 0.6 && pad.x > 0 {
            pad.x = 0;
        }
        if jump_for == 0 && stands {
            jump_for = jump;
        }
        if jump_for > 0 {
            jump_for -= 1;
            pad.jump = true;
        }
        if off.abs() < 3.3 && (y - dog_y).abs() < 4.0 && step >= flared + hands.pause {
            flared = step;
            pad.flare = true;
            if y > dog_y + 1.8 {
                pad.y = -1;
            } else if !high {
                pad.x = to_it;
            }
        }
        run.hold(pad);
        run.advance();
        if run.shared("leaving") > 0.5 {
            return false;
        }
    }
    false
}

/// Whether what runs along the ground is about to get there.
fn frost_is_near(run: &Run, x: f32) -> bool {
    ["frost-run", "frost-run-1"].iter().any(|name| {
        let [frost_x, frost_y] = run.position(run.find(name).expect(name));
        frost_y > 0.0 && (frost_x - x).abs() < 2.4
    })
}

/// What comes out of it in between: out of the black, out from under it when it stands up, over it
/// when it runs, and a flare into it when it is down or in reach.
fn stand_up_to_what_is_out(
    run: &mut Run,
    hands: Hands,
    jump_for: &mut u32,
    step: u32,
    flared: &mut u32,
) {
    let [x, y] = run.hare();
    let (it_x, it_y) = (run.board("Husk.x"), run.board("Husk.y"));
    let off = it_x - x;
    let to_it = towards(x, it_x);
    let mut pad = Pad::default();
    let mut jump = 0;
    match run.board("Husk.does").to_string().as_str() {
        "1" if run.board("Husk.marked") > 0.5 => {
            let mark = run.board("Husk.mark") - x;
            if mark.abs() < 1.6 {
                pad.x = -towards(0.0, mark);
                if !(YARD[0] + 1.5..=YARD[1] - 1.5).contains(&x) {
                    pad.x = -pad.x;
                }
            }
        }
        // Up it goes: and out from under it, and back to it once it is down.
        "2" if it_y > 7.0 && off.abs() < 4.2 => {
            pad.x = if x > 38.0 {
                -1
            } else if x < 21.0 {
                1
            } else {
                -to_it
            }
        }
        "2" if it_y < 7.0 && off.abs() > 3.0 => pad.x = to_it,
        "3" if it_y < 7.2 && off.abs() < 5.2 => {
            jump = 22;
            pad.x = to_it;
        }
        "0" if off.abs() > 4.0 => pad.x = to_it,
        _ => {}
    }
    if *jump_for == 0 && run.shared("grounded") > 0.5 {
        *jump_for = jump;
    }
    if *jump_for > 0 {
        *jump_for -= 1;
        pad.jump = true;
    }
    if off.abs() < 4.4 && (it_y - y).abs() < 5.0 && step >= *flared + hands.pause {
        *flared = step;
        pad.flare = true;
        pad.x = to_it;
    }
    run.hold(pad);
    run.advance();
}

#[test]
fn it_can_be_warmed_through_and_then_the_yard_is_open() {
    let mut run = come_to_the_yard(19.0, 6.0);
    assert!(play_the_yard(&mut run, 150, CAREFUL), "still guarding");
    run.hold(Pad::default());
    // There is somebody to see off first, and it is he who unties it.
    run.wait(9.0);
    assert!(yard(&run, "dropped") < 0.5);
    run.wait(9.5);
    // It has gone up to whoever warmed it, and what it was tied with has not.
    assert!((dog(&run)[0] - run.hare()[0]).abs() < 4.5);
    assert!(yard(&run, "broken") > 0.5 && yard(&run, "dropped") > 0.5 && yard(&run, "storm") < 0.1);
    // The ice has gone back into the ground, and the dog comes along.
    let wall = run.find("rime-1").expect("ice");
    assert!(run.position(wall)[1] < 1.0);
    let hurts = run.shared("hurts");
    run.hold(Pad {
        x: 1,
        ..Pad::default()
    });
    for _ in 0..300 {
        run.advance();
        if run.hare()[0] > YARD[1] {
            break;
        }
    }
    assert!(run.hare()[0] > YARD[1], "{:?}", run.hare());
    run.hold(Pad::default());
    run.wait(1.0);
    assert!((dog(&run)[0] - YARD[1]).abs() < 5.0, "{:?}", dog(&run));
    assert!((run.shared("hurts") - hurts).abs() < 0.1);
}

/// Somebody was in there, and only the dog knows who. It is over when he has gone, and
/// whatever the hare does meanwhile, nobody hurts it and nothing waits for it.
#[test]
fn he_comes_out_once_he_is_warm_and_the_dog_knows_him() {
    let mut run = come_to_the_yard(19.0, 6.0);
    assert!(play_the_yard(&mut run, 150, CAREFUL), "still guarding");
    let hurts = run.shared("hurts");
    let there = |run: &Run, name: &str| {
        let who = run.find(name).expect("somebody");
        run.position(who)[1] > 0.0
    };
    let (mut black, mut man) = (0, 0);
    for step in 0..18 * 60 {
        // It makes no difference to him that it is still at it.
        run.hold(Pad {
            flare: step % 60 == 0,
            ..Pad::default()
        });
        run.advance();
        let (dark, known) = (there(&run, "miller-dark"), there(&run, "miller"));
        black += u32::from(dark);
        man += u32::from(known);
        assert!(!known || black > 120, "he is nobody to begin with");
        if known {
            let off = run.position(run.find("miller").unwrap())[0] - dog(&run)[0];
            assert!(
                off.abs() > 1.5 && off.abs() < 3.5,
                "the dog is with him: {off}"
            );
        }
        assert!(
            run.board("Parting.x") > YARD[0] - 1.0 && run.board("Parting.x") < YARD[1] + 1.0
                || black == 0
        );
    }
    assert!(black > 120 && man > 180, "{black} and {man}");
    assert!(!there(&run, "miller-dark") && !there(&run, "miller") && !there(&run, "miller-pool"));
    assert!(yard(&run, "dropped") > 0.5 && run.board("Parting.at") <= 0.0);
    assert!((run.shared("hurts") - hurts).abs() < 0.1);
}

/// How loud each part of the song is: what is struck, the bass, the strings, and the humming.
fn parts(run: &Run) -> [f32; 4] {
    ["drums", "bass", "strings", "voice"].map(|part| run.board(&format!("Parts.{part}")))
}

#[test]
fn its_song_follows_what_it_does_and_the_humming_is_the_dog() {
    let mut run = come_to_the_yard(19.0, 6.0);
    let plays = |run: &Run| (run.board("Shell.song") - 14.0).abs() < 0.1;
    assert!(!plays(&run), "it lies there, and there is only the wind");
    let (mut tied, mut dazed, mut rid_of_it, mut loose) = (0, 0, 0, 0);
    let (mut heart, mut comes, mut back) = (0, 0, 0);
    let mut watch = |run: &Run| {
        if !plays(run) || run.board("Opening.since") > -0.5 {
            return;
        }
        let [drums, bass, strings, voice] = parts(run);
        if yard(run, "out") > 0.5 {
            // With nothing in it, it is itself, and that is heard under the rest.
            rid_of_it += u32::from(bass < 0.1 && strings > 1.0 && voice > 0.5);
        } else if yard(run, "part") < 1.5 {
            // On its chain: what is struck, and the bass, and no more.
            assert!(bass > 0.9 && strings < 0.1 && voice < 0.1);
            tied += u32::from(drums > 0.9);
            dazed += u32::from(drums < 0.1);
        } else if yard(run, "part") < 2.5 {
            // It has it again: there is every part of it but that one.
            assert!(voice < 0.1);
            loose += u32::from(drums > 0.9 && bass > 0.9 && strings > 0.9);
        } else {
            // There is hardly anything, but for when it comes; and at last there is the dog.
            heart += u32::from(drums < 0.1 && voice < 0.1);
            comes += u32::from(drums > 0.9 && voice < 0.1);
            back += u32::from(voice > 1.0);
        }
    };
    assert!(play_and_watch(&mut run, 150, CAREFUL, 9.0, &mut watch));
    assert!(tied > 300 && dazed > 30, "tied: {tied}, {dazed}");
    assert!(rid_of_it > 120 && loose > 300, "{rid_of_it}, {loose}");
    assert!(
        heart > 120 && comes > 20 && back > 120,
        "{heart}, {comes}, {back}"
    );
    // Nothing at all, until the dog knows him; and then nothing but that.
    run.wait(1.5);
    assert!(!plays(&run), "it is over, and something still plays");
    while run.board("Parting.at") < 7.0 {
        assert!(!plays(&run) || run.board("Parting.at") > 6.5);
        run.advance();
        assert!(run.shared("clock") < 250.0, "nobody came out");
    }
    let [drums, bass, strings, voice] = parts(&run);
    assert!(voice > 1.0 && drums + bass + strings < 0.05);
    run.wait(14.0);
    assert!(!plays(&run), "he has gone");
}

#[test]
fn crowding_it_is_quicker_and_hurts_more() {
    // As far as the storm; and in there, standing close is no way to win.
    let until_the_storm = |hands: Hands, hearts: f64| {
        let mut run = come_to_the_yard(19.0, hearts);
        let clock = run.shared("clock");
        assert!(play_part_of_it(&mut run, 120, hands, 2.5), "no storm");
        (run.shared("clock") - clock, run.shared("hurts"), run)
    };
    let close = Hands {
        stand_off: 2.4,
        ..CAREFUL
    };
    // One time can go either way: so a few, by hands that are not as quick.
    let times = |hands: Hands| {
        std::thread::scope(|all| {
            let each = [28, 34, 40, 46].map(|pause| {
                all.spawn(move || {
                    // Warm enough to last: it is counted how often, and not whether.
                    let (clock, hurts, _) = until_the_storm(Hands { pause, ..hands }, 12.0);
                    (clock, hurts)
                })
            });
            each.into_iter()
                .map(|one| one.join().unwrap())
                .fold((0.0, 0.0), |sum, one| (sum.0 + one.0, sum.1 + one.1))
        })
    };
    let (slow, safe) = times(CAREFUL);
    let (quick, hurt) = times(close);
    assert!(quick < slow, "{quick} and {slow}");
    // For as long as it takes, that is.
    assert!(
        hurt / quick > safe / slow,
        "{hurt} in {quick} and {safe} in {slow}"
    );
    // And with no more warmth than anybody has, hardly once. The chain is broken already.
    let lost = std::thread::scope(|all| {
        let each = [26, 30, 34, 40, 46].map(|pause| {
            all.spawn(move || {
                let mut run = at_the_yard(19.0);
                run.saved_before(&[("dog_loose", SaveValue::Flag(true))]);
                run.wait(0.3);
                !play_the_yard(&mut run, 90, Hands { pause, ..close }) || run.shared("falls") > 0.5
            })
        });
        each.into_iter()
            .map(|one| u32::from(one.join().unwrap()))
            .sum::<u32>()
    });
    assert!(lost >= 4, "{lost} of 5");
}

#[test]
fn tied_it_comes_no_further_than_the_chain_lets_it() {
    // Where the cart stands, and the snow has not been trodden.
    let mut run = at_the_yard(24.5);
    // Warm enough to stand about in reach of it.
    run.saved_before(&[("hearts", SaveValue::Number(9.0))]);
    run.wait(0.3);
    run.hold(Pad {
        x: -1,
        ..Pad::default()
    });
    run.wait(0.8);
    run.hold(Pad::default());
    let mut nearest = f32::MAX;
    for _ in 0..12 * 60 {
        run.advance();
        nearest = nearest.min(dog(&run)[0]);
    }
    assert!((yard(&run, "part") - 1.0).abs() < 0.1);
    let post = yard(&run, "post_x");
    // It did run at the hare, and was stopped short.
    assert!((post - nearest - 7.6).abs() < 0.2, "{nearest} from {post}");
    assert!(run.hare()[0] < nearest - 1.5, "{:?}", run.hare());
}

#[test]
fn it_has_the_better_of_whoever_does_nothing_and_is_as_it_was() {
    let mut run = at_the_yard(23.0);
    // As if last rested at the brazier by the way in.
    run.saved_before(&[
        ("rest_area", SaveValue::Number(6.0)),
        ("rest_x", SaveValue::Number(8.5)),
        ("rest_y", SaveValue::Number(5.44)),
    ]);
    for _ in 0..60 * 60 {
        run.advance();
        if run.shared("falls") > 0.5 {
            break;
        }
    }
    assert!(run.shared("falls") > 0.5, "never out of warmth");
    run.wait(1.5);
    assert!((run.hare()[0] - 8.5).abs() < 0.2, "{:?}", run.hare());
    assert!((dog(&run)[0] - 34.0).abs() < 0.1, "{:?}", dog(&run));
    assert!(!run.flag("warmed_dog"));
}

#[test]
fn once_warm_it_is_at_home_and_not_in_the_yard() {
    let warmed = [("warmed_dog", SaveValue::Flag(true))];
    let mut run = at_the_yard(26.0);
    run.saved_before(&warmed);
    run.wait(3.0);
    assert!(dog(&run)[1] < 0.0 && run.shared("hurts") < 0.5);
    for (saved, there) in [(true, true), (false, false)] {
        let mut run = Run::open_area("wick", [196.0, 34.43, 0.0, 0.0], found()).unwrap();
        if saved {
            run.saved_before(&warmed);
        }
        run.wait(0.2);
        assert_eq!(dog(&run)[1] > 0.0, there);
    }
}

#[test]
fn a_chain_that_has_been_broken_is_broken_after_a_fall_as_well() {
    let mut run = at_the_yard(30.0);
    run.saved_before(&[
        ("dog_loose", SaveValue::Flag(true)),
        ("rest_area", SaveValue::Number(6.0)),
        ("rest_x", SaveValue::Number(6.0)),
        ("rest_y", SaveValue::Number(5.44)),
    ]);
    // Nobody to fight it: it has them, and the yard is as it was left.
    for _ in 0..90 * 60 {
        run.advance();
        if run.shared("falls") > 0.5 {
            break;
        }
    }
    assert!(run.shared("falls") > 0.5, "never out of warmth");
    run.wait(3.0);
    assert!(yard(&run, "broken") > 0.5);
    assert!((yard(&run, "part") - 2.0).abs() < 0.1);
    assert!((yard(&run, "warm") - 9.0).abs() < 0.1);
}

/// It is let out, and that is seen: the hare can go on moving about in it, and
/// nothing can be done to it meanwhile; and the ice stands until it is over.
#[test]
fn it_breaks_open_before_it_is_warm() {
    let mut run = at_the_yard(19.0);
    run.wait(0.3);
    assert!(
        play_part_of_it(&mut run, 150, CAREFUL, 2.0),
        "still guarding"
    );
    run.set_board("Yard.warm", 25.5);
    for _ in 0..60 * 60 {
        assert!(play_part_of_it(&mut run, 1, CAREFUL, 9.0) || !run.flag("warmed_dog"));
        if run.board("Breaks.since") < run.board("Breaks.lasts") {
            break;
        }
    }
    assert!(run.board("Blow.hold") > 1.0, "nothing has happened");
    let wall = run.find("rime-1").expect("ice");
    assert!(run.position(wall)[1] > 5.0);
    let (hurts, from) = (run.shared("hurts"), run.hare()[0]);
    let way = towards(from, 29.5);
    run.hold(Pad {
        x: way,
        ..Pad::default()
    });
    run.wait(0.6);
    assert!((run.hare()[0] - from).abs() > 0.5, "held still");
    run.hold(Pad::default());
    while run.board("Blow.hold") > 0.05 {
        assert!(run.position(wall)[1] > 5.0 && !run.flag("warmed_dog"));
        run.advance();
    }
    run.wait(2.5);
    assert!(run.position(wall)[1] < 1.0 && run.flag("warmed_dog"));
    assert!((run.shared("hurts") - hurts).abs() < 0.1);
}

/// Warmed a third of the way, the dog is not what one is up against.
fn until_it_is_out(run: &mut Run) {
    while yard(run, "out") < 0.5 {
        assert!(!play_part_of_it(run, 1, CAREFUL, 1.0), "never came out");
        assert!(run.shared("clock") < 90.0, "never came out");
    }
}

#[test]
fn the_dog_breaks_its_chain_to_get_it_off_the_hare() {
    let mut run = come_to_the_yard(19.0, 6.0);
    until_it_is_out(&mut run);
    assert!((yard(&run, "part") - 1.0).abs() < 0.1 && yard(&run, "broken") < 0.5);
    assert!(yard(&run, "mine") < 0.1);
    while run.board("Opening.since") < 0.0 {
        assert!(!play_part_of_it(&mut run, 1, CAREFUL, 1.0));
        assert!(run.shared("clock") < 150.0, "it never had enough");
    }
    // Nothing takes the warmth out of it any more, and it has got some back.
    assert!(yard(&run, "mine") > 0.35, "{}", yard(&run, "mine"));
    // The hare is taken to where the chain does not go; nothing is done to it meanwhile.
    let hurts = run.shared("hurts");
    run.hold(Pad {
        x: 1,
        jump: true,
        ..Pad::default()
    });
    run.wait(2.2);
    let post = yard(&run, "post_x");
    assert!((run.hare()[0] - post).abs() > 9.0, "{:?}", run.hare());
    assert!(yard(&run, "broken") < 0.5 && yard(&run, "out") > 0.5);
    let mut held_back = false;
    while yard(&run, "broken") < 0.5 {
        held_back |= (dog(&run)[0] - post).abs() > 7.5;
        run.advance();
        assert!(run.board("Opening.since") < 20.0, "it is left to it");
    }
    assert!(held_back && run.flag("dog_loose"));
    run.advance();
    assert!(yard(&run, "mine") > 0.9);
    while run.board("Opening.since") > -0.5 {
        run.advance();
        assert!(run.shared("hurts") <= hurts);
    }
    // It is down the dog again, and that is nobody's friend.
    assert!(yard(&run, "out") < 0.5 && run.board("Husk.y") < 0.0);
    assert!(dog(&run)[1] > 4.0 && (yard(&run, "part") - 2.0).abs() < 0.1);
    assert!(yard(&run, "mine") < 0.1);
    assert!(run.shared("rapt") < 0.5);
}

#[test]
fn what_is_out_has_the_better_of_whoever_stands_still() {
    let mut run = come_to_the_yard(19.0, 6.0);
    until_it_is_out(&mut run);
    run.hold(Pad::default());
    // Coming out, it has no time for anybody.
    let hurts = run.shared("hurts");
    run.wait(3.0);
    assert!(run.shared("hurts") <= hurts);
    run.wait(12.0);
    assert!(
        run.shared("hurts") > hurts + 2.5,
        "{}",
        run.shared("hurts") - hurts
    );
    assert!(yard(&run, "part") < 1.5);
}
