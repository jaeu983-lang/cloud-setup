# Claude Code와 Codex 전역 설정

[처음 설치](#설치본) · [설치 확인](#설치-상태-확인) · [충돌 해결](#갱신과-충돌) · [쇼츠 공용 환경](#쇼츠-공용-codex-cloud)

이미 설정된 환경에서는 먼저 설치 상태를 확인한다. 주 세션은 독립 검토가 필요할 때만 아래 순서로 검토자를 호출한다.

| 역할 | 클로드 주도 | 코덱스 주도 |
|---|---|---|
| 설계·원인 분석 | Opus 5.6 Low | Astra 6.3 High |
| 구현 | Opus 5.6 Low (Codex에서는 Astra 6.3 High) | Astra 6.3 High |
| 많이 읽기·시험 작성·확인 실행 | Astra 6.3 Low | Astra 6.3 Low |
| 설계 반론·진단 검토·최종 검토 | Astra 6.3 High | Opus 5.6 Low |
| 첫 검토자 호출 실패 | 별도 Opus 5.6 Low | 별도 Astra 6.3 High |

대화에 "클로드 주도"나 "코덱스 주도"라고 쓰면 그 세션의 모드가 바뀐다. 말이 없으면 Claude Code는 클로드 주도, Codex는 코덱스 주도다. Claude Code의 주 세션을 Sonnet으로 고르면 코덱스 주도로 시작한다. Claude Code는 모드가 바뀔 때 `모드: 코덱스 주도`처럼 한 줄로 알리고, 모드 훅(`mode.py`)이 대화 기록에서 마지막 표시를 읽어 메시지마다, 그리고 대화가 압축되거나 재개될 때 다시 알려 준다. Codex에는 이 훅이 없다. Claude Code에서 Claude 사용량이 부족할 때의 대체 모델은 [모델 배정](claude/MODELS.md#when-claude-usage-runs-short)에 있다.

인증 실패(401), 시간 초과, 빈 응답도 호출 실패다. 주 세션이 새 검토자를 호출하며 검토자는 다시 위임하지 않는다. 둘 다 실패했을 때만 주 세션이 직접 점검하고 독립 검토를 못 한 이유를 밝힌다. 이 동작은 에이전트 지침과 호출 도구를 함께 사용한다. CLI 단독 호출이 실패하면 오류 상태로 종료한다.

## 공통 원칙과 차이

두 도구는 같은 우선순위, 한국어 보고, 기존 변경 보존, 비밀 보호, 검토 시점을 적용한다. Codex는 사소한 작업의 플레이북을 생략한다. [Claude Code 클라우드](platforms/cloud/CLOUD.md#작업-분류와-스킬-자동-선택)는 오타 수정이나 한 곳만 보면 되는 질문을 제외하고 요청 유형에 맞는 절차를 먼저 확인한다. 복잡한 작업은 WORKFLOW.md, 긴 보고는 REPORTING.md를 필요한 시점에 읽는다. 검토 시점과 안전 규칙은 기본 지침 안에 남는다.

| 기능 | Claude Code | Codex |
|---|---|---|
| pstack | 사용자 스킬 | 사용자 스킬 |
| Matt Pocock | 진단과 모듈 설계 2개 | 진단과 모듈 설계 2개 |
| ponytail | 클라우드에서는 플러그인, PC는 기존 설치 확인 | 스킬 7개, 플러그인 훅 없음 |
| astra | Codex CLI에 작업을 맡기는 스킬 | 검토자 둘 다 실패한 경우 직접 여는 자체 점검 |
| 검토 도구 | Astra 호출기와 읽기 전용 Opus 에이전트 | 고정 버전의 Opus 호출기와 별도 Astra 세션 |

두 프로그램의 스킬 사본은 독립적으로 갱신한다. 공통 정책표에서 승인한 스킬만 자동 호출 대상이며 새 pstack 스킬은 기본 잠금 상태다. 같은 이름의 astra는 역할이 다르므로 덮어쓰거나 서로 연결하지 않는다. 기존 PC 플러그인과 사용자 MCP 구성은 그대로 둔다.

### Matt Pocock 선별 설치

<details>
<summary>설치 범위와 기존 플러그인이 있을 때의 처리</summary>

[공식 원본 1.3.2](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering)에서 두 스킬의 필요한 문서와 MIT 라이선스만 가져온다. 전체 플러그인, 추가 훅, 실행 스크립트는 설치하지 않는다.

| 작업 | 담당 |
|---|---|
| 원인 불명의 버그와 성능 저하 재현, 가설 검증 | Pocock `diagnosing-bugs`의 진단 단계 |
| TDD와 회귀 시험 | 기존 pstack `tdd`만 사용 |
| 전체 구조와 대안 | pstack `architect` |
| 모듈 인터페이스와 시험 경계 | Pocock `codebase-design`과 DEEPENING.md |
| 코드 단순화 | ponytail |

기존 진단 결과는 그대로 이어 쓴다. 별도 시험 루프, 병렬 에이전트 호출과 수동 입력 스크립트에 대한 원본 지시는 선별본에서 제외한다. 각 도구의 독립 검토 순서는 유지한다.

기존 동명 사용자 폴더는 덮어쓰지 않는다. 전역 설정에서 Matt Pocock 전체 플러그인이 켜져 있으면 기존 설정을 보존하고 두 스킬의 신규 등록을 생략한다. 이미 설치한 관리 사본의 자동 호출도 끈다. 이 경우 전체 플러그인 자체의 tdd가 별도로 노출될 수 있어 경고한다. `required` 모드에서는 중복 가능성이 있으면 파일 변경 전에 중단한다. 프로젝트 전용 플러그인과 개별 수동 설치의 노출 여부는 해당 세션에서 따로 확인해야 한다.

</details>

### 과학 Skill 선별 설치

<details>
<summary>설치 범위와 위치</summary>

[K-Dense scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills)의 고정 커밋에서 수학, 통계, 계량경제, 머신러닝, 시계열, 가설 생성, 과학적 비판, 실험 설계 Skill과 논문 검색까지 23개를 쓴다. 목록, 라이선스, 의존성, 제외 이유는 [.agents/skills/README.md](.agents/skills/README.md)에 있다.

- 이 저장소: `.agents/skills/`에 원본 사본을 두고 `.claude/skills/`는 링크한다.
- 클라우드 설치본: 같은 23개의 파일만 내려받아 사용자 스킬 폴더에 설치한다. 이때 `SKILL.md`의 `allowed-tools` 줄은 뺀다. 그 줄은 Skill이 켜진 동안 명령 실행과 파일 수정을 확인 없이 허용한다. `CLAUDE_SETUP_SKILLS`, `CODEX_SETUP_SKILLS`의 `auto`, `required`, `off`를 따른다.
- Windows 설치본은 이 Skill을 받지 않는다.

라이브러리와 MCP 서버는 설치하지 않는다. 동봉 스크립트 중에서는 논문 검색(`paper-lookup`)만 공개 학술 API에 접속한다. `transformers`, `torch-geometric`으로 작업할 때는 모델·데이터 내려받기가 필요할 수 있다.

</details>

## 설치본

| 환경 | Claude Code | Codex |
|---|---|---|
| Linux 클라우드 | [setup.sh](setup.sh) | [codex/setup.sh](codex/setup.sh) |
| Windows PC | [claude.py](installers/windows/claude.py) | [codex.py](installers/windows/codex.py) |

Python 3.11 이상과 Git을 권장한다. 기존 TOML 설정을 병합할 때는 Python 3.11 이상이 필요하다. 설치본은 각각 파일 하나로 실행할 수 있다.

클라우드와 Windows PC 모두 외부 스킬과 같은 다운로드 설정으로 cloud-setup의 고정 커밋에서 [설명서 작성 도구](common/guide_artifact_kit/)를 받는다. 설치 위치는 Claude Code의 `~/.claude/guide_artifact_kit/`, Codex의 `$CODEX_HOME/guide_artifact_kit/`(기본 `~/.codex/guide_artifact_kit/`)다.

### 클라우드

도구에 맞는 아래 내용을 환경의 Setup script에 넣는다. 두 설치본을 바꿔 쓰지 않으며 기존 다른 설치 단계는 보존한다.

Claude Code

```bash
set -eo pipefail
f=$(mktemp)
curl -fsSL --retry 5 --retry-all-errors --retry-max-time 60 --max-time 30 -o "$f" https://raw.githubusercontent.com/jaeu983-lang/cloud-setup/main/setup.sh
bash "$f"
python3 -I "$HOME/.claude/bin/doctor.py"
```

Codex

```bash
set -eo pipefail
f=$(mktemp)
curl -fsSL --retry 5 --retry-all-errors --retry-max-time 60 --max-time 30 -o "$f" https://raw.githubusercontent.com/jaeu983-lang/cloud-setup/main/codex/setup.sh
bash "$f"
python3 -I "${CODEX_HOME:-$HOME/.codex}/bin/doctor.py"
```

설치할 때마다 `main`의 최신본을 받으므로 갱신할 때 다시 붙여 넣지 않는다. 설치 결과가 캐시된 환경에는 이틀쯤 늦게 반영될 수 있다. 바로 반영하려면 스크립트 맨 위에 날짜 주석을 넣거나 바꾼다. 이미 열린 세션에는 적용되지 않는다. 다운로드가 일시적으로 실패하면 다시 시도한다. 저장소가 비공개로 바뀌거나 GitHub에 연결할 수 없으면 설치가 실패한다. 이때는 설치본 전체를 붙여 넣는다. 붙여 넣은 설치본은 자동으로 바뀌지 않는다.

환경 변경을 저장하고 새 세션에서 모델과 지침을 확인한다. 관리형 대화는 화면에서 지정한 모델이 우선할 수 있다.

- Claude Code는 `~/.claude`에 지침과 설정, 읽기 전용 검토자 `opus-reviewer`, 작업자 `worker`, 시작 훅, 모드 훅을 설치한다. 클라우드에서는 기존 Kairos 시작 훅을 유지하고, 없는 Codex CLI와 ponytail 플러그인 설치를 시도한다. 설치 결과는 실행 출력에 나온다. 시작 훅은 플랫폼이 제공하는 `session-start-hook` 스킬이 있으면 견본의 비동기 설정과 `IMPORTANT` 표시만 지운다.
- Claude Code는 시작 훅에서 로그인 주소나 코드를 출력하지 않는다. Astra를 호출할 때 Codex CLI 로그인을 확인한다. 본인만 보는 터미널에서 `codex login --device-auth`로 승인할 수 있다. 재사용 중인 분할 로그인 변수 `CODEX_AUTH_1`부터 `CODEX_AUTH_3`까지는 Claude 클라우드에서만 복원한다. 기존 인증 파일은 덮어쓰지 않는다. 이 변수들은 계정 접근 권한을 가지므로 명령에 노출될 수 있는 공유 환경에 넣지 않는다.
- 로그인 상태가 정상이어도 모델 요청이 401이면 실제 접근이 확인되지 않은 상태다. 이때 독립 검토는 새 Opus 검토자에게 넘어간다. 로그인 코드나 토큰을 대화에 붙이지 않는다.
- Codex는 [설정 및 Opus 연결 안내](codex/README.md)를 따른다. [휴대폰 토큰 발급 화면](codex/mobile/README.md)은 별도로 실행한다.

### Windows PC

Python 3.11 이상과 Git for Windows를 설치하고 Git Bash의 `bash`와 `codex`가 PATH에서 실행되는지 확인한다. 아래 PowerShell 명령 중 사용하는 도구의 설치본을 실행한다. 두 도구를 함께 써도 된다.

```powershell
py -3 -X utf8 -I .\installers\windows\claude.py
py -3 -X utf8 -I .\installers\windows\codex.py
```

Claude Code와 Codex CLI의 주 작업용 프로그램 및 계정은 PC에서 준비한다. Claude Code에는 시작 스크립트와 상태 표시줄을 함께 설치한다. 기존 사용자 스크립트와 플러그인은 보존한다. Codex에서 Opus를 검토자로 부르면 검토용 CLI가 PC의 기존 Claude 로그인을 사용한다. `CLAUDE_CODE_OAUTH_TOKEN`이 있으면 그 연결만 쓴다. 토큰을 설치본에 넣지 않는다.

## 설치 상태 확인

저장소 없이 설치된 진단기를 실행할 수 있다. Python 3.11 이상을 쓴다.

```bash
python3 -I "$HOME/.claude/bin/doctor.py"
python3 -I "${CODEX_HOME:-$HOME/.codex}/bin/doctor.py"
```

```powershell
py -3 -X utf8 -I "$HOME/.claude/bin/doctor.py"
$cx = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { "$HOME/.codex" }
py -3 -X utf8 -I "$cx/bin/doctor.py"
```

- `core=ok`와 종료 코드 0은 주 설정과 필수 파일 검사 통과를 뜻한다. 사용자 PC 스크립트는 별도 표시한다. 기본 지침, 모델 설정, 필수 파일 또는 시작 훅 검사에 실패하면 1로 끝난다.
- `skills`는 관리 중인 SKILL.md의 해시 일치 수다. 이전 링크나 수동 설치본, 의도적으로 생략한 스킬도 미확인으로 집계될 수 있다. 자동 노출 수와는 다르다.
- Claude에서는 CLI 버전·필요 옵션과 ponytail 등록·활성·고정 버전을, Codex에서는 검토용 Claude 실행 파일의 SHA-256을 확인한다. 도구가 없거나 버전이 달라도 기본 설정이 정상이면 진단 결과에서 해당 항목만 구분한다.
- 설치·진단은 모델에 요청을 보내지 않는다. 모델 접근은 첫 실제 위임에서 확인한다. 로그인 정보, 토큰, CLI 오류 원문은 결과에 포함하지 않는다.

## 갱신과 충돌

- 설치 위치는 Claude Code의 `~/.claude`, Codex의 `CODEX_HOME`(기본 `~/.codex`) 및 `~/.agents/skills`다. 새 Claude 스킬은 `~/.claude/skills`에 둔다.
- 이전 배포본과 일치하거나 마지막 설치 기록(`.cloud-setup-manifest.json`)과 같은 관리 파일만 갱신한다. 줄바꿈과 UTF-8 BOM 차이는 허용한다. 기존 Claude 클라우드가 만든 표준 pstack 링크는 보존하고 그 경로를 통해 쓰지 않는다.
- 이름을 바꾼 `user-guide-writing.md`는 설치본이 깐 내용 그대로면 `.md.bak`로 옮기고, 사용자가 고쳤으면 남기고 알린다.
- 사용자 편집본이나 예상 밖 링크가 있으면 파일을 쓰기 전에 중단한다. 차이를 검토하고 필요한 내용을 별도로 보관한 뒤 다시 실행한다. 파일 쓰기 실패 시 이번에 쓴 설정을 되돌린다. 외부 프로그램과 플러그인 설치는 별도 단계다.
- Claude 설정은 지정한 모델과 강도를 적용하고 다른 옵션·훅을 보존한다(설치기가 넣은 훅만 담긴 그룹의 실행 조건은 설치본 값으로 되돌리고 알린다). Codex는 이전 설치본의 모델 설정이나 누락된 키를 갱신한다. 사용자가 다른 모델을 지정했다면 중단한다.
- 외부 스킬은 기본적으로 다운로드 실패 시 생략한다. `CLAUDE_SETUP_SKILLS` 또는 `CODEX_SETUP_SKILLS`에 `required`를 지정하면 실패 시 중단하고 `off`면 받지 않는다. `CLAUDE_SETUP_TOOLS=off`는 Claude 클라우드의 외부 도구 설치, `CODEX_SETUP_CLAUDE=off`는 Codex의 검토용 CLI 설치를 생략한다.

외부 도구도 `auto`(기본), `required`, `off`를 지원한다. Claude 클라우드는 `CLAUDE_SETUP_TOOLS`, Codex는 `CODEX_SETUP_CLAUDE`를 사용한다. `auto`의 도구 오류는 경고로 표시한다. `required`의 도구 오류는 설치한 기본 설정을 유지하고 비정상 종료한다. PC의 Claude 설치본은 외부 프로그램을 관리하지 않으므로 `required`를 거부한다.

기존 CLI 버전이 달라도 자동 교체하지 않는다. Windows에서 ponytail을 업데이트할 때는 `~/.claude/settings.json`의 ponytail 마켓플레이스에 `"ref": "v5.4.0"`을 지정한다. 지정하지 않으면 미출시 커밋이 설치되어 `pin-unverified`로 표시될 수 있다. 고정 버전을 바꾸면 `plugins/catalog.json`과 이 태그를 함께 바꾼다. Claude 클라우드의 ponytail 등록이 실패하면 같은 설치본을 다시 실행한다. 고정 커밋의 깨끗한 저장소만 재사용하고 등록과 활성 상태를 다시 확인한다. 비활성화, 다른 버전, 사용자 변경, 다른 출처의 마켓은 보존한다. 손상된 설치는 관리 출처가 확인될 때만 등록을 다시 시도하며 기존 캐시는 삭제하지 않는다.

## 원본과 빌드

| 폴더 | 담당 |
|---|---|
| [common/](common) | 모델 ID, 공통 결정·작업·검토·보고·문서 규칙, 스킬 정책과 버전 |
| [claude/](claude) | Claude Code 진입 규칙, 역할, Astra 호출 |
| [codex/](codex) | Codex 진입 규칙, 역할, Opus 검토 도구, 모바일 화면 |
| [platforms/](platforms) | Windows·클라우드 경로, 훅과 도구. Windows의 이전 개인 설정은 참고용으로 보관 |
| [plugins/](plugins) | 고정 도구 버전과 ponytail·Matt Pocock 스킬 목록 |
| [diagnostics/](diagnostics) | 양쪽 설치 상태를 확인하는 공통 진단기 |
| [build/](build) | 네 설치본의 생성·설치 코드와 이전 배포본 해시 |
| [DECISIONS.md](DECISIONS.md) | 사용자 결정과 변경 이력 |

## 고칠 때

배포용 파일에는 압축된 자료가 들어 있다. 설치본에 포함되는 원본을 수정했다면 먼저 `python3 -m build`로 네 설치본을 다시 만든다. README만 고쳤을 때는 저장소 루트에서 아래 검사로 시작한다.

```bash
python3 -m build --check
python3 test_setup.py
python3 test_targets.py
python3 -m unittest discover -s tests
python3 codex/test_setup.py
```

외부 스킬 다운로드까지 확인할 때는 마지막 명령 대신 `TEST_CODEX_SKILLS=1 python3 codex/test_setup.py`를 실행한다.

기존 명령 `python3 build_setup.py`와 `python3 codex/build.py`도 각각 해당 도구의 두 설치본을 생성한다. 시험은 임시 홈을 사용한다. Windows용 설치본을 Linux에서 실행하는 시험은 Windows 자체의 권한·PowerShell·Git Bash 동작까지 확인하지 않는다.

## 쇼츠 공용 Codex Cloud

새 채팅은 프로젝트 인수인계에 지정된 브랜치와 원격 커밋을 대조한 뒤 해당 버전의 오프라인 점검부터 실행한다. 전역 설정과 프로젝트 가상환경은 별도로 설치한다.

| 확인할 항목 | 기준 |
|---|---|
| 환경 | 저장한 설정과 현재 실행 환경을 구분한다. HTTP 시크릿의 등록 여부·허용 도메인과 일반 변수 `CLOUDFLARE_ACCOUNT_ID`의 존재만 확인한다. 같은 이름이 두 방식에 등록됐다면 별도 초안에서 해결한다. |
| 접속과 복구 | `hermes-setup/README.md`에서 확인한다. 키·장부가 없으면 기존 환경을 먼저 찾는다. 스냅샷에 넣거나 VPS를 재설치하지 않는다. |
| 운영 | 장부와 서명은 `hermes-ops/cloud/hermes/README.md`를 따른다. |

가상환경의 도구를 추가로 확인할 때만 아래 명령을 사용한다.

```bash
source /workspace/shared/shorts/bin/activate && hermes-check
```

SQLite, gpgv와 `hermes-check`는 프로젝트 환경에서 준비한다. 명령이 없으면 설치 단계와 가상환경 경로부터 확인한다. 설치된 점검기와 `hermes-ops/cloud/hermes/check.py`의 버전이 다를 수 있다. 이 결과만으로 작업 브랜치가 최신인지, 서버에 연결되는지 알 수 없다.
