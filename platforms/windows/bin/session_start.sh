#!/usr/bin/env bash
if [ -f "$HOME/.claude/skills/poteto-mode/SKILL.md" ]; then
  echo "Read ~/.claude/skills/poteto-mode/SKILL.md first. Follow CLAUDE.md precedence. Workers use worker.md."
fi
codex login status >/dev/null 2>&1 || echo "Astra unavailable. Check Codex CLI and run codex login in a private terminal."
exit 0
