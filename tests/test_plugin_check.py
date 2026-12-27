"""What `scripts/ci/plugin-check.sh` says of a skill's `allowed-tools` (work item 646, ADR 0003) and of how a hook starts
(ADR 0004): the form that Anthropic's directory was seen to accept passes, and everything else is refused. Each case
runs the real script on a copy of the plugin in a repository of its own, with no shellcheck on PATH."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = ("sh", "git", "awk", "sed", "grep", "sort", "find", "head", "python3", "env")
SCRIPT = "${CLAUDE_PLUGIN_ROOT}/scripts/tldr-hook.py"
REFUSED = {
    "the line that shipped until 0.7.1": f"allowed-tools: Bash(python3 {SCRIPT[:-3]}:*)",
    "the script run directly": f"allowed-tools: Bash({SCRIPT}:*)",
    "a list": f'allowed-tools:\n  - Bash(python3 "{SCRIPT}" status *)',
    "a list that is not indented": f"allowed-tools:\n- Bash({SCRIPT} status *)",
    "a second entry on the accepted line": f"allowed-tools: Bash(claude plugin:*) Bash({SCRIPT}:*)",
    "a second entry on a line under it": f"allowed-tools: Bash(claude plugin:*)\n  Bash({SCRIPT}:*)",
    "a second entry after a blank line": f"allowed-tools: Bash(claude plugin:*)\n\n  Bash({SCRIPT}:*)",
    "any python3": "allowed-tools: Bash(python3 *)",
    "every command": "allowed-tools: Bash",
    "a quoted key": '"allowed-tools": Bash',
}
# What one hook says in place of the shipped entry, and a word of the reason that is given.
HOOKS = {
    "the script as the command, as until 0.7.1": ({"command": SCRIPT, "args": []}, "name the interpreter"),
    "a shell string": ({"command": f"python3 {SCRIPT}", "args": None}, "name the interpreter"),
    "no args": ({"args": None}, "has the args None"),
    "empty args": ({"args": []}, "has the args []"),
    "a name that does not fit python3": ({"args": [SCRIPT[:-3]]}, "has the args"),
    "an inline program": ({"args": ["-c", "print()"]}, "has the args"),
    "a file outside the plugin": ({"args": ["${CLAUDE_PLUGIN_ROOT}/../x.py"]}, "has the args"),
    "a word after the file, which would mute everybody": ({"args": [SCRIPT, "off"]}, "and nothing more"),
    "no timeout": ({"timeout": None}, "no timeout"),
    "a timeout that is no number": ({"timeout": True}, "no timeout"),
    "a timeout of nothing": ({"timeout": 0}, "no timeout"),
    "another type": ({"type": "prompt"}, "not command"),
}


class PluginCheck(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="telder-plugin-check-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.tree, bin_ = os.path.join(self.dir, "tree"), os.path.join(self.dir, "bin")
        os.mkdir(bin_)
        for tool in TOOLS:
            os.symlink(shutil.which(tool), os.path.join(bin_, tool))
        self.env = {"PATH": bin_, "HOME": self.dir, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
        for part in ("plugin", "scripts"):
            shutil.copytree(os.path.join(ROOT, part), os.path.join(self.tree, part),
                            ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        self.skill = os.path.join(self.tree, "plugin", "skills", "tldr", "SKILL.md")
        for args in (("init", "-q"), ("add", ".")):
            subprocess.run(["git", *args], cwd=self.tree, env=self.env, check=True)

    def check(self):
        return subprocess.run(["sh", "scripts/ci/plugin-check.sh"], cwd=self.tree, env=self.env, capture_output=True, text=True)

    def declare(self, lines):
        with open(self.skill, encoding="utf-8") as f:
            text = f.read()
        self.assertTrue(text.startswith("---\nname: tldr\n"))
        with open(self.skill, "w", encoding="utf-8") as f:
            f.write(text.replace("name: tldr\n", f"name: tldr\n{lines}\n", 1))

    def test_the_tree_as_it_is_passes(self):
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ok: no skill pre-approves a command the directory refuses", r.stdout)

    def test_the_accepted_value_passes_in_any_skill(self):
        self.declare("allowed-tools: Bash(claude plugin:*)")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_the_text_under_the_front_matter_may_speak_of_it(self):
        with open(self.skill, "a", encoding="utf-8") as f:
            f.write("\nallowed-tools: Bash\n")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_everything_else_is_refused_with_the_reason(self):
        with open(self.skill, encoding="utf-8") as f:
            before = f.read()
        for what, lines in REFUSED.items():
            with self.subTest(what):
                with open(self.skill, "w", encoding="utf-8") as f:
                    f.write(before)
                self.declare(lines)
                r = self.check()
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("plugin/skills/tldr/SKILL.md: ", r.stderr)
                self.assertIn("docs/decisions/0003-", r.stderr)

    def test_a_hook_on_another_event_or_none_is_refused(self):
        path = os.path.join(self.tree, "plugin", "hooks", "hooks.json")
        with open(path, encoding="utf-8") as f:
            groups = json.load(f)["hooks"]["MessageDisplay"]
        for events in ({"MesageDisplay": groups}, {"MessageDisplay": groups, "Stop": groups}, {"MessageDisplay": []}, {}):
            with self.subTest(sorted(events)):
                with open(path, "w", encoding="utf-8") as f:
                    json.dump({"hooks": events}, f)
                r = self.check()
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("the plugin is one hook, on MessageDisplay", r.stderr)

    def test_a_hook_that_starts_another_way_is_refused_with_the_reason(self):
        path = os.path.join(self.tree, "plugin", "hooks", "hooks.json")
        with open(path, encoding="utf-8") as f:
            before = f.read()
        for what, (change, reason) in HOOKS.items():
            with self.subTest(what):
                manifest = json.loads(before)
                hook = manifest["hooks"]["MessageDisplay"][0]["hooks"][0]
                hook.update(change)
                for key in [k for k, v in hook.items() if v is None]:
                    del hook[key]
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(manifest, f)
                r = self.check()
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("plugin-check: plugin/hooks/hooks.json ", r.stderr)
                self.assertIn(reason, r.stderr)


if __name__ == "__main__":
    unittest.main()
