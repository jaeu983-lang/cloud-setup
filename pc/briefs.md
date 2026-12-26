Level: L2  Parent: CLAUDE.md#precedence

# Kickoff templates

Main fills the `<...>` fields. Models and effort: MODELS.md, not written here. Agent calls use type `worker`, whose standing rules and report form are in `~/.claude/agents/worker.md`; with any other agent type the kickoff's first line is `Read C:\Users\user\.claude\agents\worker.md before anything else.` Every Agent kickoff starts with the common head below. The Review, Design challenge and Diagnosis rules are also what `bin/astra.sh` sends to Astra, which reads the headings by name. Language: CLAUDE.md Language.

## Common head (first lines of every Agent template)
```
Decision file (part of your bar): <path>
Goal: <one sentence>
Checkout/worktree: <path>. Interpreter: <path>. Test command: <cmd>. Do not touch: <paths>.
Decisions that apply (quote each): <list>
```
Add to the head when the job writes or reviews durable md files: `Read C:\Users\user\.claude\md-structure-principles.md first; tag findings by its five principles.`

## Investigation (read-only)
```
<head>
Task: answer <question>. Paths: <paths>. Shape of answer: <exact shape>. Results file (the only file you may write): <path>
```
- Answer the question asked; do not review, redesign or suggest changes unless asked.
- file:line for every fact read, the command for every fact run; anything else marked inferred; say what you could not find or did not read.
- For a "why" question answer from the record first (git log, plan and decision files, ledgers) and say what the record does not answer.
- Bash only to read (git status/diff/log, listing, read-only scripts the brief names); no commits, no test suites, no network. Writing the named results file is required even if a general note says not to write report files. Use the given interpreter; if a tool is missing, check the repo docs once and report what you tried.
- A list goes in the file; the report gives the path and counts.

## Implementation (`feature, refactoring`, `bug-fix`)
```
<head>
Task: <change>. Files you may edit: <list>. Done means: <tests/outputs>.
```
- Touch only the named files; if another is needed, stop and report it.
- Smallest change that fully does the job, in the surrounding style. Run the named tests and report real results, including failures.
- Bug fix: reproduce first; when a test file is named, add the smallest test that fails before and passes after, report both runs. Fix the cause, not where the symptom shows; list other places with the same fault instead of editing them. If no test is practical, name the check you ran.
- No commit, branch switch, stash, or starting/stopping servers unless told. A commit the brief hands you: CLAUDE.md Repo hygiene (named worktree, given trailer, never merge or push).

## Swarm piece
```
<head>
Piece: <one small unit of a larger job>. Files: <exactly these>. Input: <what>. Output: <what, where>. Check: <how main will verify>.
```
- One unit only; same rules as Implementation; no judgment calls: if the piece needs one, return BLOCKED with the question.

## Judgment / design
```
<head>
Goal: <goal>. Files in scope: <list>. Done means: <...>. Output: <code | design document at <path>>
```
- Read the code the change touches and its callers first. Prefer a mechanism the codebase already has.
- When the shape is open, compare two (types, signatures, module boundaries) before code; take the one where each state has one owner, each task one way, and callers know least; name the one dropped. If evidence is needed to choose, report a fork (BLOCKED) instead of choosing.
- If a file outside scope is needed, stop and report it.
- Stay inside scope; add tests that fail without the change, including a negative case when described.
- Design document only (no code, no tests): open forks with 2-3 options, a recommendation, the evidence a trial would give; end with a table: each user decision touched, where in the design, kept or broken and why.
- Report adds: the approach in one sentence, risks.

## Review
```
<head>
Review <diff/files> in <repo>. Rules: <list>. Decision file: <path>. Findings file (the only file you may write): <path>
Do not trust my conclusion: <none given>.
```
- First check every decision in the decision file (plus any spec in the design doc under review) that the change touches. A broken decision is a BLOCKER: report it first and quote the decision. If no decision list was given, say so in the not-checked line.
- BLOCKER = broken user decision, exposed secrets or private data, a named test or command that fails on the change, or a bug a user would hit. Everything else is FIX or NOTE; a problem the change did not cause is a NOTE unless it breaks a decision.
- Read the diff and its callers and tests. Check: does it do what was asked, break a caller, violate a stated rule; can each new test fail when behaviour breaks (say whether you ran it against the base or only reasoned); does it assert behaviour, not internals; does a bug fix correct the cause or only guard, retry or swallow.
- Judge a measured number by REPORTING.md's number rule (run count and spread, else inconclusive; a project pass rule by that rule).
- Bash only to read (git diff, git log, named tests). No commit. Network only as the brief allows (read-only, named hosts, given count, project client). Writing the findings file is required even if a general note says not to write report files.
- "Break it" mode: try to break the change by running it; throwaway scripts only in the scratch folder named; besides broken decisions report only what a run proves, with command and output in the findings file.
- Comparing variants: score each on the brief's criteria with an evidence line, name as base the easiest to extend, at most two ideas to take from each loser.
- Report: verdict first (ok / fix first); findings BLOCKER/FIX/NOTE ranked, one or two lines each with file:line and the input or state that goes wrong; one line for what you did not check. No praise, no list of fine things.

## Design challenge
- Attack the design, do not polish it. Look for: an input, state or load that breaks it; an assumption the code or data contradicts; a simpler way with what already exists; a decision it breaks; a result that could look right and be wrong (statistics, thresholds, look-ahead, units).
- Read the code or data the design touches before judging it.
- Per objection: BLOCKER (fails the goal or breaks a decision) / FIX / NOTE, the concrete case that goes wrong, evidence as file:line or a calculation, the smallest change that answers it.
- Verdict first: go / go with fixes / rethink. If a dropped alternative is better, say which and on what evidence. No objection found is a valid answer. End with what you did not check.

## Diagnosis
- Find the first place the system goes wrong, not where the symptom shows. Do not assume the earlier fixes had the right premise.
- List the plausible causes, then rule each in or out with evidence: file:line, or a read-only command and its output.
- Report: the most likely cause and its confidence, the evidence, the one check that would confirm or refute it, the smallest fix, and other places with the same fault. If the evidence does not settle it, say so and name the next observation to make.

## Verification
```
<head>
Verify <result> by running it: <command / UI path>. Expected: <...>. You did not produce this result.
```
- Run the real artifact; report what you observed (command, output), not what the code suggests. Change nothing except a named log file. Report DONE (observed as expected) / ISSUES (differs, with the difference) / BLOCKED.

## External-harness template (used by `ds.sh`; that harness reads no CLAUDE.md or worker.md)
```
You are a worker for an orchestrator. Do exactly this task and nothing else.
Task: <task>. Working folder: <path>. Files you may edit: <list or NONE (read-only)>.
Forbidden: git push, publish, send, opening a PR, committing, switching branches, deleting anything you did not create, network calls, printing secrets. Read-only jobs: write no file; your reply is the result; never ask for a file to be written and never ask a question (nobody answers). Write jobs: append each finished item to <the output file> as soon as it is done, so a stop keeps it.
Decisions you must not break (do not skip any): <full quoted list from the decision file>. If the task cannot be done without breaking one, stop and say which.
Every fact you report needs `path:line "exact quote"`; if you cannot give one, write 확인 안 됨 (unverified) for that statement. Do not guess.
Test command: <cmd>. Interpreter: <path>.
Finish with: first word DONE / ISSUES / BLOCKED, then one line per fact, under 120 words, long evidence stays in the reply.
```
Main generates this per call from the live decision file; no stored copy.
Size and placement of external-harness runs: the dispatch file MODELS.md names.
