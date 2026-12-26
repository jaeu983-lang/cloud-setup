#!/usr/bin/env bash
# Can Codex be called here? Prints one line. codex_check.sh [--call]   --call also asks it one tiny question.
# Exit: 0 ready, 1 not signed in, 2 not installed, 3 signed in but the call failed.
command -v codex >/dev/null || { echo "CODEX: not installed. Run: npm install -g @openai/codex@CODEX_VERSION"; exit 2; }
codex login status >/dev/null 2>&1 || { echo "CODEX: not signed in. The user signs in once per new session: codex login --device-auth"; exit 1; }
[ "${1:-}" = --call ] || { echo "CODEX: signed in"; exit 0; }
model=$(sed -n 's/^astra_model:[[:space:]]*//p' "$HOME/.claude/MODELS.md" | head -1)
if out=$(timeout 180 codex exec --ignore-user-config --ephemeral --skip-git-repo-check -m "$model" -s read-only "Reply with the word ready." </dev/null 2>&1); then
  echo "CODEX: signed in, $model answered"
else
  echo "CODEX: signed in, but the call failed: $(tail -n 1 <<<"$out" | cut -c1-300)"; exit 3
fi
