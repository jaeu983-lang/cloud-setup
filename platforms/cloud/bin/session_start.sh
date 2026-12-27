#!/usr/bin/env bash
# SessionStart output becomes model context. Never request or display login codes.
if ! command -v codex >/dev/null; then
  echo "Astra CLI unavailable. For independent checks use a fresh opus-reviewer."
fi
exit 0
