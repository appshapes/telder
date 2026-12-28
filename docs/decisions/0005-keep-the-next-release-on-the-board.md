# 0005. Keep the next release on the board, and put landed work into it

- **Status:** Accepted
- **Date:** 2026-12-27
- **Supersedes:** 0002, in part: the first sentence of its point 2, and of its point 1 that every finished work item
  stays open until a release

## Context

The page of a project on the Brigade Board says which release is out and which comes next, and with which work. It reads
the releases on the board. Telder wrote a release there only after it was published (ADR 0002, point 2), so the page never
had a next one, and nobody could see there what was waiting to go out.

On 2026-12-27 the owner lost track of which version of Brigade was getting ready. They were asked whether a rule should
keep that line current, and answered: "Option 1, but the rule should exist for all `appshapes` repos (except Muster,
which is not going to be maintained)" (decision d1e1e307 on the project Brigade). Option 1 is that whoever cuts a release
enters the next one as to come, and that a landing puts its work item into the release that carries it.

ADR 0002 had turned down naming the release at the landing, because the board refuses a release that it does not have and
the version is chosen at the cut. With the next release on the board neither holds: it is there to be named, and a rename
gives it another number and keeps the work that is in it.

Work item 646 showed a case that neither ADR 0002 nor the owner's words name. Its change to the plugin went out in 0.7.2
while the work item itself was not finished.

## Decision

1. **The next release stands on the board before it is cut.** Whoever cuts a release publishes it there and then adds the
   next one as one to come, under the next patch number. A cut that takes another number renames that one before anything
   else, and adds no second one.
2. **A landing puts its work item into the release that carries it**, and the landing comment names that release. It is the
   first release whose tag has the last of the work item's commits that changes what the plugin ships, which is anything
   under `plugin/`. A later commit that only writes records or pages does not move it. A work item with no such commit
   goes into none.
3. **A session puts no unfinished work item into a release**, whichever of its commits a release has. What the owner
   planned for a release stays there. When a cut finds it unfinished, the owner is asked where it goes.
4. **Work that is finished after the release that carries it is out is written into that release when it lands, and leaves
   the lists then.** Whoever lands it tells the owner. This is the one way in which a session takes work off the lists
   outside a release. For all else point 4 of ADR 0002 stands.
5. **The cut holds the finished work against the tags** before it publishes: each work item belongs to the first release
   whose tag has it. What landed after the tag goes into the next release and out of this one.
6. **A work item that also waits on another repository's release** goes into that one as well, and leaves the lists when
   both are out.

The rest of ADR 0002 stands. The rule is in [the conventions rule file](../agent/repository/conventions.md). The commands
are in [the release page](../developer/release/cut-a-release.md) and, for a landing, on
[the contributor's page](../developer/contribute/work-items.md).

## Alternatives considered

- **No rule: the leading session enters the next release by hand.** Turned down by the owner. The page is then current
  only while such a session is at work.
- **Leave it as it was.** Turned down by the owner. The page would show the last release only.
- **Put a work item into a release when its first commit is in it.** The board refuses to publish a release that has
  unfinished work in it, so 646 would have stopped 0.7.2.
- **Leave work that is finished after its release in Done until the next cut.** Its release would not show it until then,
  and the next cut could take it for work of its own.
- **Enter the next minor**, as Brigade means to. Brigade adds something in nearly every release. The last two releases of
  Telder were patches, and a wrong guess costs one rename.
- **Have the release command add the next release.** ADR 0002, point 6: it needs no board and runs none of the step.

## Evidence

All of 2026-12-27. Nothing was tried on the team's board.

- Read in Brigade's source (`internal/harness/commands/release.go` and `project_links.go`), and run by QA at v0.68.0 on a
  made-up project in Brigade's own test fixture:
  - `release rename` keeps the work items that name the release. `add` and `rename` refuse a number that is taken.
  - `work-item release` adds a release and takes none away. It is refused for a release that is out.
  - A finished work item in a release of each of two projects stays on the lists when the first is published, and leaves
    them when the second is. The same when it was put into the first with `release carried`, after that one was out.
  - `release carried` is refused for a work item that is not done, and for a release that is not out.
  - `release publish` is refused while a work item in the release is not done. It does not notice a work item whose commit
    is not in the tag. `--unfinished <release>` moves every unfinished work item at once.
- `tests/test_release_prep.py`: the release script prints the rename, the publish and the next patch number in that order,
  and runs no `brigade`.

## Consequences

- The project's page says what comes next and what waits for it, between releases too.
- A landing has one more step, and so has a cut. No gate checks either. Work that was forgotten is found at the cut,
  where the landing comments of the work in Done are still read.
- A landing comment can name a number that a rename changes later. The board shows the new one.
- A work item of the kind of point 4 never waits in Done.
- Revisit the number if most releases come to be renamed.

## References

- Work item 696 on the Brigade Board, and the owner's ruling, decision d1e1e307 on the project Brigade there. Brigade's
  own copy of the rule is its work item 694.
- [ADR 0002](0002-close-finished-work-with-a-release.md), which this replaces in part.
- `scripts/release-prep.sh`, which prints the step; `.claude/skills/work-item-start/SKILL.md`, which follows it.
