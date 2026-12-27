# Commit and push

Telder is developed on `master`: merges only, never rebase, and every commit goes through one chain:

```sh
make push message="127: Redesign the documentation around three personas"
```

`make commit` pulls (`git pull --no-rebase --no-edit`, a plain merge whatever git's configuration says), runs the
tests (the documentation gate among them) and `plugin-check`, stages **every** working-tree change
(`git add --verbose :/ .`) and commits; `make push` adds the push. In a shared checkout, check `git status` first:
another session's edits are staged too.

With nothing to commit, `make push` needs no message: it says so and pushes what the branch is ahead of origin by, a
merge you concluded or a push that was refused. With nothing ahead either, it says there is nothing to push. Both end
well, and the tests run first in both.

**A merge conflict** is resolved where it happens, by whoever hit it: keep what both sides meant, run the gates, and
say in the merge's commit message which files conflicted and how each was resolved. Never `git merge --abort` to
escape one, never a rebase or a force-push to resolve one. When what a side meant cannot be told from the code, its
commits and its work item, ask whoever wrote it, and leave the merge in progress meanwhile. The steps, for a pull
that conflicts and for one that refuses because local changes would be overwritten, are in one place, the rule file:
[Conventions](../../agent/repository/conventions.md). Follow its stash steps to the letter: a `git stash drop` too
many drops somebody's parked work, with no error. A Claude Code session follows the rule on its own and asks you
only when it cannot tell what a side meant.

- **The message** is `<work item>: <Imperative summary>`, the number being the Brigade Board work item the work
  belongs to ([Take a work item](work-items.md)). `/commit <work item>` in Claude Code writes the message from the
  diff, prints the command and runs the chain without asking; it refuses without a numeric work item and stops
  for anything in the diff that looks like a secret.
- **Plans** go in `.context/plans/`, **scratch** in `.ignored/` (gitignored); never a stray file in the root. A
  piece of work that lands appends its lines to `.context/plans/handoff-2026-09-30.md`, the state of the work,
  and a feature gets a dated record page beside it ([Evidence](../evidence/README.md)).
- **Scratch ends with its work item.** It is named for the work item's number and removed when the work item
  lands, and nothing may depend on a path in `.ignored/`: the rule is in
  [Conventions](../../agent/repository/conventions.md).
- **Shell** goes through shellcheck 0.11.0, CI's version, before a push ([Run the gate](../build-and-test/gates.md)).
- **Every push is a submission.** Anthropic's directory scans each commit on `master`, so a change under
  `plugin/` passes the whole gate first ([Change the listing](../change/listing.md)).
- **Documentation** moves with the change: a changed procedure changes its leaf and its TL;DR; a new `make`
  help line runs `make docs-generate`; a new option gets its row on two pages; a change the user sees gets
  its `[Unreleased]` entry, and one that asks something of the user or changes something under them also changes the
  `**User:**` line above the entries ([Documentation](../documentation/README.md)).
