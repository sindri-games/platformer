#!/usr/bin/env python3
"""Keep this game on one Sindri engine commit.

The commit is written in two places that must agree: .sindri-engine, which CI
uses to check out the engine's tools and browser player, and every engine
dependency's `rev` in Cargo.toml, which the Rust tests build against.

    python3 tools/pin_engine.py            # print the pinned commit
    python3 tools/pin_engine.py --check    # fail if the two places disagree
    python3 tools/pin_engine.py <commit>   # move both to a full 40-character commit
    python3 tools/pin_engine.py --branch main  # build against a branch (CI's nightly check; not committed)
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIN = ROOT / ".sindri-engine"
MANIFEST = ROOT / "Cargo.toml"
ENGINE = 'git = "https://github.com/vardirhq/sindri-engine"'
SOURCE = re.compile(re.escape(ENGINE) + r', (?:rev|branch) = "([^"]+)"')


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("commit", nargs="?", help="a full engine commit to pin")
    parser.add_argument("--check", action="store_true", help="fail if the pins disagree")
    parser.add_argument("--branch", help="point Cargo.toml at a branch instead")
    args = parser.parse_args()
    pin = PIN.read_text().strip()
    manifest = MANIFEST.read_text()
    revs = set(SOURCE.findall(manifest))
    if not revs:
        sys.exit("Cargo.toml has no sindri-engine git dependency")
    if args.branch:
        MANIFEST.write_text(SOURCE.sub(f'{ENGINE}, branch = "{args.branch}"', manifest))
        return
    if args.commit:
        if not re.fullmatch("[0-9a-f]{40}", args.commit):
            sys.exit("give the full 40-character commit")
        PIN.write_text(args.commit + "\n")
        MANIFEST.write_text(SOURCE.sub(f'{ENGINE}, rev = "{args.commit}"', manifest))
        print(f"pinned {args.commit}; run cargo test to update Cargo.lock")
        return
    if args.check and revs != {pin}:
        sys.exit(f".sindri-engine has {pin} but Cargo.toml has {', '.join(sorted(revs))}; "
                 "run python3 tools/pin_engine.py <commit>")
    print(pin)


if __name__ == "__main__":
    main()
