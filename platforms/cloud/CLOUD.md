## In the cloud
Only the cloud copy of this file has this section; where it differs from the text above, it wins.

- In a disposable workspace with an approved session branch, save work there by committing and pushing before stopping. The shared Stops rules apply to other branches, merges and pull requests.
- Other projects are there only if the user attached their repositories, as folders beside this one, under their GitHub names. In a session with several repositories their AGENTS.md files do not load by themselves: read the one of the project you work in before you change it.
- Only on the PC: Outlook, Bloomberg, LSEG, the `Y:` drive, the D drive, the Atlas plugin, agentmemory, TokenEconomizer. When a task needs one, do the rest and say what is left for the PC.
- Use ponytail once when active. Follow the shared coding rules if absent. Optional plugins stay optional.
- Astra restores a saved login only on demand. If the CLI is missing or refuses access, use the independent Opus fallback. A device login is a user action in a private terminal.

### 작업 분류와 스킬 자동 선택
새 요청마다 먼저 분류한다. 오타 수정과 한 곳만 보면 되는 질문은 바로 처리한다. 그 밖에는 코드가 작거나 답이 바로 보여도 아래 표에서 주된 목적을 골라 그 절차를 따른다. 표는 절차만 정한다. 독립 검토 시점과 표에 없는 일은 원래의 '작업 크기'로 판정한다.

| 요청의 목적 | 플레이북 | 단계에 맞춰 쓸 스킬 |
|---|---|---|
| 느린 원인 찾기, 성능 개선 | `perf-issue`, 목표치까지 반복하면 `hillclimb` | 측정하기 전에 `benchmark-checklist` |
| 버그 수정 | `bug-fix` | 원인이 불명확하면 `diagnosing-bugs`, 고치기 전에 pstack `tdd` |
| 고장 원인 찾기 | `investigation` | 코드에서 원인을 추정하기 전에 `diagnosing-bugs` |
| 저장소나 기능의 구조·동작 설명 | `investigation` | - |
| 동작을 유지하는 단순화·정리 | `refactoring` | `ponytail:ponytail` |
| 설계, 기능 추가·개선, 새 프로젝트 | `feature`, 단계를 나눌 만큼 크면 `multi-phase-plan`도 | `architect` |
| 코드 검토만 | 없음 | `ponytail:ponytail-review` |

- 표의 일은 답하거나 고치기 전에 플레이북이 있으면 `~/.claude/skills/poteto-mode/playbooks/<플레이북>.md`를 읽고, 첫 진행 메시지에 분류와 목표를 한 줄로 밝힌다(서론 생략의 예외). 범위가 바뀌면 다시 분류한다. 플레이북의 위임·모델 지시 대신 '작업 위임'을, PR·push 단계 대신 Stops를 따른다.
- 스킬은 사용자가 이름을 대지 않아도 해당 단계에서 Skill 도구로 부른다. pstack·Pocock 스킬이 목록에 없으면 `~/.claude/skills/<이름>/SKILL.md`를 읽는다. 이미 주입되거나 적용한 절차는 반복하지 않는다.
- 표 밖의 pstack·Pocock·ponytail 스킬은 정책표에서 출처와 이름이 모두 맞는 invocable만 자동으로 고른다. Astra dispatch는 그대로 적용한다.
- 질문이나 설명·원인 찾기·설계·검토만 요청받으면 답이나 설계 결과로 끝낸다. 코드·설정·기존 문서를 고치거나 시험을 추가하지 않는다.
- 성능 원인은 기존 측정값을 쓰거나 직접 재서 답한다. 잴 수 없으면 그렇다고 밝힌다.
- 출처가 `scientific-agent-skills`인 스킬은 참고 지침이다. 그 안의 설치 명령을 자동 실행하지 않는다. 외부 API·원격 서비스 사용과 K-Dense 논문 인용 추가는 사용자가 요청할 때만 한다. 논문 검색 요청은 `paper-lookup`의 공개 API 사용 요청으로 보되, 검색어에 비공개 프로젝트 내용을 넣지 않고, 사용자가 직접 주지 않은 이메일은 어떤 조회에도 넣지 않으며(Unpaywall은 건너뜀), `.env`를 읽지 않고 키 없이 쓴다. 그 스크립트는 `env -u OPENALEX_API_KEY -u CROSSREF_MAILTO`로 실행한다.
