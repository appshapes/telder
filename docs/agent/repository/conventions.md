# Conventions: git, commits, work items, plans, names

- **Branch and history.** Work on `master`. Merges only: never `git rebase`, never `git pull --rebase`, never a
  force-push of pushed history. Integrate with `git pull --no-edit`.
- **A merge conflict is the session's to resolve, in place** (the owner's global rule, made this repository's on
  2026-11-13, work item 297; its stash steps corrected by work item 299). A pull conflicts when origin and local
  commits it has not seen change the same lines; `make push` then stops at its pull, with a merge in progress.
  1. Read what each side meant (`git log --merge -p`, and the work items its commits name), keep both, and leave
     no marker; fix as well what the merged tree breaks beyond the markers (a file that merged cleanly but fails
     combined).
  2. Stage the files the resolution touched, and none of the work's own uncommitted changes (where a fix belongs
     in a file that also holds the work's changes, stage the fix's lines alone, `git add -p`), then run the gates
     (`make test plugin-check`, and `make lint` for a shell file) until they pass. They run on the working tree,
     the merge with the work's uncommitted changes: a failure that comes from the unfinished work is the work's to
     fix, not the merge's.
  3. Conclude the merge with a commit that names every file that conflicted and how it was resolved:
     `git commit -m "<work item>: Merge origin/master: <file>: <how>; <file>: <how>"`. No pull works until it is
     concluded.
  4. Push: `make push message="…"` when the work itself is still uncommitted, otherwise `make pull` then
     `git push` (on a clean tree `make push` stops at the commit, with nothing to commit). If origin moved again,
     its new conflict is resolved the same way.

  When the pull refuses with `Your local changes to the following files would be overwritten by merge`, no merge has
  started. Other sessions may share the checkout and its one list of stashes:
  1. Stash the files the refusal names and no others, under a message that is this session's alone:
     `git stash push -m "<work item>: <session>: before the pull" -- <files>`. Where a named file also holds another
     session's edits, settle it with that session first.
  2. `make pull`. If that pull conflicts, resolve it by steps 1 to 3 above before going on: no stash can be popped
     into a merge. A gate that fails there only because part of the work is in the stash is no reason to wait and
     nothing to mend: conclude the merge and pop, and `make push` runs the gates on the whole.
  3. Pop that stash: find it by its message in `git stash list` and name it, `git stash pop stash@{n}`. A stash that
     another session makes moves the numbers, so read the list again right before each command that names one.
  4. Go by what the pop printed:
     - `Dropped`: nothing is left to resolve, reset or drop. Run `make push`.
     - `CONFLICT` and `The stash entry is kept`: it left markers, `Updated upstream` for origin's side and
       `Stashed changes` for the work. Read the two sides with `git stash show -p stash@{n}` and
       `git log -p 'stash@{n}^..HEAD' -- <file>` (`git log --merge` fails here, no merge being in progress), keep
       both, clear the unmerged state of the files that conflicted with `git reset -q -- <files>`, drop that one stash
       with `git stash drop stash@{n}`, and run `make push` with a message that also names each of them and how. A
       file that one side deleted has no markers (`CONFLICT (modify/delete)`): tell from the two sides whether it
       stays, and keep it or delete it.
     - `would be overwritten by merge` and `The stash entry is kept`: a file was edited again since the stash, and
       nothing was applied. Do not reset, drop or push: the stash is the only copy of the work. Settle that edit with
       whoever made it, then pop again.

  Never drop a stash after a pop that dropped its own, and never one whose message is not this session's: it is
  someone's parked work.

  Two kinds of file a refusal can name are not for the stash. Another session's is that session's to settle; for the
  work's own:
  - An untracked file (the refusal says so), which origin has added too: move it to
    `.ignored/<work item>/<its path>`, where `make push` does not stage it, run `make pull`, and carry what it held
    into origin's file by hand.
  - A file the work deleted with `git rm` or renamed with `git mv` (of a rename, the refusal may name either path). Do
    this before any stash, because a stash records the rename as well:
    1. If the work has written a new file at the old path, move that one to `.ignored/<work item>/<its path>`. The
       next step overwrites it without a word, and there is no other copy.
    2. Put the old path back: `git reset -q -- <the paths>`, then `git restore -- <old path>`.
    3. Stash the other files the refusal names, if any, by step 1 above, and run `make pull`.
    4. Carry what origin changed in the old path (`git log -p ORIG_HEAD..HEAD -- <old path>`) by hand into the file
       that holds that text now.
    5. Delete the old path again, or put the new file back there. Then pop the stash, if there is one, by step 3
       above.

  Never `git merge --abort` to escape a conflict, though `git status` offers it, never a rebase or a force-push to
  resolve one. When what one side meant cannot be told from the code, its commits and its work item, ask the
  user at once and leave the merge in progress, never aborted: until it is concluded, no other session in the
  checkout can pull.
- **Commit messages** are `<work item>: <Imperative summary>`, the number being the Brigade Board work item the
  work belongs to. Commit and push through `make push message="<work item>: …"` (pull, test, plugin-check, stage
  every working-tree change, commit, push) or the `/commit <work item>` skill, which is a port of it and runs it
  without asking for approval. `make push` stages everything in the checkout, including another session's edits:
  check `git status` first in a shared checkout.
- **Plans** go in `.context/plans/`; **ephemeral scratch** in `.ignored/` (gitignored) or the session's scratchpad.
  Never a stray file in the repository root. `.context/plans/handoff-2026-09-30.md` is the state of the work
  (append to it when a piece of work lands) and `telder-build-2026-09-30.md` the record of every measurement and
  decision; a feature gets a dated record page of its own beside them.
- **Scratch ends with its work item** (the owner's word of 2026-12-24, work item 593). A work item's scratch in
  `.ignored/` is named for its number: `.ignored/<number>/`, or a name that starts with `<number>-` or
  `<number>.`. Nothing may depend on a path in `.ignored/`, because a new machine starts with it empty: no plan,
  rule, page, script or code comment sends a reader to a file there, and no script needs one that an earlier run
  left; a script may write its output there. What has to outlast the work item is moved out before it lands: a
  check worth running again becomes a test or a script and is committed, a document a person reads goes to
  `.context/plans/` or the tree under `docs/`. Landing removes the rest: each entry by its literal absolute path
  in an `rm` command of its own (no variable, no wildcard, no `cd` first), a git worktree through
  `git worktree remove`. A session removes its own scratch and never another running session's. Build output is
  not scratch.
- **Work items.** Telder's work is on the Brigade Board of the team `appshapes`, which the team's repositories
  share with one sequence of numbers (since 2026-11-13, work item 272); a Telder work item carries the tag
  `telder`. `brigade work-item list` shows the board, `/brigade:work-item <number>` reads or changes one, and
  `brigade work-item add --tag telder`, the title on stdin, adds one in Wanting. `/work-item-start <number>
  [<collaborator session>]` takes one from reading it to Done: read, assigned to the user and moved to Doing, the
  scope agreed, built, proven, reviewed, on `master` with CI green, released when it changes what the plugin
  ships, its scratch removed, the landing comment, moved to Done. In this repository it is the way to start a
  work item, not the plugin's `/brigade:work-item-start`, which knows none of these gates. A work item is
  finished when its done criteria are met and shipped (released, or on `master` with CI green when no release
  carries it; a research or decision work item when its answer is on it) and nothing on it is open. Then comment
  on it with what shipped and move it to Done without being asked. Never close it: closing is the owner's word.
  A comment carries no `Session stamp:` line, because the board records the member and the session. When
  something is still open, say what it is and leave it in Doing; never report a work item as done without having
  moved it. Never put a secret, a credential, a recipient's address or a customer's name on a work item: the
  board is a folder on every teammate's machine. Numbers in commits and records before 2026-11-13 are cards of
  the AppShapes Trello board, which holds no open card; they are history, and the same number on the board can
  be another piece of work.
- **Decisions** (ADR 0001; the file's own rules are in [documentation.md](documentation.md)). An ADR is required
  for a change to an invariant in [invariants.md](invariants.md), to what the listing says leaves the user's
  machine (`plugin/README.md`, "What leaves your machine, and where it goes"), and to an option's default, which
  changes for every user; it is encouraged for anything a newcomer would ask "why" about. A decision that waits
  on someone (the owner's own hand, another session, evidence not yet measured) is not a file: it is a work item
  tagged `decision` beside `telder`, with the question, the options and the evidence in the ADR template's
  sections and the ruling as a decision on it; the owner's ruling is asked for with
  `brigade decision --to <the owner's roster label> --card <work item>`, the question on stdin, which writes it on
  the work item too; an answer that the owner gives on the board closes the ask; when it came another way, the
  asking session, or another session of the member who asked, closes it with
  `brigade decision --close <the ask's id> --given-by <the owner's roster label>`, the owner's words on stdin,
  which writes the answer on the work item (a session of another member that receives the answer tells the asker).
  A ruling that nobody asked for that way is written down with
  `brigade decision record <work item> --given-by <label>`, a `question:` line and an `answer:` line on stdin, the
  answer in the words it was given in. Once it is ruled, the ADR lands with the change it explains, its References
  name the work item, and the work item's landing comment names the ADR. A decision a session makes on its own
  inside a work item needs no work item of its own: its ADR lands in that work item's change. The decisions made
  before ADR 0001 stay in the records where they were written (no backfill). A decision is written once: the
  build record and the dated record pages hold the measurements and the account of the work, and from ADR 0001
  on a record and a rule file name the ADR by its number instead of retelling its reasons.
- **Skills of this repository** live in `.claude/skills/`: [`commit`](../../../.claude/skills/commit/SKILL.md) and
  [`work-item-start`](../../../.claude/skills/work-item-start/SKILL.md). Each is linked here, and `make docs-check`
  fails on one that is not and on a link to one that is gone. The plugin's own skills (`plugin/skills/`) are the
  product.
- **Names.** Telder is the product and `telder` the plugin (`/plugin install telder@telder`; it was `tldr` until
  0.3.0, renamed for the directory, where a name is permanent and `tldr` drew three look-alike holds); `/tldr`
  and `/telder:update` are its skills; the script `tldr-hook`, its log prefix `tldr:` and `TLDR_INNER` keep the
  old spelling.
- **Dates** in plans and records are absolute (`2026-10-22`), never relative.
