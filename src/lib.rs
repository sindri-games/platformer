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

use sindri_platform::Key;
use sindri_runtime::ProjectRun;

use sim::Pad;

/// How many levels there are.
pub const LEVELS: usize = 6;

/// One fixed step, as every host takes it.
pub const STEP: f32 = 1.0 / 60.0;

/// Where the project is, from wherever the harness is being run.
#[must_use]
pub fn project() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).to_path_buf()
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

    /// Opens the project on one of its levels.
    ///
    /// # Errors
    /// As [`Self::open`], and a level there is not.
    pub fn open_level(number: usize) -> Result<Self, String> {
        Self::open_scene(&format!("level-{number}.scene"))
    }

    /// Opens the project on one of its scenes, named as `Scene.go` names it.
    ///
    /// # Errors
    /// As [`Self::open`], and a scene the project does not list.
    pub fn open_scene(scene: &str) -> Result<Self, String> {
        ProjectRun::open_scene(&project(), scene, SCREEN).map(|run| Self(Box::new(run)))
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
    }

    /// Where the hare is.
    ///
    /// # Panics
    /// In a scene with no hare in it.
    #[must_use]
    pub fn hare(&self) -> [f32; 2] {
        let hare = self.entity("hare").expect("a hare");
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
