## 클라우드 작업 분류와 스킬 자동 선택
- 새 요청마다 먼저 위 작업 크기를 판정한다. 사소한 일은 바로 처리한다.
- 복잡한 일은 구현 전에 $CODEX_HOME/rules/WORKFLOW.md의 Intake에 따라 조사, 버그 수정, 기존 기능 개선, 신규·대규모 변경, 성능 작업 중 주된 목적을 정한다. 검토 전용은 검토로 분류하고 수정하지 않는다. 첫 진행 메시지에서 분류와 목표를 한 번 밝히고 범위가 바뀌면 다시 판정한다.
- $CODEX_HOME/rules/skills-policy.tsv에서 출처와 이름이 모두 일치하는 invocable 스킬만 자동 선택한다. 사용자가 이름을 지정하지 않아도 로컬 파일을 확인한다.
- poteto-mode를 읽은 뒤 Intake에 맞는 ~/.agents/skills/poteto-mode/playbooks/<유형>.md를 읽는다. 검토 전용은 전역 검토 규칙을 따른다.
- 각 단계 전에 위 스킬 역할에 맞는 ~/.agents/skills/<이름>/SKILL.md를 읽고 적용한다. 코드 검토는 ponytail-review를 사용한다. 이미 적용한 절차는 반복하지 않는다.
