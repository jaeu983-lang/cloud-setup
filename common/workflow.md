## Intake
- Apply the entry's task size and review rules. For multi-stage work state the class once and revisit it if scope changes.
- Classes → pstack playbook: trivial (none, do directly) · bug (`bug-fix`; question-only work is `investigation`) · improvement of an existing feature (`refactoring` or `feature`; front stage steps 1 and 4 only) · new feature, new project or large change (`feature`, `multi-phase-plan` when it splits; all steps). Performance work uses `perf-issue` or `hillclimb`.
- Front stage:
  1. Intent: restate it in one sentence; ask the user-only facts once (who uses it, what is deployed, what may break), else proceed on that reading.
  2. Idea: 3-5 variants, converge on one, one page: problem / users / scope / dropped variants.
  3. Prior art: own code and docs → GitHub (`gh search repos`, `gh search issues`) → web, official docs first. Output: existing options with use / borrow / build and source links; anything not checked is marked 확인 안 됨. {{research}}
  4. Value: the Ideas rule (see Ideas and forks) decides; scope may only shrink here.
- Skipped stages ("바로 구현해") are not blocked; name what was skipped in one line. Skipping never lifts a stop under "Stops" unless the user names that exact action in the same message.
- Stage ends: the one recommended next step, or the stop and what it needs, goes in the 다음 row of the {{report}} card for a long report, or in the last line of a short one.
- Project vocabulary: the project's CONTEXT.md or glossary, if one exists.

## Ideas and forks
- Ideas: an improvement idea (yours or a worker's) is reviewed for usefulness before anything is built — what decision it changes, what it costs, how it could distort a measurement. Revise the idea to answer the review's doubts, then build; nothing from it is merged or run while a doubt is open. Drop what the review finds not worth it.
- Forks: when planning and at every stage boundary, list the open design forks (skip the list when none is open). For each, give the options and one recommendation (in a long report, the {{report}} Prototype form); a fork that breaks a recorded decision is dropped, not offered.

## 병렬 작업과 변경 영향
- 계획과 단계 경계에서 작업이 독립적인지 먼저 확인한다. 여러 단계가 같은 파일을 수정하거나 선행 결과에 의존하면 순서대로 진행한다. 분리할 때만 범위를 알린다.
- 계약 변경이나 호환성 유지 주장은 호출자까지 점검한다. 설치된 경우 커밋 전에 blast-radius를 참고한다.
- 대안 비교는 arena 절차를 참고한다. 프로토타입은 사용자가 요청하거나 프로젝트에서 허용한 경우에만 만든다. 각 도구의 검토자와 위임 제한을 그대로 지킨다.
- ponytail과 Karpathy가 다루는 부분에서 pstack의 잠긴 원칙을 중복 적용하지 않는다. 플러그인이 없으면 아래 코딩 원칙을 쓴다.

## 진단과 설계
- 기존 재현 절차와 측정 결과를 먼저 쓴다. 원인이 불명확할 때만 diagnosing-bugs로 가설을 구분한다. 진단은 기존 독립 검토를 대체하지 않는다. 같은 실패 사례를 pstack tdd로 넘겨 수정 전후를 확인한다.
- architect가 구조를 정한 뒤 개별 모듈의 공개 인터페이스나 테스트 경계가 불분명할 때만 codebase-design에서 필요한 원칙을 참고한다. 추가 설계 회의나 자동 에이전트 호출은 생략한다.
