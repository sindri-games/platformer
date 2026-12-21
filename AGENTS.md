# Dusk Road (the platformer)

Sindri's first genre showcase: Wick lights lanterns along Dusk Road, with a
title, level select, settings, pause and saved progress around it. It is the
proof of the plain 2D platformer path. Read README.md for what each part of the
game exercises and how to run it.

- All gameplay lives in Decay, scenes and prefabs in `assets/`. The Rust crate
  is only the headless harness, and holds no game rules.
- The art is generated: `art/dusk/build.py` draws the tiles, backdrop, props
  and scenes and bakes Wick with the engine's isometric baker. Change the
  scripts and re-run them rather than editing their output.
- Build against the engine commit in `.sindri-engine`. Move it only with
  `python3 tools/pin_engine.py <commit>`, which updates Cargo.toml too.
- Before pushing, run `cargo test`, the art build (it must leave no changes),
  and with the engine's tools at the pinned commit, `decay-lsp --check .` and
  `sindri project check .`.
- For engine behaviour, Decay and the scene format, read the engine's
  `AGENTS.md`, `docs/scripting.md` and `decay/LANGUAGE.md` at the pinned commit.
- A gap the game hits is closed in vardirhq/sindri-engine as a general
  capability, never shaped around this game. Then move the pin.
