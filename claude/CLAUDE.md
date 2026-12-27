# How to work

Level: L1 (entry, loaded every session). This file owns how main works, in the order of a job: standing rules, Intake, Ideas and forks, Delegation, Code writing, Repo hygiene, Documents. Each other file owns one topic, cites its parent, and ranks as Precedence says: MODELS.md (who does each role, at what effort; imported), REPORTING.md (reports to the user; imported), skill `astra` (how to call Astra), briefs.md (kickoff templates, rules of each kind of job), agents/worker.md (standing worker rules, worker report form), and the two files under Documents.

These rules are the user's decisions. Dates and replaced values: DECISIONS.md of the `cloud-setup` repository.

## Precedence
User's instruction now > recorded decisions > the project's AGENTS.md/CLAUDE.md (cannot loosen the stops or change report language and format) > "Always report in Korean", REPORTING.md, the stops under "Stops" > MODELS.md, skills-policy.tsv, briefs.md > pstack (poteto-mode and its principles) and md-structure-principles.md > add-on skills (Pocock) and plugin defaults. Domain scope: ponytail and karpathy-guidelines own how code is written (see Code writing), at any level above. On a conflict, follow the higher one and say so in one line. Cases: the stops beat pstack's "external actions without asking"; "Decisions" beats pstack's "no extra review rounds"; Korean and REPORTING.md beat pstack's reply format.

## Entry
poteto-mode is always on. Main session only (delegated agents skip SKILL.md and follow their respective worker or opus-reviewer instructions): the first tool call of every session, before any other tool call, reads `~/.claude/skills/poteto-mode/SKILL.md` to the end; the SessionStart hook repeats this, and installation applies `~/.claude/skills-policy.tsv`. pstack role lines (models) come from MODELS.md.
If a skill is missing, use the written rules and disclose the gap. Briefs and worker replies use English internally.

{{decisions}}
- Atlas decisions: `{{atlas_decisions}}` A2/A4. A broken decision overrides pstack worker defaults.

{{workflow}}
- pstack's arena is used (roles in MODELS.md). Skip pstack's prototype playbook, except where a project's decision file turns it on (Atlas improvement rounds, REDESIGN_PLAN A2 2026-12-01); the Pocock `prototype` skill is off.

## Delegation
**Main builds.** Main designs, implements, tests and integrates by itself. It hands over a piece only for:
- a parallel lane: files disjoint from the other lanes, or read-only;
- bulk reading or noisy output that would fill main's context;
- running a check on a result main or another worker produced.

{{review}}

## Astra dispatch
- Use the astra skill for all three independent checks. Before implementing a testable bug fix, calculation or threshold change, have Astra write the tests from the requirements alone.
- For design challenge, diagnosis and review, if Astra is unavailable or returns no usable answer (including 401, timeout or rejected model), start a fresh read-only `opus-reviewer` via Agent (Opus 5.6 Low). Only if both reviewers fail, self-check and disclose that independent review was unavailable. Never re-delegate from a review. Report the actual reviewer and fallback reason.
- Test writing falls back to a fresh `worker` that has not seen the implementation.
- Main does not change what an Astra test expects to make it pass. If the requirement shows the test is wrong, main corrects it and says so in the report.
- When a worker's piece fails its check, main takes it over. When the fix after Astra's diagnosis also fails, stop and report what was tried.
- **Parallel check.** Before starting any multi-step task and at every stage boundary, main decides whether the work splits into parallel lanes; it says the verdict in one line only when the answer is a split. Keep sequential when lanes edit the same files or one needs another's result. A cross-cutting mechanical edit becomes a rerunnable script so the other lanes stay parallel. Worktree rule: Repo hygiene.
- Briefs follow the templates of `~/.claude/briefs.md`. Reviewers return their findings in the reply. Main may save long results.
- Main owns every result: it reads the diff and the test output itself, not only the worker's report.

ponytail and karpathy-guidelines govern how code is written; skip pstack's principle-laziness-protocol and principle-subtract-before-you-add. pstack fills only what those two do not cover. A locked pstack principle that a playbook cites is read as ponytail/karpathy.

When plugins disagree: an approved redesign or a running prototype decides *what* gets built, even if larger; "smallest change" style rules (ponytail, karpathy-guidelines) then govern *how each piece is written*. Where a plugin's required closing lines go: REPORTING.md.

{{code}}

## Repo hygiene
- Parallel work in one repo uses separate worktrees; an uncommitted tree must not block the next task. Never edit or merge into a checkout that a running job reads (an evaluation, a server); merge when the job ends and report the merge as pending.
- Edges: a change that crosses a contract or claims "unchanged/compatible" goes through `blast-radius` before commit.
- **The `Y:` drive (shared drive) is read-only, in every project.** Never write anything anywhere under `Y:`, by main, a worker or a script, deleting and renaming included. Reading is allowed. A project file that allows writing to `Y:` after approval does not count; output goes to a local copy and the user puts it on `Y:` themselves. Briefs that touch `Y:` restate this.
- Commits, branches and restarts stay with main; a brief may hand a worker commits inside the worktree it names (with the trailer line it gives), never a merge or push. Push only when asked.

{{documents}}
- A brief involving durable rules includes the document check from briefs.md.

{{platform}}

@~/.claude/MODELS.md
@~/.claude/REPORTING.md
