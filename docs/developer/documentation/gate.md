# Run the gate

```sh
make docs-check        # python3 scripts/ci/docscheck.py check: one finding per line, then the summary; exit 1 on any
make docs-generate     # rewrite docs/developer/reference/make-targets.md from the Makefile's ## lines
```

The gate is `scripts/ci/docscheck.py`, offline, nothing outside the repository and the standard library, a second.
The one program it runs is `git`, to read the ADRs as the default branch has them for the `decisions` check.
`tests/test_docscheck.py` runs it inside `make test` against the repository and against a copy of the tree with
each violation planted, so the gate is proven able to fail; `make push` therefore runs it before every commit,
CI's `fast` job runs it as a step, `scripts/release-prep.sh` runs it as a precondition, and `release.yml` runs it
as a guard before publishing.

| Check | Fails when |
| --- | --- |
| `readme` | `README.md` has more than one H2, a heading below H2, or its persona list is not exactly the three roots in order |
| `persona` | a persona root lacks the `If you want to` table, a row names something that is not a topic root, a topic has no section or no row, a section has more than two sentences, or a topic directory has no `README.md` |
| `topic` | a topic root lacks the table, an action has no `Details:` line or no row, a row names no action, an action section is over 20 lines, or a page beside the README is named by no `Details:` line |
| `links` | a relative link or `#anchor` in `README.md`, `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md`, `SECURITY.md`, `plugin/README.md` or `docs/**` does not resolve; an `@import` in `CLAUDE.md` names no file |
| `reach` | a page under `docs/` is reachable from `README.md` by no chain of links |
| `skills` | a `plugin/skills/*/SKILL.md` is not named by path on `docs/agent/in-a-session/skills.md`, or a `.claude/skills/*/SKILL.md` (the repository's own skills) is not linked from `docs/agent/repository/conventions.md`; a link to a skill that was removed fails `links` |
| `agent` | a file under `docs/agent/repository/` is not imported by `CLAUDE.md` or not linked from `AGENTS.md` |
| `options` | a `userConfig` key of `plugin/.claude-plugin/plugin.json` is not in `docs/user/configure/options.md` or not in `plugin/README.md` |
| `make` | `docs/developer/reference/make-targets.md` differs from what `make docs-generate` writes |
| `changelog` | the manifest pins a version (not `0.0.0`) with no `## [<version>]` section in `CHANGELOG.md` |
| `decisions` | an ADR under `docs/decisions/` is not named `NNNN-short-title.md`, reuses a number, does not start `# NNNN. `, has no valid Status (Proposed is not one), no Date or no Supersedes line, or no `## Decision` section or an empty one, names a superseding ADR that does not exist or the ADRs that supersede a part out of order, is not listed under "The decisions" in `docs/decisions/README.md`, or carries a misplaced or misspelt Corrected entry; and, where the tree is a git repository, an ADR that has landed on the default branch differs from its text there beyond its Status line without a new Corrected entry, in its title, another header line or its Decision section, or is gone from the tree (a link's target may change; one of two ADRs that landed under one number may be renumbered; an ADR a branch added may be revised until it merges) |

External links are never checked: a site going down is not a bug in this repository. Markdown inside fenced code
blocks and inline code is ignored. A link may wrap over the lines of its paragraph or list item, and is read as one.
An anchor matches a heading by GitHub's slug rule, and by letters and digits
alone when a dialect differs.

A finding reads `docs-check: <check>: <path>: <what>`; fix the page it names. The planted violations in the test
are the catalogue of what each check catches.
