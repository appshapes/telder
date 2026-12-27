# Cut a release

```sh
make release version=0.8.0 work_item=272     # on a clean master, gh logged in
```

`scripts/release-prep.sh` does, in order:

0. **Preconditions**: a `MAJOR.MINOR.PATCH` version without the `v` (`0.0.0` is the pre-release sentinel and is
   refused), a work item's number (`work_item=<n>`; `card=<n>` is still accepted), the repository root, a clean tree
   (untracked files included: step 3 stages everything), `master`, no local tag `v<v>`, a `## [Unreleased]` section in
   `CHANGELOG.md` that holds an entry (a release says what changed; the "Who must act" lines and a bare heading are
   none), `make docs-check` green, then `git pull --no-rebase --no-edit`. Read the `**User:**` line against the
   section's entries first: the release notes begin with it, and no check does this for you
   ([Documentation](../../agent/repository/documentation.md), "A changelog section opens with who must act").
1. **Bump the pin**: `plugin/.claude-plugin/plugin.json` › `version`.
2. **The changelog**: `## [Unreleased]` becomes `## [<v>] — <today>` with its lines and entries, under a fresh
   `## [Unreleased]` that opens with `**Who must act**` and `**User:** nothing.`
3. **Commit**: `make push message="<work item>: Release <v>"`, which pulls, runs the tests with the documentation
   gate (the new pin now needs its `## [<v>]` section, which step 2 wrote), runs `plugin-check`, commits and
   pushes.
4. **Tag**: `git tag -a v<v> && git push origin v<v>`.
5. **The board**: it prints the commands of [Write the release on the board](#write-the-release-on-the-board) and runs
   none of them, so it needs no `brigade`.

`release.yml` then checks that the tag is not already published (GitHub delivers a tag push at least once), guards
that the manifest pins the tag, takes the tag's changelog section with `scripts/ci/release-notes.sh` (which refuses
one with no entry) and runs `make docs-check`, and publishes the GitHub release with the section as its notes:
`--latest` for a plain version, `--prerelease` for one with a hyphen. There are no binaries: the release is the
tag.

```sh
gh run list --workflow release.yml --branch v<v>    # the tag's own run
```

Without `--branch` the newest run listed can be an older release's: on 2026-12-27 the list held 0.7.1 and then 0.4.2,
and none of the releases between them.

## After

- Claude Code moves every install from the marketplace in the background and asks for `/reload-plugins`;
  `/telder:update` does it at once ([Update right now](../../user/update/update-now.md)).
- Anthropic's directory picks up the push within about 6 hours and approves or refuses the version. No mail came for
  any since October, so look at the plugin's Versions tab in the portal: an approved version is served only after Publish is pressed there
  ([The directory](../../agent/repository/directory.md)).
- Comment the work item with the version, the commit, the tag and the run ids, and move it to Done when its
  criteria are met ([Take a work item](../contribute/work-items.md)).

## Write the release on the board

A work item stays open in Done until a release ([ADR 0002](../../decisions/0002-close-finished-work-with-a-release.md)).
Whoever cut the release does this once `release.yml` is green and the release's own work item is in Done, one command
at a time:

```sh
brigade release Telder                           # the releases the board has
brigade release add Telder <v>                   # when <v> is not among them
brigade work-item list --list done --tag telder  # the work items in Done
brigade work-item show <n>                       # each one's landing comment
git merge-base --is-ancestor <commit> v<v> && echo in    # is the commit it landed as in the release's tag?
brigade work-item release <n> Telder <v>         # for each one whose work this release carries, its own among them
brigade release publish Telder <v>               # it is out
brigade work-item close <n> done                 # for each one whose landing comment says that nothing ships
brigade roadmap --project Telder                 # the roadmap items: look at each one under `to settle`
brigade work-item show <roadmap item>            # how each work item under it stands, and when the goal is reached
brigade work-item close <roadmap item> done      # when all work under it is closed or out, and no part of the goal is without work
brigade release show Telder <v>                  # read it back: out since when, and what it carried
```

- The order matters. `publish` is refused (`unfinished`) while a work item that names the release is not done: finish
  it, or ask the owner where its work goes, which `--unfinished <release>` or `--unfinished none` says. Naming a work
  item for a release that is not on the board yet is refused too, and for one that is out.
- A landing comment says that the next release carries the work, or that this version does, or that nothing ships. "The
  next release" can be a later one than this: work that landed after the tag is not in it, so a work item that a
  release carries and whose commit is not in this tag stays in Done for the release after.
- What the release carried leaves the lists by itself; nobody closes it. A work item that was forgotten goes in
  afterwards with `brigade release carried Telder <v> <n>`. A second `publish` carries nothing more.
- `brigade roadmap` counts a work item in Done as done, so its count is not the test for a roadmap item. `show` is. It
  prints each work item under it with its list, and the word after the comma tells: `done` or `dropped` has ended,
  also with `out in Telder <v>` behind it, which a release carried. Anything else has not ended, such as `put off` or
  no word at all, as in `(Done)`, and holds the roadmap item open. The board would close it all the same and say
  nothing.
- Before you close a roadmap item, read when it says it is reached against the work items under it. When a part of it
  has no work item, say so to the owner and leave it open until they have answered.
- These commands usually print several questions about requirements. They go to the owner in one message after the
  last close, as they stand, and the release does not wait for the answers
  ([Conventions](../../agent/repository/conventions.md), "The project Telder"). When the owner has answered, write the
  answer down with the command that the question names: `brigade requirement mark Telder <label> <answer>` for a
  `to say:` or an `in doubt:`, and `brigade release confirm Telder <v> <label>` for a yes to what was said ahead of the
  release. A no to that is a `requirement mark` too, such as `does-not-hold`.
- Leave a work item that also carries another repository's tag while part of its work waits on that repository's
  release.
- A release whose `release.yml` failed is not out: publish it on the board after the recovery below. One that was
  forgotten is written later, with its day: `brigade release publish Telder <v> --published <YYYY-MM-DD>`.

## Recovery

- If `release.yml` fails after the tag exists, fix the cause, delete the never-published tag
  (`git tag -d v<v> && git push --delete origin v<v>`) and tag again by hand
  (`git tag -a v<v> -m v<v> && git push origin v<v>`); the script cannot be rerun on a tree that is already
  pinned. A **published** tag is never rewritten: bump the patch version instead.
- `DRY_RUN=1 work_item=<n> scripts/release-prep.sh <v>` does steps 1 and 2 for real, prints 3 to 5, and stops; revert
  the two files afterwards.
