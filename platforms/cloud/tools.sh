#!/usr/bin/env bash
# Install missing cloud tools only. Do not replace existing CLI or marketplace state.
set -u
install_cli() {
  if command -v "$1" >/dev/null; then echo "$1 already installed"
  elif timeout 180 npm install -g --no-fund --no-audit "$2" >/dev/null 2>&1; then echo "$1 OK"
  else echo "$1 FAILED"; fi
}
ponytail() (
  local parent="$HOME/.agents" p="$HOME/.agents/ponytail" stage
  if [ -L "$parent" ] || [ -e "$p" ] || [ -L "$p" ]; then
    echo "ponytail directory preserved"
    return
  fi
  mkdir -p "$parent" || return 1
  stage=$(mktemp -d "$parent/.ponytail.XXXXXX") || return 1
  trap 'rm -rf -- "$stage"' EXIT
  git -C "$stage" init -q &&
    timeout 60 git -C "$stage" fetch -q --depth 1 https://github.com/DietrichGebert/ponytail.git {{ponytail}} &&
    git -C "$stage" checkout -q FETCH_HEAD &&
    mv -Tn "$stage" "$p" && [ ! -d "$stage" ] || return 1
  trap - EXIT
  if timeout 60 claude plugin marketplace add "$p" </dev/null >/dev/null 2>&1 &&
     timeout 60 claude plugin install ponytail@ponytail --config ledger=false </dev/null >/dev/null 2>&1; then
    (set -C; echo off > "$HOME/.claude/.ponytail-band") 2>/dev/null || true
    (set -C; : > "$HOME/.claude/.ponytail-statusline-nudged") 2>/dev/null || true
    echo "ponytail OK"
  else
    echo "ponytail registration FAILED. Check claude plugin list and marketplace list before retrying."
  fi
)
install_cli codex @openai/codex@{{codex_version}} &
install_cli opencode @opencode/cli@{{opencode_version}} &
ponytail || echo "ponytail download FAILED"
wait
