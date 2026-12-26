#!/usr/bin/env bash
# Can Codex be called here? Prints one line. Exit: 0 ready, 1 not signed in, 2 not installed.
command -v codex >/dev/null || { echo "CODEX: not installed. Run: npm install -g @openai/codex@CODEX_VERSION"; exit 2; }
codex login status >/dev/null 2>&1 || { echo "CODEX: not signed in. The user signs in once per new session."; exit 1; }
echo "CODEX: signed in"
