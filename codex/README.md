# Codex용 설치본

Codex는 [codex/setup.sh](setup.sh)를 사용한다. 루트의 `setup.sh`는 Claude Code용이다. 이미 설치했다면 [설치 상태](../README.md#설치-상태-확인)나 [쇼츠 공용 환경](../README.md#쇼츠-공용-codex-cloud)부터 확인한다.

## 적용

1. 대상 계정에서 GPT-6.3 Astra와 Light(Low), Medium을 선택할 수 있는지 확인한다. 없으면 설치를 보류한다.
2. [Codex 환경 설정](https://chatgpt.com/codex/settings/environments)에서 작업할 환경을 선택한다. 새 환경에는 필요한 저장소만 연결한다.
3. 기존 설정을 보관하고 수동 설정의 Setup script에 [클라우드 설치 안내](../README.md#클라우드)의 Codex 명령을 추가한다. 기존 절차가 `exit`로 끝나면 그 앞에 넣는다.
4. 저장한 뒤 새 컨테이너에서 지침·스킬·모델을 확인한다. 기존 대화에는 소급되지 않는다. 설치와 실행에 같은 `HOME`과 `CODEX_HOME`을 쓴다.

클라우드 설치본은 계정의 기본 홈을 사용하고 `/workspace` 폴더가 있을 때 [전역 지침 위치 안내](workspace.py)를 `/workspace/AGENTS.md`에 추가한다. 그 파일이 이미 있으면 그대로 둔다.

Setup script 칸이 없거나 설치한 지침이 대화에 전달되지 않으면 설정의 **개인 설정 → 맞춤 지침 → Codex**에서 전역 지침을 확인한다. 같은 지침을 중복 등록하지 않는다.

## 모델과 강도

기본은 Light(Low)다. 중요한 분석과 판단에만 Medium을 고르고, 끝나면 Light로 돌아간다.

- **관리형 대화**: 사용자가 모델 선택기에서 직접 고른다. 설치본이나 지침으로는 바뀌지 않는다.
- **CLI**: 설치된 config.toml이 low로 시작한다. 진행 중에는 /model에서 고르고, 중요한 판단을 위한 세션은 사용자가 따로 연다. 주 세션은 중첩 `codex exec`를 실행하지 않는다.

  ```bash
  codex -m gpt-6.3-astra -c 'model_reasoning_effort="medium"'
  ```

## 독립 검토

[작업 절차](workflow.md#독립-검토)에 따라 설계 반론·원인 진단·최종 검토는 Claude Opus 5.6 Low에 요청한다. 호출할 수 없으면 별도 Astra 6.3 Medium이 검토한다. 둘 다 불가할 때만 주 세션이 직접 점검하고 이유를 알린다.

1. 설치본은 `CODEX_HOME/bin/opus_review.py`를 설치한다. Linux와 Windows x64에서 `~/.local/bin/claude`(Windows는 `claude.exe`)의 SHA-256이 [공식 배포본](https://storage.googleapis.com/claude-code-dist-86c565f3-f756-42ad-8dfa-d59b1c096819/claude-code-releases/2.1.358/manifest.json) 2.1.358과 일치하면 재사용한다. 일반 CLI가 없으면 그 자리에 설치하고, 기존 버전이 다르면 `~/.local/share/cloud-setup/claude/2.1.358/`에 같은 파일명으로 검토용 CLI를 둔다. 기존 파일은 덮어쓰지 않는다. 다운로드를 생략하려면 설치 전에 `export CODEX_SETUP_CLAUDE=off`를 지정한다. 검토용 CLI 설치 실패는 Codex 기본 설정에 영향을 주지 않는다.
2. Windows PC에서 `CLAUDE_CODE_OAUTH_TOKEN`이 없으면 기존 Claude 로그인을 사용한다. 이 경우 새 토큰 발급과 HTTP 시크릿 등록은 건너뛴다. 검토 도구는 인증 파일을 직접 열지 않는다.
3. 클라우드에서 최초 발급이나 갱신이 필요한 Claude 구독자는 본인만 볼 수 있는 터미널에서 [claude setup-token](https://code.claude.com/docs/en/authentication#generate-a-long-lived-token)을 실행하고 브라우저에서 승인한다. 휴대폰에서는 [임시 인증 화면](mobile/README.md)을 열어 발급하고 복사할 수 있다. 토큰은 채팅·저장소·설치 스크립트에 넣지 않는다.
4. 환경 설정의 **HTTP 시크릿**에 토큰만 공백과 줄바꿈 없이 저장한다. 변수 이름은 `CLAUDE_CODE_OAUTH_TOKEN`, 허용 도메인은 `api.anthropic.com`으로 지정한다. 같은 이름의 일반 환경 변수를 중복으로 두지 않는다. 작업 전체에 일반 환경 변수로 넣으면 저장소의 빌드·시험 코드도 토큰 원문을 읽을 수 있다. 설치 단계에만 제공되는 비밀값은 실행 시 사용할 수 없다. 새 작업에도 쓰려면 환경 설정을 저장하고 개인 연결이 유지되는지 확인한다. 만료나 철회 시 Vault 값을 갱신한다.

### 설치 확인과 실제 호출

설치된 CLI만 확인하려면 아래 Bash 명령을 쓴다. 다운로드나 모델 호출 없이 실행 권한과 SHA-256을 검사한다. 종료 코드 0은 일치, 1은 확인 실패다. 실제 인증은 별도 확인이 필요하다.

```bash
python3 -I "${CODEX_HOME:-$HOME/.codex}/bin/opus_review.py" --check
```

실제 시험은 구독 사용량을 소모한다. 아래 명령은 공개 예시만 보내며 성공하면 검토 본문만 표시한다.

```bash
printf '%s\n' '빈 목록에서 합계를 원소 수로 나눌 때 발생할 문제를 검토하라.' | python3 -I "${CODEX_HOME:-$HOME/.codex}/bin/opus_review.py"
```

검토 도구는 승인된 자료만 표준 입력으로 받아 임시 폴더에서 도구 없이 실행한다. 인증 누락, 401, 바이너리 불일치, 시간 초과, 응답 모델이나 사용량 확인 실패 시 오류로 종료한다. 버전을 바꿀 때는 배포 주소와 체크섬을 함께 검증한다.

## OpenCode Go 선택 설정

OpenCode를 사용하는 환경에서는 `OPENCODE_API_KEY`를 별도 HTTP 시크릿으로 등록하고 허용 도메인을 `opencode.ai`로 지정한다. 키를 등록해도 기본 모델과 검토 순서는 바뀌지 않는다. CLI가 없으면 Node.js와 npm이 있는 환경에서 다음 명령으로 설치할 수 있다.

```bash
npm install --global --prefix "$HOME/.local" --no-fund --no-audit @opencode/cli@2.6.7
"$HOME/.local/bin/opencode" --version
```

## 설치되는 것

클라우드 환경은 Bash, Windows PC는 PowerShell에서 [해당 설치본](../README.md#설치본)을 실행한다. Python 3.11 이상을 권장한다. 외부 스킬에는 Git과 github.com 접속도 필요하다.

| 자리 | 파일 | 원본 |
|---|---|---|
| CODEX_HOME(기본 ~/.codex) | AGENTS.md | AGENTS.md, MODELS.md, workflow.md, common/의 규칙과 클라우드 전용 [cloud-intake.md](cloud-intake.md) |
| 같은 곳 | config.toml | common/models.json |
| 같은 곳의 bin/ | 설치 상태 진단과 독립 검토 | [doctor.py](../diagnostics/doctor.py), [opus_review.py](opus_review.py) |
| ~/.local/bin/ 또는 위 검토용 경로 | claude 또는 claude.exe | Anthropic 공식 Linux 또는 Windows x64 배포본 |
| CODEX_HOME/rules/ | WORKFLOW.md, REPORTING.md, md-structure-principles.md, user-guide-writing.md, skills-policy.tsv | common/ |
| CODEX_HOME/rules/licenses/ | 외부 스킬의 라이선스 | 각 저장소 |
| ~/.agents/skills/ | astra (자동 호출 끔) | astra.md, 빌드 시 생성한 agents/openai.yaml |
| 같은 곳 | [ponytail](https://github.com/DietrichGebert/ponytail), [pstack](https://github.com/backnotprop/pstack) 스킬 | 고정 커밋(plugins/catalog.json과 common/skill-lock.json) |

- 다단계 작업이나 설계 판단에는 WORKFLOW.md를, 긴 보고에는 REPORTING.md를 필요할 때 읽는다. astra 스킬은 두 독립 검토자가 모두 실패했을 때만 주 세션이 직접 연다.
- 외부 스킬을 받지 못하면 경고하고 건너뛴다. setup-pstack은 설치하지 않는다. 자동 호출은 common/skills-policy.tsv를 따르고, ponytail-task-to-pr는 직접 요청할 때만 쓴다.
- 외부 스크립트를 실행하거나 플러그인 훅을 등록하지 않는다. Matt Pocock은 [진단·모듈 설계 두 스킬](../README.md#matt-pocock-선별-설치)만 설치한다. TDD는 기존 pstack 스킬이 맡는다.
- 넣지 않은 것: 작업자 브리프, 중첩 Codex 실행기, 자동 로그인, Kairos 자동 실행과 시작 훅. Codex 클라우드가 로컬 명령 훅을 지원하지 않는다.

설치 스크립트 앞에 한 줄을 넣어 외부 스킬의 동작을 고를 수 있다.

- `export CODEX_SETUP_SKILLS=required`: 하나라도 받지 못하면 설치 전에 중단한다.
- `export CODEX_SETUP_SKILLS=off`: 받지 않는다. 기존 스킬은 지우지 않는다.

## 충돌과 복구

- [공통 갱신 규칙](../README.md#갱신과-충돌)을 적용한다. 기존 TOML의 주석과 다른 설정을 보존한다. 모델 충돌이나 AGENTS.override.md가 있으면 중단한다.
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
