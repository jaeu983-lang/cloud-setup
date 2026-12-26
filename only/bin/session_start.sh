#!/usr/bin/env bash
# User-level SessionStart hook in the cloud. The PC has its own, with parts that need Windows. stdout becomes session context.
SKILL="$HOME/.agents/skills/poteto-mode/SKILL.md"
if [ -f "$SKILL" ]; then
  echo "POTETO MODE ACTIVE (SessionStart hook). Your FIRST tool call in this session, before any other tool call of any kind (questions and status checks included), is Read of $SKILL to the end. Then follow it. Precedence: ~/.claude/CLAUDE.md (Precedence, Entry) applies over it. Delegated workers read worker.md instead."
else
  echo "WARNING: poteto-mode SKILL.md not found at $SKILL; poteto mode is off in this session. Setup log: ~/.claude/setup.log"
fi
bash "$HOME/.claude/bin/codex_check.sh" || [ $? -ne 1 ] || bash "$HOME/.claude/bin/codex_login.sh"
exit 0
