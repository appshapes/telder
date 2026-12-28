# Release

The current release is the one `plugin/.claude-plugin/plugin.json` pins. A release is one command on a clean
`master`, published by the workflow the tag triggers, and served to users by Claude Code's background update,
and by Anthropic's directory once it has approved the version and Publish was pressed in its portal.

## If you want to

| If you want to | Go to |
| --- | --- |
| cut a release | [Cut a release](#cut-a-release) |

## Cut a release

1. Write the `[Unreleased]` section of `CHANGELOG.md`, which opens with who must act, and read that line against its
   entries; `make docs-check` must pass. A patch for a fix, a minor for a feature; `1.0.0` not yet.
2. `make release version=<v> work_item=<n>` on a clean `master` with `gh` logged in: pins the manifest, renames the
   section, commits `<n>: Release <v>` through `make push`, tags `v<v>`, pushes the tag.
3. `release.yml` guards and publishes; `gh run list --workflow release.yml --branch v<v>` shows its run. Comment the
   work item with the version and move it to Done.
4. Write the release on the board: give the release to come this number if it has another, hold the work in it against
   the tag, `brigade release publish Telder <v>`, and `brigade release add Telder <next>` for the next one; then close
   the Done work that ships nothing, and each roadmap item whose work has all ended, when no part of its goal is
   without a work item.

Details: [Cut a release](cut-a-release.md).
