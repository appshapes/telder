"""The documentation gate (card 127). scripts/ci/docscheck.py holds the rules; this file is what proves each of
them can FAIL, which is the only property a check really has: the gate runs against the repository itself (and
must pass), and against a copy of the tree with one violation planted at a time (and must name it). `make test`
runs both, so the gate bites in `make push`, in CI and in the release sequence before anything is tagged."""
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SCRIPT = os.path.join(REPO, "scripts", "ci", "docscheck.py")


def load_script():
    loader = importlib.machinery.SourceFileLoader("docscheck", SCRIPT)
    spec = importlib.util.spec_from_loader("docscheck", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


docscheck = load_script()

# The parts of the repository the copy leaves out: the git directory, caches, scratch, and what a machine keeps for
# itself and git does not track (CLAUDE.user.md can hold a secret). Everything the gate reads or a link names is in it.
SKIP = shutil.ignore_patterns(".git", ".ignored", ".brigade", "CLAUDE.user.md", "__pycache__", ".pytest_cache", ".ruff_cache", ".playwright-cli", "worktrees", ".DS_Store")


def read(root, rel):
    with open(os.path.join(root, *rel.split("/")), encoding="utf-8") as f:
        return f.read()


def write(root, rel, body):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)


def replace(root, rel, old, new):
    """Rewrite the first occurrence of old in rel, and fail loudly when old is absent: a mutation that changed
    nothing would make the failure test vacuous."""
    text = read(root, rel)
    if old not in text:
        raise AssertionError("the mutation's target %r is not in %s, so the mutation would prove nothing" % (old, rel))
    write(root, rel, text.replace(old, new, 1))


def append(root, rel, text):
    write(root, rel, read(root, rel) + text)


def pin_version(root, version):
    manifest = read(root, docscheck.PLUGIN_MANIFEST)
    new = re.sub(r'^(\s*"version":\s*)"[^"]+"', r'\1"%s"' % version, manifest, count=1, flags=re.M)
    if new == manifest:
        raise AssertionError("the manifest's version line was not found")
    write(root, docscheck.PLUGIN_MANIFEST, new)


# The planted ADR of the decisions cases: well formed, with a fact, a titled link, a reference link, a link that wraps
# over two lines, and code that looks like a link on one line and over two in its Context, and a sentence and a link in its Decision, for a case to change.
PLANTED_NAME = "9999-a-planted-decision.md"
PLANTED_REL = docscheck.DECISIONS_DIR + "/" + PLANTED_NAME
PLANTED_FACT = "counted 4 planted"
PLANTED_DECISION = "We plant one ADR."
PLANTED_CORRECTED = "- **Corrected:** 2026-11-14: the count was given as 4; it is 3\n"
# The heading that follows the index's list of ADRs.
PLANTED_LIST_END = "\n## Record a decision\n"


def planted_adr(number="9999", status="Accepted"):
    return ("# %s. Plant a decision for the gate to hold\n\n" % number
            + "- **Status:** %s\n- **Date:** 2026-11-13\n- **Supersedes:** none\n\n" % status
            + "## Context\n\nThe gate counted 4 planted violations. See [the template](0000-template.md \"the template\"), "
            + "[the index][idx] and the form `[words](target.md)`, or [`0000`](0000-template.md).\n\n[idx]: README.md\n\n"
            + "A link [whose words\nwrap](README.md#record-a-decision) is one, and `[a form\nthat wraps](target.md)` is none.\n\n"
            + "## Decision\n\nWe plant one ADR. [The index](README.md) lists it.\n\n"
            + "## Alternatives considered\n\n- Plant none. Lost: the rule would be unproven.\n\n"
            + "## Evidence\n\nNone measured.\n\n## Consequences\n\nNone.\n\n## References\n\n- Work item 310.\n")


def planted_row(name):
    return "- [a planted decision](%s)\n" % name


def plant_adr(root, name=PLANTED_NAME, text=None):
    """Write an ADR into the copy and list it in the index, under the section that lists the ADRs, so that the one
    thing wrong with it is what the mutation made wrong."""
    write(root, docscheck.DECISIONS_DIR + "/" + name, planted_adr() if text is None else text)
    replace(root, docscheck.DECISIONS_INDEX, PLANTED_LIST_END, planted_row(name) + PLANTED_LIST_END)


def changed(text, old, new):
    """str.replace that fails when it replaced nothing: a case that changes nothing proves nothing."""
    if old not in text:
        raise AssertionError("%r is not in the text, so the case would change nothing" % old)
    return text.replace(old, new, 1)


MUTATIONS = [
    ("readme: a persona dropped from the list", "readme",
     lambda root: replace(root, docscheck.README_FILE, "- **[Developer](docs/developer/README.md)**", "- **Developer**")),
    ("readme: a second H2", "readme",
     lambda root: append(root, docscheck.README_FILE, "\n## Install\n\nType `/plugin install telder@telder`.\n")),
    ("persona: a topic overview of three sentences", "persona",
     lambda root: replace(root, "docs/user/README.md", "## Install\n\n", "## Install\n\nOne sentence more. ")),
    ("persona: a topic with no section", "persona",
     lambda root: (write(root, "docs/user/extra/README.md", "# Extra\n\n## If you want to\n\n| If you want to | Go to |\n| --- | --- |\n| do it | [Do it](#do-it) |\n\n## Do it\n\n1. Done.\n\nDetails: [Do it](do-it.md).\n"),
                   write(root, "docs/user/extra/do-it.md", "# Do it\n\nDone.\n"))),
    ("topic: an action with no Details line", "topic",
     lambda root: replace(root, "docs/user/install/README.md", "Details: [Install the plugin](install.md).", "See the page.")),
    ("topic: an orphan leaf", "topic",
     lambda root: write(root, "docs/user/install/stray.md", "# Stray\n\nNobody names this page.\n")),
    ("topic: an action over twenty lines", "topic",
     lambda root: replace(root, "docs/user/install/README.md", "## Install the plugin\n", "## Install the plugin\n" + "- one more line of detail that belongs on the leaf\n" * 21)),
    ("links: a missing page", "links",
     lambda root: append(root, "docs/user/install/install.md", "\nSee [nowhere](nowhere.md).\n")),
    ("links: a missing anchor", "links",
     lambda root: append(root, "docs/user/install/install.md", "\nSee [a section](uninstall.md#no-such-heading).\n")),
    ("links: a missing page behind words that wrap", "links",
     lambda root: append(root, "docs/user/install/install.md", "\nSee [nowhere\nat all](nowhere.md).\n")),
    ("links: a missing page on the line after its words", "links",
     lambda root: append(root, "docs/user/install/install.md", "\nSee [nowhere](\nnowhere.md).\n")),
    ("links: a missing page between two pieces of code that wrap", "links",
     lambda root: append(root, "docs/user/install/install.md", "\nSee `one\ntwo` and [nowhere](nowhere.md) and `three\nfour`.\n")),
    ("links: a CLAUDE.md import that names no file", "links",
     lambda root: append(root, docscheck.CLAUDE_FILE, "\n@docs/agent/repository/missing.md\n")),
    ("reach: a page nothing links", "reach",
     lambda root: write(root, "docs/lost.md", "# Lost\n\nNo chain of links reaches this page.\n")),
    ("skills: a skill missing from the skills page", "skills",
     lambda root: write(root, "plugin/skills/extra/SKILL.md", "---\nname: extra\n---\n")),
    ("skills: a repository skill the conventions rule file does not link", "skills",
     lambda root: write(root, ".claude/skills/extra/SKILL.md", "---\nname: extra\n---\n")),
    ("links: a page that links a removed repository skill", "links",
     lambda root: shutil.rmtree(os.path.join(root, ".claude", "skills", "commit"))),
    ("agent: a rule file CLAUDE.md does not import", "agent",
     lambda root: replace(root, docscheck.CLAUDE_FILE, "@docs/agent/repository/gates.md\n", "")),
    ("options: an option with no row", "options",
     lambda root: replace(root, docscheck.PLUGIN_MANIFEST, '"userConfig": {', '"userConfig": {\n    "brand_new_option": {"type": "string", "description": "undocumented"},')),
    ("make: a stale make-targets page", "make",
     lambda root: append(root, docscheck.MAKE_TARGETS_PAGE, "| `imaginary` | a target the Makefile does not have |\n")),
    ("changelog: a pinned version with no section", "changelog",
     lambda root: pin_version(root, "9.9.9")),
    ("decisions: an ADR with a bad name", "decisions",
     lambda root: write(root, docscheck.DECISIONS_DIR + "/12-Planted_Decision.md", planted_adr("0012"))),
    ("decisions: a reused number", "decisions",
     lambda root: (plant_adr(root), plant_adr(root, "9999-another-planted-decision.md"))),
    ("decisions: a title line of another number", "decisions",
     lambda root: plant_adr(root, text=planted_adr("9998"))),
    ("decisions: a Proposed ADR", "decisions",
     lambda root: plant_adr(root, text=planted_adr(status="Proposed"))),
    ("decisions: an ADR with no Status line", "decisions",
     lambda root: plant_adr(root, text=changed(planted_adr(), "- **Status:** Accepted\n", ""))),
    ("decisions: superseded by an ADR that does not exist", "decisions",
     lambda root: plant_adr(root, text=planted_adr(status="Superseded by 9998"))),
    ("decisions: superseded in part by a list that names an ADR that does not exist", "decisions",
     lambda root: plant_adr(root, text=planted_adr(status="Accepted; superseded in part by 0001 and 9998"))),
    ("decisions: superseded in part by a list out of order", "decisions",
     lambda root: plant_adr(root, text=planted_adr(status="Accepted; superseded in part by 9999 and 0001"))),
    ("decisions: an ADR with no Decision section", "decisions",
     lambda root: plant_adr(root, text=changed(planted_adr(), "## Decision\n", "## What we do\n"))),
    ("decisions: an ADR with an empty Decision section", "decisions",
     lambda root: plant_adr(root, text=changed(planted_adr(), "We plant one ADR. [The index](README.md) lists it.\n", ""))),
    ("decisions: an ADR with no Date line", "decisions",
     lambda root: plant_adr(root, text=changed(planted_adr(), "- **Date:** 2026-11-13\n", ""))),
    ("decisions: an ADR whose Date is not a date", "decisions",
     lambda root: plant_adr(root, text=changed(planted_adr(), "2026-11-13\n", "2026-13-11\n"))),
    ("decisions: an ADR with no Supersedes line", "decisions",
     lambda root: plant_adr(root, text=changed(planted_adr(), "- **Supersedes:** none\n", ""))),
    ("decisions: an ADR missing from the index", "decisions",
     lambda root: write(root, PLANTED_REL, planted_adr())),
    ("decisions: an ADR the index links, but not in its list", "decisions",
     lambda root: (write(root, PLANTED_REL, planted_adr()),
                   append(root, docscheck.DECISIONS_INDEX, "\nSee also [a planted decision](%s).\n" % PLANTED_NAME))),
    ("decisions: an index with no list section", "decisions",
     lambda root: replace(root, docscheck.DECISIONS_INDEX, "## The decisions\n", "## Some decisions\n")),
    ("decisions: a misspelt Corrected entry", "decisions",
     lambda root: plant_adr(root, text=changed(planted_adr(), "- **Supersedes:** none\n", "- **Supersedes:** none\n- **Corrected:** yesterday: the count\n"))),
    ("decisions: a Corrected entry outside the header", "decisions",
     lambda root: plant_adr(root, text=planted_adr() + "\n- **Corrected:** 2026-11-14: the count was 3, not 4\n")),
    ("decisions: no index", "decisions",
     lambda root: os.remove(os.path.join(root, *docscheck.DECISIONS_INDEX.split("/")))),
]


class DocsGate(unittest.TestCase):
    def copy_tree(self):
        dst = tempfile.mkdtemp(prefix="telder-docs-")
        self.addCleanup(shutil.rmtree, dst, True)
        shutil.copytree(REPO, dst, ignore=SKIP, dirs_exist_ok=True)
        return dst

    def test_passes_on_the_repository(self):
        """The gate as CI runs it."""
        findings, summary = docscheck.run(REPO)
        self.assertEqual([], [str(f) for f in findings])
        self.assertGreater(summary.pages, 0)
        self.assertGreater(summary.links, 0)
        self.assertGreaterEqual(summary.skills, 2)
        self.assertGreaterEqual(summary.repo_skills, 2)
        self.assertGreater(summary.targets, 0)

    def test_passes_on_an_unmutated_copy(self):
        """The positive control: the same code path on an untouched copy, and silence."""
        root = self.copy_tree()
        findings, _ = docscheck.run(root)
        self.assertEqual([], [str(f) for f in findings])

    def test_fails_on_planted_violations(self):
        """Every check can fail, one planted violation at a time, and the finding names the check it belongs to."""
        checks = set()
        for name, check, mutate in MUTATIONS:
            with self.subTest(name):
                root = self.copy_tree()
                mutate(root)
                findings, _ = docscheck.run(root)
                self.assertTrue(findings, "the mutation changed nothing the gate can see, so the check %r is vacuous" % check)
                self.assertIn(check, {f.check for f in findings}, "the gate reported %r, none of them under the check %r" % ([str(f) for f in findings], check))
                checks.add(check)
        self.assertEqual({"readme", "persona", "topic", "links", "reach", "skills", "agent", "options", "make", "changelog", "decisions"}, checks)

    def test_a_link_goes_no_further_than_its_block(self):
        """What a line break may stand in, and what ends the block a link is read in."""
        for page, want in (
                ("[a](one.md) and [b\nc](two.md)", ["one.md", "two.md"]),
                ("[a](\n  one.md\n)", ["one.md"]),
                ("[a](one.md\n\"a title\")", ["one.md"]),
                ("[`a\nb`](one.md)", ["one.md"]),
                ("- [a\n  b](one.md)\n- [c](two.md)", ["one.md", "two.md"]),
                ("[a\nb]: one.md\n[c]: two.md", ["two.md"]),
                ("[a\n\nb](one.md)", []),
                ("[a\n- b](one.md)", []),
                ("[a\n# b](one.md)", []),
                ("[a\n| b](one.md) |", []),
                ("[a\n```\nb](one.md)\n```", []),
                ("```\n[a](one.md)\n```\n[b](two.md)", ["two.md"]),
                ("`a\n[b](one.md)\nc`", []),
                ("``a`b`` and [c](one.md)\nand `code`", ["one.md"]),
                ("``a ` [b](one.md)\n`` and [c](two.md)", ["two.md"]),
                ("an escaped \\` and [c](one.md)\nand `code`", ["one.md"]),
                ("a ` alone\n\n[b](one.md) and ` alone", ["one.md"]),
                ("[a](`one.md`)", [])):
            with self.subTest(page=page):
                self.assertEqual([l.target for l in docscheck.Doc("page.md", page).links], want)

    def test_a_status_names_every_adr_that_supersedes_a_part(self):
        """A Status that is superseded in part names each superseding ADR once, the lowest number first (brigade's
        ADR 0009). Each refused list gives one finding, the one that says what is wrong with it."""
        root = self.copy_tree()
        for number in ("9996", "9997", "9998"):
            plant_adr(root, number + "-a-later-decision.md", planted_adr(number))
        plant_adr(root)
        for by, want in [
            ("9996", None),
            ("9996 and 9997", None),
            ("9996, 9997 and 9998", None),
            ("9996 and 9995", "names ADR 9995, which is not in"),
            ("9996 and 9995", "the lowest number first"),
            ("9995 and 9996", "names ADR 9995, which is not in"),
            ("9997 and 9996", "names ADR 9996 after ADR 9997"),
            ("9996, 9996 and 9997", "names ADR 9996 after ADR 9996"),
            ("9996, 9997", "never Proposed"),
            ("9996 and 9997 and 9998", "never Proposed"),
            ("9996, 9997, and 9998", "never Proposed"),
        ]:
            write(root, PLANTED_REL, planted_adr(status="Accepted; superseded in part by " + by))
            got = [str(f) for f in docscheck.run(root)[0]]
            with self.subTest(by, want=want):
                if want is None:
                    self.assertEqual([], got)
                else:
                    self.assertTrue(any(want in f for f in got), "the gate reported %r; want a finding that says %r" % (got, want))
                    self.assertEqual(2 if by == "9996 and 9995" else 1, len(got), got)
        # A whole supersession names one ADR: one decision replaces it.
        write(root, PLANTED_REL, planted_adr(status="Superseded by 9996 and 9997"))
        self.assertIn("never Proposed", "".join(str(f) for f in docscheck.run(root)[0]))

    def test_ci_gives_the_gate_the_history(self):
        """The job of ci.yml that runs `make docs-check` fetches the whole history. With checkout's default, one
        commit, a pull request's clone has no default branch, so the gate would hold each ADR against the pull
        request's own text and pass whatever it changed."""
        jobs = re.split(r"(?m)^  (?=[a-z-]+:)", read(REPO, ".github/workflows/ci.yml").split("\njobs:\n", 1)[1])
        gated = [job for job in jobs if "run: make docs-check" in job]
        self.assertEqual(1, len(gated), "one job of ci.yml runs the gate as a step")
        self.assertRegex(gated[0], r"uses: actions/checkout@\S+\n\s+with: \{fetch-depth: 0\}")

    def test_output_shape(self):
        """`docscheck.py check` prints one finding per line and a summary line, and exits 1."""
        root = self.copy_tree()
        write(root, "docs/lost.md", "# Lost\n")
        text, ok = docscheck.check(root)
        self.assertFalse(ok)
        self.assertIn("docs-check: reach: docs/lost.md:", text)
        self.assertIn("finding(s)", text)
        cwd = os.getcwd()
        os.chdir(root)
        try:
            out, err = io.StringIO(), io.StringIO()
            self.assertEqual(1, docscheck.main(["check"], out, err))
            self.assertIn("docs-check: reach: docs/lost.md:", out.getvalue())
            self.assertEqual(2, docscheck.main(["bogus"], out, err))
        finally:
            os.chdir(cwd)

    def test_generate_writes_the_page_the_check_expects(self):
        root = self.copy_tree()
        os.remove(os.path.join(root, *docscheck.MAKE_TARGETS_PAGE.split("/")))
        findings, _ = docscheck.run(root)
        self.assertIn("make", {f.check for f in findings})
        cwd = os.getcwd()
        os.chdir(root)
        try:
            out = io.StringIO()
            self.assertEqual(0, docscheck.main(["generate"], out, io.StringIO()))
            self.assertIn("docscheck: wrote " + docscheck.MAKE_TARGETS_PAGE, out.getvalue())
        finally:
            os.chdir(cwd)
        findings, _ = docscheck.run(root)
        self.assertNotIn("make", {f.check for f in findings})
        page = read(root, docscheck.MAKE_TARGETS_PAGE)
        self.assertIn("| `test` |", page)
        self.assertIn("| `docs-check` |", page)

    def test_the_manifest_is_the_pin_the_changelog_rule_reads(self):
        version = json.loads(read(REPO, docscheck.PLUGIN_MANIFEST))["version"]
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertIn("## [%s]" % version, read(REPO, docscheck.CHANGELOG_FILE))


class DecisionsHistory(unittest.TestCase):
    """The half of the `decisions` check that reads git (ADR 0001, work item 310): an ADR that has landed keeps its
    text. The planted violations above live in a plain copy of the tree, which has no history; these tests make the
    copy a repository, commit a planted ADR in it, and hold every kind of edit against the gate: the ones it must
    refuse, and the ones it must let through, which are the controls."""

    def git(self, root, *args):
        """git in the copy, with an environment built from scratch: its own identity, a home of its own, no
        signing, no hooks, none of git's own maintenance (it outlives the command, and can still be writing when
        the copy is removed), and nothing inherited that could point git at another repository."""
        env = {"PATH": os.environ.get("PATH", ""), "HOME": self.home, "GIT_CONFIG_GLOBAL": os.devnull,
               "GIT_CONFIG_SYSTEM": os.devnull, "GIT_AUTHOR_NAME": "gate-test", "GIT_AUTHOR_EMAIL": "gate-test@example.invalid",
               "GIT_COMMITTER_NAME": "gate-test", "GIT_COMMITTER_EMAIL": "gate-test@example.invalid"}
        done = subprocess.run(["git", "-C", root, "-c", "commit.gpgsign=false", "-c", "core.hooksPath=" + os.devnull,
                               "-c", "gc.auto=0", "-c", "maintenance.auto=false"] + list(args), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
        if done.returncode != 0:
            self.fail("git %s: exit %d\n%s" % (" ".join(args), done.returncode, done.stdout.decode("utf-8", "replace")))
        return done.stdout.decode("utf-8", "replace").strip()

    def repo(self):
        """A copy of the tree that is a repository: the decisions as the tree has them in its first commit, and the
        planted ADR, listed in the index, in its second. Returns the copy and the two commits."""
        if shutil.which("git") is None:
            self.fail("git is needed to prove the rule that reads it")
        root = tempfile.mkdtemp(prefix="telder-adr-")
        self.addCleanup(shutil.rmtree, root, True)
        self.home = tempfile.mkdtemp(prefix="telder-adr-home-")
        self.addCleanup(shutil.rmtree, self.home, True)
        shutil.copytree(REPO, root, ignore=SKIP, dirs_exist_ok=True)
        self.git(root, "init", "-q", "-b", "master")
        self.git(root, "add", "--", docscheck.DECISIONS_DIR)
        self.git(root, "commit", "-q", "-m", "the decisions")
        before = self.git(root, "rev-parse", "HEAD")
        plant_adr(root)
        self.commit(root, "plant a decision")
        return root, before, self.git(root, "rev-parse", "HEAD")

    def commit(self, root, message):
        self.git(root, "add", "-A", "--", docscheck.DECISIONS_DIR)
        self.git(root, "commit", "-q", "-m", message)

    def found(self, root):
        return [str(f) for f in docscheck.run(root)[0] if f.check == "decisions"]

    def hold(self, name, root, want):
        """One case: the gate's findings are none (want is None), or one of them says want."""
        got = self.found(root)
        with self.subTest(name):
            if want is None:
                self.assertEqual([], got, "the gate refused a change it must allow")
            else:
                self.assertTrue(any(want in f for f in got), "the gate reported %r; want a finding that says %r" % (got, want))

    def test_holds_a_committed_adr(self):
        """With no remote branch, what is committed has landed. The gate lets a landed ADR's Status line change, a
        fact be corrected under a dated Corrected entry and a link be repointed, and refuses every other change."""
        root, _, _ = self.repo()
        committed = read(root, PLANTED_REL)
        index = read(root, docscheck.DECISIONS_INDEX)
        self.assertEqual([], self.found(root), "the gate found fault with the ADRs as committed")
        link = os.path.join(tempfile.mkdtemp(prefix="telder-adr-link-"), "linked")
        self.addCleanup(shutil.rmtree, os.path.dirname(link), True)
        os.symlink(root, link)
        self.hold("the tree reached through a link", link, None)

        corrected = changed(changed(committed, PLANTED_FACT, "counted 3 planted"),
                            "- **Supersedes:** none\n", "- **Supersedes:** none\n" + PLANTED_CORRECTED)
        cases = [
            ("the Status line alone", changed(committed, "- **Status:** Accepted", "- **Status:** Rejected"), None),
            ("a Status that names the ADR that supersedes a part", changed(committed, "- **Status:** Accepted", "- **Status:** Accepted; superseded in part by 0001"), None),
            ("a fact corrected under a Corrected entry", corrected, None),
            ("a link in the Decision repointed", changed(committed, "(README.md)", "(0000-template.md)"), None),
            ("a titled link repointed", changed(committed, '(0000-template.md "the template")', '(README.md "the template")'), None),
            ("a reference link repointed", changed(committed, "[idx]: README.md", "[idx]: 0000-template.md"), None),
            ("a link whose words are inline code repointed", changed(committed, "[`0000`](0000-template.md)", "[`0000`](README.md)"), None),
            ("a link whose words wrap repointed", changed(committed, "wrap](README.md#record-a-decision)", "wrap](0000-template.md)"), None),
            ("the words of a link that wraps", changed(committed, "[whose words\n", "[whose word\n"), "beyond the Status line"),
            ("what looks like a link inside code that wraps", changed(committed, "that wraps](target.md)`", "that wraps](other.md)`"), "beyond the Status line"),
            ("the inline code of a link's words", changed(committed, "[`0000`]", "[`0001`]"), "beyond the Status line"),
            ("what looks like a link inside inline code", changed(committed, "`[words](target.md)`", "`[words](other.md)`"), "beyond the Status line"),
            ("a titled link's title", changed(committed, '"the template")', '"a template")'), "beyond the Status line"),
            ("a fact changed with no Corrected entry", changed(committed, PLANTED_FACT, "counted 3 planted"), "beyond the Status line"),
            ("a section added", committed + "\n## Afterthought\n\nOne more thing.\n", "beyond the Status line"),
            ("the Decision section", changed(committed, PLANTED_DECISION, "We plant two ADRs."), "Decision section changed"),
            ("the Decision section, even with a Corrected entry", changed(corrected, PLANTED_DECISION, "We plant two ADRs."), "Decision section changed"),
            ("a link's words in the Decision", changed(committed, "[The index]", "[The list]"), "Decision section changed"),
            ("the title", changed(committed, "Plant a decision for", "Plant a ruling for"), "title changed"),
            ("another header line", changed(committed, "- **Date:** 2026-11-13", "- **Date:** 2026-11-14"), "header line other than Status"),
            ("the file removed", None, "gone from the tree"),
        ]
        # The cases share the one repository, so they run one after another, each undone before the next.
        for name, text, want in cases:
            if text is None:
                os.remove(os.path.join(root, *PLANTED_REL.split("/")))
            else:
                write(root, PLANTED_REL, text)
            self.hold(name, root, want)
            write(root, PLANTED_REL, committed)

        # A renamed ADR is a removed one and a new one: the old name is gone from the tree.
        renamed = "9999-a-renamed-decision.md"
        os.rename(os.path.join(root, *PLANTED_REL.split("/")), os.path.join(root, *(docscheck.DECISIONS_DIR + "/" + renamed).split("/")))
        write(root, docscheck.DECISIONS_INDEX, changed(index, PLANTED_NAME, renamed))
        self.hold("the file renamed", root, "gone from the tree")
        os.remove(os.path.join(root, *(docscheck.DECISIONS_DIR + "/" + renamed).split("/")))
        write(root, PLANTED_REL, committed)
        write(root, docscheck.DECISIONS_INDEX, index)

        # A second correction is held against the first: commit the corrected ADR, then change it again.
        write(root, PLANTED_REL, corrected)
        self.commit(root, "correct the count")
        self.assertEqual([], self.found(root), "the gate found fault with the corrected ADR as committed")
        again = changed(corrected, "Lost: the rule would be unproven.", "Lost: the rule would be untested.")
        second = changed(again, PLANTED_CORRECTED, PLANTED_CORRECTED + "- **Corrected:** 2026-11-15: the alternative said unproven; it says untested\n")
        for name, text, want in [
            ("a second change with no entry of its own", again, "beyond the Status line"),
            ("a second change with its own entry", second, None),
            ("the first entry rewritten", changed(second, "the count was given as 4", "the count was given as 5"), "changed or removed"),
            ("the first entry removed", changed(second, PLANTED_CORRECTED, ""), "changed or removed"),
        ]:
            write(root, PLANTED_REL, text)
            self.hold(name, root, want)
            write(root, PLANTED_REL, corrected)

    def test_holds_what_landed(self):
        """With a remote default branch, an ADR is held against what that branch has. One that a branch added and
        the default branch has not can be revised, commit after commit; one that landed is held even after the edit
        to it is committed; and putting the landed text back satisfies the gate again."""
        root, before, planted = self.repo()
        committed = read(root, PLANTED_REL)
        index = read(root, docscheck.DECISIONS_INDEX)

        def land_at(commit):
            self.git(root, "update-ref", "refs/remotes/origin/master", commit)

        # 1. The default branch does not have the ADR yet: the branch may revise it.
        land_at(before)
        write(root, PLANTED_REL, changed(committed, PLANTED_DECISION, "We plant two ADRs."))
        self.hold("a branch's own ADR, its Decision revised in the working tree", root, None)
        self.commit(root, "revise the decision")
        self.hold("a branch's own ADR, its Decision revised in a second commit", root, None)

        # 2. The default branch has the ADR as it was added: the same revision, committed, is now an edit to a
        # landed ADR, though the working tree is clean.
        land_at(planted)
        self.hold("a landed ADR whose Decision a commit changed", root, "Decision section changed")
        write(root, PLANTED_REL, committed)
        self.commit(root, "put the decision back")
        self.hold("the landed text put back", root, None)

        # 3. A landed ADR removed by a commit, with the index following it.
        os.remove(os.path.join(root, *PLANTED_REL.split("/")))
        write(root, docscheck.DECISIONS_INDEX, changed(index, planted_row(PLANTED_NAME), ""))
        self.commit(root, "remove the decision")
        self.hold("a landed ADR a commit removed", root, "gone from the tree")
        write(root, PLANTED_REL, committed)
        write(root, docscheck.DECISIONS_INDEX, index)
        self.commit(root, "put the decision's file back")
        self.hold("the removed ADR put back", root, None)

        # 4. A correction lands; a later commit changes the ADR again with no entry of its own.
        corrected = changed(changed(committed, PLANTED_FACT, "counted 3 planted"),
                            "- **Supersedes:** none\n", "- **Supersedes:** none\n" + PLANTED_CORRECTED)
        write(root, PLANTED_REL, corrected)
        self.commit(root, "correct the count")
        land_at(self.git(root, "rev-parse", "HEAD"))
        self.hold("a correction, landed", root, None)
        write(root, PLANTED_REL, changed(corrected, "Lost: the rule would be unproven.", "Lost: the rule would be untested."))
        self.commit(root, "change it again")
        self.hold("a landed, corrected ADR a commit changed with no new entry", root, "beyond the Status line")

    def test_holds_a_pull_request(self):
        """The shape a pull request has in CI: HEAD is detached at the merge of the branch and the default branch.
        With the default branch in the clone (`fetch-depth: 0`), the gate holds what the branch did to a landed
        ADR and lets it revise its own."""
        root, _, planted = self.repo()
        committed = read(root, PLANTED_REL)
        own_name = "9998-a-decision-of-the-branch.md"

        def pull_request():
            """The branch's commits merged into master, as GitHub makes refs/pull/<n>/merge."""
            branch = self.git(root, "rev-parse", "HEAD")
            self.git(root, "checkout", "-q", "--detach", "refs/remotes/origin/master")
            self.git(root, "merge", "-q", "--no-ff", "-m", "the pull request's merge", branch)

        # master moves on after the branch was cut, so the merge is a real one.
        write(root, docscheck.DECISIONS_DIR + "/9997-a-later-decision.md", planted_adr("9997"))
        replace(root, docscheck.DECISIONS_INDEX, "## The decisions\n\n", "## The decisions\n\n" + planted_row("9997-a-later-decision.md"))
        self.commit(root, "a later decision")
        self.git(root, "update-ref", "refs/remotes/origin/master", "HEAD")

        self.git(root, "checkout", "-q", "-B", "branch", planted)
        plant_adr(root, own_name, planted_adr("9998"))
        self.commit(root, "a decision of the branch")
        write(root, docscheck.DECISIONS_DIR + "/" + own_name, changed(planted_adr("9998"), PLANTED_DECISION, "We plant two ADRs."))
        self.commit(root, "revise it")
        pull_request()
        self.hold("a pull request that adds an ADR and revises it", root, None)

        self.git(root, "checkout", "-q", "branch")
        write(root, PLANTED_REL, changed(committed, PLANTED_DECISION, "We plant two ADRs."))
        self.commit(root, "change a landed decision")
        pull_request()
        self.hold("a pull request that changes a landed ADR's Decision", root, "Decision section changed")

    def test_says_when_it_can_not_tell_what_landed(self):
        """A clone that has the default branch and no commit it shares with HEAD (a shallow clone of another branch)
        cannot say what landed. The gate says so, and does not hold the ADRs against HEAD, which would pass."""
        root, _, planted = self.repo()
        self.git(root, "update-ref", "refs/remotes/origin/master", planted)
        self.git(root, "checkout", "-q", "--orphan", "alone")
        replace(root, PLANTED_REL, PLANTED_DECISION, "We plant two ADRs.")
        self.commit(root, "a landed decision changed, with no history")
        self.hold("no commit shared with the default branch", root, "was not checked")

    def test_lets_a_number_clash_be_repaired(self):
        """Two ADRs that landed with one number are the one case in which a landed ADR is renamed. The gate refuses
        the clash, lets one of the two take a number of its own with nothing else changed, and still refuses a
        rename that changes anything else or that no clash calls for."""
        root, _, _ = self.repo()
        twin = "9999-a-second-planted-decision.md"
        twin_rel = docscheck.DECISIONS_DIR + "/" + twin
        twin_text = changed(planted_adr(), "Plant a decision for", "Plant a second decision for")
        plant_adr(root, twin, twin_text)
        self.commit(root, "a second decision under the same number")
        index = read(root, docscheck.DECISIONS_INDEX)
        self.hold("two landed ADRs with one number", root, "reuses the number 9999")
        renumbered = "9998-a-second-planted-decision.md"

        def move(name, text):
            os.remove(os.path.join(root, *twin_rel.split("/")))
            write(root, docscheck.DECISIONS_DIR + "/" + name, text)
            write(root, docscheck.DECISIONS_INDEX, changed(index, planted_row(twin), planted_row(name)))

        def undo(name):
            os.remove(os.path.join(root, *(docscheck.DECISIONS_DIR + "/" + name).split("/")))
            write(root, twin_rel, twin_text)
            write(root, docscheck.DECISIONS_INDEX, index)

        move(renumbered, changed(twin_text, "# 9999. ", "# 9998. "))
        self.hold("one of the two given a number of its own", root, None)
        undo(renumbered)
        move(renumbered, changed(changed(twin_text, "# 9999. ", "# 9998. "), PLANTED_DECISION, "We plant two ADRs."))
        self.hold("renumbered, and its Decision changed on the way", root, "gone from the tree")
        undo(renumbered)

        # One of the two moves, not both: what cites the number still finds an ADR under it.
        first = "9997-a-planted-decision.md"
        planted_text = read(root, PLANTED_REL)
        move(renumbered, changed(twin_text, "# 9999. ", "# 9998. "))
        os.remove(os.path.join(root, *PLANTED_REL.split("/")))
        write(root, docscheck.DECISIONS_DIR + "/" + first, changed(planted_text, "# 9999. ", "# 9997. "))
        write(root, docscheck.DECISIONS_INDEX, changed(read(root, docscheck.DECISIONS_INDEX), planted_row(PLANTED_NAME), planted_row(first)))
        self.hold("both of the two renumbered", root, "gone from the tree")
        os.remove(os.path.join(root, *(docscheck.DECISIONS_DIR + "/" + first).split("/")))
        write(root, PLANTED_REL, planted_text)
        undo(renumbered)

        # With the clash repaired and landed, there is no clash left to excuse a rename.
        move(renumbered, changed(twin_text, "# 9999. ", "# 9998. "))
        self.commit(root, "give the second decision its own number")
        self.hold("the repair, landed", root, None)
        again = "9997-a-second-planted-decision.md"
        text = read(root, docscheck.DECISIONS_DIR + "/" + renumbered)
        os.remove(os.path.join(root, *(docscheck.DECISIONS_DIR + "/" + renumbered).split("/")))
        write(root, docscheck.DECISIONS_DIR + "/" + again, changed(text, "# 9998. ", "# 9997. "))
        write(root, docscheck.DECISIONS_INDEX, changed(read(root, docscheck.DECISIONS_INDEX), planted_row(renumbered), planted_row(again)))
        self.hold("renumbered with no clash to repair", root, "gone from the tree")

    def test_takes_an_adrs_own_words(self):
        """What looks like a heading or a Corrected entry inside a fenced block, and a sentence that starts with the
        word, are an ADR's own words and no fault. The copy is a plain tree, so the history half does not run."""
        root = tempfile.mkdtemp(prefix="telder-adr-")
        self.addCleanup(shutil.rmtree, root, True)
        shutil.copytree(REPO, root, ignore=SKIP, dirs_exist_ok=True)
        self.assertFalse(os.path.lexists(os.path.join(root, ".git")), "the copy has a .git, so it is not a plain tree")
        self.assertEqual([], self.found(root), "the gate found fault with a plain copy")
        plant_adr(root, text=planted_adr() + "- Corrected counts were taken again on 2026-11-20.\n\n"
                  + "```markdown\n## Decision\n\n- **Corrected:** YYYY-MM-DD: <what was wrong>\n```\n")
        self.hold("a fenced example and a sentence that starts with Corrected", root, None)


if __name__ == "__main__":
    unittest.main()
