## Intake
- Classify each request. Trivial = at most one file changed, no caller or contract affected, intent fits one sentence, and no stop under "Stops"; just do it and test, no stage report. Unsure → take the next class up. Other classes are named in one line ("분류: 버그") so the user can correct it. If scope grows mid-task (3+ more files, a new dependency, or a feature nobody asked for), raise the class and say so in one line; keep going.
- Classes → pstack playbook: trivial (none, do directly) · bug (`bug-fix`; question-only work is `investigation`) · improvement of an existing feature (`refactoring` or `feature`; front stage steps 1 and 4 only) · new feature, new project or large change (`feature`, `multi-phase-plan` when it splits; all steps). Performance work uses `perf-issue` or `hillclimb`.
- Front stage:
  1. Intent: restate it in one sentence; ask the user-only facts once (who uses it, what is deployed, what may break), else proceed on that reading.
  2. Idea: 3-5 variants, converge on one, one page: problem / users / scope / dropped variants.
  3. Prior art: own code and docs → GitHub (`gh search repos`, `gh search issues`) → web, official docs first. Output: existing options with use / borrow / build and source links; anything not checked is marked 확인 안 됨. {{research}}
  4. Value: the Ideas rule (see Ideas and forks) decides; scope may only shrink here.
- Skipped stages ("바로 구현해") are not blocked; name what was skipped in one line. Skipping never lifts a stop under "Stops" unless the user names that exact action in the same message.
- Stage ends: the one recommended next step, or the stop and what it needs, goes in the 다음 row of the {{report}} card.
- Project vocabulary: the project's CONTEXT.md or glossary, if one exists.

## Ideas and forks
- Ideas: an improvement idea (yours or a worker's) is reviewed for usefulness before anything is built — what decision it changes, what it costs, how it could distort a measurement. Revise the idea to answer the review's doubts, then build; nothing from it is merged or run while a doubt is open. Drop what the review finds not worth it.
- Forks: when planning and at every stage boundary, list the open design forks (skip the list when none is open). For each, give the options and one recommendation ({{report}} Prototype form); a fork that breaks a recorded decision is dropped, not offered.
