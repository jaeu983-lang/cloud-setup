# Claude Code 클라우드 작업 분류와 스킬 자동 선택 요청

사용자 요청에 따라 Codex 클라우드에 적용된 동작을 Claude Code 클라우드에도 적용해 주세요.

[Codex 변경 전체](https://github.com/jaeu983-lang/cloud-setup/commit/a1ff67703eef5ad71a923edb88a5314ff136bb6d)

- codex/cloud-intake.md처럼 작업 크기부터 판정하고 복잡하면 WORKFLOW.md의 Intake로 목적을 분류해 첫 진행 메시지에서 밝힙니다. 사소한 일은 바로 처리하고 검토 전용은 수정하지 않습니다.
- 출처와 이름으로 skills-policy.tsv를 확인하고 invocable만 자동 선택합니다. pstack poteto-mode와 해당 playbook, 단계별 SKILL.md를 읽습니다. TDD는 pstack만, Pocock은 diagnosing-bugs와 codebase-design만 사용하고 Ponytail은 Claude 플러그인 설정을 따릅니다.
- codex/workspace.py와 build/generate.py의 목적은 새 세션에서 지침이 보이게 하는 것입니다. Claude의 전역 CLAUDE.md와 시작 훅을 먼저 확인하고 기존 사용자 지침을 보존하세요. Codex와 Windows 설치본은 유지합니다.
- codex/test_setup.py처럼 새 설치, 재실행, 기존 지침 보존을 시험하고 스킬명을 쓰지 않은 버그 조사 요청으로 실제 파일 읽기까지 확인해 주세요.
