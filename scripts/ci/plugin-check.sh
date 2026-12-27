#!/bin/sh
# usage: scripts/ci/plugin-check.sh          (run from the repository root; no arguments)
#
# Static checks of the shipped plugin tree (`make plugin-check` runs this and then no-secrets.sh). Ported from
# appshapes/brigade. Exits non-zero on the FIRST failure, so a red line is always the whole story. One `ok: …`
# line per check.
#
# 1  plugin/ holds only allow-listed paths            5  hooks.json is exec form: python3 and the script,
# 2  plugin/scripts/tldr-hook.py is 100755 in git        on MessageDisplay, with a timeout
# 3  plugin.json "version" is one version token       6  the hook script compiles under python3
# 4  no bin/, no mcpServers, no channels under plugin/ 7  sh -n and shellcheck -s sh on every shell script
#                                                     8  no skill declares disable-model-invocation
#                                                     9  the listing icon is a square PNG the directory accepts,
#                                                        and the plugin README stays clear of two directory holds
#                                                     10 no skill pre-approves a command the directory refuses
#
# Why textual JSON checks: hooks.json and plugin.json are small hand-written manifests, jq is not on every host
# that runs `make plugin-check`, and the schema half is covered by `make plugin-validate` (`claude plugin validate
# --strict`, which Brigade measured as login-free but blind to a missing hook command -- hence check 5).
set -eu

die() { printf 'plugin-check: %s\n' "$1" >&2; exit 1; }
ok() { printf 'ok: %s\n' "$1"; }

[ -d plugin ] || die "run me from the repository root: no plugin/ directory here"

plugin_json=plugin/.claude-plugin/plugin.json
hooks_json=plugin/hooks/hooks.json
hook_script=plugin/scripts/tldr-hook.py

# ---- 1. the plugin/ file allowlist -------------------------------------------------------------------------------
# find, not `git ls-files`: an untracked stray (a .DS_Store, a __pycache__) would be packaged by --plugin-dir just
# the same, so the check has to see the working tree.
find plugin -type f -print | LC_ALL=C sort | while IFS= read -r f; do
  rel=${f#plugin/}
  case $rel in
    .claude-plugin/plugin.json|.claude-plugin/icon.png|hooks/hooks.json|scripts/tldr-hook.py|README.md) ;;
    skills/*/*) ;;   # a skill directory and whatever it carries beside its SKILL.md
    *) die "not allow-listed under plugin/: $f" ;;
  esac
done
ok "plugin/ contains only allow-listed paths"

# ---- 2. the hook script's mode as git records it (its first line lets a person run it by hand) --------------------
git rev-parse --git-dir >/dev/null 2>&1 || die "not a git repository: cannot check the recorded file modes"
modes=$(git ls-files -s plugin) || die "git ls-files failed"
[ -n "$modes" ] || die "git tracks no file under plugin/"
printf '%s\n' "$modes" | grep -q "^100755 .*	$hook_script\$" || die "git does not track $hook_script as 100755 (git update-index --add --chmod=+x $hook_script)"
ok "$hook_script is 100755 in git"

# ---- 3. the version pin ------------------------------------------------------------------------------------------
[ -f "$plugin_json" ] || die "missing $plugin_json"
manifest=$(sed -nE 's/^[[:space:]]*"version":[[:space:]]*"([^"]+)".*/\1/p' "$plugin_json" | head -n 1)
[ -n "$manifest" ] || die "$plugin_json declares no \"version\" on a line of its own"
case $manifest in
  [0-9]*.[0-9]*.[0-9]*) ;;
  *) die "$plugin_json version is not MAJOR.MINOR.PATCH: '$manifest'" ;;
esac
ok "$plugin_json pins version $manifest"

# ---- 4. no bin/, no MCP, no channels ----------------------------------------------------------------------------
# A plugin with a top-level bin/ is not installable from claude.ai or Cowork; check 1's allowlist already refuses
# the directory, so what is left is the content half: an mcpServers or channels key inside an allow-listed file.
if grep -rlE '"mcpServers"|"channels"' plugin >/dev/null 2>&1; then
  grep -rnE '"mcpServers"|"channels"' plugin >&2 || true
  die "an mcpServers or channels key appears under plugin/"
fi
ok "no bin/, no mcpServers and no channels anywhere under plugin/"

# ---- 5. hooks.json: exec form, python3 and the plugin's script, with a timeout ------------------------------------
# The directory asks for the interpreter by name in `command`, the file first in `args`, and a file name that fits the
# interpreter (ADR 0004). Check 6 fails when the file is missing, which `claude plugin validate` does not see.
[ -f "$hooks_json" ] || die "missing $hooks_json"
python3 - "$hooks_json" "$hook_script" <<'PY' || exit 1
import json
import sys

path, script = sys.argv[1:]
start = ["${CLAUDE_PLUGIN_ROOT}/" + script[len("plugin/"):]]


def die(message):
    sys.exit(f"plugin-check: {path} {message}")


with open(path, encoding="utf-8") as f:
    events = json.load(f)["hooks"]
hooks = [hook for groups in events.values() for group in groups for hook in group["hooks"]]
if set(events) != {"MessageDisplay"} or not hooks:
    die(f"registers {sorted(events)!r}: the plugin is one hook, on MessageDisplay")
for hook in hooks:
    command, args = hook.get("command"), hook.get("args")
    if hook.get("type") != "command":
        die(f"has a hook whose type is not command: {hook.get('type')!r}")
    if command != "python3":
        die(f"has the command {command!r}: name the interpreter, python3, and put the file first in args")
    if args != start:
        die(f"has the args {args!r}: they are {start!r} and nothing more (no args makes the command a shell string, and"
            " a word after the file is a command to the script)")
    if type(hook.get("timeout")) is not int or hook["timeout"] <= 0:
        die("has a hook with no timeout in seconds: the nested model call outlives the default")
PY
ok "$hooks_json is exec form: one event, the plugin's script through python3, with a timeout"

# ---- 6. the hook script compiles -------------------------------------------------------------------------------
[ -f "$hook_script" ] || die "missing $hook_script"
head -n 1 "$hook_script" | grep -q '^#!/usr/bin/env python3$' || die "$hook_script must start with #!/usr/bin/env python3"
# compile(), not py_compile: py_compile would drop a __pycache__ under plugin/, which check 1 rightly refuses.
python3 -c 'import sys; compile(open(sys.argv[1]).read(), sys.argv[1], "exec")' "$hook_script" || die "$hook_script does not compile"
ok "$hook_script compiles under $(python3 --version 2>&1)"

# ---- 7. every shell script parses, and shellcheck agrees ----------------------------------------------------------
set -- scripts/ci/*.sh scripts/*.sh
for f in "$@"; do
  [ -f "$f" ] || continue
  sh -n "$f" || die "sh -n $f failed"
done
if command -v shellcheck >/dev/null 2>&1; then
  shellcheck -s sh "$@" || die "shellcheck reported problems"
  ok "shellcheck -s sh clean: $*"
elif [ -n "${CI:-}" ]; then
  die "shellcheck is not installed and CI is set: the runner image preinstalls it, so this is a real failure"
else
  printf 'plugin-check: WARNING: shellcheck is not installed; skipping (CI enforces it)\n' >&2
  ok "shellcheck skipped with a warning (not CI)"
fi

# ---- 8. no skill disables model invocation --------------------------------------------------------------------
# Ported from Brigade (card 28): a skill the model cannot reach on its own is a skill that cannot help unasked.
disabled=""
for f in plugin/skills/*/SKILL.md; do
  [ -f "$f" ] || continue
  if grep -qE '^[[:space:]]*disable-model-invocation[[:space:]]*:' "$f"; then
    disabled="$disabled $f"
  fi
done
[ -z "$disabled" ] || die "disable-model-invocation is declared in:$disabled -- every skill stays reachable by the model"
ok "no skill declares disable-model-invocation"

# ---- 9. what Anthropic's plugin directory checks, and `claude plugin validate` does not -----------------------------
# The directory takes the listing icon from .claude-plugin/icon.png: a square PNG, 512 to 2048 px a side, under
# 2 MB. The size is read from the PNG header (bytes 16 to 23 of the file), so no image library is needed.
icon=plugin/.claude-plugin/icon.png
[ -f "$icon" ] || die "missing $icon (the directory's listing icon)"
python3 - "$icon" <<'PY' || die "$icon is not a square PNG of 512 to 2048 px a side and under 2 MB"
import struct
import sys

data = open(sys.argv[1], "rb").read()
ok = data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR" and len(data) < 2 * 1024 * 1024
if ok:
    width, height = struct.unpack(">II", data[16:24])
    ok = width == height and 512 <= width <= 2048
sys.exit(0 if ok else 1)
PY
# The directory's scan holds a plugin whose README names a shell variable beside a URL ("uses a credential from
# the user's machine"; Brigade measured it on `$PWD`), and one that names a bundled image in backticks.
readme=plugin/README.md
[ -f "$readme" ] || die "missing $readme (the directory shows it as the listing)"
if grep -n '\$' "$readme" >&2; then
  die "$readme contains a dollar sign: the directory's scan reads a shell variable there as a credential"
fi
if grep -n 'icon\.png' "$readme" >&2; then
  die "$readme names the icon file: the directory's scan holds a bundled image that a README names"
fi
ok "$icon is a square PNG the directory accepts, and $readme has no dollar sign and does not name the icon"

# ---- 10. no skill pre-approves a command that the directory refuses ------------------------------------------------
# An allow-list, because only the directory's own validator says which allowed-tools value passes. It refused every form
# that names the plugin's Python script, and took the one below (measured 2026-12-27, ADR 0003). A new value is measured
# there first, on a throwaway branch, and then added here. Only the front matter is read, and the value has to be whole
# on its line: an indented line under the key, after a blank one too, adds to it.
preapproved=$(awk '
  FNR == 1 { front = /^---[[:space:]]*$/; key = 0; next }
  !front { next }
  /^---[[:space:]]*$/ { front = 0; next }
  key && /^[[:space:]]*$/ { next }
  key && /^[[:space:]]/ { print FILENAME ": " $0; next }
  { key = 0 }
  tolower($0) ~ /^[[:space:]"\047]*allowed-tools["\047]?[[:space:]]*:/ {
    key = 1
    if ($0 != "allowed-tools: Bash(claude plugin:*)") print FILENAME ": " $0
  }' plugin/skills/*/SKILL.md)
if [ -n "$preapproved" ]; then
  printf '%s\n' "$preapproved" >&2
  die "a skill pre-approves something other than 'Bash(claude plugin:*)': the directory refuses the plugin's own Python script in allowed-tools in every form, so measure a new value in its validator first (docs/decisions/0003-declare-no-allowed-tools-on-the-tldr-skill.md)"
fi
ok "no skill pre-approves a command the directory refuses"

printf 'plugin-check: all checks passed\n'
