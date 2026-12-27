# 0001. Record decisions as ADRs in the repository

- **Status:** Accepted
- **Date:** 2026-12-27
- **Supersedes:** none

## Context

Until this ADR, Telder kept its decisions in three places: lines in the rule files `CLAUDE.md` imports, the build
record `.context/plans/telder-build-2026-09-30.md` ("the record of every measurement and decision", as the
conventions rule file calls it), and the dated record pages beside it, one for a feature. Each says what was
decided, among the measurements and the account of the work. None has a fixed place for the alternatives that
lost, and a reader has to know which record to search.

Cavalry and muster, two other repositories of the same team, record each decision as an ADR in `docs/decisions/`
(Cavalry's ADR 0001, 2026-10-10). On 2026-12-27 Cavalry held 198 ADRs and muster 23.

Work item 302 of the team's Brigade Board asked whether work items on the board should replace those ADRs. The
owner ruled on 2026-11-13, in answers recorded on work items 302 and 307:

1. A clone alone must still say why a decision was made: "I love the ADR method...and I hope to get all appshapes
   repos not already using it to use it."
2. An ADR is written in the repository. The board carries a decision until it is accepted.
3. All five repositories are covered: Cavalry and muster, which have the method, and brigade, telder and
   appshapes-www, which adopt it (work items 309, 310 and 311).
4. An ADR file is never Proposed: "It goes." A decision that still waits lives on the board alone.

Two facts weighed. The board is kept on the members' machines and on the team's Brigade server: it is in no clone
and CI cannot read it. And this repository is public: its listing in Anthropic's plugin directory points readers
at it.

Brigade adopted the method on 2026-11-13 (its ADR 0001, work item 309), and three later ADRs of its own changed
parts of it: who closes an ask (its ADR 0002), how a Status names more than one superseding ADR (its ADR 0009),
and the form a decision has on the board (its ADR 0071, 2026-12-25). Telder's adoption was built on 2026-11-13 too
and then waited, on the owner's word, until 2026-12-27. This ADR takes the method as Brigade has it on that day:
the same rules, and the same check, ported to this repository's documentation gate.

## Decision

Telder records a decision as an ADR, from this one on.

1. **One decision, one file**: `docs/decisions/NNNN-short-title.md`, copied from `0000-template.md`, numbered in
   order, listed in `docs/decisions/README.md`, and written in the same change as the code, the rule or the page
   it explains.
2. **A file is never Proposed.** Its Status is `Accepted`, `Accepted; superseded in part by NNNN`,
   `Superseded by NNNN` or `Rejected`. An ADR that is superseded in part names every ADR that supersedes a part of
   it, each once, the lowest number first: `by 0002`, `by 0002 and 0009`, `by 0006, 0007 and 0008`. A decision
   that waits on someone (the owner's own hand, another session, evidence not yet measured) is a work item on the
   Brigade Board tagged `decision` beside `telder`: the question, the options and the evidence in the template's
   sections, and the ruling as a decision on it. The owner's ruling is asked for with `brigade decision`, naming
   that work item, so that the question stands on it. The answer is written there too, in the owner's words and
   as the owner's; the owner's own answer on the board closes the ask, and one that came another way is written
   and the ask closed from the asker's side. The commands are in
   [the conventions rule file](../agent/repository/conventions.md). Once it is ruled, the ADR lands with the
   change, its References name the work item, and the work item's landing comment names the ADR. A decision a
   session makes on its own inside a work item needs no work item of its own: its ADR lands in that work item's
   change.
3. **An ADR on `master` keeps its text.** Its Status line changes when a later ADR supersedes it. A statement of
   fact that was wrong when it was written (a date, a count, a citation, who decided something) may be corrected
   in place, and each correction adds a dated `- **Corrected:**` entry to the header that says what was wrong.
   The title, the other header lines and the Decision section never change. A change of mind is a new ADR that
   supersedes the old one. An ADR is never removed or renamed, with one exception: when two ADRs have landed
   under one number, one of them takes the next free number and changes nothing else. A link in it is repointed
   when the page it names moves: a link's target is not part of the text.
4. **An ADR is required** for a change to an invariant in `docs/agent/repository/invariants.md`, to what the
   listing says leaves the user's machine (`plugin/README.md`, "What leaves your machine, and where it goes"),
   and to an option's default, which changes for every user. It is encouraged for anything a newcomer would ask
   "why" about.
5. **No backfill.** The decisions made before this ADR stay in the records where they were written. An ADR may
   cite them.
6. **A decision is written once.** The build record and the dated record pages hold the measurements and the
   account of the work, and a rule file states the rule. From this ADR on, each names the ADR by its number
   instead of retelling its reasons.
7. **The documentation gate holds what a check can** of points 1 to 3 (`make docs-check`, the `decisions` check):
   an ADR's name, number, title line, header lines and Decision section, its place in the index, and that a landed
   ADR keeps its text.

## Alternatives considered

- **Keep the records as the only place.** Lost: the reasons stay among the measurements, the alternatives go
  unrecorded unless a record happens to keep them, and it is not what the owner asked for.
- **Keep decisions on the board alone** (work item 302's third option). Lost on the owner's first answer: a clone,
  CI and a reader of this public repository would not see them. A decision has a form of its own on the board since
  2026-12-25, but any member's machine can write one in anybody's name (brigade's ADR 0071).
- **Write the ADR on the board and export it into the repository.** Set aside on the owner's second answer: it
  needs an export that the board does not have. It can be added later without undoing this.
- **Spell out the board's commands in the Decision section**, as brigade's ADR 0001 does. Lost: the section never
  changes, and those commands changed twice in the six weeks after brigade's ADR 0001, each time by a new ADR (its
  ADRs 0002 and 0071). A rule file can follow a command as it changes.
- **Keep Proposed as a Status of a file.** Lost on the owner's fourth answer: one place for a pending decision is
  simpler than two.
- **Allow nothing but the Status line to change**, Cavalry's rule. Lost to muster's ADR 0018, which the owner
  chose on 2026-11-13 after a wrong fact was found in an accepted ADR there: without a correction the wrong fact
  stays for good with nothing to tell a reader it is wrong.
- **Rewrite the past decisions as ADRs.** Lost: they were written at the time in another form, and restating them
  after the fact risks getting wrong who decided what and why.
- **Have the gate refuse a change that needs an ADR and has none.** Not built. A check can only watch files, and
  the files point 4 names also change for reasons that need no ADR (a wording fix, a note added to an
  invariant). Point 4 is held by the agent review before a push.
- **Rules of this repository's own, or a check written afresh.** Lost: the repositories of one team read more
  easily under one method, and brigade's check had been through two agent reviews before it landed and has been
  in use there since 2026-11-13.

## Evidence

- The counts of Cavalry's and muster's ADRs were taken on 2026-12-27 in their trees on `master` (Cavalry's
  079e6dc5, muster's 01c196a): the numbered files in `docs/decisions/` without the template.
- The `decisions` check is proven able to fail in `tests/test_docscheck.py`: one planted violation at a time
  against a copy of this tree, and, for the history, against copies that are git repositories with a planted ADR
  committed, on a branch and landed.
- The check is a port of `internal/docscheck/decisions.go` in `github.com/appshapes/brigade` as of its commit
  66a57cd2, the last one to change that file as of 2026-12-27. Brigade's execution log (row P96-1) lists what two
  agent reviews found in the check before it first landed.
- The agent review of the port found four faults that brigade's check had too on that day, each reproduced on a
  planted copy before it was mended here. A link whose words are inline code could not be repointed. An ADR
  with an empty Decision section, or with no Date or Supersedes line, could land and then not be repaired. Both of
  two ADRs under one number could be renumbered, so that nothing was left under it. And a clone that shares no
  commit with the default branch held an ADR against itself and passed.
- What the check does in the clones CI makes was run on 2026-12-27 with git 2.55.0, in clones shaped as
  `actions/checkout` makes them. In a pull request's clone of one commit there is no default branch to read, and
  an edit to a landed ADR's Decision section passed; with the whole history it failed. On a push to `master` the
  depth changed nothing.

## Consequences

- Easier: finding why a rule is the way it is, with what was rejected; and telling a pending decision from a
  made one, since the first is a work item and the second is a file.
- Harder: a change that point 4 names carries a writing step.
- To maintain: the `decisions` check, which runs `git` to read what has landed, and which is a second copy of
  brigade's, to be kept in step with it by hand, the four mended faults apart. It holds an ADR against the text the
  default branch has: an edit is refused in the working tree, in a commit not yet on that branch and in a pull
  request, an ADR that a branch added can be revised until it merges, and putting the landed text back always passes.
  For the pull request, `ci.yml`'s job that runs `make docs-check` has to fetch the whole history. Two limits. In a
  tree that is not a repository that half does not run, and in a clone without the default branch it holds an ADR
  against the clone's own last commit. And the gate does not look back: an edit that reached the default branch some
  other way, without passing the gate, is the landed text from then on.
- Revisit when the board gains an export and an accepted state that no member can edit, which would make the
  set-aside alternative cheap; or when a change that needed an ADR reaches `master` without one, which would
  argue for building the refusal into the gate.

## References

- Work items 302, 307 and 310 on the Brigade Board: the owner's answers, in the owner's words, are in their
  comments and descriptions.
- Brigade's ADR 0001 (record decisions as ADRs in the repository), ADR 0002 (close a decision's ask from the
  asker's side), ADR 0009 (name every ADR that supersedes a part in the Status line) and ADR 0071 (give a decision
  its form on the board), Cavalry's ADR 0001 and muster's ADR 0018 (correct a fact in an accepted ADR by editing
  it), in `docs/decisions/` of `github.com/appshapes/brigade`, `github.com/appshapes/cavalry` and
  `github.com/appshapes/muster`.
- `docs/agent/repository/documentation.md` and `docs/agent/repository/conventions.md`, which state the rules;
  `scripts/ci/docscheck.py`, which holds them.
