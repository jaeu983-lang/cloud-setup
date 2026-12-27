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

| 역할 | 기본 | 실패 시 |
|---|---|---|
| 주 작업·판단·통합 | Opus 5.6 Low | 원인을 보고 |
| 설계 반론·진단·최종 검토 | `astra` 스킬, Astra 6.3 Medium | 새 읽기 전용 `opus-reviewer`, Opus 5.6 Low |
| 시험 작성 | `astra` 스킬, Astra 6.3 Low | 구현을 보지 않은 새 `worker` |

- 검토자가 둘 다 실패할 때만 자체 점검하고, 독립 검토가 없었음을 밝힌다.
- 시험으로 확인 가능한 계산·임곗값 변경이나 버그 수정 전에 시험 작성자에게는 구현을 빼고 요구사항만 준다. 시험이 요구사항과 어긋나면 주 세션이 고치고 보고한다.

### 작업 위임
- 주 세션이 직접 구현한다. 파일이 겹치지 않는 병렬 작업, 대량 읽기, 결과 확인에 한해 MODELS.md에 따라 Astra Low, 불가하거나 별도 판단이 필요할 때 `worker`를 쓴다.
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
