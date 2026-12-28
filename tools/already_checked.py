#!/usr/bin/env python3
"""Whether CI has already checked these very files, so that a merge need not.

A pull request is checked as what main would be with it merged. When main has
not moved in between, that is what main becomes: the same tree, which is git's
name for every byte of every file, the checks' own among them. A run where
everything passed leaves an artifact named after the tree it checked, and this
looks for one.

    python3 tools/already_checked.py OWNER/REPO TREE

Prints the number of the run that checked it, or nothing. When it cannot find
out, that is nothing as well, and everything is checked again."""

import json
import subprocess
import sys

LEFT = "checked-"
WORKFLOW = ".github/workflows/ci.yml"


def github(path):
    said = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True)
    return json.loads(said.stdout)


def checked_by(repo, tree, ask=github):
    """The run that found nothing wrong with this tree, if there is one.

    Anybody's pull request can leave an artifact by any name, so what counts is
    the run it is from: this workflow, in this repository, and all of it green.
    """
    for left in ask(f"repos/{repo}/actions/artifacts?name={LEFT}{tree}")["artifacts"]:
        if left["expired"]:
            continue
        run = ask(f"repos/{repo}/actions/runs/{left['workflow_run']['id']}")
        ours = (run.get("head_repository") or {}).get("full_name") == repo
        if ours and run["path"] == WORKFLOW and run["conclusion"] == "success":
            return run["id"]
    return None


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        run = checked_by(*sys.argv[1:])
    except (subprocess.CalledProcessError, OSError, KeyError, TypeError, ValueError) as problem:
        print(f"cannot tell: {problem}", file=sys.stderr)
        run = None
    print(run or "")


if __name__ == "__main__":
    main()
