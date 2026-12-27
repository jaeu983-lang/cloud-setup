#!/usr/bin/env bash
# Can Codex be called here? Prints one line. Exit: 0 local login exists, 1 not signed in, 2 not installed.
command -v codex >/dev/null || { echo "CODEX: not installed. Run: npm install -g @openai/codex@{{codex_version}}"; exit 2; }
# The user's saved sign-in, in parts. gunzip refuses a cut one; ln never replaces a newer one; no trace, it would print them.
{ set +x; } 2>/dev/null
directory="${CODEX_HOME:-$HOME/.codex}"
a="$directory/auth.json"
v=${CODEX_AUTH_1:-}${CODEX_AUTH_2:-}${CODEX_AUTH_3:-}
if [ ! -e "$a" ] && [ -n "$v" ] && [ ! -L "$directory" ] && [[ "$directory" = /* ]]; then
  (umask 077
   mkdir -p "$directory" || exit 1
   t=$(mktemp "$a.XXXXXX") || exit 1
   trap 'rm -f "$t"' EXIT
   set -o pipefail
   base64 -d <<<"$v" | gunzip >"$t" && ln "$t" "$a"
  ) 2>/dev/null
fi
unset CODEX_AUTH_1 CODEX_AUTH_2 CODEX_AUTH_3 v
codex login status >/dev/null 2>&1 || { echo "CODEX: not signed in. The user has to sign in."; exit 1; }
echo "CODEX: local login found. Model access unverified."
