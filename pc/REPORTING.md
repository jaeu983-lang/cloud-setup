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
