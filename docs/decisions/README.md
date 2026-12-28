# Decisions

Telder records a decision that a newcomer would ask "why" about as an ADR, an architecture decision record: one
file per decision, numbered, with the alternatives that lost and the evidence, and never rewritten once it is on
`master`. [ADR 0001](0001-record-decisions-as-adrs.md) is the decision to work this way and says why. The rules an
agent follows are in [documentation.md](../agent/repository/documentation.md) and
[conventions.md](../agent/repository/conventions.md); `make docs-check` holds them.

## The decisions

- [0001. Record decisions as ADRs in the repository](0001-record-decisions-as-adrs.md)
- [0002. Close finished work with a release, and write the release on the board](0002-close-finished-work-with-a-release.md)
- [0003. Declare no allowed-tools on the /tldr skill](0003-declare-no-allowed-tools-on-the-tldr-skill.md)
- [0004. Start the hook through python3, from a file that ends in .py](0004-start-the-hook-through-python3.md)
- [0005. Keep the next release on the board, and put landed work into it](0005-keep-the-next-release-on-the-board.md)

## Record a decision

1. **While it waits on someone**, it is not a file. A decision that waits on the owner's own hand, on another
   session or on evidence not yet measured is a work item on the Brigade Board tagged `decision` beside `telder`:
   the question, the options and the evidence in the sections of [the template](0000-template.md), and the ruling
   as a decision on it. Ask for the owner's ruling with
   `brigade decision --to <the owner's roster label> --card <work item>`, the question on stdin, which writes it
   on the work item too. An answer that the owner gives on the board closes the ask. When it came another way, the
   asking session, or another session of the member who asked, closes it with
   `brigade decision --close <the ask's id> --given-by <the owner's roster label>`, the owner's words on stdin,
   which writes the answer on the work item; a session of another member that receives the answer tells the asker.
   A ruling that nobody asked for that way is written down with
   `brigade decision record <work item> --given-by <label>`, a `question:` line and an `answer:` line on stdin,
   the answer in the words it was given in.
2. **Once it is decided**, copy the template to `NNNN-short-title.md` with the next number, the title in the
   imperative, and write it in the same change as the code, the rule or the page it explains. Until it is on
   `master` it can still be revised, on a pull request's branch too. Its Status is
   `Accepted` (or `Rejected`, for a decision ruled against that a newcomer would still ask about); a file is never
   Proposed. Its References name the work item it was carried by or made in.
3. **List it** under "The decisions" above, by its number and title.
4. **Land it** with the change. The work item's landing comment names the ADR.

A decision a session makes on its own inside a work item needs no work item of its own: its ADR lands in that work
item's change.

## Change one that is on master

An ADR keeps its text. What can still change:

- **Its Status line**, when a later ADR supersedes it: `Superseded by NNNN`, or `Accepted; superseded in part by
  NNNN` when only part of it is replaced. When more than one ADR has replaced a part, the line names each once,
  the lowest number first: `by 0002 and 0009`, `by 0006, 0007 and 0008`. A change of mind is always a new ADR.
- **A fact that was wrong when it was written** (a date, a count, a citation, who decided something): correct it
  in place and add one entry to the header, after the Supersedes line and any earlier entry:
  `- **Corrected:** YYYY-MM-DD: <what was wrong, and what the ADR says now>`, continued on lines indented two
  spaces when it is long. Earlier entries stay as they are.

The title, the other header lines and the Decision section never change, and an ADR is never removed or renamed.
Two things are not a change. A link is repointed when the page it names moves: a link's target is not part of an
ADR's text, its words are. And when two ADRs have landed under one number, one of them takes the next free number,
in its file name and its title line, with nothing else changed.

## What the gate holds

`make docs-check` (the `decisions` rule) fails when an ADR is not named `NNNN-short-title.md`, reuses a number,
does not start `# NNNN. `, has no valid Status, no Date or no Supersedes line, has no `## Decision` section or an
empty one, names a superseding ADR that does not
exist or names the ADRs that supersede a part out of order, is not listed under "The decisions" above, or carries
a Corrected entry that is misspelt or outside the header. Where the tree is a git repository it also compares each
ADR with its text on `master` as the tree has it, and fails when a landed ADR has changed beyond what the section
above allows, or is gone from the tree: in the working tree, in a commit that is not on `master` yet, or in a pull
request. Putting the landed text back always passes. The gate does not look back at what `master` already did, and
a clone that has no `master` (a pull request's, one commit deep) gives it nothing to compare with, so CI's `fast`
job fetches the whole history. A clone that has `master` and shares no commit with it is a failure.
