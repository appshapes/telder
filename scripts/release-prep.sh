#!/bin/sh
# usage: work_item=<n> scripts/release-prep.sh <version>          (run by `make release version=0.1.0 work_item=<n>`)
#        DRY_RUN=1 work_item=<n> scripts/release-prep.sh <version>  -- steps 1-2 for real, then stop and PRINT 3-5
#        card=<n> is still accepted in place of work_item=<n>
#
# The release sequence, ported from appshapes/brigade and cut down: no binaries, no checksums, so the tag is the
# release and release.yml publishes it with the changelog section as its notes.
#
#   preconditions   a MAJOR.MINOR.PATCH version, a work item's number, the repository root, a clean tree, master, a
#                   Unreleased section with an entry, the documentation gate green (make docs-check)
#   1  bump the pin        plugin/.claude-plugin/plugin.json "version"
#   2  the changelog       CHANGELOG.md: rename `## [Unreleased]` to `## [<v>] — <today>` under a fresh
#                          `## [Unreleased]` that opens with who must act, reading `nothing` (work item 653);
#                          refuse an Unreleased section with no entry (a release says what changed)
#   3  commit              make push message="<work item>: Release <v>"
#   4  tag                 git tag -a v<v> && git push origin v<v>  ->  release.yml publishes the GitHub release
#   5  the board           printed, never run: whoever cut the release writes it on the Brigade Board, which closes the
#                          finished work, and adds the next one there (ADR 0002 and 0005). This script needs no `brigade`
#
# A PUBLISHED tag is never rewritten: bump the patch version instead. A tag that release.yml refused (version
# mismatch) is deleted with `git tag -d v<v> && git push --delete origin v<v>` before the next attempt.
set -eu

die() { printf 'release-prep: %s\n' "$1" >&2; exit 1; }
say() { printf 'release-prep: %s\n' "$1"; }
# The board's step, the last thing a release prints. The page holds the whole of it: the order, and what is the owner's.
board_step() {
  say "  5. by hand, once release.yml is green and work item $work_item is in Done, write the release on the board"
  say "     (docs/developer/release/cut-a-release.md#write-the-release-on-the-board), one command at a time:"
  say "       brigade release Telder                              (the release to come has 'no' under OUT)"
  say "       brigade release rename Telder <its number> $v    (first of all, when it has another number)"
  say "       brigade work-item list --list done --tag telder"
  say "       brigade work-item release <n> Telder $v          (each one whose work v$v is the first tag to have, $work_item too;"
  say "                                                            the page says where any other goes)"
  say "       brigade release publish Telder $v"
  say "       brigade release add Telder $next                    (the next one, as one to come)"
  say "       brigade work-item close <n> done                    (each one whose landing comment says nothing ships)"
  say "       brigade roadmap --project Telder"
  say "       brigade work-item close <roadmap item> done         (each one to settle, when all work under it is closed or out"
  say "                                                            and no part of its goal is without a work item)"
}

plugin_json=plugin/.claude-plugin/plugin.json
changelog=CHANGELOG.md

v=${1:-}
work_item=${work_item:-}
card=${card:-}
case ${DRY_RUN:-0} in
  ''|0|no|false) dry_run=0 ;;
  *)             dry_run=1 ;;
esac

# ---- preconditions -------------------------------------------------------------------------------------------
[ -n "$v" ] || die "usage: scripts/release-prep.sh <version>   (make release version=X.Y.Z work_item=<n>)"
case $v in
  v*)                   die "pass the version without the leading 'v' (got '$v'); the script tags v<version> itself" ;;
  0.0.0)                die "0.0.0 is the pre-release sentinel and cannot be released: pass make release version=X.Y.Z" ;;
  *[!0-9.]*)            die "not a MAJOR.MINOR.PATCH version: '$v'" ;;
  [0-9]*.[0-9]*.[0-9]*) ;;
  *)                    die "not a MAJOR.MINOR.PATCH version: '$v'" ;;
esac
# card=<n> is the earlier spelling of work_item=<n>; two numbers that disagree are refused, never one chosen.
if [ -n "$work_item" ] && [ -n "$card" ] && [ "$work_item" != "$card" ]; then
  die "work_item=$work_item and card=$card disagree: pass one number"
fi
work_item=${work_item:-$card}
# The number the next release is entered under on the board: the next patch (ADR 0005).
next=$(printf '%s\n' "$v" | awk -F. '{ print $1 "." $2 "." $3 + 1 }')
case $work_item in
  '')        die "usage: make release version=X.Y.Z work_item=<n>: the number of the Brigade Board work item the release belongs to" ;;
  *[!0-9]*)  die "work_item must be a work item's number (got '$work_item')" ;;
esac
if [ ! -f "$plugin_json" ] || [ ! -f "$changelog" ]; then
  die "run this from the repository root (no $plugin_json / $changelog here)"
fi
git rev-parse --git-dir >/dev/null 2>&1 || die "not a git repository"

dirty=$(git status --porcelain --untracked-files=normal)
if [ -n "$dirty" ]; then
  printf '%s\n' "$dirty" >&2
  die "tree not clean: commit or discard your changes first (step 3's 'make push' runs 'git add :/ .')"
fi
branch=$(git branch --show-current)
[ "$branch" = master ] || die "release from master, not '$branch'"
git tag -l "v$v" | grep -q . && die "tag v$v already exists locally"

grep -q '^## \[Unreleased\]' "$changelog" || die "$changelog has no '## [Unreleased]' section"
# The section must hold an entry beside the "Who must act" lines, which step 2 writes into every new one; what counts
# as an entry is release-notes.sh's to say, which release.yml asks too.
"$(dirname "$0")/ci/release-notes.sh" Unreleased >/dev/null 2>&1 || die "$changelog's Unreleased section has no entry: a release says what changed"

# The documentation gate (card 127): a release ships with its pages. Step 3's `make push` runs it again, through
# `make test`, against the bumped pin and the renamed changelog section.
make docs-check >/dev/null || die "the documentation gate failed: run 'make docs-check' and fix what it names before releasing"

if [ "$dry_run" = 1 ]; then
  say "DRY_RUN=1: skipping 'git pull --no-rebase --no-edit'"
else
  git pull --no-rebase --no-edit
fi

# ---- 1. bump the pin --------------------------------------------------------------------------------------------
sed -i.bak -E "s/^([[:space:]]*\"version\":[[:space:]]*)\"[^\"]+\"/\1\"$v\"/" "$plugin_json"
rm -f "$plugin_json.bak"
manifest=$(sed -nE 's/^[[:space:]]*"version":[[:space:]]*"([^"]+)".*/\1/p' "$plugin_json" | head -n 1)
[ "$manifest" = "$v" ] || die "the bump did not take in $plugin_json (its version reads as '$manifest'): \"version\" must start its own line"
say "1. pinned $plugin_json to $v"

# ---- 2. the changelog -------------------------------------------------------------------------------------------
today=$(date +%Y-%m-%d)
awk -v v="$v" -v d="$today" '
  /^## \[Unreleased\]/ && !done {
    print "## [Unreleased]"; print ""; print "**Who must act**"; print ""; print "- **User:** nothing."; print ""
    print "## [" v "] — " d; done=1; next
  }
  { print }
' "$changelog" > "$changelog.new" && mv "$changelog.new" "$changelog"
grep -q "^## \[$v\] — $today" "$changelog" || die "the changelog rename did not take"
say "2. $changelog: Unreleased is now [$v] — $today"

if [ "$dry_run" = 1 ]; then
  say "DRY_RUN=1: stopping before the commit. A real run would now:"
  say "  3. make push message=\"$work_item: Release $v\""
  say "  4. git tag -a v$v -m v$v && git push origin v$v"
  board_step
  exit 0
fi

# ---- 3. commit --------------------------------------------------------------------------------------------------
make push message="$work_item: Release $v"
say "3. committed and pushed the release commit"

# ---- 4. tag -----------------------------------------------------------------------------------------------------
git tag -a "v$v" -m "v$v"
git push origin "v$v"
say "4. pushed v$v; release.yml now publishes the GitHub release with the changelog section as its notes"
say "What is left:"
board_step
