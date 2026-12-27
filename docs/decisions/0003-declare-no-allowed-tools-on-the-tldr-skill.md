# 0003. Declare no allowed-tools on the /tldr skill

- **Status:** Accepted
- **Date:** 2026-12-27
- **Supersedes:** none

## Context

The `/tldr` skill has Claude run the plugin's own script, `tldr-hook`, in the session's shell. A skill can name commands
in its `allowed-tools` line, and Claude Code then runs them without asking. Until 0.7.1 the skill had such a line for the
script: `Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tldr-hook:*)`.

Anthropic's plugin directory refuses that line, with the finding "Pre-approves broad shell access in allowed-tools". The
other findings about code that runs on the user's machine say that such code is accepted from a Verified organization.
This one does not go away with that, by the directory's own words: from a Verified organization too, a script run by
another interpreter "can still count as broad", and what passes is the plugin's own shell script run with `bash`, because
the directory "reads shell scripts only". The owner wants the directory to serve the current release (work item 646).

The line did not do its work either. It names the script's path without quotes and the skill's command has the path in
quotes, and Claude Code does not match the two: in the modes that ask, the user was asked all the same.

## Decision

1. **The `/tldr` skill declares no `allowed-tools`.** The user's permission mode and settings alone decide whether Claude
   may run the script for `/tldr`: in auto mode Claude Code's own check does, and in the modes that ask, the user is asked
   unless their settings allow the command.
2. **The `update` skill keeps `Bash(claude plugin:*)`**, which the directory does not count as broad.
3. **`make plugin-check` holds an allow-list** of `allowed-tools` values under `plugin/skills/`, with that one value in
   it. A new value is first put to the directory's validator on a throwaway branch, and is added when it passes.

## Alternatives considered

- **Name the script's five subcommands**, through `python3` with the path in quotes. It takes the question away in Claude
  Code. The directory refuses it in the same words.
- **Run the script directly**, with no `python3` in the line or the command, with and without the subcommands named. The
  same: no question in Claude Code, refused by the directory.
- **A shell script that starts the Python one**, named as `Bash(bash ${CLAUDE_PLUGIN_ROOT}/<file> *)`, the form the
  directory's finding suggests. Not measured. It is a new file in a plugin that is one script by its first invariant, and
  the directory could read the wrapper and still not what it starts. It is left to the owner as a later
  choice, if the question turns out to be a nuisance.
- **Keep the line and appeal the finding.** One appeal is open. The rule is written down and the finding says what passes,
  so there is nothing to appeal; and the line did nothing.
- **Refuse in `plugin-check` only the entries that name the plugin's folder.** `Bash(python3 *)` or a bare `Bash` would
  pass it and is broader still.

## Evidence

All of 2026-12-27, on throwaway branches that were `master` at `9e39de3` plus one change. The directory's validator was
run on each branch with nothing saved. In Claude Code 2.1.358 on macOS each form was loaded in a nested `claude -p` in
manual mode (`default` in the settings, and not the mode people get by default) with no settings, so the skill's line was
the only permission there was; `/tldr status` and `/tldr instructions` were run with each, at least once.

| The `/tldr` skill's `allowed-tools` | The directory's "broad" finding | Claude Code, manual mode |
| --- | --- | --- |
| through `python3`, path not quoted (0.7.1) | refused | asks, 4 runs of 4 |
| none | gone | asks |
| through `python3`, path not quoted, subcommands named | not validated | asks |
| through `python3`, path quoted, subcommands named | refused | does not ask |
| the script directly | refused | does not ask |
| the script directly, subcommands named | refused | does not ask |

With no line on `/tldr`, the update skill's `Bash(claude plugin:*)` draws only the finding that a Verified organization
settles, and naming its three commands one by one changes nothing in that. With no line on either skill that finding is
gone too. AppShapes was not Verified on that day, so no validation was run as a Verified organization: what is said of one
here is the directory's word.

QA ran 0.7.1's line on other versions the same day, in `claude -p` in manual mode with no user settings. Real models
typed the skill's command with its quotes in 16 runs of 16, on 2.1.358 with three models and on seven versions from
2.1.348 to 2.1.357, and each needed approval. With a stand-in for the model that types the command word for word,
`/tldr status`, `off` and `on` needed approval on 2.1.285, 2.1.305, 2.1.330 and 2.1.358. A command typed without the
quotes did match the line.

In auto mode, which a fresh configuration of 2.1.358 opens in, QA saw no question with either skill: 0.7.1's ran in 4 runs
of 4, and the skill without the line ran `status`, `off`, `on`, `instructions` and a plain `/tldr`. In manual mode and in
accept-edits mode Claude Code asks. The prompt of an interactive session offers Yes, "Yes, and don't ask again for:
python3 *", a switch to auto mode, and No. The second choice approves every `python3` command, not Telder's alone.

## Consequences

- One of the four findings that refuse a new version is mended. The other three wait for the organization's Verified
  status, which a person at Anthropic decides.
- In manual and accept-edits mode a user of `/tldr` is asked before the script runs, or allows the command in their own
  settings. In auto mode no run showed a question. The automatic summaries run as a hook and never ask.
- The prompt's second choice is wider than Telder needs, so the user page advises a plain Yes.
- Where a model leaves the quotes out, the old line did match, and in the modes that ask the question is new. No run
  showed a model that does.
- The allow-list has to be widened by hand for a new skill that pre-approves a command, after a measurement.
- Revisit if the directory learns to read Python, or if users say that the question gets in their way.

## References

- Work item 646 on the Brigade Board, with the directory's findings as printed.
- `.context/plans/directory-submission-2026-09-30.md`, the record of the submission.
- [The directory rule file](../agent/repository/directory.md), and check 10 of `scripts/ci/plugin-check.sh` with
  `tests/test_plugin_check.py`.
- Claude Code's documentation of the field: <https://code.claude.com/docs/en/skills>, "Pre-approve tools for a skill".
