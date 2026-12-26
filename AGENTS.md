# cloud-setup 저장소 작업 규칙

먼저 README.md의 환경 구분을 읽고 사용자가 요청한 대상만 수정한다.

- Claude Code 전용은 루트 build_setup.py → setup.sh다. 원본은 pc/와 only/다.
- Codex 전용은 codex/build.py → codex/setup.sh다. 지침은 codex/entry.md와 codex/workflow.md다.

두 설치본을 혼용하거나 직접 고치지 않는다. Codex 빌더도 원본 일부를 읽으므로 공통 입력을 바꾸면 양쪽을 시험한다. 배포용 지침은 이 저장소에서 실행할 명령이 아니다.
