Level: L3  Parent: MODELS.md#deepseek

# DeepSeek dispatch

Read only when a job uses DeepSeek (when that is: MODELS.md DeepSeek).

## Before a run
- Call `~/.claude/bin/ds.sh read|write --level low|high|max --brief <file> --out <file>`; `Agent` cannot start it. The model is the `ds_model:` line in MODELS.md.
- DeepSeek reads neither CLAUDE.md nor worker.md: use the external-harness template in `briefs.md`.
- Level: split pieces and mechanical work = low; any other work = high; max only for the retry below.
- Size: at most 25 items when each needs web reading plus tool checks; at most 8 DeepSeek runs at once.
- Place: a read run's `--dir` is never a folder another run writes. For writes in a Git repository, use a linked worktree (`git worktree add`). Switching branches in the primary worktree still fails. Outside a Git repository the command only warns.
- Key: on the PC the user sets it as a user environment variable (`OPENCODE_API_KEY`); in the cloud it is a network secret (CLAUDE.md In the cloud). Never ask for or write its value.

## During a run
- Only stderr shows liveness (`{{error_log}}`, one line per tool call): when it has not grown for 30 minutes, main checks the run instead of waiting.
- Stopping a run by hand: kill the whole process tree (`{{kill_tree}}` on the opencode PID); killing the bash wrapper leaves opencode writing.

## After a run
- Every fact needs `path:line "quote"`. `ds.sh verify <result>` checks file, line range and quote (at least 3 chars; zero citations fails, exit 6) and prints the failure rate. An unverifiable fact is not used; unquoted statements are reported as 확인 안 됨; main greps 3 key facts (or 20%).
- A `worker` or main verifies the result, never DeepSeek itself.
- On a failed check or an empty reply, retry once at max with the failure attached, then hand over (MODELS.md DeepSeek). Same-text repetition means split the work smaller and run low.

## When it stops
A run that fails after it started keeps `<out>.partial` and `<out>.err`.

| Exit | Meaning | Do |
|---|---|---|
| 3 | not logged in | use `worker`, do not stop; say so once in the card's 다음 row (the user fixes it) |
| 4 | a read run's folder changed: files or git state (HEAD, branch tip, staged changes, stash) | main decides; nothing is repaired. Writes outside `--dir` are not detected. Tests that create files (other than `__pycache__`) belong in `write` mode in a scratch worktree |
| 7 | past `DS_TIMEOUT` seconds (default 7200) | check the worktree, then split the brief smaller or raise `DS_TIMEOUT`; never rerun the same brief unchanged |
| 8 | OpenCode Go's 5-hour limit | do not retry at max; use the fallback until it resets, and say so once in the card |
