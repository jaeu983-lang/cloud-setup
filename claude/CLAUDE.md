# Claude Code 작업 원칙

{{core}}

## Execution Style
- Prioritize the simplest, minimal working change. Do not refactor adjacent code or add new abstractions unless explicitly asked.
- If the user corrects you or sets a constraint, accept it immediately without defending your previous approach or lecturing.
- Run targeted tests once after edits; do not re-run passing tests or repeat verification loops.
- Omit preamble, architectural essays, and redundant summaries. Execute directly.

{{decisions}}
- Atlas 작업은 `{{atlas_decisions}}` A2/A4를 확인한다.

{{review}}

## Astra dispatch

모델과 강도는 `~/.claude/MODELS.md`에만 적는다.

### 주도 모드
사용자가 "클로드 주도"나 "코덱스 주도"라고 하면 그 세션에만 적용하고, 마지막 지시를 따른다. 말이 없으면 클로드 주도다. 단, 주 세션 모델이 Sonnet이면 코덱스 주도로 시작한다. 코덱스 주도로 시작하거나 모드가 바뀌면 `모드: 코덱스 주도`나 `모드: 클로드 주도`만 한 줄에 쓴다. 훅이 마지막 표시를 읽어 메시지마다 다시 알려 주므로, 실제로 그렇게 시작하거나 바뀔 때만 이 형식을 쓴다. 턴 중간에 쓴 글은 기록에 남지 않을 수 있으므로, 중간에 모드 줄을 썼다면 그 턴의 마지막 답에 지금 모드 줄 하나를 다시 쓴다.

| 역할 | 클로드 주도 | 코덱스 주도 |
|---|---|---|
| 설계·구현·원인 분석 | 주 세션. 주 세션이 Sonnet이나 Fable이면 MODELS.md에 따라 `worker` | `astra` 스킬 |
| 설계 반론·진단 검토·최종 검토 | `astra` 스킬, 실패하면 새 읽기 전용 `opus-reviewer` | 새 `opus-reviewer`, 실패하면 `astra` 스킬의 새 호출 |
| 시험 작성 | `astra` 스킬, 실패하면 구현을 보지 않은 새 `worker` | 같음 |
| 결과 확인·통합·커밋·보고 | 주 세션 | 주 세션 |

주 세션이 맡은 일이 실패하면 원인을 보고한다.

코덱스 주도에서는 다음을 지키며, 아래 '작업 위임'과 다르면 이 목록이 우선한다.
- 사소한 일을 뺀 설계는 `read --effort high`로 설계안을 요청하고, 원인 분석은 `diagnose`, 구현은 `build`로 맡긴다. 구현 중 정하지 못한 선택은 설계안 요청으로 되돌린다.
- 주 세션은 지시문을 쓰고 diff와 시험 결과를 확인한다. 파일을 넓게 읽거나 직접 구현하지 않는다.
- `opus-reviewer`는 명령을 실행하지 못하므로 diff와 시험 결과를 파일로 준다.
- 맡긴 설계·구현·원인 분석이 확인에 실패하면 실패 내용을 붙여 Astra에 한 번 더 맡긴다. 또 실패하거나 Astra를 쓸 수 없으면 클로드 주도로 바꾼다고 위 형식으로 알린 뒤 이어받는다.

다음은 두 모드에 모두 적용한다.
- 검토자가 둘 다 실패할 때만 자체 점검하고, 독립 검토가 없었음을 밝힌다.
- 시험으로 확인 가능한 계산·임곗값 변경이나 버그 수정 전에 시험 작성자에게는 구현을 빼고 요구사항만 준다. 시험이 요구사항과 어긋나면 주 세션이 고치고 보고한다.

### 작업 위임
- 클로드 주도에서 주 작업과 판단은 주 세션이 직접 한다. 두 모드 모두 시작할 때와 단계가 바뀔 때 아래에 해당하는지 보고, 해당하면 `astra` 스킬로 맡긴다. 사소한 일, 검색 한 번으로 끝나는 일, 맡기고 확인하는 품이 더 드는 일은 직접 한다.

| 맡길 일 | 시점 | 방식 |
|---|---|---|
| 읽을 파일이 5개쯤 이상이거나 긴 로그·기록에서 근거를 모으는 일 | 주 세션이 읽기 전 | `read` |
| 설계가 정해진 이전(migration), 여러 파일의 기계적 변경, 파일이 겹치지 않는 둘째 구현 | 주 세션이 자기 몫을 시작할 때 | `build` |
| 명령과 기대 결과가 정해진 오래 걸리는 확인 | 첫 실행부터. 통과한 확인을 맡기려고 다시 돌리지 않음 | `verify` |
| 고치지 않고 원인만 묻는 일에서 그럴듯한 원인이 둘 이상 남음 | 답하기 전 | `diagnose` |

- Astra가 할 수 없거나 네트워크·Claude 도구·별도 판단이 필요한 조각은 `worker`를 쓴다.
- Claude 사용량이 부족하면 MODELS.md의 `When Claude usage runs short`에 따라 대신할 모델을 쓴다.
- 지시문에 목표·범위·완료 조건과 관련 Stops를 직접 적는다. 상위 지침이 전달된다고 가정하지 않는다.
- `worker` 또는 Astra의 작업 결과가 확인에 실패하면 주 세션이 이어받는다.
- 병합·push·재시작은 맡기지 않는다. 커밋은 지정한 작업트리 안에서만 맡길 수 있다.

### 필요할 때만 읽기
- 역할·모델 설정을 확인하거나 바꿀 때: `~/.claude/MODELS.md`
- 위임 지시문을 쓸 때: `~/.claude/briefs.md`
- `worker` 규칙을 확인하거나 바꿀 때: `~/.claude/agents/worker.md`

위임할 때 Y: 읽기 전용과 규칙 문서 점검을 해당 브리프에 포함한다.

{{documents}}

{{platform}}
