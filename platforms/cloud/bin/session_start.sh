#!/usr/bin/env bash
# SessionStart output becomes model context. Never request or display login codes.
if ! command -v codex >/dev/null; then
  echo "Astra CLI unavailable. For independent checks use a fresh opus-reviewer."
fi
# The platform supplies this skill in each new container, so correct it in place:
# the first hook must be synchronous, and plain steps need no IMPORTANT.
skill="$HOME/.claude/skills/session-start-hook/SKILL.md"
if [ -f "$skill" ]; then
  sed -i -e 's/^IMPORTANT: //' \
    -e '/^cat > .*session-start\.sh/,/^EOF$/{/^echo .{"async": true/d}' "$skill" 2>/dev/null
fi
exit 0
