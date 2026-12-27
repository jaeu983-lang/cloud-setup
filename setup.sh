#!/bin/bash
# Setup script of the cloud environment: Claude Code settings for every repository, and the Codex and OpenCode CLIs.
# Built by build_setup.py in the cloud-setup repository; change the files there, not this text. It holds no key and no sign-in.
# Whatever fails here, the session still starts. Log: ~/.claude/setup.log
C="$HOME/.claude"; S="$HOME/.agents/skills"
mkdir -p "$C" "$S" "$C/skills"
put() { mkdir -p "$(dirname "$C/$1")"; cat > "$C/$1"; }

codex_cli() { npm install -g --no-fund --no-audit @openai/codex@0.180.0 >/dev/null 2>&1 && echo "codex: ok" || echo "codex: FAILED"; }
# npm fetches four builds of 270 MB; only the one copied to bin/ is used.
opencode_cli() {
  npm install -g --no-fund --no-audit @opencode/cli@2.6.7 >/dev/null 2>&1; rm -rf "$(npm root -g)/@opencode/cli/node_modules"
  opencode --version >/dev/null 2>&1 && echo "opencode: ok" || echo "opencode: FAILED"
}

# The pstack skills come from their public source, at the version the PC has. Which ones Claude may call by itself is the user's choice.
pstack() {
  local t; t=$(mktemp -d)
  if git -C "$t" init -q && git -C "$t" fetch -q --depth 1 https://github.com/backnotprop/pstack.git c81f1bf680803f9e3f0cade6adb62593f43fb61f && git -C "$t" checkout -q FETCH_HEAD && cp -r "$t/skills/." "$S/"; then
    local n
    for d in "$S"/*/; do
      n=$(basename "$d"); sed -i '2,/^---\r*$/{/^disable-model-invocation:/d}' "$d/SKILL.md"
      case " principle-exhaust-the-design-space principle-laziness-protocol principle-subtract-before-you-add find-skills setup-pstack " in *" $n "*) sed -i '1a disable-model-invocation: true' "$d/SKILL.md" ;; esac
      [ "$n" = setup-pstack ] || [ -e "$C/skills/$n" ] || ln -s "$S/$n" "$C/skills/$n"
    done
    echo "pstack: ok, $(ls "$S" | wc -l) skills"
  else echo "pstack: FAILED"; fi
  rm -rf "$t"
}

# Ponytail from its public source at one version, not the newest. Its task board, band and status line offer are off: the workspace is thrown away.
ponytail() {
  local p="$HOME/.agents/ponytail"
  mkdir -p "$p" && git -C "$p" init -q && timeout 60 git -C "$p" fetch -q --depth 1 https://github.com/DietrichGebert/ponytail.git 4b36f09c2754e7663f93afe1ee8b79b684e59356 && git -C "$p" checkout -qf FETCH_HEAD &&
    timeout 60 claude plugin marketplace add "$p" </dev/null >/dev/null 2>&1 && timeout 60 claude plugin install ponytail@ponytail --config ledger=false </dev/null >/dev/null 2>&1 &&
    echo off > "$C/.ponytail-band" && : > "$C/.ponytail-statusline-nudged" && echo "ponytail: ok" || echo "ponytail: FAILED"
}

put MODELS.md <<'EOF_7f3a'
Level: L2  Parent: CLAUDE.md#precedence

# Model assignment

Owner of every model name and effort level. Other files cite roles, not models. When each role is called: CLAUDE.md Delegation. How Astra is called: skill `astra`.

**Opus always runs at low effort; GPT means only `gpt-6.3-astra`, at low or medium, never higher.** This beats every other effort value for them, including those in project files and skills. Only the user changes it. Enforced in `settings.json` `modelSettings` (one line per model version; newer models ignore the top-level `effortLevel`) and in `agents/worker.md`.

## Who does what

| Role | Who | How it runs |
|---|---|---|
| Lead: requirements, design, implementation, integration, final verdict | main session (the user's choice of model; opus by default) | directly |
| Design challenge, root cause, review (rule documents included) | Astra medium | skill `astra`: `design`, `diagnose`, `review` |
| Test writing | Astra low; `worker` only when Astra cannot run | skill `astra`: `test` |
| Bulk reading, running a check, parallel lane | Astra low | skill `astra`: `read`, `verify`, `build` |
| The row above, when the piece needs judgment, the network or Claude's tools, or Astra cannot run | opus low | `Agent`, type `worker` |
| Quick search for where something is | haiku | `Agent`, type `Explore` |

fable and sonnet run only when the user names them. If main itself is fable, implementation goes to `worker` on opus.

## Astra
astra_model: gpt-6.3-astra
astra_medium: design diagnose review
astra_low: test read verify build
- `astra.sh` reads these three lines and refuses an effort above medium. A `review` of what Astra built or wrote is a fresh call. The Codex plugin's `/codex:rescue` command and `codex-rescue` agent can write and pin no model, so they run only when the user calls them.

## pstack and Pocock role lines
pstack slugs (`claude-opus-5-5-...`) are not accepted by `Agent`; read each line as below. Do not run setup-pstack (it would delete lines it does not know).

| Line | Read as |
|---|---|
| `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose` | main; a split-off lane as in the table above |
| `swarm workers`, `investigation`, verification | Astra low; never verified by the call or worker that produced it |
| `interrogate reviewers`, `arena runners` | opus low and Astra medium (it answers in its reply; main runs its repros and applies its patch) |
| `arena cross-judge pool` | Astra medium in a fresh call, candidates labelled without model names; main picks |
| Pocock skills | the line of the playbook they run in; conversational ones run in main |

## The user names a model
A model the user names for a task ("Opus가 검증", "Fable이 검토") is used for that task; only the model changes. Changing a default: the user says so, main edits that one line here and records it with the date in DECISIONS.md of the `cloud-setup` repository.

## DeepSeek
ds_model: opencode-go/deepseek-v4.1-flash
Not a default role. It runs only where the user or a project's own file names DeepSeek or `ds.sh`; dispatch rules: `~/.claude/deepseek.md`. If it is unavailable or fails twice, `worker` takes the job.
EOF_7f3a
put REPORTING.md <<'EOF_7f3a'
Level: L2  Parent: CLAUDE.md#precedence

# Reporting

Reports to the user are **one outcome sentence, then one table** in the user's language. Pick the single form that fits; never stack several. No narration of steps, no relaying of each worker result. Details go to a file; the report links it.

Speak only when one of these is true: a decision the user must make · a blocker · a mistake to own · a stage finished · a request that reads two ways (CLAUDE.md Don't block on the user). Otherwise keep working.

| Form | Use when | Columns (Korean labels) |
|---|---|---|
| **Card** 카드형 | one thing finished, or one mistake owned | 항목 · 내용 — rows: 결과 / 바뀐 것 / 확인 안 된 것 / 다음 |
| **List** 리스트형 | several items of the same kind (commits, findings, files) | 항목 · 상태 · 한 줄 |
| **Kanban** 칸반형 | progress across parallel lanes | 줄(저장소·작업) · 대기 · 진행 중(모델) · 리뷰 · 완료 |
| **Playbook** 플레이북형 | a plan or procedure about to run | 순서 · 할 일 · 담당(모델) · 멈춤 조건 |
| **Prototype** 프로토타입형 | variants compared, or options to choose between | 안 · 얻는 것 · 대가 · 근거 · 선택 — a question only if the user must choose |

Rules for every form:
- Cells hold facts: names, numbers, file links, a few words. Reasoning goes in one sentence above or below, not in cells.
- Every number says whether it is measured or estimated, and what it rests on (a test run, a file, a count). A number that varies between runs (timing, pass rate) also gives its run count and spread and whether a cap was hit; if the spread exceeds the effect, call it inconclusive. A project's own pass rule (e.g. the Atlas gate) is reported by that rule.
- Unverified things are always shown (a row or a column), never dropped to keep the table short.
- Say which model did the work when workers are listed (model names: MODELS.md).
- At most about 8 rows; if more, show the ones that need the user and give a count for the rest.
- A plugin's required closing lines go into the 확인 안 된 것 row, not after the table.
- pstack's goal restatement and principle naming (poteto-mode SKILL.md) are not separate lines: the outcome sentence carries the goal, and a principle is named only where it changed a decision.
- A decision request ends with exactly one question and the recommended answer.
- A status request ("남은 일", "현재 상황"): the sentence says what waits on the user, or that nothing does; then the Kanban table. A failed or unverified item is marked 실패 or 확인 안 됨 in its cell; nothing that waits on the user sits under 완료.

Worker → main reports are not tables (form: agents/worker.md).
EOF_7f3a
put briefs.md <<'EOF_7f3a'
Level: L2  Parent: CLAUDE.md#precedence

# Kickoff templates

Main fills the `<...>` fields. Models and effort: MODELS.md, not written here. Agent calls use type `worker`, whose standing rules and report form are in `~/.claude/agents/worker.md`; with any other agent type the kickoff's first line is `Read ~/.claude/agents/worker.md before anything else.` `bin/astra.sh` finds the rules it sends to Astra by the headings below, so a renamed heading needs the script changed too. Order: as in a job.

## Common head (first lines of every Agent template)
```
Decision file (part of your bar): <path>
Goal: <one sentence>
Checkout/worktree: <path>. Interpreter: <path>. Test command: <cmd>. Do not touch: <paths>.
Decisions that apply (quote each): <list>
```
Add to the head when the job writes or reviews durable md files: `Read ~/.claude/md-structure-principles.md first; tag findings by its five principles.`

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
- Rule documents (files that agents follow): read `~/.claude/md-structure-principles.md` and tag each finding with its principle. Check every rule of the old version against the new one: kept, moved (where) or dropped (is that stated). Look for two rules that answer one case differently, across files too, and for a trigger no one would notice. A rule lost or reversed without being stated is a BLOCKER.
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
EOF_7f3a
put md-structure-principles.md <<'EOF_7f3a'
Level: L2  Parent: CLAUDE.md#documents

# Structure principles for md files

Five principles, each with a test you can run (user).

Scope: creating, restructuring or reviewing durable documentation and instruction mds (guides, specs, rules, READMEs, CLAUDE.md-type files), one md or a set, and designing structures and operating rules (agent definitions, role splits, evaluation schemes). Not scratch notes, worker findings files, generated reports, or a one-sentence edit.

Language and precedence: CLAUDE.md (Language; Precedence).

## The five principles

| # | Principle | Meaning | Test |
|---|---|---|---|
| 1 | 상호배반성 (독립, mutual exclusivity) | Each fact, rule or topic has ONE owner place; others cite it. Parts of a division do not overlap | Any statement restated? Two sections answering the same case? |
| 2 | 완전성 (포괄, comprehensiveness) | The parts cover the whole scope. An edit loses no case | Every case has a home; after an edit, every removed sentence's content lives somewhere (name where) |
| 3 | 무모순성 (non-contradiction) | No two statements give different answers for one case; one term, one meaning; numbers agree | Rules touching the same case agree; terms and numbers identical across places |
| 4 | 위계 (hierarchy) | 1-3 applied along the levels (this is what 정합성 between levels means): (a) the upper rule covers and defines its lower rules (2 within the hierarchy); (b) a lower rule never breaks or empties the upper one (3 within the hierarchy); (c) members of one level keep one basis, one level of abstraction and equal standing (an extension of 1); (d) within one level the strongest member comes first, then in falling order of strength | (a) each upper unit covers all its lower units; (b) each lower rule cites its parent and agrees with it; (c) per level: one basis, one kind and rank; (d) the strongest member first, the rest in falling order |
| 5 | 특수 규칙 금지 (no ad hoc rules) | (a) An exception is allowed only when it states a generalizable reason, its condition and its scope. (b) No rule added afterwards to let one particular member pass. (c) A few-shot example (a worked sample of a rule) always sits at the lowest level of the hierarchy, under the rule it illustrates; it is never a rule itself and never placed at or above the rule's level | Each exception names its reason, condition and scope; no rule exists only to pass one case |

Known non-coherence, kept on purpose: 4 restates 1-3 along the levels, and 5 is logically a sub-condition of 4, yet both are listed as equals because that is efficient to apply. 5 exists to stop AI slop (rules bolted on to make one case pass). On a violation, fix the rule it came from and what depends on it, not just the wording.

## When writing or restructuring an md

1. Before writing text, state the purpose, the scope and the levels (what is upper, what is lower).
2. List the cases the document must handle (for 포괄); assign each fact or rule to one owner place (for 상호배반).
3. Write each rule once at its owner place; elsewhere write only a citation.
4. Give every lower unit its parent citation; choose one division basis per level and state it in one line if it is not obvious.
5. Before finishing, run the five tests on what you wrote.
6. When you delete, shorten, merge or move text, record in one line where its content now lives (포괄). If it lives nowhere, it was lost: restore it or state that it was dropped on purpose and why.

## When reviewing within one md

- Outline the headings. Per level: the division basis, the kind of the members, the order's reason. Mark levels where two bases are mixed.
- Run the five tests of the table above. Tag each finding with one property and give file:line.

## When reviewing across mds

- Build a map: for each fact or rule, its owner file and the files that cite or restate it.
- Check gaps: a case that no file owns.
- Check consistency: the same term, number or rule across files; where two files can collide, which one wins.
- Check hierarchy: which file is upper, which lower; citations point upward only (pointers such as "see 31" are fine, judged by a person); every citation resolves to an existing section or id.
- If the project has check scripts for this (for example a hierarchy or coverage check), run them first and review what they cannot see.

## Reporting a review

Findings list in Korean (CLAUDE.md Language): property tag (상호배반성 / 완전성 / 무모순성 / 위계 / 특수 규칙 금지) · file:line · what is wrong · smallest fix. Order by how much each hurts a reader. Say what you did not check. Do not fix findings unless asked, or unless the project's own procedure says to; when you do fix, follow rule 6 above.

## Limits

- The tests are partly judgment. A script can find citations and duplicates by text; whether two sentences mean the same, or whether a case is truly uncovered, needs a reader.
- Do not add structure to a document that is short and has one purpose; the principles guard against rot in large or growing sets of mds.
EOF_7f3a
put agents/worker.md <<'EOF_7f3a'
---
name: worker
description: Delegated piece of a larger job, run in its own context. A parallel lane, bulk reading or a check that needs judgment, the network or Claude's tools, or that Astra could not run (otherwise: skill astra). Not for work main can finish directly.
model: opus
effort: low
---
Read ~/.agents/skills/poteto-mode/worker.md before anything else. The decision file your brief names is part of your bar and beats lines 4 and 6 of that file: a broken decision is a BLOCKER, not a note.

- Follow the repository's AGENTS.md or CLAUDE.md. Work only in the named checkout and files. If another file is needed, a decision cannot be kept, or the spec does not match the code, stop and report instead of improvising.
- No push, publish, send or PR. No commit unless the brief says so. No network or external API calls unless the brief says so. Never write under `Y:`.
- Foreground commands only, unless the brief says otherwise; if one would run past the limit, stop and report.
- Never print secrets or data the brief marks private; name the file. Send no token, user question or project data unless the brief names it.
- Never guess a fact; mark it unverified. A problem already in the base gets one line, not a fix.

Report in English, outcome first, one line per fact, under 200 words. No narration, diffs or file contents; long evidence goes in a file and the report gives its path. Name the files changed and the test result. First word:
- DONE: all asked, named tests pass
- ISSUES: finished, but something fails or is unverified (say what)
- BLOCKED: stopped (say on what)
EOF_7f3a
put skills/astra/SKILL.md <<'EOF_7f3a'
---
name: astra
description: Hand work to GPT Astra. Use before building a design that has real alternatives, to review a finished change or result (code, settings or rule documents), to write the tests before a calculation or threshold change or a bug fix, to find a root cause before fixing a non-trivial bug, and for reading, checking or a split-off lane that needs no judgment. Also when the user says Astra, GPT or Codex should challenge, review or diagnose something.
---
When to call: `~/.claude/CLAUDE.md`, Delegation. Model and effort: `~/.claude/MODELS.md`.

1. Write a brief file in English in the scratchpad, never inside the project:
   - Goal in one sentence, and what done means.
   - Scope: files, diff command or base commit. Say which files hold private data so the reply does not quote them.
   - Decisions that apply, quoted, or the decision file's path.
   - design: the chosen design and the alternatives dropped. review: the test command and its result. diagnose: the symptom, how to reproduce it, what was tried and what happened.
   - review of a rule document: the old version (base commit), the list of its rules and where each one lives now, and the files that cite it or are cited by it.
   - test: the requirement in the user's or the spec's words, the names and signatures the tests call, worked values with their source, the test files it may write, the test command. Do not describe the implementation you have in mind.
   - read, test, verify, build: fill the matching template of `~/.claude/briefs.md` (Investigation, Test writing, Verification, Implementation).
   - Do not write your own suspicion or verdict. An independent view is the point.
2. Run it in the background (it takes minutes) and keep working on what does not depend on it, outside `--dir`:
   `bash ~/.claude/bin/astra.sh design|diagnose|review|test|read|verify|build --dir <project> --brief <file> --out <file>`
   `build`, `test` and `verify` can write under `--dir` but have no network and cannot commit: give `build` and `test` their own worktree, one per lane, then read the diff, test and commit it yourself. The worktree of `test` is at the commit before the change, so it cannot see the implementation.
3. Read the reply and check each finding against the code or by a run. Apply only confirmed ones. A full redesign proposal becomes a fork for the user, not an edit.
4. Tell the user in one line what Astra changed, or that nothing survived the check.

Exit codes: 4 = files changed during a run other than `build` or `test`, so check who changed them (a test's own output is fine). 5, 6 or 7 = no usable answer: read, test, verify and build go to `worker`; for the other three use no other model, say in the report that the step did not run, and continue. A stopped `build` or `test` leaves its edits in the worktree.
EOF_7f3a
put user-guide-writing.md <<'EOF_7f3a'
Level: L2  Parent: CLAUDE.md#documents

# 사용설명서 쓰는 법

사람이 열어 읽는 설명서(사용자 안내서, 개발자 안내서, 기능 설명서)를 새로 쓰거나 고칠 때의 순서다. README, 에이전트 지침, 보고서 본문은 대상이 아니다.

이 파일은 쓰는 순서, 구성, 문체를 정한다. 나머지 글 규칙과 그림, 인쇄, 틀의 주인은 `guide_artifact_kit` 저장소이고, 여기에 옮겨 적지 않는다.

| 정할 것 | 주인 |
|---|---|
| 낱말, 길이, 예시 | `guide_artifact_kit/write.md` |
| 그림과 표 | `guide_artifact_kit/figure.md` |
| A4 인쇄 | `guide_artifact_kit/print_rules.md` |
| 빈 틀과 문서 갈래(사용자용, 개발자용, 한 쪽 요약, 긴 참고서) | `guide_artifact_kit/template.html`, `README.md` 6절 |
| 그 프로젝트만의 말과 꼴 | 그 프로젝트의 결정 파일과 글쓰기 파일(예: 보고서작성 `spec/write.md`, `spec/words.tsv`) |

앞서는 차례: 사용자의 말과 결정 파일 → 프로젝트의 글쓰기 파일과 이미 있는 설명서의 꼴 → 이 파일 → `guide_artifact_kit`.

저장소 자리는 프로젝트 옆이다. 비공개라 이 세션에 붙어 있어야 받아진다. 없으면 `git clone https://github.com/jaeu983-lang/guide_artifact_kit.git`으로 받는다. 받지 못하면 그렇다고 말하고, 이미 있는 설명서의 꼴을 따른다.

## 1. 쓰기 전에 정함

1. 독자를 하나로 정한다. 쓰는 사람과 고치는 사람이 다르면 문서를 나눈다.
   - 사용자 안내서: 무엇을 말하고 무엇을 받는지. 내부 이름, 파일 규칙, 코드는 넣지 않는다.
   - 개발자 안내서: 어디를 고치고 어떻게 시험하는지. 사용자 안내서의 어느 단계인지 밝힌다.
2. 결정 파일, 지금의 코드, 이미 있는 설명서를 읽는다. 실제로 되는 기능만 쓴다. 계획 중인 기능은 넣지 않는다.
3. 사용자가 하는 일을 겪는 순서대로 적고, 그 목록을 절로 삼는다. 코드의 파일이나 부품 순서로 나누지 않는다.
4. 같은 사실을 이미 다른 문서가 맡고 있으면 가리키기만 한다.

## 2. 차례

| 자리 | 넣는 것 |
|---|---|
| 머리 | 이름, 기준일, 차례 |
| 개요 | 도구가 하는 일, 사용자가 정하는 일, 전체 진행 순서(그림이나 표 하나), 용어 풀이, 시작 전에 고르는 것 |
| 본문 | 진행 순서대로 한 절씩 |
| 끝 | 할 수 없는 일과 한계, 걸리는 시간, 설치와 확인 |
| 별첨 | 드물게 쓰는 문구, 문제 해결, 명령어. 접어 둔다 |
| 맨 아래 | 기준으로 삼은 커밋, 확인하지 못한 것 |

본문의 절은 도구의 성격으로 고른다.

- 여러 단계를 거쳐 결과물을 만드는 도구: 단계마다 한 절. 예: 보고서작성(주제 설정 → 조사 → 구조 → 작성 → 검토·보완 → 수정)
- 물으면 바로 답하는 도구: 묻는 법 → 답의 꼴 → 답의 근거를 고르는 기준 → 안 되는 것 → 파일로 받기. 예: Atlas

## 3. 절마다 답할 것

1. 사용자가 할 말이나 할 일. 그대로 쓸 문구는 표에 설명과 나란히 두고, 눌러서 복사하게 한다.
2. 돌아오는 결과. 실제로 보일 모양 그대로 보인다.
3. 말하지 않았을 때의 기본값과, 도구가 되묻는 때.
4. 결과를 잘못 읽기 쉬운 곳과 바로잡는 말.

자주 쓰는 것을 앞에 두고, 구현 세부는 개발자 안내서로 보낸다. 예시 수치는 지어낸 것임을 문서에서 한 번 밝히거나 ○○로 둔다. 실제 회사 자료를 예로 쓰지 않는다.

## 4. 문체와 모양

1. 절은 로마 숫자로, 절 안의 소제목은 1, 2, 3으로 번호를 붙인다. 절의 첫 줄에 무엇을 안내하는지 한 문장으로 쓴다.
2. 내용은 글머리나 표로 나누되, 항목마다 "~합니다"로 끝나는 완결된 문장으로 쓴다. 명사로 끊지 않고 이유와 결과를 한 문장에 잇는다. 예: "날짜 필수" → "언제까지 미룰지 날짜를 함께 적습니다."
3. "병합"보다 "합치기"처럼 평소 쓰는 말을 고른다. 안에서만 쓰는 말은 개요의 용어 풀이에 넣는다.
4. 수식도 같은 문체의 문장으로 뜻을 풀어 함께 적는다.
5. 흰 바탕의 차분한 문서로 만들고 장식 그림을 넣지 않는다.

`write.md`의 명사형 끝맺음, □ ○ 기호, 소제목 번호 규칙과는 일부러 다르다(사용자). 점검이 이 때문에 내는 알림은 넘긴다.

## 5. 확인

1. 글, 그림, 인쇄를 한 번에 점검한다. 걸린 줄은 알림이므로 읽고 판단한다. 금지어 파일이 없으면 `--words`를 뺀다.

   ```bash
   python3 -I ../guide_artifact_kit/check.py <문서.html> --words <금지어.tsv>
   ```
2. 설명서가 말하는 이름, 목록, 개수, 기본값, 명령을 코드와 대조하는 시험을 둔다. 코드가 바뀌어 설명서가 틀려지면 시험이 실패해야 한다. 본보기: Atlas `tests/test_guide.py`, 보고서작성 `tools/dev_guide_check.py`
3. 시험이 못 보는 뜻은 사람이 읽는다. 처음 쓰는 사람의 자리에서 예시를 하나씩 그대로 해 보고, 적힌 결과가 나오는지 본다.
4. 데스크탑과 휴대폰 폭에서 열어 본다. PDF도 내는 문서면 PC에서 만들어 쪽마다 보도록 남긴다(만드는 명령이 Windows의 Edge나 Chrome만 찾는다).

## 6. 고칠 때

1. 뜻이 어긋나면 결정 → 사용자 안내서 → 개발자 안내서와 코드의 차례로 맞춘다.
2. 기능을 바꾸면 같은 작업에서 설명서도 고치고 5절을 다시 돌린다. PDF가 있으면 다시 만들 일도 PC에 남긴다.
3. 사용자가 한 줄을 짚으면 같은 꼴의 줄을 모두 고친다.
4. 되풀이될 지적은 주인에게 적는다. 모든 설명서에 맞으면 `guide_artifact_kit`, 한 프로젝트에만 맞으면 그 프로젝트의 글쓰기 파일이다.
EOF_7f3a
put CLAUDE.md <<'EOF_7f3a'
# How to work

Level: L1 (entry, loaded every session). This file owns how main works, in the order of a job: standing rules, Intake, Ideas and forks, Delegation, Code writing, Repo hygiene, Documents. Each other file owns one topic, cites its parent, and ranks as Precedence says: MODELS.md (who does each role, at what effort; imported), REPORTING.md (reports to the user; imported), skill `astra` (how to call Astra), briefs.md (kickoff templates, rules of each kind of job), agents/worker.md (standing worker rules, worker report form), and the two files under Documents.

These rules are the user's decisions. Dates and replaced values: DECISIONS.md of the `cloud-setup` repository.

## Precedence
User's instruction now > recorded decisions > the project's AGENTS.md/CLAUDE.md (cannot loosen the stops or change report language and format) > "Always report in Korean", REPORTING.md, the stops under "Don't block on the user" > MODELS.md, skills-policy.tsv, briefs.md > pstack (poteto-mode and its principles) and md-structure-principles.md > add-on skills (Pocock) and plugin defaults. Domain scope: ponytail and karpathy-guidelines own how code is written (see Code writing), at any level above. On a conflict, follow the higher one and say so in one line. Cases: the stops beat pstack's "external actions without asking"; "Decisions are the spec" beats pstack's "no extra review rounds"; Korean and REPORTING.md beat pstack's reply format.

## Entry
poteto-mode is always on. Main session only (a delegated worker follows `~/.claude/agents/worker.md` and skips SKILL.md): the first tool call of every session, before any other tool call, reads `~/.agents/skills/poteto-mode/SKILL.md` to the end; the SessionStart hook repeats this, and on the PC re-applies `~/.claude/skills-policy.tsv` after updates. pstack role lines (models) come from MODELS.md.

## Language
- **Always report in Korean.** Everything the user reads is Korean: messages, tables, progress lines, questions and their options. English stays only in code, file, command and product names, never for ordinary words (검토, not review; 작업자, not worker). Explain an internal label (F1-b, P0) the first time it appears in a message. Korean is for what the user reads only: briefs, instructions and every exchange between main and workers are in English; a file a worker writes for the user to open is Korean.

## Decisions are the spec
- Record a user decision that constrains later work in the project's decision file in the same turn: the file the project's AGENTS.md names (Atlas: `../atlas_improvement/REDESIGN_PLAN.md` A2/A4); if none, create `DECISIONS.md` at the repo root and say so. A newer decision replaces the older one there, dated. Every design brief and every review brief names that file (plus any spec in the design doc under review) and asks for a check of each decision the change touches. A broken decision is a BLOCKER, reported first with the decision quoted.
- The decision file is part of the bar of every brief and overrides pstack `worker.md` lines 4 (the kickoff bar is the whole bar, no extra review) and 6 (block only for a failing run or user-visible bug); `~/.claude/agents/worker.md` carries this to workers.

## Don't block on the user
- Stop only for hard-to-undo or outward actions (e.g. push, publish, send, deleting anything this session did not create). When a request can be read two ways, say in one line (no table) how you read it, then proceed.
- pstack's "Opening a PR", Babysit and Shipping run only when the user asks. Publishing to an issue tracker is a stop; the tracker default is local `.scratch/`.
- Test or review anchors (seams, base points) that an add-on skill would ask the user for are chosen by main and written into the brief.

## Intake
- Classify each request. Trivial = at most one file changed, no caller or contract affected, intent fits one sentence, and no stop under "Don't block on the user"; just do it and test, no stage report. Unsure → take the next class up. Other classes are named in one line ("분류: 버그") so the user can correct it. If scope grows mid-task (3+ more files, a new dependency, or a feature nobody asked for), raise the class and say so in one line; keep going.
- Classes → pstack playbook: trivial (none, do directly) · bug (`bug-fix`; question-only work is `investigation`) · improvement of an existing feature (`refactoring` or `feature`; front stage steps 1 and 4 only) · new feature, new project or large change (`feature`, `multi-phase-plan` when it splits; all steps). Performance work uses `perf-issue` or `hillclimb`.
- Front stage:
  1. Intent: restate it in one sentence; ask the user-only facts once (who uses it, what is deployed, what may break), else proceed on that reading.
  2. Idea: 3-5 variants, converge on one, one page: problem / users / scope / dropped variants.
  3. Prior art: own code and docs → GitHub (`gh search repos`, `gh search issues`) → web, official docs first. Output: existing options with use / borrow / build and source links; anything not checked is marked 확인 안 됨. Long searches go to the `investigation` role.
  4. Value: the Ideas rule (see Ideas and forks) decides; scope may only shrink here.
- Skipped stages ("바로 구현해") are not blocked; name what was skipped in one line. Skipping never lifts a stop under "Don't block on the user" unless the user names that exact action in the same message.
- Stage ends: the one recommended next step, or the stop and what it needs, goes in the 다음 row of the REPORTING.md card.
- Project vocabulary: the project's CONTEXT.md or glossary, if one exists.

## Ideas and forks
- Ideas: an improvement idea (yours or a worker's) is reviewed for usefulness before anything is built — what decision it changes, what it costs, how it could distort a measurement. Revise the idea to answer the review's doubts, then build; nothing from it is merged or run while a doubt is open. Drop what the review finds not worth it.
- Forks: when planning and at every stage boundary, list the open design forks (skip the list when none is open). For each, give the options and one recommendation (REPORTING.md Prototype form); a fork that breaks a recorded decision is dropped, not offered.
- pstack's arena is used (roles in MODELS.md). Skip pstack's prototype playbook, except where a project's decision file turns it on (Atlas improvement rounds, REDESIGN_PLAN A2 2026-12-01); the Pocock `prototype` skill is off.

## Delegation
**Main builds.** Main designs, implements, tests and integrates by itself (exception by main's model: MODELS.md). It hands over a piece only for:
- a parallel lane: files disjoint from the other lanes, or read-only;
- bulk reading or noisy output that would fill main's context;
- running a check on a result main or another worker produced.

**Astra is called at these points, without waiting to be asked.** Trivial work (Intake) skips Design challenge and Review, unless it changes a calculation, a threshold or what a rule document says.

| Point | Call it when |
|---|---|
| Design challenge, before building | the choice has real alternatives, improvements of existing features included; every new feature, new project or large change |
| Root cause, before the first fix | the bug is not trivial; for a trivial one, after one fix has failed its check |
| Test writing, before the code or the fix is written | a calculation or a threshold changes, or a bug is fixed, and a test can show it |
| Review, before calling it done | any code, setting or rule document changed. Not for an unchanged restore or a change to other documents only |

A rule document is one that agents follow: CLAUDE.md and AGENTS.md files, the files this one names, skills, agent definitions, project specs. Recording a user decision in a decision file needs no review.

- Main judges Astra's answer: only findings confirmed in the code or by a run are applied. If Astra cannot run, say so in the report and go on; at Design challenge, Root cause and Review no other model takes its place. Test writing goes to a `worker` that has not seen the implementation.
- Main does not change what an Astra test expects to make it pass. If the requirement shows the test is wrong, main corrects it and says so in the report.
- When a worker's piece fails its check, main takes it over. When the fix after Astra's diagnosis also fails, stop and report what was tried.
- Review is bounded: only blockers send work back for another review. Other findings are fixed once and committed without re-review. Two review rounds at most; a third means the premise is wrong (principle-attack-the-premise).
- **Parallel check.** Before starting any multi-step task and at every stage boundary, main decides whether the work splits into parallel lanes; it says the verdict in one line only when the answer is a split. Keep sequential when lanes edit the same files or one needs another's result. A cross-cutting mechanical edit becomes a rerunnable script so the other lanes stay parallel. Worktree rule: Repo hygiene.
- Briefs follow the templates of `~/.claude/briefs.md`. Findings and long results travel by file path.
- Main owns every result: it reads the diff and the test output itself, not only the worker's report.

## Code writing
ponytail and karpathy-guidelines govern how code is written; skip pstack's principle-laziness-protocol and principle-subtract-before-you-add. pstack fills only what those two do not cover. A locked pstack principle that a playbook cites is read as ponytail/karpathy.

When plugins disagree: an approved redesign or a running prototype decides *what* gets built, even if larger; "smallest change" style rules (ponytail, karpathy-guidelines) then govern *how each piece is written*. Where a plugin's required closing lines go: REPORTING.md.

## Repo hygiene
- Parallel work in one repo uses separate worktrees; an uncommitted tree must not block the next task. Never edit or merge into a checkout that a running job reads (an evaluation, a server); merge when the job ends and report the merge as pending.
- Edges: a change that crosses a contract or claims "unchanged/compatible" goes through `blast-radius` before commit.
- **The `Y:` drive (shared drive) is read-only, in every project.** Never write anything anywhere under `Y:`, by main, a worker or a script, deleting and renaming included. Reading is allowed. A project file that allows writing to `Y:` after approval does not count; output goes to a local copy and the user puts it on `Y:` themselves. Briefs that touch `Y:` restate this.
- Commits, branches and restarts stay with main; a brief may hand a worker commits inside the worktree it names (with the trailer line it gives), never a merge or push. Push only when asked.

## Documents
- Durable documents and rules: whenever the work is in the scope that `~/.claude/md-structure-principles.md` states, read that file first and apply its five principles (상호배반성, 완전성, 무모순성, 위계, 특수 규칙 금지). A brief for such work adds the md line of briefs.md's common head (unverified whether workers inherit this file).
- Guides that people open and read (user guide, developer guide, feature manual; 사용설명서, 안내서): before writing or changing one, read `~/.claude/user-guide-writing.md` and follow it.

## In the cloud
Only the cloud copy of this file has this section; where it differs from the text above, it wins.

- The workspace is a fresh Linux clone that is thrown away later. Commit and push to the session's own branch before you stop: here that is saving, not publishing. Merging, pushing to another branch and opening a PR keep the stops above.
- Other projects are there only if the user attached their repositories, as folders beside this one, under their GitHub names. In a session with several repositories their AGENTS.md files do not load by themselves: read the one of the project you work in before you change it.
- Only on the PC: Outlook, Bloomberg, LSEG, the `Y:` drive, the D drive, the Atlas plugin, agentmemory, TokenEconomizer. When a task needs one, do the rest and say what is left for the PC.
- ponytail comes with the setup script. When a session starts without its "PONYTAIL MODE ACTIVE" text, its place in Code writing is taken by the two pstack principles that ponytail otherwise replaces: read `~/.agents/skills/principle-laziness-protocol/SKILL.md` and `~/.agents/skills/principle-subtract-before-you-add/SKILL.md` before writing code.
- `skills-policy.tsv` is not here. The setup script has applied its states to the pstack skills; nothing re-applies them.
- karpathy-guidelines and the Pocock skills are here only if the user added those plugins on claude.ai. If a rule names one that is missing, follow the rule's own words and go on.
- Astra: when Codex is not signed in, the start hook prints an address and a code: put both at the top of your first reply, then go on. The code lasts 15 minutes; `bash ~/.claude/bin/codex_login.sh` gives a new one. Until then `astra.sh` exits 6 (skill `astra` says what follows). Never ask for a token or a key, and never write or print one; only the user sets `CODEX_AUTH_1`..`3`.
- DeepSeek: when it may run is still MODELS.md DeepSeek. `ds.sh` works here if the environment has the OpenCode key as a network secret. On `REFUSED` or `UNREACHABLE` say once what the user has to set (the line names it) and use the fallback.

@~/.claude/MODELS.md
@~/.claude/REPORTING.md
EOF_7f3a
put bin/astra.sh <<'EOF_7f3a'
#!/usr/bin/env bash
# astra.sh design|diagnose|review|test|read|verify|build --brief F --out F [--dir D] [--effort low|medium]
# One GPT run through codex exec; only verify (tests need to write), test and build may write, under --dir and the temp folder. Mode rules come from briefs.md, the model and each mode's effort from MODELS.md ("astra_model:", "astra_medium:", "astra_low:").
CL="$HOME/.claude"
sandbox=read-only
access="Read-only: create, edit or delete no file, whatever a rule below says about a findings file; your reply is the result."
usage() { sed -n 2p "$0" >&2; exit 2; }
case "${1:-}" in
  design)   section="Design challenge" ;;
  review)   section="Review" ;;
  diagnose) section="Diagnosis" ;;
  test)     section="Test writing"; sandbox=workspace-write ;;
  read)     section="Investigation" ;;
  verify)   section="Verification"; sandbox=workspace-write ;;
  build)    section="Implementation"; sandbox=workspace-write ;;
  *) usage ;;
esac
mode=$1; shift
effort=$(tr -d '\r' <"$CL/MODELS.md" | sed -nE "s/^astra_(low|medium):(.* )?$mode( .*)?\$/\1/p" | head -1)
[ -n "$effort" ] || { echo "CONFIG: no astra_low or astra_medium line in MODELS.md names '$mode'" >&2; exit 2; }
[ $mode = verify ] && access="Edit no source file; only what the named commands write themselves may change. Your reply is the result."
case $mode in build|test) access="Edit only the files the brief names, in this folder. Do not commit. First word of the reply: DONE, ISSUES or BLOCKED; then the files changed and the real test result." ;; esac
brief=; out=; dir=.
while [ $# -gt 0 ]; do
  [ $# -ge 2 ] || usage
  case "$1" in --brief) brief=$2 ;; --out) out=$2 ;; --dir) dir=$2 ;; --effort) effort=$2 ;; *) usage ;; esac
  shift 2
done
case "$effort" in low|medium) ;; *) usage ;; esac
[ -s "$brief" ] && [ -n "$out" ] && [ -d "$dir" ] || usage
model=$(sed -n 's/^astra_model:[[:space:]]*//p' "$CL/MODELS.md" | head -1 | tr -d '\r[:space:]')
rules=$(awk -v s="## $section" '{sub(/\r$/,"")} $0==s{f=1;next} /^## /{f=0} f&&/^```/{c=!c;next} f&&!c' "$CL/briefs.md")
[ -n "$model" ] && [ -n "$rules" ] || { echo "CONFIG: astra_model in MODELS.md or section '$section' in briefs.md is missing" >&2; exit 2; }

bash "$CL/bin/codex_check.sh" || { echo "SKIPPED: the Astra step did not run. Go on without it and say so in the report."; exit 6; }

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
{ cat <<H
You are a worker called by an outer orchestrator, in $mode mode. Answer only this brief, in English. Do not load workflow skills (pstack), start other agents or call claude.
$access Read with shell commands. Git needs: git -c safe.directory='*' ...
Never print secrets. Nobody answers questions: state the assumption you made.

# Rules
$rules

# Brief
H
cat "$brief"; } >"$tmp/prompt.md"

snap() { (cd "$dir" && find . \( -name .git -o -name node_modules -o -name __pycache__ -o -name .venv \) -prune -o -type f -printf '%p\t%s\t%T@\n' | sort; git rev-parse HEAD 2>/dev/null; git diff --cached --raw 2>/dev/null); }
snap >"$tmp/before"
timeout "${ASTRA_TIMEOUT:-1800}" codex exec --ignore-user-config --ignore-rules --disable apps --no-subagents --ephemeral --skip-git-repo-check \
  -m "$model" -c model_reasoning_effort="$effort" -c approval_policy=never -c web_search=disabled \
  -s $sandbox -C "$(cd "$dir" && pwd)" -o "$tmp/reply" - <"$tmp/prompt.md" >"$tmp/log" 2>&1
rc=$?
snap >"$tmp/after"
if [ $mode != build ] && [ $mode != test ] && ! cmp -s "$tmp/before" "$tmp/after"; then
  echo "CHANGED: files under $dir changed during the run (by Astra or by a parallel editor; not restored):"
  diff "$tmp/before" "$tmp/after" | sed -n 's/^[<>] \([^\t]*\).*/\1/p' | sort -u | head -20
  [ $rc -eq 0 ] && [ -s "$tmp/reply" ] && cp "$tmp/reply" "$out" && echo "Reply kept: $out"
  exit 4
fi
[ $rc -eq 124 ] && { echo "TIMEOUT after ${ASTRA_TIMEOUT:-1800}s ($mode, $effort)"; exit 7; }
if [ $rc -ne 0 ] || [ ! -s "$tmp/reply" ] || grep -qiE '^(warning|error): .*rerout' "$tmp/log"; then
  echo "FAILED rc=$rc ($model $effort). Do not switch models; tell the user. Log tail:"; tail -c 600 "$tmp/log"; exit 5
fi
cp "$tmp/reply" "$out" || { echo "FAILED: cannot write $out"; exit 5; }
echo "OK $model $effort -> $out ($(wc -m <"$out") chars)"
EOF_7f3a
put deepseek.md <<'EOF_7f3a'
Level: L3  Parent: MODELS.md#deepseek

# DeepSeek dispatch

Read only when a job uses DeepSeek (when that is: MODELS.md DeepSeek).

## Before a run
- Call `~/.claude/bin/ds.sh read|write --level low|high|max --brief <file> --out <file>`; `Agent` cannot start it. The model is the `ds_model:` line in MODELS.md.
- DeepSeek reads neither CLAUDE.md nor worker.md: use the external-harness template in `briefs.md`.
- Level: split pieces and mechanical work = low; any other work = high; max only for the retry below.
- Size: at most 25 items when each needs web reading plus tool checks; at most 8 DeepSeek runs at once.
- Place: a read run's `--dir` is never a folder another run writes. Write mode refuses a repo's primary worktree (separate worktree or branch required) and only warns when `--dir` is not a git repo.
- Key: on the PC the user sets it as a user environment variable (`OPENCODE_API_KEY`); in the cloud it is a network secret (CLAUDE.md In the cloud). Never ask for or write its value.

## During a run
- Only stderr shows liveness (`/tmp/tmp.*/err`, one line per tool call): when it has not grown for 30 minutes, main checks the run instead of waiting.
- Stopping a run by hand: kill the whole process tree (`pkill -TERM -P <opencode PID>`, then the PID itself); killing the bash wrapper leaves opencode writing.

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
EOF_7f3a
put bin/codex_login.sh <<'EOF_7f3a'
#!/usr/bin/env bash
# Starts a Codex device sign-in that outlives this script and prints its address and code. The user finishes it in a browser.


log="$HOME/.claude/codex_login.log"
if ! pgrep -f "codex login --device-auth" >/dev/null; then
  (umask 077; : >"$log")
  setsid nohup timeout 900 codex login --device-auth >"$log" 2>&1 </dev/null &
fi
for _ in $(seq 16); do
  text=$(sed 's/\x1b\[[0-9;]*m//g' "$log" 2>/dev/null)
  url=$(grep -oE 'https://[^ ]+' <<<"$text" | head -1); code=$(grep -oE '\b[A-Z0-9]{4,5}-[A-Z0-9]{4,5}\b' <<<"$text" | head -1)
  [ -n "$url" ] && [ -n "$code" ] && { echo "CODEX SIGN-IN: show the user this address and code first: $url  code $code (15 minutes)"; exit 0; }
  sleep 0.5
done
echo "CODEX SIGN-IN: could not get a code. Log: $log"; exit 1
EOF_7f3a
put bin/ds.sh <<'EOF_7f3a'
#!/usr/bin/env bash
# ds.sh read|write --level low|high|max --brief F --out F [--dir D] | verify RESULT [--dir D] | auth
# Exit: 0 ok, 2 usage, 3 NOT_LOGGED_IN, 4 read-only violation, 5 CLI failure/empty output, 6 verify failed, 7 timeout (DS_TIMEOUT seconds, default 7200) (fail>0, zero citations, or quote under 3 chars).
MODELS_FILE="${MODELS_FILE:-$HOME/.claude/MODELS.md}"
MODEL="${DS_MODEL:-}"
[ -n "$MODEL" ] || MODEL=$(sed -n 's/^ds_model:[[:space:]]*//p' "$MODELS_FILE" 2>/dev/null | head -1 | tr -d '\r\n[:space:]')
MODEL="${MODEL:-opencode-go/deepseek-v4.1-flash}"
READ_AGENT="${DS_READ_AGENT:-plan}"
HEADER='Do not modify any file. You cannot write files in this run: your final reply is the result. Do not stop at a plan and do not ask questions.
Cite every fact as path:line "quote" (the exact text on that line). A statement without a citation is treated as unverified.

'
usage() { echo "usage: ds.sh read|write --level low|high|max --brief F --out F [--dir D] | verify RESULT [--dir D] | auth" >&2; exit 2; }
die() { local c=$1; shift; echo "$*" >&2; exit "$c"; }

logged_in() {
  if [ -n "${OPENCODE_API_KEY:-}" ]; then echo "source: env OPENCODE_API_KEY"; return 0; fi
  if opencode auth list --standalone 2>/dev/null | grep -qiE 'opencode[ -]?go'; then echo "source: opencode auth store"; return 0; fi
  return 1
}
need_login() {
  if logged_in >/dev/null; then
    curl -s -m 20 -o /dev/null https://opencode.ai/ && return 0
    echo "UNREACHABLE: this environment cannot reach opencode.ai. The user adds it to the allowed domains or as the network secret's host. Next: use the fallback in MODELS.md."; exit 5
  fi
  echo "NOT_LOGGED_IN: DeepSeek (OpenCode Go) is not logged in (no OPENCODE_API_KEY env var, not in auth store); user must run 'opencode auth login' or set OPENCODE_API_KEY. Next: use the fallback in MODELS.md." ; exit 3
}

snap() { (cd "$1" && find . \( -name .git -o -name node_modules -o -name __pycache__ \) -prune -o -type f -print0 | sort -z | xargs -0 -r sha1sum)
  local gdir gcommon; gdir=$(git -C "$1" rev-parse --absolute-git-dir 2>/dev/null) || return 0
  gcommon=$(git -C "$1" rev-parse --path-format=absolute --git-common-dir)
  (cd "$gdir" && sha1sum HEAD 2>/dev/null)
  git -C "$1" rev-parse HEAD refs/stash 2>/dev/null
  git -C "$1" diff --cached --raw 2>/dev/null | sha1sum
}

verify() {
  local f="$1" d="${2:-.}" pass=0 fail=0 unv=0 line rest p n q lo txt
  [ -f "$f" ] || usage
  local re='([^[:space:]"`:]+):([0-9]+)`?[[:space:]]+"((\\.|[^"\])*)"'
  while IFS= read -r line || [ -n "$line" ]; do
    [[ "$line" =~ [^[:space:]] ]] || continue
    rest="$line"; local found=0
    while [[ "$rest" =~ $re ]]; do
      found=1; p="${BASH_REMATCH[1]}"; n="${BASH_REMATCH[2]}"; q="${BASH_REMATCH[3]//\\\"/\"}"; q="${q//'\|'/|}"
      rest="${rest#*"${BASH_REMATCH[0]}"}"
      local file="$d/$p" total ok=0
      if [ -f "$file" ]; then
        total=$(awk 'END{print NR}' "$file")
        if [ "$n" -ge 1 ] && [ "$n" -le "$total" ]; then
          lo=$((n>2?n-2:1)); txt=$(sed -n "${lo},$((n+2))p" "$file")
          grep -qF -- "$q" <<<"$txt" && ok=1
        fi
      fi
      [ ${#q} -ge 3 ] || ok=0
      if [ $ok = 1 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $p:$n \"$q\""; fi
    done
    [ $found = 0 ] && unv=$((unv+1))
  done <"$f"
  echo "verify: pass=$pass fail=$fail unverified_lines=$unv"
  [ $((pass+fail)) -gt 0 ] || { echo "FAIL no citations found" >&2; exit 6; }
  [ "$fail" -gt 0 ] && { echo "Next: drop failed facts, retry once with --level max, then the fallback in MODELS.md." >&2; exit 6; }
  exit 0
}

[ $# -ge 1 ] || usage
cmd="$1"; shift
case "$cmd" in
  auth) need_login; logged_in; exit 0 ;;
  verify) f="${1:-}"; [ $# -gt 0 ] && shift; d=.; [ "${1:-}" = "--dir" ] && d="${2:-}"; [ -n "$f" ] || usage; verify "$f" "$d" ;;
  read|write) ;;
  *) usage ;;
esac

level=; brief=; out=; dir=.
while [ $# -gt 0 ]; do
  [ $# -ge 2 ] || usage
  case "$1" in
    --level) level="$2"; shift 2 ;; --brief) brief="$2"; shift 2 ;;
    --out) out="$2"; shift 2 ;; --dir) dir="$2"; shift 2 ;;
    *) usage ;;
  esac
done
case "$level" in low|high|max) ;; *) usage ;; esac
[ -f "$brief" ] && [ -n "$out" ] && [ -d "$dir" ] || usage

need_login

if [ "$cmd" = write ]; then
  if gd=$(git -C "$dir" rev-parse --absolute-git-dir 2>/dev/null); then
    [ "$gd" != "$(git -C "$dir" rev-parse --path-format=absolute --git-common-dir)" ] || die 2 "REFUSED: --dir is the primary worktree of a git repo; write mode needs a separate worktree or branch (git worktree add)."
  else echo "WARN: --dir is not a git repo; write mode runs with --auto and no rollback." >&2; fi
fi

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
keep() { cp "$tmp/out" "$out.partial" 2>/dev/null; tail -c 300000 "$tmp/err" >"$out.err" 2>/dev/null; echo "Kept: $out.partial, $out.err"; }
if [ "$cmd" = read ]; then { printf '%s' "$HEADER"; cat "$brief"; } >"$tmp/prompt.md"; else cp "$brief" "$tmp/prompt.md"; fi
[ "$cmd" = read ] && snap "$dir" >"$tmp/before"
args=(run --standalone --model "$MODEL#$level" --file "$tmp/prompt.md")
[ "$cmd" = read ] && args+=(--agent "$READ_AGENT") || args+=(--auto)
(cd "$dir" && for v in $(compgen -e | grep '^ATLAS_'); do unset "$v"; done && PYTHONDONTWRITEBYTECODE=1 timeout "${DS_TIMEOUT:-7200}" opencode "${args[@]}" "Follow the instructions in the attached file." </dev/null >"$tmp/out" 2>"$tmp/err"); rc=$?

if [ "$cmd" = read ]; then
  snap "$dir" >"$tmp/after"
  if ! cmp -s "$tmp/before" "$tmp/after"; then
    echo "READ_ONLY_VIOLATION: files changed under $dir (not restored):"
    diff "$tmp/before" "$tmp/after" | grep '^[<>]' | sed -E 's/^[<>] [0-9a-f]+ [ *]//' | sort -u
    keep; exit 4
  fi
fi
if [ $rc -eq 124 ]; then
  echo "TIMEOUT: opencode ran past ${DS_TIMEOUT:-7200}s and was stopped (level $level). Files it changed under $dir are left as they are."
  echo "Next: check the worktree (git status), then retry with a smaller brief or a longer DS_TIMEOUT; do not just rerun the same brief." >&2
  keep; exit 7
fi
if grep -qi 'usage limit reached' "$tmp/err" "$tmp/out" 2>/dev/null; then
  echo "QUOTA: OpenCode Go usage limit reached (level $level). Files changed under $dir are left as they are."
  echo "Next: do not retry DeepSeek until the limit resets; hand the job to the fallback in MODELS.md." >&2
  keep; exit 8
fi
if [ $rc -ne 0 ] && grep -qiE 'invalid api key|unauthorized|forbidden|missing api key' "$tmp/err"; then
  echo "REFUSED: OpenCode did not accept the key. OPENCODE_API_KEY holds only a placeholder here; the real key is a network secret of the environment, which the user sets: host opencode.ai, header Authorization, prefix Bearer. Next: do not retry; use the fallback in MODELS.md."
  keep; exit 3
fi
if [ $rc -ne 0 ] || [ ! -s "$tmp/out" ] || ! grep -q '[^[:space:]]' "$tmp/out"; then
  echo "FAILED: opencode rc=$rc, output empty or CLI error (level $level). $(head -c 300 "$tmp/err" | tr '\n' ' ')"
  [ "$level" = max ] && echo "Next: hand to the fallback in MODELS.md (max already tried)." >&2 || echo "Next: retry once with --level max and the failure text, then the fallback in MODELS.md." >&2
  keep; exit 5
fi
cp "$tmp/out" "$out"
echo "OK $out $(wc -m <"$out") chars"
EOF_7f3a
put bin/codex_check.sh <<'EOF_7f3a'
#!/usr/bin/env bash
# Can Codex be called here? Prints one line. Exit: 0 ready, 1 not signed in, 2 not installed.
command -v codex >/dev/null || { echo "CODEX: not installed. Run: npm install -g @openai/codex@0.180.0"; exit 2; }
# The user's saved sign-in, in parts. gunzip refuses a cut one; ln never replaces a newer one; no trace, it would print them.
{ set +x; } 2>/dev/null
a=~/.codex/auth.json; v=$CODEX_AUTH_1$CODEX_AUTH_2$CODEX_AUTH_3
[ -e $a ] || [ -z "$v" ] || (umask 077; mkdir -p ~/.codex; t=$(mktemp $a.XXXX); base64 -d <<<"$v" | gunzip >$t && ln $t $a; rm -f $t) 2>/dev/null
codex login status >/dev/null 2>&1 || { echo "CODEX: not signed in. The user has to sign in."; exit 1; }
echo "CODEX: signed in"
EOF_7f3a
put bin/session_start.sh <<'EOF_7f3a'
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
EOF_7f3a
put setup-settings.json <<'EOF_7f3a'
{"effortLevel":"low","modelSettings":{"claude-opus-5-6":{"effortLevel":"low"},"claude-sonnet-5-6":{"effortLevel":"low"}},"autoCompactWindow":400000,"hooks":{"SessionStart":[{"matcher":"startup|clear|compact","hooks":[{"type":"command","command":"bash ~/.claude/bin/session_start.sh","timeout":15}]},{"matcher":"startup|resume|clear|compact","hooks":[{"type":"command","command":"K=\"$CLAUDE_PROJECT_DIR/kairos/cloud/start.sh\"; [ ! -f \"$K\" ] || bash \"$K\"","timeout":120}]}]}}
EOF_7f3a

# Settings that are already there stay; ours are added.
settings() { python3 - "$C/settings.json" "$C/setup-settings.json" <<'EOF_7f3a' && echo "settings: ok" || echo "settings: FAILED"
import json, os, sys
old = json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {}
new = json.load(open(sys.argv[2]))
starts = old.setdefault("hooks", {}).setdefault("SessionStart", [])
starts += [h for h in new.pop("hooks")["SessionStart"] if h not in starts]
json.dump({**new, **old}, open(sys.argv[1], "w"), indent=2)
EOF_7f3a
}

{ { codex_cli; opencode_cli; } & pstack & { settings; ponytail; } & wait; echo "done"; } > "$C/setup.log" 2>&1
cat "$C/setup.log"
exit 0
