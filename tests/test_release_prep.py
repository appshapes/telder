"""The release script, run to its end where it can reach nothing: a small repository whose only origin is a bare one in
the same temporary directory, and a `make` that stands in for the gates and the push chain. It proves that a release
needs no `brigade` on PATH, and that the board's step is printed last and never run (work item 645, ADR 0002)."""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(HERE), "scripts", "release-prep.sh")
TOOLS = ("sh", "git", "awk", "sed", "grep", "date", "mv", "rm", "head", "cat", "env")

MAKE = """#!/bin/sh
case $1 in
  docs-check) exit 0 ;;
  push)       git add . && git commit -q -m "${2#message=}" && git push -q ;;
  *)          echo "unexpected: make $*" >&2; exit 2 ;;
esac
"""
CHANGELOG = "# Changelog\n\n## [Unreleased]\n\n### Fixed\n\n- A thing.\n\n## [0.7.0] — 2026-10-22\n\n- Another.\n"
BOARD = ("brigade release add Telder 0.7.1", "brigade work-item list --list done --tag telder",
         "brigade work-item release <n> Telder 0.7.1", "brigade release publish Telder 0.7.1", "brigade work-item close <n> done",
         "brigade roadmap --project Telder", "brigade work-item close <roadmap item> done")


def write(path, body, mode=0o644):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
    os.chmod(path, mode)


class ReleasePrep(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="telder-release-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.bin, self.tree, self.origin = (os.path.join(self.dir, d) for d in ("bin", "tree", "origin.git"))
        os.mkdir(self.bin)
        for tool in TOOLS:
            os.symlink(shutil.which(tool), os.path.join(self.bin, tool))
        write(os.path.join(self.bin, "make"), MAKE, 0o755)
        # PATH is this directory alone, so what is not linked here is not there for the script.
        self.env = {"PATH": self.bin, "HOME": self.dir, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
                    "GIT_ALLOW_PROTOCOL": "file", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
        write(os.path.join(self.tree, "plugin", ".claude-plugin", "plugin.json"), '{\n  "name": "telder",\n  "version": "0.7.0"\n}\n')
        write(os.path.join(self.tree, "CHANGELOG.md"), CHANGELOG)
        self.git("init", "-q", "-b", "master")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "start")
        self.git("init", "-q", "--bare", "-b", "master", self.origin)
        self.git("remote", "add", "origin", self.origin)
        self.git("push", "-q", "-u", "origin", "master")

    def git(self, *args):
        done = subprocess.run(["git", *args], cwd=self.tree, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.assertEqual(done.returncode, 0, done.stdout)
        return done.stdout.strip()

    def release(self, **env):
        return subprocess.run(["sh", SCRIPT, "0.7.1"], cwd=self.tree, env={**self.env, "work_item": "642", **env},
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def holds_the_board_step(self, out):
        """Every command of the step, in order, and nothing after it."""
        at = [out.find(command) for command in BOARD]
        self.assertNotIn(-1, at, out)
        self.assertEqual(at, sorted(at), out)
        self.assertIn("no part of its goal is without a work item", out.strip().splitlines()[-1])
        self.assertIn("work item 642 is in Done", out)

    def test_a_release_needs_no_brigade_and_ends_with_the_boards_step(self):
        self.assertIsNone(shutil.which("brigade", path=self.bin))
        done = self.release()
        self.assertEqual(done.returncode, 0, done.stdout)
        self.holds_the_board_step(done.stdout)
        self.assertEqual(self.git("ls-remote", "--tags", self.origin, "v0.7.1").split()[-1], "refs/tags/v0.7.1")
        self.assertEqual(self.git("log", "-1", "--format=%s", "origin/master"), "642: Release 0.7.1")

    def test_the_boards_step_is_printed_and_not_run(self):
        called = os.path.join(self.dir, "called")
        write(os.path.join(self.bin, "brigade"), '#!/bin/sh\necho "$*" >> "%s"\n' % called, 0o755)
        done = self.release()
        self.assertEqual(done.returncode, 0, done.stdout)
        self.holds_the_board_step(done.stdout)
        self.assertFalse(os.path.exists(called), "the release script ran brigade")

    def test_a_dry_run_prints_it_too_and_tags_nothing(self):
        done = self.release(DRY_RUN="1")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.holds_the_board_step(done.stdout)
        self.assertEqual(self.git("tag", "-l"), "")
        self.assertEqual(self.git("ls-remote", "--tags", self.origin), "")


if __name__ == "__main__":
    unittest.main()
