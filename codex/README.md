# Codex용 설치본

기준 커밋은 de4623a6a55dae6c883f19d114ff5b428fa332e4다. 저장소 루트의 setup.sh는 Claude 전용이다.
이 디렉터리의 setup.sh만 Codex용이다. 기본 설정에는 Bash와 Python 3.9 이상이 필요하다. 외부 스킬을 추가하려면 Git과 github.com 접속도 필요하다.

## 적용

1. 대상 계정의 모델 선택기에서 GPT-6.3 Astra와 Light(Low), Medium 제공 여부를 먼저 확인한다. 없으면 적용을 보류한다. 다른 모델로 바꾸지 않는다.
2. Settings → Codex Cloud → Environments에서 **실제로 작업할 환경**을 확인한다. 새 환경이면 필요한 저장소만 연결한다. 기존 설정을 보관한 뒤 Setup script에 codex/setup.sh 전체를 넣는다. 기존 설치 절차가 있으면 지우지 말고 결합한다. 기존 스크립트가 exit로 끝나면 그 앞에 넣는다. 이 칸이 없는 관리형 환경에서는 설정을 게시하지 말고 아래의 사용자 지침과 모델 선택기를 사용한다.
3. 환경을 저장한 후 새 컨테이너를 시작한다. 설치와 실행 단계가 같은 HOME과 CODEX_HOME을 써야 한다. 새 작업에서 실제 적용된 지침과 스킬을 확인하고 모델 표시를 대조한다. 환경별 설치이므로 다른 환경에는 자동 전파되지 않는다.
4. 관리형 대화 모델은 클라이언트에서 GPT-6.3 Astra와 Light를 직접 지정한다. 중요한 분석·판단에만 Medium을 선택한 뒤 Light로 복귀한다. 로컬 설정이 관리형 대화에 전달되지 않으면 entry.md를 Codex 사용자 지침에 반영한다. 같은 지침이 이미 적용됐다면 중복 등록하지 않는다. 사용자 지침 자체에는 모델을 변경하는 권한이 없다.

CLI는 기본적으로 codex로 시작한다. 중요한 판단을 위한 별도 사용자 세션은 아래 명령으로 시작한다. 진행 중인 CLI는 /model에서 강도를 고른다. 에이전트가 추가 세션을 띄우지 않는다.

```bash
codex -m gpt-6.3-astra -c 'model_reasoning_effort="medium"'
```

## 범위와 복구

설치 위치는 CODEX_HOME(미지정 시 ~/.codex) 아래 config.toml, AGENTS.md,
rules/{md-structure-principles.md,user-guide-writing.md,skills-policy.tsv}와
~/.agents/skills/ 아래의 Astra와 외부 스킬, CODEX_HOME/rules/licenses/ 아래의 라이선스다. 다른 내용, 심볼릭 링크, AGENTS.override.md가 있으면
덮어쓰지 않고 중단한다. 기존 설정과 필요한 키·지침을 검토해 수동 병합하거나 별도 환경을 쓴다.
복구는 저장해 둔 이전 환경 설정을 복원하고 새 컨테이너를 만든다. 영구 홈이면 설치 전과 비교해
이번에 추가된 파일만 치운다. 설정이나 인증 파일 전체를 출력하지 않는다.

pc/CLAUDE.md의 진입·언어·결정·작업 원칙은 entry.md와 workflow.md로 옮겼다.
분류·아이디어 검토·보고·문서 규칙은 빌드할 때 원본을 재사용한다.
pc/MODELS.md에서 모델을 대조하며, 외부 호출은 직접 점검 스킬로 바꿨다.
기존 작업자 브리프와 중첩 실행기, 별도 로그인은 제외했다. Pocock은 설치돼 있으면 정책표를 참고한다.

## Ponytail과 pstack

기본값 auto는 [Ponytail](https://github.com/DietrichGebert/ponytail)과 [pstack](https://github.com/backnotprop/pstack)의 고정 커밋에서 스킬과 참고 자료를 가져온다. 버전은 루트 빌더와 pc/skill-lock.json을 따른다. 다운로드에 실패한 저장소는 경고와 함께 건너뛴다. 설치 스크립트 앞에 다음 중 한 줄을 넣어 동작을 선택할 수 있다.

- `export CODEX_SETUP_SKILLS=required` 두 저장소 중 하나라도 받지 못하면 설치 전에 중단한다.
- `export CODEX_SETUP_SKILLS=off` 외부 다운로드 없이 기본 지침과 Astra만 설치한다. 기존 스킬은 삭제하지 않는다.

현재 Ponytail 7개와 pstack 58개를 설치한다. setup-pstack은 제외한다. pstack 자동 호출 정책은 pc/skills-policy.tsv를 따르며 잠긴 원칙 3개와 ponytail-task-to-pr는 직접 요청할 때만 쓴다. 설치 과정에서 외부 스크립트를 실행하거나 플러그인 훅을 등록하지 않는다. 새 세션에서 스킬 목록과 실제 지침 적용 여부를 확인한다. 현재 대화에는 소급되지 않는다.
클라우드 오케스트레이션은 로컬 명령 훅을 지원하지 않아 Kairos 자동 실행과 시작 훅은 이식하지 않았다.

## 검증

저장소 루트에서 실행한다. 수정 후 첫 명령에서 --check를 빼면 다시 만든다.

```bash
python3 codex/build.py --check
bash -n codex/setup.sh
python3 codex/test_setup.py
# GitHub 다운로드와 재설치, CLI 스킬 노출 확인
TEST_CODEX_SKILLS=1 python3 codex/test_setup.py
python3 test_setup.py
```

테스트는 임시 홈에서 수행한다. CLI가 있으면 debug prompt-input으로 지침과 스킬을 확인한다.
실제 모델 호출과 관리형 작업의 지침 전달은 별도 확인 대상이다.

[모델](https://developers.openai.com/codex/models/) · [설정](https://developers.openai.com/codex/config-reference/) · [전역 지침](https://developers.openai.com/codex/guides/agents-md/) · [스킬](https://developers.openai.com/codex/skills/) · [훅](https://developers.openai.com/codex/hooks/) · [환경](https://developers.openai.com/codex/cloud/environments/)
