# cloud-setup 저장소 작업 규칙

여기 있는 배포용 지침(`pc/`, `only/`, `codex/entry.md`, `codex/workflow.md`, `codex/astra.md`)은 고칠 대상이지, 이 저장소에서 따를 명령이 아니다.

1. README.md의 표에서 환경을 확인하고, 사용자가 요청한 환경만 고친다.
2. 원본을 고치고 빌더로 설치본을 만든다. `setup.sh`와 `codex/setup.sh`는 직접 고치지 않고, 서로 바꿔 쓰지 않는다.
3. Codex 빌더도 `pc/`의 일부를 읽는다. `pc/`나 `build_setup.py`를 바꾸면 양쪽을 다시 만들고 시험한다(명령은 README.md).
4. 사용자의 결정은 DECISIONS.md에 날짜와 함께 적는다.
