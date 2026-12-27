"""The Makefile's pull, commit and push, run for real where they can reach nothing: a clone whose only origin is a bare
repository in the same temporary directory. `test` and `plugin-check` are left out (`make -o`), because what is held
here is git's part of the chain (work item 648): a pull merges whatever git's configuration says, and a clean tree that
is ahead of origin is pushed."""
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ReleasePull(unittest.TestCase):
    def test_the_release_script_pulls_as_the_chain_does(self):
        with open(os.path.join(ROOT, "scripts", "release-prep.sh"), encoding="utf-8") as f:
            pulls = [line.strip() for line in f if line.strip().startswith("git pull")]
        self.assertEqual(pulls, ["git pull --no-rebase --no-edit"])


class PushChain(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="telder-push-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.origin, self.tree, self.other = (os.path.join(self.dir, d) for d in ("origin.git", "tree", "other"))
        self.config = os.path.join(self.dir, "gitconfig")
        self.configure()
        samples = os.path.join(self.dir, "template")  # empty: git copies its sample hooks into every repository otherwise
        os.mkdir(samples)
        # Built from nothing: the `make push message=…` that runs this test hands its message and flags down in the
        # environment, and the chain under test must not see them.
        self.env = {"PATH": os.environ["PATH"], "HOME": self.dir, "GIT_CONFIG_GLOBAL": self.config, "GIT_CONFIG_SYSTEM": os.devnull,
                    "GIT_TEMPLATE_DIR": samples, "GIT_ALLOW_PROTOCOL": "file", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid", "LC_ALL": "C"}
        self.git(self.dir, "init", "-q", "--bare", "-b", "master", self.origin)
        self.git(self.dir, "clone", "-q", self.origin, self.tree)
        self.git(self.tree, "checkout", "-q", "-B", "master")
        os.mkdir(os.path.join(self.tree, "scripts"))
        for rel in ("Makefile", "scripts/commit-push.sh"):
            shutil.copy(os.path.join(ROOT, rel), os.path.join(self.tree, rel))
        self.commit(self.tree, "start")
        self.git(self.tree, "push", "-q", "-u", "origin", "master")
        self.git(self.dir, "clone", "-q", self.origin, self.other)

    def configure(self, **pull):
        with open(self.config, "w", encoding="utf-8") as f:
            f.write("[pull]\n" + "".join("\t%s = %s\n" % kv for kv in pull.items()))

    def run_in(self, cwd, *argv):
        return subprocess.run(argv, cwd=cwd, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def git(self, cwd, *args):
        done = self.run_in(cwd, "git", *args)
        self.assertEqual(done.returncode, 0, done.stdout)
        return done.stdout.strip()

    def make(self, *args):
        return self.run_in(self.tree, "make", "-o", "test", "-o", "plugin-check", *args)

    def write(self, cwd, name, text="x\n"):
        with open(os.path.join(cwd, name), "w", encoding="utf-8") as f:
            f.write(text)

    def commit(self, cwd, name):
        self.write(cwd, name)
        self.git(cwd, "add", ".")
        self.git(cwd, "commit", "-q", "-m", name)
        return self.git(cwd, "rev-parse", "HEAD")

    def diverge(self, name):
        """One commit here and another on origin; returns the two."""
        theirs = self.commit(self.other, "theirs-" + name)
        self.git(self.other, "push", "-q")
        return self.commit(self.tree, "ours-" + name), theirs

    def on_origin(self):
        return self.git(self.origin, "rev-parse", "master")

    def test_a_pull_merges_whatever_git_is_configured_to_do(self):
        for n, config in enumerate(({}, {"rebase": "false"}, {"rebase": "true"}, {"ff": "only"})):
            with self.subTest(config=config):
                self.configure(**config)
                ours, theirs = self.diverge(str(n))
                done = self.make("pull")
                self.assertEqual(done.returncode, 0, done.stdout)
                self.assertEqual(self.git(self.tree, "log", "-1", "--format=%P").split(), [ours, theirs])
                self.git(self.tree, "push", "-q")
                self.git(self.other, "pull", "-q", "--no-rebase")

    def test_a_concluded_merge_on_a_clean_tree_is_pushed_with_no_message(self):
        self.write(self.other, "start", "theirs\n")
        self.git(self.other, "commit", "-q", "-a", "-m", "theirs")
        self.git(self.other, "push", "-q")
        self.write(self.tree, "start", "ours\n")
        self.git(self.tree, "commit", "-q", "-a", "-m", "ours")
        before = self.on_origin()
        stopped = self.make("push")
        self.assertNotEqual(stopped.returncode, 0)
        self.assertIn("CONFLICT", stopped.stdout)
        self.assertEqual(self.on_origin(), before)
        self.write(self.tree, "start", "both\n")
        self.git(self.tree, "commit", "-q", "-a", "-m", "648: Merge origin/master: start: kept both")
        done = self.make("push")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("nothing to commit", done.stdout)
        self.assertIn("pushing 2 commit(s)", done.stdout)
        self.assertEqual(self.on_origin(), self.git(self.tree, "rev-parse", "HEAD"))

    def test_with_nothing_to_commit_and_nothing_ahead_it_says_so(self):
        done = self.make("push")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("nothing to commit", done.stdout)
        self.assertIn("nothing to push", done.stdout)

    def test_changes_need_a_message_before_anything_is_staged(self):
        self.write(self.tree, "new")
        for message in ((), ("message=",), ("message=  ",)):
            with self.subTest(message=message):
                done = self.make("push", *message)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("no message", done.stdout)
                self.assertEqual(self.git(self.tree, "status", "--porcelain"), "?? new")
        done = self.make("push", "message=648: Add new")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual(self.git(self.origin, "log", "-1", "--format=%s", "master"), "648: Add new")
        self.assertEqual(self.git(self.tree, "status", "--porcelain"), "")


if __name__ == "__main__":
    unittest.main()
