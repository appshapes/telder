# 0004. Start the hook through python3, from a file that ends in .py

- **Status:** Accepted
- **Date:** 2026-12-27
- **Supersedes:** none

## Context

Until 0.7.1 `plugin/hooks/hooks.json` named the plugin's script itself as the hook's program:
`${CLAUDE_PLUGIN_ROOT}/scripts/tldr-hook`, with no arguments. The file had no extension, and its first line,
`#!/usr/bin/env python3`, found the interpreter.

Anthropic's plugin directory has two notes about that. The first asks for the interpreter in `command` and the file first
in `args`, and says that on Windows a script named as the program is not meant to start. When only that is done, the
second asks for a file name that fits the interpreter, `.py` for `python3`. Both say: "This is a note, not a refusal; a
later release of the Directory may make it one." The owner wants the directory to serve the current release (work item
646), and its rules had already changed once under a version that it had approved.

## Decision

1. **The hook's `command` is `python3`, and the script is the first of its `args`.** It stays exec form, never a shell
   string.
2. **The script's file is `plugin/scripts/tldr-hook.py`.** The script's name in its usage text and in the pages stays
   `tldr-hook`, and its log prefix stays `tldr:`.
3. **`make plugin-check` holds both**: a hook that starts any other way, or with a further argument, is refused.

## Alternatives considered

- **Leave it until the directory refuses it.** Nothing would change now. A refusal stops every later version, and no
  mail came for any of those refused since October: they were found two months later.
- **Name `python3` and keep the file's name.** Measured: the first note goes and the second comes in its place.
- **A shell script that starts the Python one.** Another file in a plugin that is one script by its first invariant, and it
  needs a shell on Windows.

## Evidence

All of 2026-12-27.

- The directory's validator, on throwaway branches with nothing saved: with `python3` named, one note in place of the
  other; with the file renamed as well, both notes gone and no new finding.
- Two launches of each form in headless Claude Code 2.1.358 on macOS, with a real nested call. All four show the TL;DR; the
  hook took 2.1 and 2.5 s in the old form, 2.1 and 2.6 s in the new.
- The same with no `python3` on `PATH`: with either form the reply is shown whole with no summary, and nothing on the
  screen says so. Only the debug file differs, `env: python3: No such file or directory` before and
  `Executable not found in $PATH: "python3"` now.
- The update, measured by QA on 2.1.358 on macOS, with installs from a git marketplace in throwaway configurations and a
  stand-in for the model. A session on 0.7.1 stayed open while the install moved to the new tree: it went on starting
  0.7.1's file from 0.7.1's folder and showed the TL;DR. After `/reload-plugins`, and in a new session, it started
  `python3` with the new file and showed the TL;DR. Each version had a folder of its own, and at no step were the old
  `hooks.json` and the new file name together. The same from 0.4.2, which the directory serves that day.
- An update while the new files were pushed and not released: "already at the latest version", the install not touched.
- Linux, by QA: a Debian container, arm64, Python 3.11, headless 2.1.358. The TL;DR shows, and without `python3` the reply
  is whole and nothing is printed.
- Not measured: the removal of an old version's folder. Claude Code's documentation says 14 days after the version was
  replaced at the earliest, and never while a session uses it.
- Windows: not measured.

## Consequences

- Nothing changes for a user on macOS or Linux. The script needed a `python3` on `PATH` before, too.
- One known obstacle on Windows is gone. Whether the hook works there is still unknown: it needs a `python3` on `PATH`,
  and no run says so (work item 647).
- A permission rule that a user wrote for the script's file has to name the new file.
- Where the plugin loads in place (`--plugin-dir`, or a marketplace added from a path), a session that runs while the file
  is renamed shows no summary, and no error, until `/reload-plugins`.
- The file keeps its first line and its mode, so that a person can run it by hand. The hook needs neither.

## References

- Work item 646 on the Brigade Board, with the directory's notes as printed; [ADR 0003](0003-declare-no-allowed-tools-on-the-tldr-skill.md),
  made in the same work.
- [The invariants rule file](../agent/repository/invariants.md), "The hook script", and check 5 of
  `scripts/ci/plugin-check.sh` with `tests/test_plugin_check.py`.
- Claude Code's documentation, <https://code.claude.com/docs/en/plugins/loading>: "Updates during a running session" and
  "Cleanup of previous versions".
