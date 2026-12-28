"""The release script, run to its end where it can reach nothing: a small repository whose only origin is a bare one in
the same temporary directory, and a `make` that stands in for the gates and the push chain. It proves that a release
needs no `brigade` on PATH, that the board's step is printed last and never run (work item 645, ADR 0002) and adds the
next release (work item 696, ADR 0005), and that a changelog section opens with who must act and is no release without an
entry beside those lines (work item 653)."""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(HERE), "scripts", "release-prep.sh")
NOTES = os.path.join(os.path.dirname(HERE), "scripts", "ci", "release-notes.sh")
TOOLS = ("sh", "git", "awk", "sed", "grep", "date", "mv", "rm", "head", "cat", "env", "dirname")

MAKE = """#!/bin/sh
case $1 in
  docs-check) exit 0 ;;
  push)       git add . && git commit -q -m "${2#message=}" && git push -q ;;
  *)          echo "unexpected: make $*" >&2; exit 2 ;;
esac
"""
NOTHING = "**Who must act**\n\n- **User:** nothing.\n\n"
ASKS = "**Who must act**\n\n- **User:** with `model` set, set it again\n  after the update (\"A thing\").\n\n"
ENTRY = "### Fixed\n\n- **A thing.** It is fixed.\n\n"
BEFORE = "## [0.7.0] — 2026-10-22\n\n- Another.\n"
CHANGELOG = "# Changelog\n\n## [Unreleased]\n\n" + ASKS + ENTRY + BEFORE
BOARD = ("brigade release rename Telder <its number> 0.7.1", "brigade work-item list --list done --tag telder",
         "brigade work-item release <n> Telder 0.7.1", "brigade release publish Telder 0.7.1", "brigade release add Telder 0.7.2",
         "brigade work-item close <n> done",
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

    def release(self, version="0.7.1", **env):
        return subprocess.run(["sh", SCRIPT, version], cwd=self.tree, env={**self.env, "work_item": "642", **env},
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def changelog(self):
        with open(os.path.join(self.tree, "CHANGELOG.md"), encoding="utf-8") as f:
            return f.read()

    def notes(self, version):
        return subprocess.run(["sh", NOTES, version], cwd=self.tree, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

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

    def test_the_next_release_is_the_next_patch(self):
        for version, after in (("0.7.9", "0.7.10"), ("0.8.0", "0.8.1"), ("1.0.0", "1.0.1")):
            with self.subTest(version=version):
                done = self.release(version, DRY_RUN="1")
                self.assertEqual(done.returncode, 0, done.stdout)
                self.assertIn("brigade release add Telder %s " % after, done.stdout)
                self.assertNotIn("brigade release add Telder %s " % version, done.stdout)
                self.git("checkout", "-q", ".")

    def test_the_section_keeps_its_who_must_act_and_the_next_one_opens_with_nothing(self):
        done = self.release()
        self.assertEqual(done.returncode, 0, done.stdout)
        head, _, rest = self.changelog().partition("## [0.7.1] — ")
        self.assertEqual(head, "# Changelog\n\n## [Unreleased]\n\n" + NOTHING)
        self.assertEqual(rest.partition("\n")[2], "\n" + ASKS + ENTRY + BEFORE)
        notes = self.notes("v0.7.1")
        self.assertEqual(notes.returncode, 0, notes.stderr)
        self.assertEqual(notes.stdout.strip(), (ASKS + ENTRY).strip())

    def test_a_section_with_no_entry_is_no_release(self):
        self.assertEqual(self.release().returncode, 0)
        after = self.changelog()
        for section in (NOTHING, "", ASKS, NOTHING + "### Changed\n\n"):
            with self.subTest(section=section):
                write(os.path.join(self.tree, "CHANGELOG.md"), after.replace("## [Unreleased]\n\n" + NOTHING, "## [Unreleased]\n\n" + section))
                if self.git("status", "--porcelain"):
                    self.git("commit", "-q", "-a", "-m", "section")
                done = subprocess.run(["sh", SCRIPT, "0.7.2"], cwd=self.tree, env={**self.env, "work_item": "642"},
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                self.assertEqual(done.returncode, 1, done.stdout)
                self.assertIn("Unreleased section has no entry", done.stdout)
                self.assertEqual(self.notes("Unreleased").returncode, 1)
        self.assertEqual(self.git("tag", "-l"), "v0.7.1")

    def test_an_entry_under_no_heading_counts(self):
        write(os.path.join(self.tree, "CHANGELOG.md"), "# Changelog\n\n## [Unreleased]\n\n" + NOTHING + "- A thing.\n\n" + BEFORE)
        self.git("commit", "-q", "-a", "-m", "section")
        done = self.release()
        self.assertEqual(done.returncode, 0, done.stdout)


if __name__ == "__main__":
    unittest.main()
