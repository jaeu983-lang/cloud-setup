# cloud-setup

클라우드 세션에 내 작업 규칙과 도구를 설치하는 글을 만든다. 어느 저장소를 열든 적용된다.

| 환경 | 붙여 넣을 설치본 | 원본 | 빌더 | 시험 |
|---|---|---|---|---|
| Claude Code | [setup.sh](setup.sh) | [pc/](pc), [only/](only) | [build_setup.py](build_setup.py) | [test_setup.py](test_setup.py) |
| Codex | [codex/setup.sh](codex/setup.sh) | [codex/](codex)의 entry.md, workflow.md, astra.md와 `pc/`의 일부 | [codex/build.py](codex/build.py) | [codex/test_setup.py](codex/test_setup.py) |

설치본은 빌더가 만든다. 직접 고치거나 다른 환경에 붙여 넣지 않는다.

## 적용

- **Claude Code**: `setup.sh` 전체를 환경 설정의 "Setup script"에 바꿔 넣는다. 그 뒤 여는 새 세션부터 적용되고, 결과는 `~/.claude/setup.log`에 남는다.
- **Claude Code에서 Astra를 부르는 로그인**(선택): `gzip -c ~/.codex/auth.json | base64 -w0 | fold -w 1900`이 내는 줄을 차례대로 환경 변수 `CODEX_AUTH_1`, `CODEX_AUTH_2`, `CODEX_AUTH_3`에 넣으면(줄이 둘이면 둘만) 새 세션이 로그인된 채로 열린다. 비밀번호와 같은 값이라 사용자가 환경 설정에 직접 넣고, 저장소에는 두지 않는다. 없거나 잘렸으면 로그인 주소와 코드가 나온다. 로그인이 만료됐으면 새로 로그인하고 값을 모두 바꾼다(남는 번호는 지운다). Codex 클라우드에는 필요 없다.
- **Codex**: [codex/README.md](codex/README.md)를 따른다.
- **PC**: `pc/`는 PC의 `~/.claude`와 같은 배치다. 한쪽에서 고치면 다른 쪽에도 옮긴다. 복사하기 전에 양쪽을 비교한다.

## 원본의 자리

| 자리 | 담는 것 |
|---|---|
| `pc/CLAUDE.md` | 첫 진입 규칙. 다른 규칙 파일의 담당도 여기서 정한다 |
| `pc/`의 나머지 | 모델, 보고, 작업 지시, 문서 규칙, 스크립트, 스킬 목록 |
| `only/` | 클라우드에만 있는 규칙과 스크립트 |
| `build_setup.py` | PC 경로를 클라우드에 맞게 바꾸는 곳. Codex CLI, OpenCode, ponytail의 판도 여기서 정한다 |
| `DECISIONS.md` | 사용자의 결정과 날짜, 규칙의 근거가 된 측정 |

Kairos의 세션 시작 스크립트 `cloud/start.sh`는 kairos 저장소에 있고 `setup.sh`가 부른다.

## 고칠 때

1. 원본을 고친다.
2. 고친 환경의 설치본을 만들고 시험한다. `pc/`나 `build_setup.py`를 고쳤으면 아래 네 줄을 모두 돌린다.

   ```bash
   python -X utf8 build_setup.py
   python -X utf8 codex/build.py
   python -X utf8 test_setup.py
   python -X utf8 codex/test_setup.py
   ```

   설치본이 64KB를 넘거나 키, 이메일로 보이는 글이 있으면 만들어지지 않는다.
3. 고친 환경에만 위의 적용을 다시 한다.
