#!/usr/bin/env python3
"""Takes the pictures for the workshop, `art/workshop`, out of the game itself.

    python3 tools/workshop.py bosses-3 above     # one, or a whole page; or all of them
    python3 tools/build.py                       # and puts them on their sheet

It presses the button for it, and looks a moment later. It needs `sindri`, built
with `cargo build --release -p sindri-cli` in the engine: say where in SINDRI."""

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

import pages

# What is done first, where only to be there shows nothing of it.
FIRST = {
    "bosses-1": "wait:5", "bosses-4": "wait:2.7", "bosses-5": "wait:7.3", "bosses-6": "wait:1 key:C wait:13.8", "bosses-7": "wait:5.6", "bosses-11": "wait:1 key:C wait:9",
    "moments-1": "wait:8", "moments-2": "wait:14",
}
# And two that are best seen in the end itself.
ENDS = {"moments-5": "ending-some", "moments-6": "ending-all"}


def take(name):
    which, i = name.split("-")
    with tempfile.TemporaryDirectory() as there:
        # By then nothing is written over it any more.
        steps = f"wait:0.3 click:start-{i} " + FIRST.get(name, "wait:6.5")
        scene = f"workshop-{which}"
        if name in ENDS:
            scene, steps = ENDS[name], "wait:6"
        subprocess.run([os.environ.get("SINDRI", "sindri"), "play", "run", ".", "--scene", f"{scene}.scene", "--size", "960x540", "--shots", there, "--steps", f"{steps} shot:it"],
                       cwd=pages.ROOT, check=True, capture_output=True)
        seen = Image.open(Path(there) / "it.png").convert("RGB")
    # Without what is written over it, at the top.
    seen = seen.crop((160, 130, 800, 490) if name in ENDS else (80, 90, 880, 540)).resize((240, 135), Image.LANCZOS).quantize(96, dither=Image.Dither.NONE)
    (pages.ROOT / "art/workshop").mkdir(exist_ok=True)
    seen.save(pages.ROOT / "art/workshop" / f"{name}.png", optimize=True)
    return name


if __name__ == "__main__":
    every = [f"{which}-{i}" for which, (_, starts) in pages.PAGES.items() for i in range(len(starts))]
    asked = [n for n in every if not sys.argv[1:] or n in sys.argv[1:] or n.split("-")[0] in sys.argv[1:]]
    with ThreadPoolExecutor(2) as hands:
        for name in hands.map(take, asked):
            print(name, flush=True)
