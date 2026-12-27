# Documentation: where a page goes, and the gate that holds it

The documentation is one tree for humans and one for agents (card 127,
`.context/plans/documentation-redesign-2026-10-22.md`, the shape of Brigade's card 110).

- **Humans enter at `README.md`**, which has two parts only: the title, description and sample; and the three
  personas, each a link to its root. The roots are `docs/user/`, `docs/developer/` and `docs/agent/`, each a
  `README.md`.
- **A persona root** has an `## If you want to` table whose rows link to the persona's topic roots, then one H2
  per topic: at most two sentences and a link to the topic's `README.md`. Nothing else.
- **A topic root** (`docs/<persona>/<topic>/README.md`) has an `## If you want to` table whose rows link to its
  own action sections, then one H2 per action: the TL;DR (the shortest listing that gets it done, at most 20
  lines) and a `Details:` line linking to the action's page. Every `.md` beside the README is such a page and is
  named by exactly one `Details:` line; a page nothing names fails the gate.
- **A detail page** is the leaf: the details, concise, in one logical order, no mannered prose, no restating of
  the TL;DR. It may link to a reference document instead of repeating it.
- **Reference documents stay where code and manifests name them** and are reached from the tree:
  `plugin/README.md` (the directory listing and the privacy statement `privacyPolicyUrl` names; its headings
  are anchors the manifest and the tree depend on), `SECURITY.md`, `CHANGELOG.md`, the records under
  `.context/plans/`, the ADRs under `docs/decisions/` (below), and the generated
  `docs/developer/reference/make-targets.md`. A directory under a persona that holds reference pages rather than
  a topic is registered in the gate's `REFERENCE_DIRS`.
- **A changelog section opens with who must act** (work item 653, the owner's word of 2026-12-27; Brigade's rule, its
  work item 396: a rule, and no check of `make docs-check`). In `CHANGELOG.md`, the first lines under
  `## [Unreleased]`, and so under every `## [<version>]` after 0.7.0, are `**Who must act**` and one bullet,
  `**User:**`. It says what a user has to do when the release reaches them, or `nothing`: who exactly (an install from
  the directory or from the repository's marketplace, which option), what, before or after the update, by which date
  when one applies, and the entry or the page that has the detail. It holds what must be done and what changes under
  someone unless they act, and never what a release merely offers, which stays in its entries. A change whose entry
  asks something of the user or changes something under them changes that line in the same commit. It stays one bullet
  when several entries do, and names each of them; a line that reads `nothing` says that none does. A developer and an
  agent have their own trees and no line. The lines are read outside the file, because the GitHub release's notes are
  the section and so begin with them. So a link in them is absolute, under
  `https://github.com/appshapes/telder/blob/master/`, and they name an entry by its title and never by a work item's
  number. `make release` opens the new `## [Unreleased]` with them, reading `nothing`, and refuses a section that
  holds no entry beside them. The sections of the releases before have none and are given none.
- **A decision is an ADR** (ADR 0001, work items 302 and 310): one file `docs/decisions/NNNN-short-title.md`,
  copied from `0000-template.md`, with the next number, listed in `docs/decisions/README.md`, in the same change
  as the code, the rule or the page it explains. Its Status is `Accepted`, `Accepted; superseded in part by NNNN`,
  `Superseded by NNNN` or `Rejected`, never Proposed. Once it is on `master` it keeps its text: its Status line
  changes when a later ADR supersedes it (every ADR that supersedes a part is named, the lowest number first:
  `by 0002 and 0009`, `by 0006, 0007 and 0008`), and a fact that was wrong when it was written is corrected in place
  under a dated header entry, `- **Corrected:** YYYY-MM-DD: <what was wrong, and what the ADR says now>`, after
  the Supersedes line and any earlier entry. The title, the other header lines and the Decision section never
  change, and an ADR is never removed or renamed: a change of mind is a new ADR that supersedes the old one.
  Two things are not a change: a link in it is repointed when the page it names moves, and when two ADRs have
  landed under one number, one of them takes the next free number with nothing else changed. Which changes need
  one, and where a decision lives before it is made, is in [conventions.md](conventions.md).
- **Agents enter at `CLAUDE.md`**, whose `@docs/agent/repository/<file>.md` imports load every rule file; a rule
  belongs in one of those files, never in `CLAUDE.md` itself, and every file under `docs/agent/repository/` must
  be imported there and linked from `AGENTS.md`. Inside a session, the plugin's skills are the agent's
  documentation: `docs/agent/in-a-session/skills.md` names each skill by path.
- **The gate** is `make docs-check` (`scripts/ci/docscheck.py`, `tests/test_docscheck.py`), offline, standard library
  only (the one program it runs is `git`, for the ADRs), in `make test`, CI's `fast` job, `scripts/release-prep.sh`
  and `release.yml`. Its rules: the README shape;
  the persona and topic shapes above; every relative link and `#anchor` in the root pages, the listing and `docs/**`
  resolves, and every `@` import in `CLAUDE.md` names a file; every page under `docs/` is reachable from `README.md`;
  every `plugin/skills/*/SKILL.md` is named on the skills page, and every `.claude/skills/*/SKILL.md` is linked from
  the conventions rule file; the rule files' imports and links; every `userConfig` option of
  `plugin/.claude-plugin/plugin.json` named in `docs/user/configure/options.md` and in `plugin/README.md`;
  `docs/developer/reference/make-targets.md` equal to what `make docs-generate` writes from the Makefile's `##` help
  lines; a `## [<version>]` changelog section for the version the manifest pins; and the ADRs (the `decisions`
  check): each one's name, number, title line, header lines and `## Decision` section, its place in the index's list,
  and, read from git, that an ADR which has landed on the default branch keeps its text as the bullet above says,
  whether the edit is in the working tree, in a commit not yet on that branch or in a pull request (a tree that
  is no repository skips that half, and a clone with no default branch has nothing to hold an ADR against, so the
  `fast` job fetches the whole history; an ADR a branch added may be revised until it merges; the gate does not
  look back at what the default branch already did). External links are never checked: a site going down is not a bug
  in this repository.
- **When you change** a `make` target's help line, run `make docs-generate`. When you add or change an option, its
  default changes in three places: the manifest, the options page and the listing. When you add a plugin skill, add
  its row to the skills page; a repository skill, its link in the conventions rule file. When you add a page, name it
  from a `Details:` line. When a procedure changes, change the leaf and the TL;DR together, and the listing where it
  says the same. When a change needs an ADR, write it in the same change and list it in the index.
