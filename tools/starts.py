#!/usr/bin/env python3
"""Whether a download starts: unzipped somewhere new, left running for a while,
and read for what it had to say.

    python3 tools/starts.py Tinderfoot-linux.zip

On Linux it needs Xvfb, and something for Vulkan to draw with."""

import os
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

WAIT = 25  # seconds, which is long enough for a machine with no graphics card


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    windows = os.name == "nt"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as here:
        here = Path(here)
        with zipfile.ZipFile(sys.argv[1]) as packed:
            packed.extractall(here)
            for one in packed.infolist():
                # Python leaves this out, and an unzipper does not.
                if mode := one.external_attr >> 16:
                    (here / one.filename).chmod(mode)
        game = here / "Tinderfoot"
        program = game / ("Tinderfoot.exe" if windows else "Tinderfoot")
        saves = here / "saves"
        saves.mkdir()
        env = {**os.environ, "XDG_DATA_HOME": str(saves), "APPDATA": str(saves)}
        screen = None
        if not windows:
            env["DISPLAY"] = ":91"
            env.pop("WAYLAND_DISPLAY", None)
            screen = subprocess.Popen(["Xvfb", ":91", "-screen", "0", "1280x720x24"])
            time.sleep(2)
        running = subprocess.Popen([str(program)], env=env, cwd=here)
        time.sleep(WAIT)
        ended = running.poll()
        running.kill()
        running.wait()
        if screen:
            screen.terminate()
            screen.wait()
        logs = "".join(p.read_text(errors="replace") for p in saves.rglob("log.txt"))
        saved = [p.name for p in saves.rglob("*.json")]
    print(logs or "It said nothing.")
    if ended is not None:
        sys.exit(f"It ended by itself, with {ended}.")
    if " ERROR " in logs:
        sys.exit("It is running, but not well.")
    # The title writes this down once it is up.
    if not saved:
        sys.exit("It is running, but never got as far as its title.")
    print("It started, and stayed.")


if __name__ == "__main__":
    main()
