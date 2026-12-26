# cloud-setup

| 환경 | 복사할 설치 파일 | 안내 |
|---|---|---|
| Claude Code | [setup.sh](setup.sh) | [기존 설정](#claude-code) |
| Codex | [codex/setup.sh](codex/setup.sh) | [설치와 검증](codex/README.md) |

- **Claude Code 전용** — [build_setup.py](build_setup.py)가 [pc/CLAUDE.md](pc/CLAUDE.md), [pc/MODELS.md](pc/MODELS.md), [only/CLOUD.md](only/CLOUD.md) 등을 조합해 루트의 `setup.sh`를 만든다.
- **Codex 전용** — [codex/build.py](codex/build.py)가 [진입 지침](codex/entry.md), [작업 원칙](codex/workflow.md), [Astra 점검](codex/astra.md)과 원본의 일부 규칙을 조합해 `codex/setup.sh`를 만든다. 설치 대상은 Codex의 AGENTS.md, config.toml, 사용자 스킬과 규칙이다.

두 에이전트 모두 요청받은 환경의 빌더만 사용한다. 설치본을 직접 편집하거나 다른 환경에 붙여 넣지 않는다.

## Codex

[Codex 환경 설정](https://chatgpt.com/codex/settings/environments)에서 대상 환경을 편집하고 수동 설정(Manual)의 Setup script에 Codex용 파일 전체를 넣는다. 기존 설치 절차는 보존한다. 저장 후 새 작업에서 확인한다.

모델 선택기에서 GPT-6.3 Astra 지원을 먼저 확인한다. 기본은 Light(Low), 중요한 분석과 판단에만 Medium을 선택한다. 관리형 대화의 모델과 강도는 설치 파일만으로 자동 전환되지 않는다.

## Claude Code

Claude Code 클라우드 환경에 쓰는 전역 설정이다. 어느 저장소를 열든 적용된다.

| 파일 | 담는 것 |
|---|---|
| `setup.sh` | 환경 설정의 "Setup script"에 통째로 붙이는 글. 손으로 고치지 않는다 |
| `build_setup.py` | `pc/`와 `only/`로 `setup.sh`를 만든다. Codex, OpenCode, 포니테일의 판도 여기서 정한다 |
| `pc/` | PC의 `~/.claude`에서 그대로 가져온 글. 규칙은 PC에서 고친 뒤 여기로 옮긴다 |
| `only/` | 클라우드에만 있는 글과 스크립트 |
| `apply_pc.py` | `pc/`의 규칙을 PC의 `~/.claude`에 넣는다. PC에서 고친 파일은 남겨 두고 알린다 |
| `test_setup.py`, `test_apply_pc.py` | 시험 |

## 고칠 때

1. `pc/`나 `only/`, `build_setup.py`를 고친다.
2. `python -X utf8 build_setup.py`로 만들고 `python -X utf8 test_setup.py`로 시험한다. 글이 64KB를 넘거나 키, 이메일로 보이는 글이 있으면 만들어지지 않는다.
3. `setup.sh` 전체를 환경 설정의 "Setup script"에 바꿔 넣는다. 그 뒤 여는 새 세션부터 적용되고, 결과는 `~/.claude/setup.log`에 남는다.
4. 여기서 고친 `pc/`를 PC에 반영할 때는 PC의 이 저장소에서 `git pull` 뒤 `python -X utf8 apply_pc.py`를 돌린다. `--check`를 붙이면 바꾸지 않고 보여만 준다. 바뀐 파일의 옛것은 `~/.claude/backups/`에 남는다. `settings.json`과 `skill-lock.json`은 넣지 않는다.

2026-12-26에 kairos의 `cloud/`에서 옮겨 왔다. 그 전의 기록과 결정은 kairos의 git 기록과 `DECISIONS.md`에 있다. Kairos의 세션 시작 스크립트 `cloud/start.sh`는 kairos에 남아 있고 `setup.sh`가 부른다.
