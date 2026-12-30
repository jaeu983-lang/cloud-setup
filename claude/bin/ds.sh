#!/usr/bin/env bash
# ds.sh read|write --level low|high|max --brief F --out F [--dir D] | verify RESULT [--dir D] | auth
# Exit: 0 ok, 2 usage, 3 NOT_LOGGED_IN, 4 read-only violation, 5 CLI failure/empty output, 6 verify failed, 7 timeout (DS_TIMEOUT seconds, default 7200) (fail>0, zero citations, or quote under 3 chars).
# model name is owned by MODELS.md: env DS_MODEL, else its "ds_model:" line, else the constant below
MODELS_FILE="${MODELS_FILE:-$HOME/.claude/MODELS.md}"
MODEL="${DS_MODEL:-}"
[ -n "$MODEL" ] || MODEL=$(sed -n 's/^ds_model:[[:space:]]*//p' "$MODELS_FILE" 2>/dev/null | head -1 | tr -d '\r\n[:space:]')
MODEL="${MODEL:-opencode-go/deepseek-v4.1-flash}"
READ_AGENT="${DS_READ_AGENT:-plan}"   # shortcut: agent name unverified; the hash guard is the real protection
HEADER='Do not modify any file. You cannot write files in this run: your final reply is the result. Do not stop at a plan and do not ask questions.
Cite every fact as path:line "quote" (the exact text on that line). A statement without a citation is treated as unverified.

'
usage() { echo "usage: ds.sh read|write --level low|high|max --brief F --out F [--dir D] | verify RESULT [--dir D] | auth" >&2; exit 2; }
die() { local c=$1; shift; echo "$*" >&2; exit "$c"; }

# opencode v2.4.3 catalog: provider "opencode-go" ("OpenCode Go") reads env OPENCODE_API_KEY (value never printed)
logged_in() {
  # a user env var set after this app started is missing from our env; read it from the registry (value never printed)
  if [ -z "${OPENCODE_API_KEY:-}" ] && command -v powershell.exe >/dev/null; then
    OPENCODE_API_KEY=$(powershell.exe -NoProfile -Command "[Environment]::GetEnvironmentVariable('OPENCODE_API_KEY','User')" 2>/dev/null | tr -d '\r\n'); export OPENCODE_API_KEY
  fi
  if [ -n "${OPENCODE_API_KEY:-}" ]; then echo "source: env OPENCODE_API_KEY"; return 0; fi
  if opencode auth list --standalone 2>/dev/null | grep -qiE 'opencode[ -]?go'; then echo "source: opencode auth store"; return 0; fi
  return 1
}
need_login() {
  if logged_in >/dev/null; then
    [ ! -f "$HOME/.claude/bin/codex_check.sh" ] && return 0
    curl -s -m 20 -o /dev/null https://opencode.ai/ && return 0
    die 5 "UNREACHABLE: check opencode.ai access and use MODELS.md fallback"
  fi
  echo "NOT_LOGGED_IN: DeepSeek (OpenCode Go) is not logged in (no OPENCODE_API_KEY env var, not in auth store); user must run 'opencode auth login' or set OPENCODE_API_KEY. Next: use the fallback in MODELS.md." ; exit 3
}

snap() { (cd "$1" && find . \( -name .git -o -name node_modules -o -name __pycache__ \) -prune -o -type f -print0 | sort -z | xargs -0 -r sha1sum)
  # git state (HEAD, index, refs) so commits and branch moves are caught.
  # shortcut: writes outside --dir (../x, other repos, network) are not detected; run risky jobs in a throwaway worktree. Upgrade: a container or OS sandbox.
  local gdir gcommon; gdir=$(git -C "$1" rev-parse --absolute-git-dir 2>/dev/null) || return 0
  gcommon=$(git -C "$1" rev-parse --path-format=absolute --git-common-dir)
  # HEAD, this worktree's branch tip, staged changes and stash only (2026-12-17): hashing the index file and every ref
  # flagged runs when git status refreshed the index or another worktree committed (six false READ_ONLY_VIOLATIONs).
  (cd "$gdir" && sha1sum HEAD 2>/dev/null)
  git -C "$1" rev-parse HEAD refs/stash 2>/dev/null
  git -C "$1" diff --cached --raw 2>/dev/null | sha1sum
}

verify() {
  local f="$1" d="${2:-.}" pass=0 fail=0 unv=0 line rest p n q lo txt
  [ -f "$f" ] || usage
  local re='([^[:space:]"`:]+):([0-9]+)`?[[:space:]]+"((\\.|[^"\])*)"'  # deepseek wraps path:line in backticks; a quote may hold \" escapes
  while IFS= read -r line || [ -n "$line" ]; do
    [[ "$line" =~ [^[:space:]] ]] || continue
    rest="$line"; local found=0
    while [[ "$rest" =~ $re ]]; do
      found=1; p="${BASH_REMATCH[1]}"; n="${BASH_REMATCH[2]}"; q="${BASH_REMATCH[3]//\\\"/\"}"; q="${q//'\|'/|}"  # unescape \" and markdown \|
      rest="${rest#*"${BASH_REMATCH[0]}"}"
      local file="$d/$p" total ok=0
      if [ -f "$file" ]; then
        total=$(awk 'END{print NR}' "$file")
        if [ "$n" -ge 1 ] && [ "$n" -le "$total" ]; then
          lo=$((n>2?n-2:1)); txt=$(sed -n "${lo},$((n+2))p" "$file")
          grep -qF -- "$q" <<<"$txt" && ok=1
        fi
      fi
      [ ${#q} -ge 3 ] || ok=0
      if [ $ok = 1 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $p:$n \"$q\""; fi
    done
    [ $found = 0 ] && unv=$((unv+1))
  done <"$f"
  echo "verify: pass=$pass fail=$fail unverified_lines=$unv"
  [ $((pass+fail)) -gt 0 ] || { echo "FAIL no citations found" >&2; exit 6; }
  [ "$fail" -gt 0 ] && { echo "Next: drop failed facts, retry once with --level max, then the fallback in MODELS.md." >&2; exit 6; }
  exit 0
}

[ $# -ge 1 ] || usage
cmd="$1"; shift
case "$cmd" in
  auth) need_login; logged_in; exit 0 ;;
  verify) f="${1:-}"; [ $# -gt 0 ] && shift; d=.; [ "${1:-}" = "--dir" ] && d="${2:-}"; [ -n "$f" ] || usage; verify "$f" "$d" ;;
  read|write) ;;
  *) usage ;;
esac

level=; brief=; out=; dir=.
while [ $# -gt 0 ]; do
  [ $# -ge 2 ] || usage   # a flag without a value
  case "$1" in
    --level) level="$2"; shift 2 ;; --brief) brief="$2"; shift 2 ;;
    --out) out="$2"; shift 2 ;; --dir) dir="$2"; shift 2 ;;
    *) usage ;;
  esac
done
case "$level" in low|high|max) ;; *) usage ;; esac
[ -f "$brief" ] && [ -n "$out" ] && [ -d "$dir" ] || usage

need_login

if [ "$cmd" = write ]; then
  if gd=$(git -C "$dir" rev-parse --absolute-git-dir 2>/dev/null); then
    [ "$gd" != "$(git -C "$dir" rev-parse --path-format=absolute --git-common-dir)" ] || die 2 "REFUSED. Write mode requires a linked worktree (git worktree add). Switching branches in the primary worktree still fails."
  else echo "WARN: --dir is not a git repo; write mode runs with --auto and no rollback." >&2; fi
fi

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
# keep(): on a failed exit, the reply so far and the tool-call log tail, so an hour of work is not lost (2026-12-07)
keep() { cp "$tmp/out" "$out.partial" 2>/dev/null; tail -c 300000 "$tmp/err" >"$out.err" 2>/dev/null; echo "Kept: $out.partial, $out.err"; }
if [ "$cmd" = read ]; then { printf '%s' "$HEADER"; cat "$brief"; } >"$tmp/prompt.md"; else cp "$brief" "$tmp/prompt.md"; fi
[ "$cmd" = read ] && snap "$dir" >"$tmp/before"
# --standalone: the shared background service keeps the env it started with, so a key set later is invisible to it (seen 2026-11-30)
args=(run --standalone --model "$MODEL#$level" --file "$tmp/prompt.md")
[ "$cmd" = read ] && args+=(--agent "$READ_AGENT") || args+=(--auto)
# </dev/null: opencode run waits on an open stdin (a background shell's pipe) and never starts; three runs sat 6 hours this way (2026-11-30).
# timeout: a stuck run must end by itself. DS_TIMEOUT seconds, default 7200 (2026-12-07: four 50-item web lanes were still working at 3600); rc 124 is reported as exit 7.
# unset ATLAS_*: a 2026-12-06 read worker ran Atlas code with the LSEG keys set and real LSEG calls went out; keyless sources are still reachable.
(cd "$dir" && for v in $(compgen -e | grep '^ATLAS_'); do unset "$v"; done && PYTHONDONTWRITEBYTECODE=1 timeout "${DS_TIMEOUT:-7200}" opencode "${args[@]}" "Follow the instructions in the attached file." </dev/null >"$tmp/out" 2>"$tmp/err"); rc=$?

if [ "$cmd" = read ]; then
  snap "$dir" >"$tmp/after"
  if ! cmp -s "$tmp/before" "$tmp/after"; then
    echo "READ_ONLY_VIOLATION: files changed under $dir (not restored):"
    diff "$tmp/before" "$tmp/after" | grep '^[<>]' | sed -E 's/^[<>] [0-9a-f]+ [ *]//' | sort -u
    keep; exit 4
  fi
fi
if [ $rc -eq 124 ]; then
  echo "TIMEOUT: opencode ran past ${DS_TIMEOUT:-7200}s and was stopped (level $level). Files it changed under $dir are left as they are."
  echo "Next: check the worktree (git status), then retry with a smaller brief or a longer DS_TIMEOUT; do not just rerun the same brief." >&2
  keep; exit 7
fi
if grep -qi 'usage limit reached' "$tmp/err" "$tmp/out" 2>/dev/null; then
  # 2026-12-17: four write runs hit the OpenCode Go 5-hour limit and were reported as FAILED with "retry at max", which cannot help.
  echo "QUOTA: OpenCode Go usage limit reached (level $level). Files changed under $dir are left as they are."
  echo "Next: do not retry DeepSeek until the limit resets; hand the job to the fallback in MODELS.md." >&2
  keep; exit 8
fi
if [ $rc -ne 0 ] && grep -qiE 'invalid api key|unauthorized|forbidden|missing api key' "$tmp/err"; then
  die 3 "REFUSED: check OpenCode Go credentials. Cloud network secret host opencode.ai, Authorization, prefix Bearer."
fi
if [ $rc -ne 0 ] || [ ! -s "$tmp/out" ] || ! grep -q '[^[:space:]]' "$tmp/out"; then
  echo "FAILED: opencode rc=$rc, output empty or CLI error (level $level). $(head -c 300 "$tmp/err" | tr '\n' ' ')"
  [ "$level" = max ] && echo "Next: hand to the fallback in MODELS.md (max already tried)." >&2 || echo "Next: retry once with --level max and the failure text, then the fallback in MODELS.md." >&2
  keep; exit 5
fi
cp "$tmp/out" "$out"
echo "OK $out $(wc -m <"$out") chars"
