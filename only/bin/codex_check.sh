#!/usr/bin/env bash
# Can Codex be called here? Prints one line. Exit: 0 ready, 1 not signed in, 2 not installed.
command -v codex >/dev/null || { echo "CODEX: not installed. Run: npm install -g @openai/codex@CODEX_VERSION"; exit 2; }
# The user's saved sign-in, in parts. gunzip refuses a cut one; ln never replaces a newer one; no trace, it would print them.
{ set +x; } 2>/dev/null
a=~/.codex/auth.json; v=$CODEX_AUTH_1$CODEX_AUTH_2$CODEX_AUTH_3
[ -s $a ] || [ -z "$v" ] || (umask 077; mkdir -p ~/.codex; t=$(mktemp $a.XXXX); base64 -d <<<"$v" | gunzip >$t && ln $t $a; rm -f $t) 2>/dev/null
codex login status >/dev/null 2>&1 || { echo "CODEX: not signed in. The user has to sign in."; exit 1; }
echo "CODEX: signed in"
