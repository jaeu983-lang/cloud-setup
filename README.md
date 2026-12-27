# Claude Code와 Codex 전역 설정

PC와 클라우드에서 공통 규칙을 사용한다. 주 세션은 직접 작업하고 독립 검토가 필요한 시점에만 아래 순서로 검토자를 부른다.

| 역할 | Claude Code | Codex |
|---|---|---|
| 주 작업 | Opus 5.6 Low | Astra 6.3 Low |
| 중요한 판단 | Opus 5.6 Low | Astra 6.3 Medium |
| 설계 반론·원인 진단·최종 검토 | Astra 6.3 Medium | Opus 5.6 Low |
| 첫 검토자 호출 실패 | 별도 Opus 5.6 Low | 별도 Astra 6.3 Medium |
| DeepSeek | 명시한 경우만 | 명시한 경우만 |

인증 실패(401), 시간 초과, 빈 응답도 호출 실패다. 주 세션이 새 검토자를 호출하며 검토자는 다시 위임하지 않는다. 둘 다 실패했을 때만 주 세션이 직접 점검하고 독립 검토를 못 한 이유를 밝힌다. 이 동작은 에이전트 지침과 호출 도구를 함께 사용한다. CLI 단독 호출이 실패하면 오류 상태로 종료한다.

## 설치본

| 환경 | Claude Code | Codex |
|---|---|---|
| Linux 클라우드 | [setup.sh](setup.sh) | [codex/setup.sh](codex/setup.sh) |
| Windows PC | [claude.py](installers/windows/claude.py) | [codex.py](installers/windows/codex.py) |

Python 3.11 이상과 Git을 권장한다. 기존 TOML 설정을 병합할 때는 Python 3.11 이상이 필요하다. 설치본은 각각 파일 하나로 실행할 수 있다.

### 클라우드

해당 설치본 전체를 환경의 Setup script에 넣는다. 기존 다른 설치 단계는 보존한다. GitHub를 갱신해도 이미 붙여 넣은 설치본은 자동으로 바뀌지 않는다. 환경 변경을 저장하고 새 세션에서 모델과 지침을 확인한다. 관리형 대화는 화면에서 지정한 모델이 우선할 수 있다.

- Claude Code는 `~/.claude`에 지침과 설정, 읽기 전용 검토자 `opus-reviewer`, 작업자 `worker`, 시작 훅을 설치한다. 클라우드에서는 기존 Kairos 시작 훅을 유지하고, 없는 Codex·OpenCode CLI와 ponytail 플러그인 설치를 시도한다. 설치 결과는 실행 출력에 나온다.
- Claude Code에서 Astra를 호출하려면 Codex CLI가 로그인 상태여야 한다. 본인만 보는 터미널에서 `codex login --device-auth`로 승인할 수 있다. 재사용 중인 분할 로그인 변수 `CODEX_AUTH_1`부터 `CODEX_AUTH_3`까지는 Claude 클라우드에서만 복원한다. 기존 인증 파일은 덮어쓰지 않는다. 이 변수들은 계정 접근 권한을 가지므로 명령에 노출될 수 있는 공유 환경에 넣지 않는다.
- 로그인 상태가 정상이어도 모델 요청이 401이면 실제 접근이 확인되지 않은 상태다. 이때 독립 검토는 새 Opus 검토자에게 넘어간다. 로그인 코드나 토큰을 대화에 붙이지 않는다.
- Codex는 [설정 및 Opus 연결 안내](codex/README.md)를 따른다. [휴대폰 토큰 발급 화면](codex/mobile/README.md)은 별도로 실행한다.

### Windows PC

Python 3.11 이상과 Git for Windows를 설치하고 Git Bash의 `bash`와 `codex`가 PATH에서 실행되는지 확인한다. 아래 PowerShell 명령 중 사용하는 도구의 설치본을 실행한다. 두 도구를 함께 써도 된다.

```powershell
py -3 -X utf8 -I .\installers\windows\claude.py
py -3 -X utf8 -I .\installers\windows\codex.py
```

Claude Code와 Codex CLI의 주 작업용 프로그램 및 계정은 PC에서 준비한다. Claude Code에는 시작 스크립트와 상태 표시줄을 함께 설치한다. 기존 사용자 스크립트와 플러그인은 보존한다. Codex에서 Opus를 검토자로 쓰려면 실행 환경에 승인된 `CLAUDE_CODE_OAUTH_TOKEN` 연결이 필요하다. 토큰을 설치본에 넣지 않는다.

## 갱신과 충돌

- 설치 위치는 Claude Code의 `~/.claude`, Codex의 `CODEX_HOME`(기본 `~/.codex`) 및 `~/.agents/skills`다. 새 Claude 스킬은 `~/.claude/skills`에 둔다.
- 이전 배포본과 일치하거나 마지막 설치 기록(`.cloud-setup-manifest.json`)과 같은 관리 파일만 갱신한다. 줄바꿈과 UTF-8 BOM 차이는 허용한다. 기존 Claude 클라우드가 만든 표준 pstack 링크는 보존하고 그 경로를 통해 쓰지 않는다.
- 사용자 편집본이나 예상 밖 링크가 있으면 파일을 쓰기 전에 중단한다. 차이를 검토하고 필요한 내용을 별도로 보관한 뒤 다시 실행한다. 파일 쓰기 실패 시 이번에 쓴 설정을 되돌린다. 외부 프로그램과 플러그인 설치는 별도 단계다.
- Claude 설정은 지정한 모델과 강도를 적용하고 다른 옵션·훅을 보존한다. Codex는 이전 설치본의 모델 설정이나 누락된 키를 갱신한다. 사용자가 다른 모델을 지정했다면 중단한다.
- 외부 스킬은 기본적으로 다운로드 실패 시 생략한다. `CLAUDE_SETUP_SKILLS` 또는 `CODEX_SETUP_SKILLS`에 `required`를 지정하면 실패 시 중단하고 `off`면 받지 않는다. `CLAUDE_SETUP_TOOLS=off`는 Claude 클라우드의 외부 도구 설치, `CODEX_SETUP_CLAUDE=off`는 Codex의 검토용 CLI 설치를 생략한다.

## 원본과 빌드

| 폴더 | 담당 |
|---|---|
| [common/](common) | 모델 ID, 공통 결정·작업·검토·보고·문서 규칙, 스킬 정책과 버전 |
| [claude/](claude) | Claude Code 진입 규칙, 역할, Astra·DeepSeek 호출 |
| [codex/](codex) | Codex 진입 규칙, 역할, Opus 검토 도구, 모바일 화면 |
| [platforms/](platforms) | Windows·클라우드 경로, 훅과 도구. Windows의 이전 개인 설정은 참고용으로 보관 |
| [build/](build) | 네 설치본의 생성·설치 코드와 이전 배포본 해시 |
| [DECISIONS.md](DECISIONS.md) | 사용자 결정과 변경 이력 |

## 고칠 때

원본을 고치고 저장소 루트에서 다음 명령을 실행한다. 배포용 파일 안에는 압축된 자료가 들어 있어 직접 편집하지 않는다.

```bash
python3 -m build
python3 -m build --check
python3 test_setup.py
python3 test_targets.py
TEST_CODEX_SKILLS=1 python3 codex/test_setup.py
```

기존 명령 `python3 build_setup.py`와 `python3 codex/build.py`도 각각 해당 도구의 두 설치본을 생성한다. 시험은 임시 홈을 사용한다. Windows용 설치본을 Linux에서 실행하는 시험은 Windows 자체의 권한·PowerShell·Git Bash 동작까지 확인하지 않는다.
