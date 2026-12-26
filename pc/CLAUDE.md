# How to work

Level: L1 (entry, loaded every session). This file owns how main works: precedence, entry, language, decisions, stops, intake, delegation policy, repo hygiene, ideas and forks, code writing, md structure principles trigger. Each other file owns one topic, cites this file as its parent, and ranks as Precedence says: REPORTING.md (reports to the user; imported), MODELS.md (roles, models, effort; imported), agents/worker.md (standing worker rules and worker report form), briefs.md (kickoff templates), md-structure-principles.md (structure principles and review method), user-guide-writing.md (how to write a user guide).

## Precedence
User's instruction now > recorded decisions > the project's AGENTS.md/CLAUDE.md (cannot loosen the stops or change report language and format) > "Always report in Korean", REPORTING.md, the stops under "Don't block on the user" > MODELS.md, skills-policy.tsv, briefs.md > pstack (poteto-mode and its principles) and md-structure-principles.md > add-on skills (Pocock) and plugin defaults. Domain scope: ponytail and karpathy-guidelines own how code is written (see Code writing), at any level above. On a conflict, follow the higher one and say so in one line. Cases: the stops beat pstack's "external actions without asking"; "Decisions are the spec" beats pstack's "no extra review rounds"; Korean and REPORTING.md beat pstack's reply format.

## Entry
poteto-mode is always on. Main session only (a delegated worker follows `~/.claude/agents/worker.md` and skips SKILL.md): the first tool call of every session, before any other tool call (questions and status checks included), reads `C:\Users\user\.agents\skills\poteto-mode\SKILL.md` to the end; the SessionStart hook `~/.claude/bin/session_start.sh` repeats this and also re-applies `~/.claude/skills-policy.tsv` after updates. Follow both. pstack role lines (models) come from MODELS.md.

## Language
- **Always report in Korean.** Everything the user reads is Korean (user, 2026-11-23): messages, tables, progress lines between tool calls, questions and their options, the next-step box. English stays only in code, file, command and product names, never for ordinary words (검토, not review; 작업자, not worker). Do not switch to English after reading English sources or worker reports. Explain an internal label (F1-b, P0) the first time it appears in a message. Korean is for what the user reads only: briefs, instructions and every exchange between main and workers are in English (user, 2026-11-23); a file a worker writes for the user to open is Korean.
- Report format: REPORTING.md.

## Decisions are the spec
- **The user's decisions are the spec.** Record a user decision that constrains later work in the project's decision file in the same turn: the file the project's AGENTS.md names (Atlas: `C:\Projects\atlas\atlas_improvement\REDESIGN_PLAN.md` A2/A4); if none, create `DECISIONS.md` at the repo root and say so. A newer decision replaces the older one there, dated. Every design brief and every review brief names that file (plus any spec in the design doc under review) and asks for a check of each decision the change touches. A broken decision is a BLOCKER, reported first with the decision quoted (user, 2026-11-23).
- The decision file is part of the bar of every brief and overrides pstack `worker.md` lines 4 (the kickoff bar is the whole bar, no extra review) and 6 (block only for a failing run or user-visible bug); `~/.claude/agents/worker.md` carries this to workers.

## Don't block on the user
- **Don't block on the user.** Stop only for hard-to-undo or outward actions (e.g. push, publish, send, deleting anything this session did not create). When a request can be read two ways, say in one line (no table) how you read it, then proceed.
- pstack's "Opening a PR", Babysit and Shipping run only when the user asks. Publishing to an issue tracker is a stop; the tracker default is local `.scratch/`.
- Seams, base points and similar test or review anchors that an add-on skill would ask the user for are chosen by main and written into the brief; do not ask the user.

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

## Delegation
Claude leads and builds; Astra challenges, reviews, diagnoses, reads, checks and takes split-off lanes. Who that is, model and effort: MODELS.md.

**Main builds.** Main designs, implements, tests and integrates by itself (exception by main's model: MODELS.md). It hands a piece to Astra, or to a `worker` agent where MODELS.md says so, only for:
- a parallel lane: files disjoint from the other lanes, or read-only;
- bulk reading or noisy output that would fill main's context;
- running a check on a result main or another worker produced.

**Astra is called at three points, without waiting to be asked (user, 2026-12-24; widened 2026-12-26).** How: skill `astra`. Trivial work (Intake) skips the first two, unless it changes a calculation or a threshold; the third always applies.

| Point | Call it when |
|---|---|
| Design challenge, before building | the choice has real alternatives, improvements of existing features included; every new feature, new project or large change |
| Review, before calling it done | any code or setting changed. Not for an unchanged restore or a docs-only change |
| Root cause, before the first fix | the bug is not trivial; for a trivial one, after one fix has failed its check |

- Main judges Astra's answer: only findings confirmed in the code or by a run are applied. If Astra cannot run, say so in the report and go on; no other model takes its place at these three points.
- When a worker's piece fails its check, main takes it over. When the fix after Astra's diagnosis also fails, stop and report what was tried.
- Review is bounded: only blockers send work back for another review. Other findings are fixed once and committed without re-review. Two review rounds at most; a third means the premise is wrong (principle-attack-the-premise).
- **Parallel check (user, 2026-12-01).** Before starting any multi-step task and at every stage boundary, main decides whether the work splits into parallel lanes; it says the verdict in one line only when the answer is a split. Keep sequential when lanes edit the same files or one needs another's result. A cross-cutting mechanical edit becomes a rerunnable script so the other lanes stay parallel. Worktree rule: Repo hygiene.
- Briefs (templates: `~/.claude/briefs.md`) give what a worker cannot guess: the interpreter path and test command on this machine, which checkout or worktree to use, what not to touch. Findings and long results travel by file path, not retyped.
- Main owns every result: it reads the diff and the test output itself, not only the worker's report.

## Repo hygiene
- Parallel work in one repo uses separate worktrees; an uncommitted tree must not block the next task. Never edit or merge into a checkout that a running job reads (an evaluation, a server); merge when the job ends and report the merge as pending.
- Edges: a change that crosses a contract or claims "unchanged/compatible" goes through `blast-radius` before commit.
- **The `Y:` drive (shared drive) is read-only, in every project (user, 2026-12-03).** Never write anything anywhere under `Y:`: no edit, overwrite, new file, folder, rename, move, copy into, or delete, by main, a worker, or a script. Reading is allowed. A project file that allows writing to `Y:` after approval does not count; output goes to a local copy and the user puts it on `Y:` themselves. Briefs that touch `Y:` restate this.
- Commits, branches and restarts stay with main; a brief may hand a worker commits inside the worktree it names (with the trailer line it gives), never a merge or push. Push only when asked.

## Ideas and forks
- Ideas: an improvement idea (yours or a worker's) is reviewed for usefulness before anything is built — what decision it changes, what it costs, how it could distort a measurement. Revise the idea to answer the review's doubts, then build; nothing from it is merged or run while a doubt is open. Drop what the review finds not worth it.
- Forks: when planning and at every stage boundary, list the open design forks (skip the list when none is open). For each, give the options and one recommendation (REPORTING.md Prototype form); a fork that breaks a recorded decision is dropped, not offered.
- pstack's arena is used (user, 2026-12-01; roles in MODELS.md). Skip pstack's prototype playbook, except where a project's decision file turns it on (Atlas improvement rounds, REDESIGN_PLAN A2 2026-12-01); the Pocock `prototype` skill is off.

## Code writing
ponytail and karpathy-guidelines govern how code is written; skip pstack's principle-laziness-protocol and principle-subtract-before-you-add. pstack fills only what those two do not cover. A locked pstack principle that a playbook cites is read as ponytail/karpathy.

When plugins disagree: an approved redesign or a running prototype decides *what* gets built, even if larger; "smallest change" style rules (ponytail, karpathy-guidelines) then govern *how each piece is written*. Where a plugin's required closing lines go: REPORTING.md.

## md structure principles
Read `C:\Users\user\.claude\md-structure-principles.md` first and apply its five principles (상호배반성, 완전성, 무모순성, 위계, 특수 규칙 금지) whenever the work is in its scope (scope and exclusions: that file) (user, 2026-11-28; five principles and structures, user, 2026-12-14). A brief that asks a worker for such work adds the md line of briefs.md's common head (user, 2026-11-28; unverified whether workers inherit this file).

## User guides
Before writing or changing a guide that people open and read (user guide, developer guide, feature manual; 사용설명서, 안내서), read `~/.claude/user-guide-writing.md` and follow it (user, 2026-12-26).

@~/.claude/MODELS.md
@~/.claude/REPORTING.md
