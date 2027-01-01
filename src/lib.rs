//! Playing Tinderfoot without a window.
//!
//! What the game does is in `assets/`, its scenes and its Decay; [`Run`] opens
//! the project the way every host does, with the one runtime session every
//! host steps, so a test plays what a build plays.
//!
//! [`sim`] and [`solver`] are not part of the game: they find a way through
//! each level, and the tests then play that way on the real thing.

pub mod sim;
pub mod solver;

use std::ops::{Deref, DerefMut};
use std::path::{Path, PathBuf};

use sindri_core::{EntityId, SaveDocument, SaveValue};
use sindri_platform::{GamepadAxis, InputEvent, Key, MemorySaves, MouseButton, PadId};
use sindri_runtime::ProjectRun;

use sim::{Found, Level, Pad};

/// The areas of the world, in the order they are numbered, from one.
pub const AREAS: [&str; 22] = [
    "frost",
    "crossing",
    "hollow",
    "drip",
    "works",
    "mill",
    "peak",
    "keeper",
    "road",
    "bells",
    "wick",
    "watch",
    "undercroft",
    "lay",
    "still",
    "lakebed",
    "school",
    "gorge",
    "buried",
    "core",
    "harbour",
    "under",
];

/// One fixed step, as every host takes it.
pub const STEP: f32 = 1.0 / 60.0;

/// Where the project is, from wherever the harness is being run.
#[must_use]
pub fn project() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).to_path_buf()
}

/// An area, as `tools/build.py` wrote it for the solver.
///
/// # Panics
/// If there is no such area, or it was never written.
#[must_use]
pub fn area(name: &str) -> Level {
    let path = project().join(format!("tests/routes/{name}.json"));
    let text = std::fs::read_to_string(&path).unwrap_or_else(|_| panic!("{}", path.display()));
    serde_json::from_str(&text).expect("an area")
}

/// The screen a run is played on, in pixels.
const SCREEN: [f32; 2] = [960.0, 540.0];

/// One run of the game: the project, played as a host plays it.
pub struct Run(Box<ProjectRun>);

impl Run {
    /// Opens the project as the shipped game starts, on its title.
    ///
    /// # Errors
    /// If the project will not read, will not parse, or will not load.
    pub fn open() -> Result<Self, String> {
        ProjectRun::open(&project(), SCREEN).map(|run| Self(Box::new(run)))
    }

    /// Opens the project in one of its areas, as the area next to it would:
    /// the hare at `arrive`, x and y and its speed, able to do what it has
    /// `found`.
    ///
    /// # Errors
    /// As [`Self::open`], and an area there is not.
    #[allow(clippy::cast_possible_truncation, clippy::cast_precision_loss)]
    pub fn open_area(area: &str, arrive: [f64; 4], found: Found) -> Result<Self, String> {
        let mut run = Self::open_scene(&format!("{area}.scene"))?;
        let [x, y, vx, vy] = arrive.map(|v| v as f32);
        let number = AREAS.iter().position(|a| *a == area).map_or(0, |i| i + 1);
        for (name, value) in [
            ("area", number as f32),
            ("arrive", 1.0),
            ("arrive_x", x),
            ("arrive_y", y),
            ("arrive_vx", vx),
            ("arrive_vy", vy),
            ("can_flare", f32::from(u8::from(found.flare))),
            ("can_dash", f32::from(u8::from(found.dash))),
            ("can_claws", f32::from(u8::from(found.claws))),
            ("can_spark", f32::from(u8::from(found.spark))),
            ("can_coat", f32::from(u8::from(found.coat))),
            ("can_blue", f32::from(u8::from(found.blue))),
            ("can_throw", f32::from(u8::from(found.throw))),
            ("can_great", f32::from(u8::from(found.great))),
            ("can_hook", f32::from(u8::from(found.hook))),
            ("can_burrow", f32::from(u8::from(found.burrow))),
            ("called", f32::from(u8::from(found.fires))),
        ] {
            run.set_board(&format!("Run.{name}"), value);
        }
        Ok(run)
    }

    /// What the hare can do now.
    #[must_use]
    pub fn found(&self) -> Found {
        let can = |name: &str| self.shared(&format!("can_{name}")) > 0.5;
        Found {
            flare: can("flare"),
            dash: can("dash"),
            claws: can("claws"),
            spark: can("spark"),
            coat: can("coat"),
            blue: can("blue"),
            throw: can("throw"),
            great: can("great"),
            hook: can("hook"),
            burrow: can("burrow"),
            wicks: (1..=AREAS.len()).any(|n| self.flag(&format!("wick_{n}_0"))),
            fires: self.shared("called") > 0.5,
            lit: false,
            woken: self.flag("woken"),
            friends: false,
        }
    }

    /// Opens the project on one of its scenes, named as `Scene.go` names it.
    ///
    /// # Errors
    /// As [`Self::open`], and a scene the project does not list.
    pub fn open_scene(scene: &str) -> Result<Self, String> {
        ProjectRun::open_scene(&project(), scene, SCREEN).map(|run| Self(Box::new(run)))
    }

    /// Has this already saved, as if by an earlier run. Before whatever reads it
    /// has started.
    pub fn saved_before(&mut self, values: &[(&str, SaveValue)]) {
        let mut document: SaveDocument = self.session.saves().to_document();
        for (key, value) in values {
            document.values.insert((*key).to_owned(), value.clone());
        }
        self.session
            .keep_saves_in(Box::new(MemorySaves::holding(document)));
    }

    /// Stands still until whoever has just got up is done with getting up.
    ///
    /// # Panics
    /// If that goes on for ever.
    pub fn through_the_opening(&mut self) {
        self.hold(Pad::default());
        for _ in 0..10 * 60 {
            if self.board("Opening.since") < 0.0 {
                return;
            }
            self.advance();
        }
        panic!("it goes on getting up");
    }

    /// Plays a visit's route, as `cargo run --bin solve` wrote it down, from
    /// wherever the run has just arrived. It is played blind, so those that
    /// look up at the hare are asleep for it.
    ///
    /// # Panics
    /// If there is no such route, or the hare is hurt on the way.
    pub fn play(&mut self, visit: usize) {
        self.set_board("Small.asleep", 1.0);
        let path = project().join(format!("tests/routes/visit-{visit}.txt"));
        for (steps, pad) in solver::read(&std::fs::read_to_string(path).expect("a route")) {
            for _ in 0..steps {
                self.hold(pad);
                self.advance();
                let [x, y] = self.hare();
                assert!(
                    self.shared("hurts") < 0.5,
                    "visit {visit}: hurt at {x:.2}, {y:.2}"
                );
            }
        }
        self.hold(Pad::default());
    }

    /// Whether something has been saved as so.
    #[must_use]
    pub fn flag(&self, name: &str) -> bool {
        self.session.saves().flag(name, false)
    }

    /// A number that has been saved, or nought.
    #[must_use]
    pub fn number(&self, name: &str) -> f64 {
        self.session.saves().number(name, 0.0)
    }

    /// One fixed step.
    ///
    /// # Panics
    /// If the step reported anything: a script that failed is a failed test.
    pub fn advance(&mut self) {
        let report = self.0.step(STEP).expect("a step");
        let notes = report.notes();
        assert!(notes.is_empty(), "{notes:?}");
    }

    /// Steps for some seconds.
    #[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]
    pub fn wait(&mut self, seconds: f32) {
        for _ in 0..(seconds / STEP).round() as usize {
            self.advance();
        }
    }

    /// Holds exactly these keys: what a player's hands do.
    pub fn hold(&mut self, pad: Pad) {
        self.key(Key::ArrowRight, pad.x > 0);
        self.key(Key::ArrowLeft, pad.x < 0);
        self.key(Key::ArrowUp, pad.y > 0);
        self.key(Key::ArrowDown, pad.y < 0);
        self.key(Key::Space, pad.jump);
        self.key(Key::X, pad.dash);
        self.key(Key::C, pad.flare);
        self.key(Key::V, pad.lantern);
        self.key(Key::E, pad.hook);
    }

    /// Pushes the left stick of a pad, right and up being one, as hands would.
    pub fn stick(&mut self, x: f32, up: f32) {
        let pad = PadId(0);
        self.input.apply(InputEvent::GamepadConnected(pad));
        // A pad measures down.
        for (axis, value) in [(GamepadAxis::LeftX, x), (GamepadAxis::LeftY, -up)] {
            self.input
                .apply(InputEvent::GamepadAxisMoved { pad, axis, value });
        }
    }

    /// The scene being played.
    ///
    /// # Panics
    /// If none is.
    #[must_use]
    pub fn scene(&self) -> String {
        self.session.scene().expect("a scene").to_owned()
    }

    /// Lets go of everything until a scene is about to take its first step.
    ///
    /// # Panics
    /// If that is not within three seconds.
    pub fn until_in(&mut self, scene: &str) {
        self.hold(Pad::default());
        for _ in 0..180 {
            if self.scene() == scene && self.shared("arrive") > 0.5 {
                return;
            }
            self.advance();
        }
        panic!("still in {}, not {scene}", self.scene());
    }

    /// An entity of the scene being played. The scene a run opens on keeps the
    /// ids its file spells; one entered later has its own name before them.
    #[must_use]
    pub fn find(&self, id: &str) -> Option<EntityId> {
        self.entity(&format!("{}/{id}", self.scene()))
            .or_else(|| self.entity(id))
    }

    /// Presses the middle of a drawn button and lets go, as a finger would.
    ///
    /// # Panics
    /// If it is not there to be pressed.
    pub fn press(&mut self, button: &str) {
        // Laid out first: a scene just opened has not been yet.
        self.advance();
        let entity = self.find(button).expect(button);
        let [x, y] = self.on_screen(entity).expect(button);
        self.input.apply(InputEvent::PointerMoved { x, y });
        self.advance();
        self.input
            .apply(InputEvent::ButtonPressed(MouseButton::Left));
        self.advance();
        self.advance();
        self.input
            .apply(InputEvent::ButtonReleased(MouseButton::Left));
        self.advance();
    }

    /// Where the hare is.
    ///
    /// # Panics
    /// In a scene with no hare in it.
    #[must_use]
    pub fn hare(&self) -> [f32; 2] {
        let hare = self.find("hare").expect("a hare");
        self.position(hare)
    }

    /// A value the scripts share, by its name in `state Run`.
    #[must_use]
    pub fn shared(&self, name: &str) -> f32 {
        self.board(&format!("Run.{name}"))
    }
}

impl Deref for Run {
    type Target = ProjectRun;

    fn deref(&self) -> &ProjectRun {
        &self.0
    }
}

impl DerefMut for Run {
    fn deref_mut(&mut self) -> &mut ProjectRun {
        &mut self.0
    }
}
