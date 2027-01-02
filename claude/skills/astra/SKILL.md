---
name: astra
description: Hand work to GPT Astra. Use before building a design that has real alternatives, to review a finished change or result (code, settings or rule documents), to write the tests before a calculation or threshold change or a bug fix, to find a root cause before fixing a non-trivial bug, and for reading, checking or a split-off lane that needs no judgment. In 코덱스 주도 (Codex-led) also for design, finding causes and implementation. Also when the user says Astra, GPT or Codex should challenge, review or diagnose something.
---
When to call: `~/.claude/CLAUDE.md`, Astra dispatch. Model and effort: `~/.claude/MODELS.md`.

1. Write a brief file in English in the scratchpad, never inside the project:
   - Goal in one sentence, and what done means.
   - Scope: files, diff command or base commit. Say which files hold private data so the reply does not quote them.
   - Decisions that apply, quoted, or the decision file's path.
   - design: the chosen design and the alternatives dropped. review: the test command and its result. diagnose: the symptom, how to reproduce it, what was tried and what happened.
   - review of a rule document: the old version (base commit), the list of its rules and where each one lives now, and the files that cite it or are cited by it.
   - test: the requirement in the user's or the spec's words, the names and signatures the tests call, worked values with their source, the test files it may write, the test command. Do not describe the implementation you have in mind.
   - Codex-led design: a `read --effort high` brief that asks for the design itself, with the alternatives compared and dropped.
   - read, test, verify, build: fill the matching template of `~/.claude/briefs.md` (Investigation, Test writing, Verification, Implementation).
   - Do not write your own suspicion or verdict. An independent view is the point.
2. Run it in the background (it takes minutes) and keep working on what does not depend on it, outside `--dir`:
   `bash ~/.claude/bin/astra.sh design|diagnose|review|test|read|verify|build --dir <project> --brief <file> --out <file>`
   `--effort high` raises a low mode; `--model luna` works only with `read`. When to use either: MODELS.md.
   `build`, `test` and `verify` can write under `--dir` but have no network and cannot commit: give `build` and `test` their own worktree, one per lane, then read the diff, test and commit it yourself. The worktree of `test` is at the commit before the change, so it cannot see the implementation.
3. Read the reply and check each finding against the code or by a run. Apply only confirmed ones. A full redesign proposal becomes a fork for the user, not an edit.
4. Tell the user in one line what Astra changed, or that nothing survived the check.

Use only a successful reply. On exit 4, inspect unexpected changes before continuing.
Any failure, missing tool, timeout or unusable reply triggers the fallback in CLAUDE.md, Astra dispatch.
For design, diagnose and review in Claude-led, call a fresh read-only `opus-reviewer`. In Codex-led, a failed design request (`read`), `build` or cause-finding `diagnose` follows 주도 모드 in CLAUDE.md; a failed review means `opus-reviewer` failed before it, so main checks by itself and says so. Otherwise, for read, test, verify and build use a fresh `worker`.
A stopped build or test may leave changes in its worktree. Never rerun a reviewer from a reviewer.
