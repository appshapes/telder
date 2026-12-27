#!/bin/sh
# usage: scripts/ci/release-notes.sh <version>     (prints CHANGELOG.md's section for <version> on stdout)
#
# release.yml uses it to fill the GitHub release's notes, and release-prep.sh asks it about `Unreleased` before a
# release. Exits 1 when the section is missing or holds no entry, so a changelog that was not written is refused
# rather than published with nothing to say. The "Who must act" lines, which open every section (work item 653), and
# a heading are no entry.
set -eu
v=${1:-}
[ -n "$v" ] || { printf 'usage: release-notes.sh <version>\n' >&2; exit 1; }
v=${v#v}
notes=$(awk -v v="$v" '
  $0 ~ "^## \\[" v "\\]" { on=1; next }
  /^## \[/ { on=0 }
  on { print }
' CHANGELOG.md)
printf '%s\n' "$notes" | awk '
  /^\*\*Who must act\*\*/ { next }
  /^- \*\*User:\*\*/ { opening=1; next }
  NF == 0 || /^#/ { next }
  opening && /^[ \t]/ { next }
  { found=1; exit }
  END { exit !found }
' || { printf 'release-notes: CHANGELOG.md has no section for %s, or one with no entry\n' "$v" >&2; exit 1; }
printf '%s\n' "$notes"
