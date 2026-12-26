Level: L3  Parent: MODELS.md#deepseek

# DeepSeek dispatch

Read only when a job uses DeepSeek (when that is: MODELS.md DeepSeek).
- DeepSeek cannot be started with `Agent`. Call `~/.claude/bin/ds.sh read|write --level low|high|max --brief <file> --out <file>` (model string = the `ds_model:` line in MODELS.md + `#<level>`).
- DeepSeek reads neither CLAUDE.md nor worker.md: use the external-harness template in `briefs.md`.
- Size and placement: a run whose items each need web reading plus tool checks carries at most 25 items; a read run's `--dir` is never a folder another run writes (the read guard then fails the run, exit 4); at most 8 DeepSeek runs at once.
- Hang guard: `ds.sh` stops a run after `DS_TIMEOUT` seconds (default 7200; exit 7). Then check the worktree and split the brief smaller or raise `DS_TIMEOUT`; never rerun the same brief unchanged. A run that fails after it started keeps `<out>.partial` and `<out>.err`. Only stderr shows liveness (`%TEMP%/tmp.*/err`, one line per tool call): when it has not grown for 30 minutes, main checks the run instead of waiting. Stopping a run by hand: kill the whole process tree (`taskkill /T /F` on the opencode PID); killing the bash wrapper leaves opencode writing.
- Read-only guard: run without `--auto`, with the read-only agent; `ds.sh` exits 4 with a change list if the target folder's files or its git state (HEAD, branch tip, staged changes, stash) differ afterwards (no repair; main decides). Writes outside `--dir` cannot be detected. Write mode refuses a repo's primary worktree (separate worktree or branch required) and only warns when `--dir` is not a git repo. Tests that create files (other than `__pycache__`) trip the read guard: run them in `write` mode in a scratch worktree.
- Read results: every fact needs `path:line "quote"`. `ds.sh verify <result>` checks file, line range and quote (at least 3 chars; zero citations fails, exit 6) and prints the failure rate; an unverifiable fact is not used (retry at max); unquoted statements are reported as 확인 안 됨; main greps 3 key facts (or 20%).
- Usage limit: exit 8 (`QUOTA`) is OpenCode Go's 5-hour limit; do not retry at max, use the fallback until it resets, and say so once in the card.
- Not logged in: `ds.sh` checks auth first and exits 3 (`NOT_LOGGED_IN`) with one line. Use `worker`, do not stop, and say so once in the card's 다음 row (the user fixes it; see the next line).
- On the PC the user sets the OpenCode key as a user environment variable (`OPENCODE_API_KEY`); in the cloud it is a network secret (CLAUDE.md In the cloud). Never ask for or write the key value.
- Level: split pieces and mechanical work = low; any other work = high. On a failed check, retry once at max with the failure attached, then hand over (MODELS.md DeepSeek). Same-text repetition means split the work smaller and run low. An empty max reply counts as a failure.
- A result made by DeepSeek is verified by a `worker` or main, never by itself.
