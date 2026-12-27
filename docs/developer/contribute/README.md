# Contribute

## If you want to

| If you want to | Go to |
| --- | --- |
| commit and push a change | [Commit and push](#commit-and-push) |
| read, add or take to Done the work item the work belongs to | [Take a work item](#take-a-work-item) |
| record a decision, or correct one that is recorded | [Record a decision](#record-a-decision) |

## Commit and push

1. `make push message="<work item>: <Imperative summary>"`, or `/commit <work item>` in Claude Code.
2. `master` only, merges only, never rebase; a merge conflict is resolved in place, never aborted.
3. Plans in `.context/plans/`, scratch in `.ignored/`, named for its work item and removed when it lands.

Details: [Commit and push](commits.md).

## Take a work item

1. The number in a commit message is a work item of the team's Brigade Board, tagged `telder`:
   `brigade work-item list`, `brigade work-item show <n>`, and `brigade work-item add --tag telder --project Telder`
   with the title on stdin.
2. `/work-item-start <n>` in Claude Code takes one from reading it to Done: taken, scope agreed, built, proven,
   reviewed, on `master` with CI green, released when the plugin changes, its scratch removed, the landing comment.
3. A work item is finished when shipped and nothing on it is open: then it moves to Done, unasked. The next release
   closes it.
4. `brigade project show Telder` is what Telder must do. What of it holds is the owner's to say.

Details: [Take a work item](work-items.md).

## Record a decision

1. A decision a newcomer would ask "why" about is an ADR: `docs/decisions/NNNN-short-title.md`, copied from
   `0000-template.md`, listed in the index, in the same change as what it explains.
2. While it waits on someone it is a work item tagged `decision`; ask for the owner's ruling with
   `brigade decision --to <label> --card <work item>`, the question on stdin. A file is never Proposed.
   A ruling given another way is written down with `brigade decision record <work item> --given-by <label>`.
3. On `master` an ADR keeps its text: only its Status line changes, or a wrong fact is corrected under a dated
   `- **Corrected:**` header entry.

Details: [Decisions](../../decisions/README.md).
