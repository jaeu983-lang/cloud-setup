---
name: astra
description: Get a second opinion from GPT Astra. Use before building a design that has real alternatives, to review a finished non-trivial change or result, and to find a root cause after a failed fix. Also when the user says Astra, GPT or Codex should challenge, review or diagnose something.
---
When to call: `~/.claude/CLAUDE.md`, Delegation. Model and effort: `~/.claude/MODELS.md`.

1. Write a brief file in English in the scratchpad, never inside the project:
   - Goal in one sentence, and what done means.
   - Scope: files, diff command or base commit. Say which files hold private data so the reply does not quote them.
   - Decisions that apply, quoted, or the decision file's path.
   - design: the chosen design and the alternatives dropped. review: the test command and its result. diagnose: the symptom, how to reproduce it, what was tried and what happened.
   - Do not write your own suspicion or verdict. An independent view is the point.
2. Run it in the background (high effort takes minutes) and keep working on what does not depend on it, outside `--dir`:
   `bash ~/.claude/bin/astra.sh design|review|diagnose --dir <project> --brief <file> --out <file>`
   Add `--effort high` to a review of risky code (list: MODELS.md).
3. Read the reply and check each finding against the code or by a run. Apply only confirmed ones. A full redesign proposal becomes a fork for the user, not an edit.
4. Tell the user in one line what Astra changed, or that nothing survived the check.

Exit codes: 4 = files changed during the run, so check who changed them before going on. 5 or 7 = no usable answer. Do not switch to another model. Say in the report that the Astra step did not run, then continue.
