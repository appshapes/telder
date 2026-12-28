# 0002. Close finished work with a release, and write the release on the board

- **Status:** Accepted; superseded in part by 0005
- **Date:** 2026-12-27
- **Supersedes:** none

## Context

Until this ADR Telder's rule was that a finished work item moves to Done and that a session never closes it:
"closing is the owner's word". Nothing said when the owner would, so finished work stayed on the lists.

On 2026-12-27 the owner gave Telder a project on the team's Brigade Board: "I want Telder to have a project on
`appshapes` board, like Brigade and Cavalry do." The project holds what Telder must do as requirements, a mark on each
that says whether it holds, the releases, and the roadmap. The board can say which finished work a release carried, and
that work then leaves the lists with no close.

The owner was asked the same day who closes finished work that ships nothing, and chose Brigade's rule: "Done is not
closed; a Telder release closes the Done work items it carried and those that ship nothing, and `brigade release publish
Telder <version>` becomes a step of the release; outside a release, closing stays the owner's" (decision 280a53ca on work
item 645). The choice turned down was to leave every close to the owner.

Then the question was put for a roadmap item, which that ruling does not name. The owner: "Would aligning roadmap
handling to Brigade's rule cause issues for Telder development? If not then I would prefer consistency." It causes none
on one condition, that every part of a goal has a work item under it (decision 1fca80c6 on work item 645).

Two facts weighed. A Telder release is a tag pushed from a developer's machine and published by a workflow, and a
workflow's runner has no board. And which work a release carries is written in words, in each work item's landing comment.

## Decision

1. **A finished work item moves to Done and stays open there until a release of Telder.** Its landing comment says in
   words that a release carries its work, the one it was shipped in or the next, or that nothing ships.
2. **Whoever cuts a release writes it on the board** once it is published: the release, the finished work it carried,
   and that it is out. It carried only work that is in its tag. That work leaves the lists with it. The finished work
   that ships nothing is closed then too. Work that also waits on another repository's release stays.
3. **A roadmap item is closed at a release** when nothing of it is left on the lists and every work item under it is
   closed or went out with a release. Every part of a goal has a work item under its roadmap item. When a part has none,
   the owner is told and the roadmap item stays open until they have answered.
4. **Outside a release, closing is the owner's word**, for a work item and for a roadmap item.
5. **What holds is the owner's to say.** A session marks and confirms no requirement of its own accord, not even when
   the work for it is done or its release is out. Every question that the board asks about a requirement goes to the
   owner as it stands. When the owner has answered, a session writes that answer on the board as the owner's. No release
   waits for one.
6. **The release command prints the board's step at its end and runs none of it.** It needs no board and no `brigade`.

The rule is in [the conventions rule file](../agent/repository/conventions.md).
The commands are in [the release page](../developer/release/cut-a-release.md).

## Alternatives considered

- **Leave every close to the owner**, the rule until now. Turned down by the owner. Finished work waits on the lists for
  a word that nothing asks for.
- **Close a work item when it moves to Done.** Brigade's owner, who is Telder's, judged on 2026-12-13 that Done has a use
  of its own: it shows what is finished and waits for a release (Brigade's ADR 0046).
- **Have the release command run the board's step.** It would have to judge from a landing comment what the release
  carries, and a wrong close is quiet. It would also run too early: when the command ends the workflow has not published
  yet, and the release's own work item is not in Done, over which the board refuses to publish.
- **Have the release workflow run it.** The runner has no board, and giving it one would put a member's credential there.
- **Keep the close of a roadmap item the owner's word**, as a difference from Brigade: a goal with one work item under
  it could close before the goal is reached. Turned down by the owner for consistency. The condition in point 3 answers
  the reason for it, and a close can be undone.
- **Name the release on the board when a work item lands.** The version is chosen when the release is cut, and the board
  refuses a release it does not have. The landing comment says it in words instead.
- **Repeat the commands in this ADR.** Its Decision never changes, and the board's commands do.

## Evidence

- None measured on the team's board: no release has been written there by this step. The first release after this ADR is
  the first real run.
- What the commands do was read from their usage lines (Brigade 0.67.0) and from Brigade's source on its `master` of the
  day (0818f9d0, `internal/harness/commands/release.go` and `project_links.go`): `release publish` is refused while work
  that names the release is not done, and naming work for a release that is out is refused.
- QA rehearsed the commands on a made-up project in the test fixture of the same source, on the same day: naming work for
  a release that the board does not have is refused; a second publish answers "unchanged" and carries nothing more; and
  the questions come in several forms, so the rule is not tied to how a line begins. A publish asks about each
  requirement that holds and that the carried work serves, so nearly every release will ask something. The board does not
  hold point 3: it closed a goal with a work item still open in Done, with no warning, and its roadmap listing shows the
  two cases alike. The page of the roadmap item tells them apart.
- `tests/test_release_prep.py` runs the release script to its end against a bare repository on the same machine, with no
  `brigade` on `PATH`, and with one that records any call: there is none.

## Consequences

- Done shows what is finished and not yet released, and the project's page says what each release carried.
- The owner gets a message with the board's questions after nearly every release. Unanswered, they stay on the project's
  page.
- Whoever cuts a release reads the landing comments of the work in Done. No gate checks that the step was done: a release
  that skips it leaves the work for the next one.
- Work that ships nothing stays in Done until a release, however long that is.
- Telder writes the publish step into its release page before Brigade does. Brigade's page says, on this day, that the
  first release after its project has its releases will write it. When Brigade's does, the two are to be compared.
- A goal closes only as well as its work items cover it, which a person or a session has to read. No gate checks it.
- Revisit if releases become so rare that Done fills with work that ships nothing, or if the board learns to read which
  release carries a work item without a person.

## References

- Work item 645 on the Brigade Board, with the owner's rulings (decisions 280a53ca and 1fca80c6), and the project
  Telder there.
- Brigade's ADR 0046 (a release closes the Done work items it carries) and ADR 0070, points 3 and 6 to 8 (keep a project's
  PRD on the board, apart from its roadmap), in `docs/decisions/` of `github.com/appshapes/brigade`.
- `scripts/release-prep.sh`, which prints the step; `.claude/skills/work-item-start/SKILL.md`, which follows it.
