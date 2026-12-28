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
  criteria are met ([Take a work item](../contribute/work-items.md)). The next section puts it into the release.

## Write the release on the board

A work item stays open in Done until a release ([ADR 0002](../../decisions/0002-close-finished-work-with-a-release.md)).
The release to come stands there already, with the landed work that waits for it
([ADR 0005](../../decisions/0005-keep-the-next-release-on-the-board.md)). Whoever cut the release does this once
`release.yml` is green and the release's own work item is in Done, one command at a time:

```sh
brigade release Telder                           # the release to come is the one with `no` under OUT
brigade release rename Telder <its number> <v>   # first of all, when this release took another number
brigade work-item list --list done --tag telder  # the work items in Done
brigade work-item show <n>                       # each one's landing comment, and the release it is to go out in
git tag --contains <commit> --sort=v:refname     # of its last commit that changes what ships: the first tag is its release
brigade work-item release <n> Telder <v>         # for each one of v<v> that is in no release, its own among them
brigade release publish Telder <v>               # it is out
brigade release add Telder <next>                # the next one, as one to come: the next patch (unless it was added above)
brigade work-item close <n> done                 # for each one whose landing comment says that nothing ships
brigade roadmap --project Telder                 # the roadmap items: look at each one under `to settle`
brigade work-item show <roadmap item>            # how each work item under it stands, and when the goal is reached
brigade work-item close <roadmap item> done      # when all work under it is closed or out, and no part of the goal is without work
brigade release show Telder <v>                  # read it back: out since when, and what it carried
brigade release Telder                           # and the next one, with `no` under OUT
```

- **The rename comes first.** It keeps the work that is in the release. A second release added under the new number
  would leave that work in the old one, which never comes out. `brigade release add Telder <v>` is only for a board that
  has no release to come. When the number to be replaced has a tag (`git tag -l v<its number>`), that release came out and
  was never written here: write it first, by these same steps and with its day, and then add this one.
- **Each work item in Done belongs to the first tag that has its commit**, also when it is in a release already, because
  no command holds that against the tag. A release has the commits of all before it, so a later tag proves nothing.
  - `v<v>`: it goes into this release.
  - An earlier one: `brigade release carried Telder <that version> <n>`.
  - None: it landed after the tag and goes into the next release. Add that now and not after `publish`
    (`brigade release add Telder <next>`), then `brigade work-item release <n> Telder <next>`.
  - It has no commit that changes what ships: into none, and it is closed below.
  - One that is in this release and does not belong there is taken out as well, with
    `brigade work-item release <n> Telder <v> --not`. Putting it into another does not do that.
- **`publish` is refused (`unfinished`)** while a work item in the release is not done. Finish it, or ask the owner where
  it goes, the next release or none, and do not take it out on your own. Once they have answered, move each one with the
  commands above. Do not use `--unfinished <next>`, which moves every one of them, also one whose commits are in this
  tag.
- What the release carried leaves the lists by itself; nobody closes it. A work item that was forgotten, or that is
  finished only after the release that carries it, goes in afterwards with `brigade release carried Telder <v> <n>`, once
  it is in Done; `work-item release` is refused for a release that is out. A second `publish` carries nothing more.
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
- A work item that also waits on another repository's release is in that one as well
  (`brigade work-item release <n> <project> <release>`), and stays on the lists until both are out. While the board has
  no such release, leave it out of this one, and say so on the work item.
- A release whose `release.yml` failed is not out: publish it on the board after the recovery below. One that was
  forgotten is written later, with its day: `brigade release publish Telder <v> --published <YYYY-MM-DD>`.

## Recovery

- If `release.yml` fails after the tag exists, fix the cause, delete the never-published tag
  (`git tag -d v<v> && git push --delete origin v<v>`) and tag again by hand
  (`git tag -a v<v> -m v<v> && git push origin v<v>`); the script cannot be rerun on a tree that is already
  pinned. A **published** tag is never rewritten: bump the patch version instead.
- `DRY_RUN=1 work_item=<n> scripts/release-prep.sh <v>` does steps 1 and 2 for real, prints 3 to 5, and stops; revert
  the two files afterwards.
