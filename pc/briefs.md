Level: L2  Parent: CLAUDE.md#precedence

# Kickoff templates

Main fills the `<...>` fields. Models and effort: MODELS.md, not written here. Agent calls use type `worker`, whose standing rules and report form are in `~/.claude/agents/worker.md`; with any other agent type the kickoff's first line is `Read C:\Users\user\.claude\agents\worker.md before anything else.` `bin/astra.sh` finds the rules it sends to Astra by the headings below, so a renamed heading needs the script changed too. Order: as in a job.

## Common head (first lines of every Agent template)
```
Decision file (part of your bar): <path>
Goal: <one sentence>
Checkout/worktree: <path>. Interpreter: <path>. Test command: <cmd>. Do not touch: <paths>.
Decisions that apply (quote each): <list>
```
Add to the head when the job writes or reviews durable md files: `Read C:\Users\user\.claude\md-structure-principles.md first; tag findings by its five principles.`

## Investigation
```
<head>
Task: answer <question>. Paths: <paths>. Shape of answer: <exact shape>. Results file (the only file you may write): <path>
```
- Answer the question asked; do not review, redesign or suggest changes unless asked.
- file:line for every fact read, the command for every fact run; anything else marked inferred; say what you could not find or did not read.
- For a "why" question answer from the record first (git log, plan and decision files, ledgers) and say what the record does not answer.
- Bash only to read (git status/diff/log, listing, read-only scripts the brief names); no commits, no test suites, no network. Write the named results file even if a general note says not to write report files. Use the given interpreter; if a tool is missing, check the repo docs once and report what you tried.
- A list goes in the file; the report gives the path and counts.

## Design challenge
- Attack the design, do not polish it. Look for: an input, state or load that breaks it; an assumption the code or data contradicts; a simpler way with what already exists; a decision it breaks; a result that could look right and be wrong (statistics, thresholds, look-ahead, units).
- Read the code or data the design touches before judging it.
- Per objection: BLOCKER (fails the goal or breaks a decision) / FIX / NOTE, the concrete case that goes wrong, evidence as file:line or a calculation, the smallest change that answers it.
- Verdict first: go / go with fixes / rethink. If a dropped alternative is better, say which and on what evidence. No objection found is a valid answer. End with what you did not check.

## Diagnosis
- Find the first place the system goes wrong, not where the symptom shows. Do not assume the earlier fixes had the right premise.
- List the plausible causes, then rule each in or out with evidence: file:line, or a read-only command and its output.
- Report: the most likely cause and its confidence, the evidence, the one check that would confirm or refute it, the smallest fix, and other places with the same fault. If the evidence does not settle it, say so and name the next observation to make.

## Judgment / design
```
<head>
Goal: <goal>. Files in scope: <list>. Done means: <...>. Output: <code | design document at <path>>
```
- Implementation's rules apply. Read the code and its callers first; prefer a mechanism the codebase already has.
- When the shape is open, compare two (types, signatures, module boundaries) before code; take the one where each state has one owner, each task one way, and callers know least; name the one dropped. If evidence is needed to choose, report a fork (BLOCKED) instead of choosing.
- Add tests that fail without the change, a negative case included when described.
- Design document only (no code, no tests): open forks with 2-3 options, a recommendation, the evidence a trial would give; end with a table: each user decision touched, where in the design, kept or broken and why.
- Report adds: the approach in one sentence, risks.

## Test writing
```
<head>
Requirement (quoted, with its source): <...>. Names and signatures to call: <...>. Worked values and their source: <...>. Test files you may write: <list>. Test command: <cmd>.
```
- The code under test is not written yet, or still has the bug. Take every expected value from the requirement or by an independent calculation shown in the test, never from what the present code returns.
- Test what a caller can observe. Cover the normal case, each boundary the requirement names, and one input that must fail or be refused. The fewest tests that do this.
- Write only the named test files. Run them on the present code and report which fail and why: a new behaviour or a bug must fail because of what is missing, not because of an import or a typo; a name that does not exist yet is the one allowed cause.
- Where the requirement leaves a case open, write no test for it; list it as a question.

## Implementation
```
<head>
Task: <change>. Files you may edit: <list>. Done means: <tests/outputs>.
```
- Touch only the named files; if another is needed, stop and report it.
- Smallest change that fully does the job, in the surrounding style. Run the named tests and report real results, including failures.
- Bug fix: reproduce first; when a test file is named, add the smallest test that fails before and passes after, report both runs. Fix the cause, not where the symptom shows; list other places with the same fault instead of editing them. If no test is practical, name the check you ran.
- One small unit of a larger job: name the unit, its input, its output and how main will check it. It takes no judgment calls; if the piece needs one, return BLOCKED with the question.
- No commit, branch switch, stash, or starting/stopping servers unless told. A commit the brief hands you: in the named worktree, with the given trailer, never a merge or push.

## Verification
```
<head>
Verify <result> by running it: <command / UI path>. Expected: <...>. You did not produce this result.
```
- Run the real artifact; report what you observed (command, output), not what the code suggests. Change nothing except a named log file. Report DONE (observed as expected) / ISSUES (differs, with the difference) / BLOCKED.

## Review
```
<head>
Review <diff/files> in <repo>. Rules: <list>. Decision file: <path>. Findings file (the only file you may write): <path>
Do not trust my conclusion: <none given>.
```
- First check every decision in the decision file (plus any spec in the design doc under review) that the change touches. A broken decision is a BLOCKER: report it first and quote the decision. If no decision list was given, say so in the not-checked line.
- BLOCKER = broken user decision, exposed secrets or private data, a named test or command that fails on the change, or a bug a user would hit. Everything else is FIX or NOTE; a problem the change did not cause is a NOTE unless it breaks a decision.
- Read the diff, its callers and tests. Check: does it do what was asked, break a caller or a stated rule; can each new test fail when behaviour breaks (say whether you ran it against the base); does it assert behaviour, not internals; does a bug fix correct the cause or only guard, retry or swallow.
- Rule documents (files that agents follow): read `C:\Users\user\.claude\md-structure-principles.md` and tag each finding with its principle. Check every rule of the old version against the new one: kept, moved (where) or dropped (is that stated). Look for two rules that answer one case differently, across files too, and for a trigger no one would notice. A rule lost or reversed without being stated is a BLOCKER.
- Judge a measured number by REPORTING.md's number rule (run count and spread, else inconclusive; a project pass rule by that rule).
- Bash only to read (git diff, git log, named tests). No commit. Network only as the brief allows (read-only, named hosts, given count, project client). Write the named findings file even if a general note says not to.
- "Break it" mode: try to break the change by running it; throwaway scripts only in the scratch folder named; besides broken decisions report only what a run proves, with command and output in the findings file.
- Comparing variants: score each on the brief's criteria with an evidence line, name as base the easiest to extend, at most two ideas to take from each loser.
- Report: verdict first (ok / fix first); findings BLOCKER/FIX/NOTE ranked, one or two lines each with file:line and the input or state that goes wrong; one line for what you did not check. No praise or list of fine things.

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
Main fills this per call from the live decision file and stores no copy. Size and placement of these runs: deepseek.md.
