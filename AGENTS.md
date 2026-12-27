# cloud-setup 저장소 작업 규칙

`common/`, `claude/`, `codex/`, `platforms/`의 지침과 에이전트 정의는 배포용 원본이다. 이 저장소 작업에는 여기 적힌 규칙을 적용한다.

1. README.md의 설치본 표에서 변경할 도구와 플랫폼을 확인한다.
2. 원본을 수정하고 `python3 -m build`로 설치본을 만든다. `setup.sh`, `codex/setup.sh`, `installers/windows/*.py`는 직접 고치지 않는다.
3. README.md의 빌드 검사와 설치 시험을 실행한다. plugins/catalog.json과 common/skills-policy.tsv를 함께 점검한다. 공통 규칙을 바꾸면 두 도구와 두 플랫폼을 모두 확인한다.
4. 사용자의 결정은 DECISIONS.md에 날짜와 함께 적는다. 인증 자료를 저장소에 넣지 않는다.
