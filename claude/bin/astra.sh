#!/usr/bin/env bash
# astra.sh design|diagnose|review|test|read|verify|build --brief F --out F [--dir D] [--effort low|high] [--model astra|luna]
# One GPT run through codex exec; only verify (tests need to write), test and build may write, under --dir and the temp folder. Mode rules come from briefs.md, the model and each mode's effort from MODELS.md ("astra_model:", "luna_model:", "astra_high:", "astra_low:").
# Exit: 0 ok, 2 usage/config, 4 files under --dir changed during a run other than build or test, 5 call failed or empty reply, 6 Codex unavailable, 7 timeout (ASTRA_TIMEOUT, default 1800 s).
[ -z "${CLOUD_SETUP_REVIEWER:-}" ] || { echo "Nested review refused"; exit 2; }
CL="$HOME/.claude"
sandbox=read-only
access="Read-only: create, edit or delete no file, whatever a rule below says about a findings file; your reply is the result."
usage() { sed -n 2p "$0" >&2; exit 2; }
case "${1:-}" in
  design)   section="Design challenge" ;;
  review)   section="Review" ;;
  diagnose) section="Diagnosis" ;;
  test)     section="Test writing"; sandbox=workspace-write ;;
  read)     section="Investigation" ;;
  verify)   section="Verification"; sandbox=workspace-write ;;
  build)    section="Implementation"; sandbox=workspace-write ;;
  *) usage ;;
esac
mode=$1; shift
effort=$(tr -d '\r' <"$CL/MODELS.md" | sed -nE "s/^astra_(low|high):(.* )?$mode( .*)?\$/\1/p" | head -1)
[ -n "$effort" ] || { echo "CONFIG: no astra_low or astra_high line in MODELS.md names '$mode'" >&2; exit 2; }
[ $mode = verify ] && access="Edit no source file; only what the named commands write themselves may change. Your reply is the result."
case $mode in build|test) access="Edit only the files the brief names, in this folder. Do not commit. First word of the reply: DONE, ISSUES or BLOCKED; then the files changed and the real test result." ;; esac
brief=; out=; dir=.; name=astra
while [ $# -gt 0 ]; do
  [ $# -ge 2 ] || usage
  case "$1" in --brief) brief=$2 ;; --out) out=$2 ;; --dir) dir=$2 ;; --effort) effort=$2 ;; --model) name=$2 ;; *) usage ;; esac
  shift 2
done
case "$effort" in low|high) ;; *) usage ;; esac
case "$name:$mode:$effort" in astra:*|luna:read:low) ;; *) usage ;; esac
[ -f "$brief" ] && [ -s "$brief" ] && [ -n "$out" ] && [ -d "$dir" ] || usage
model=$(sed -n "s/^${name}_model:[[:space:]]*//p" "$CL/MODELS.md" | head -1 | tr -d '\r[:space:]')
rules=$(awk -v s="## $section" '{sub(/\r$/,"")} $0==s{f=1;next} /^## /{f=0} f&&/^```/{c=!c;next} f&&!c' "$CL/briefs.md")
[ -n "$model" ] && [ -n "$rules" ] || { echo "CONFIG: ${name}_model in MODELS.md or section '$section' in briefs.md is missing" >&2; exit 2; }

unset CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY OPENCODE_API_KEY
if [ -f "$CL/bin/codex_check.sh" ]; then
  bash "$CL/bin/codex_check.sh" || exit 6
else
  codex login status >/dev/null 2>&1 || { echo "Check codex login status"; exit 6; }
fi
unset CODEX_AUTH_1 CODEX_AUTH_2 CODEX_AUTH_3
export CLOUD_SETUP_REVIEWER=1
tmp=$(mktemp -d) || exit 5; trap 'rm -rf "$tmp"' EXIT
{ cat <<H
You are a worker called by an outer orchestrator, in $mode mode. Answer only this brief, in English. Do not load workflow skills (pstack), start other agents or call claude.
$access Read with shell commands. Git needs: git -c safe.directory='*' ...
Never print secrets. Nobody answers questions: state the assumption you made.

# Rules
$rules

# Brief
H
cat "$brief"; } >"$tmp/prompt.md"

# The Windows sandbox follows folder ACLs, so read-only still allows writes where "Authenticated Users" may modify
# (measured 2026-12-24; most project folders here). The snapshot detects a write, it does not prevent one.
# shortcut: size+mtime under --dir only; hashing or a throwaway copy if this ever proves too weak.
check_changes() { [ "$mode" != build ] && [ "$mode" != test ]; }
snap() { (cd "$dir" && find . \( -name .git -o -name node_modules -o -name __pycache__ -o -name .pytest_cache -o -name .venv \) -prune -o -type f -printf '%p\t%s\t%T@\n' | sort; git -c safe.directory='*' rev-parse HEAD 2>/dev/null; git -c safe.directory='*' diff --cached --raw 2>/dev/null); }
check_changes && snap >"$tmp/before"
# --ignore-user-config, --disable apps: no MCP servers or mail/drive/GitHub connectors, which the sandbox does not cover.
cwd=$(cd "$dir" && pwd) || exit 2
reply="$tmp/reply"
options=()
if command -v cygpath >/dev/null; then
  cwd=$(cygpath -w "$cwd")
  reply=$(cygpath -w "$reply")
  options+=(-c windows.sandbox=elevated)
fi
if codex exec --help 2>&1 | grep -q -- '--no-subagents'; then
  options+=(--no-subagents)
else
  options+=(--disable multi_agent --disable multi_agent_v2)
fi
timeout "${ASTRA_TIMEOUT:-1800}" codex exec --ignore-user-config --ignore-rules --disable apps "${options[@]}" --ephemeral --skip-git-repo-check \
  -m "$model" -c model_reasoning_effort="$effort" -c approval_policy=never -c web_search=disabled \
  -s $sandbox -C "$cwd" -o "$reply" - <"$tmp/prompt.md" >"$tmp/log" 2>&1
rc=$?
check_changes && snap >"$tmp/after"
if check_changes && ! cmp -s "$tmp/before" "$tmp/after"; then
  echo "CHANGED: files under $dir changed during the run (by Astra or by a parallel editor; not restored):"
  diff "$tmp/before" "$tmp/after" | sed -n 's/^[<>] \([^\t]*\).*/\1/p' | sort -u | head -20
  [ $rc -eq 0 ] && [ -s "$tmp/reply" ] && cp "$tmp/reply" "$out" && echo "Reply kept: $out"
  exit 4
fi
[ $rc -eq 124 ] && { echo "TIMEOUT after ${ASTRA_TIMEOUT:-1800}s ($mode, $effort)"; exit 7; }
if [ $rc -ne 0 ] || [ ! -s "$tmp/reply" ] || grep -qiE '^(warning|error): .*rerout' "$tmp/log"; then
  reason="CLI or empty response"
  grep -qiE '401|unauthorized|refresh token' "$tmp/log" && reason="401 or expired login"
  grep -qi 'unexpected argument' "$tmp/log" && reason="CLI flag incompatible"
  echo "FAILED rc=$rc ($model $effort): $reason"; exit 5
fi
cp "$tmp/reply" "$out" || { echo "FAILED: cannot write $out"; exit 5; }
echo "OK $model $effort -> $out ($(wc -m <"$out") chars)"
