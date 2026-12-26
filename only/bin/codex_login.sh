#!/usr/bin/env bash
# Starts a Codex device sign-in that outlives this script and prints its address and code. The user finishes it in a browser.

log="$HOME/.claude/codex_login.log"
# An open sign-in keeps its code: a second one would leave the user with two.
if ! pgrep -f "codex login --device-auth" >/dev/null; then
  (umask 077; : >"$log")
  setsid nohup timeout 900 codex login --device-auth >"$log" 2>&1 </dev/null &
fi
for _ in $(seq 16); do
  text=$(sed 's/\x1b\[[0-9;]*m//g' "$log" 2>/dev/null)
  url=$(grep -oE 'https://[^ ]+' <<<"$text" | head -1); code=$(grep -oE '\b[A-Z0-9]{4,5}-[A-Z0-9]{4,5}\b' <<<"$text" | head -1)
  [ -n "$url" ] && [ -n "$code" ] && { echo "CODEX SIGN-IN: show the user this address and code first: $url  code $code (15 minutes)"; exit 0; }
  sleep 0.5
done
echo "CODEX SIGN-IN: could not get a code. Log: $log"; exit 1
