# Codex용 설치본

이 디렉터리의 setup.sh만 Codex용이다. 저장소 루트의 setup.sh는 Claude Code 전용이다.

## 적용

1. **모델 확인**: 대상 계정의 모델 선택기에 GPT-6.3 Astra와 Light(Low), Medium이 있는지 본다. 없으면 적용을 보류한다. 다른 모델로 바꾸지 않는다.
2. **환경 선택**: [Codex 환경 설정](https://chatgpt.com/codex/settings/environments)에서 **실제로 작업할 환경**을 편집한다. 새 환경이면 필요한 저장소만 연결한다. 설치는 환경마다 따로 한다.
3. **붙여 넣기**: 기존 설정을 보관한 뒤 수동 설정(Manual)의 Setup script에 codex/setup.sh 전체를 넣는다. 기존 설치 절차는 지우지 말고 결합하며, 그것이 exit로 끝나면 그 앞에 넣는다.
4. **확인**: 저장한 뒤 새 컨테이너에서 새 작업을 열어 적용된 지침, 스킬, 모델 표시를 본다. 진행 중인 대화에는 소급되지 않는다. 설치와 실행 단계가 같은 HOME과 CODEX_HOME을 써야 한다.

Setup script 칸이 없는 관리형 환경에서는 설정을 게시하지 않는다. 이때와, 설치한 지침이 관리형 대화에 전달되지 않을 때는 entry.md와 workflow.md를 이어서 Codex 사용자 지침에 넣는다. 같은 지침이 이미 있으면 중복해 넣지 않는다.

## 모델과 강도

기본은 Light(Low)다. 중요한 분석과 판단에만 Medium을 고르고, 끝나면 Light로 돌아간다.

- **관리형 대화**: 사용자가 모델 선택기에서 직접 고른다. 설치본이나 지침으로는 바뀌지 않는다.
- **CLI**: 설치된 config.toml이 low로 시작한다. 진행 중에는 /model에서 고르고, 중요한 판단을 위한 세션은 사용자가 따로 연다. 에이전트가 추가 세션을 띄우지 않는다.

  ```bash
  codex -m gpt-6.3-astra -c 'model_reasoning_effort="medium"'
  ```

## 설치되는 것

Bash와 Python 3.9 이상이 필요하다. 외부 스킬에는 Git과 github.com 접속도 필요하다.

| 자리 | 파일 | 원본 |
|---|---|---|
| CODEX_HOME(기본 ~/.codex) | AGENTS.md | entry.md, workflow.md와 pc/의 작업 분류·아이디어·보고 규칙 |
| 같은 곳 | config.toml | 모델은 pc/MODELS.md와 대조한다 |
| 같은 곳의 rules/ | md-structure-principles.md, user-guide-writing.md, skills-policy.tsv | pc/ |
| 같은 곳의 rules/licenses/ | 외부 스킬의 라이선스 | 각 저장소 |
| ~/.agents/skills/ | astra | astra.md |
| 같은 곳 | [ponytail](https://github.com/DietrichGebert/ponytail), [pstack](https://github.com/backnotprop/pstack) 스킬 | 고정 커밋(루트 빌더와 pc/skill-lock.json) |

- 외부 스킬을 받지 못하면 경고하고 건너뛴다. setup-pstack은 설치하지 않는다. 자동 호출은 pc/skills-policy.tsv를 따르고, ponytail-task-to-pr는 직접 요청할 때만 쓴다.
- 외부 스크립트를 실행하거나 플러그인 훅을 등록하지 않는다. Pocock 스킬은 이미 설치돼 있을 때만 정책표를 참고한다.
- 넣지 않은 것: 작업자 브리프, 중첩 실행기, 별도 로그인, Kairos 자동 실행과 시작 훅. Codex 클라우드가 로컬 명령 훅을 지원하지 않는다.

설치 스크립트 앞에 한 줄을 넣어 외부 스킬의 동작을 고를 수 있다.

- `export CODEX_SETUP_SKILLS=required`: 하나라도 받지 못하면 설치 전에 중단한다.
- `export CODEX_SETUP_SKILLS=off`: 받지 않는다. 기존 스킬은 지우지 않는다.

## 충돌과 복구

- 내용이 다른 기존 파일, 심볼릭 링크, AGENTS.override.md가 있으면 덮어쓰지 않고 중단한다. 검토해 직접 합치거나 별도 환경을 쓴다.
- 복구는 보관해 둔 이전 환경 설정을 되돌리고 새 컨테이너를 만든다. 영구 홈이면 설치 전과 비교해 이번에 추가된 파일만 치운다.
- 설정이나 인증 파일 전체를 출력하지 않는다.

## 검증

만들고 시험하는 명령은 [루트 README](../README.md#고칠-때)에 있다. 여기서만 쓰는 명령은 다음과 같고, 저장소 루트에서 실행한다.

```bash
python3 codex/build.py --check
bash -n codex/setup.sh
# GitHub 다운로드와 재설치, CLI 스킬 노출 확인
TEST_CODEX_SKILLS=1 python3 codex/test_setup.py
```

시험은 임시 홈에서 하고, CLI가 있으면 지침과 스킬이 보이는지도 확인한다. 실제 모델 호출과 관리형 작업의 지침 전달은 따로 확인한다.

참고: [모델](https://developers.openai.com/codex/models/) · [설정](https://developers.openai.com/codex/config-reference/) · [전역 지침](https://developers.openai.com/codex/guides/agents-md/) · [스킬](https://developers.openai.com/codex/skills/) · [훅](https://developers.openai.com/codex/hooks/) · [환경](https://developers.openai.com/codex/cloud/environments/)
