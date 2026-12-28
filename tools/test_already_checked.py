import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from already_checked import checked_by

GREEN = {
    "id": 7,
    "head_repository": {"full_name": "a/game"},
    "path": ".github/workflows/ci.yml",
    "conclusion": "success",
}


def github(run, expired=False, left=True):
    def ask(path):
        if "/artifacts?" in path:
            assert path.endswith("name=checked-abc"), path
            found = [{"expired": expired, "workflow_run": {"id": 7}}] if left else []
            return {"artifacts": found}
        assert path == "repos/a/game/actions/runs/7", path
        return run

    return ask


class AlreadyChecked(unittest.TestCase):
    def test_a_green_run_of_the_same_files_counts(self):
        self.assertEqual(checked_by("a/game", "abc", github(GREEN)), 7)

    def test_nothing_was_left(self):
        self.assertIsNone(checked_by("a/game", "abc", github(GREEN, left=False)))

    def test_what_has_expired_does_not_count(self):
        self.assertIsNone(checked_by("a/game", "abc", github(GREEN, expired=True)))

    def test_nor_does_a_run_from_elsewhere_or_of_something_else_or_not_green(self):
        for wrong in (
            {"head_repository": {"full_name": "b/game"}},
            {"head_repository": None},
            {"path": ".github/workflows/other.yml"},
            {"conclusion": "failure"},
            {"conclusion": None},
        ):
            with self.subTest(wrong):
                self.assertIsNone(checked_by("a/game", "abc", github({**GREEN, **wrong})))


if __name__ == "__main__":
    unittest.main()
