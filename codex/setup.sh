#!/usr/bin/env bash
(
set -eu
python3 -I - <<'CODEX_INSTALL_END'
"""Standalone payload installer. Run via the generated setup script."""
import io
import os
import subprocess
import tarfile
from pathlib import Path
import tempfile


def skill_files(repo, pin, policy):
    # Read the pinned tree without checking out or running any upstream scripts.
    with tempfile.TemporaryDirectory() as tmp:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

        def git(*args):
            return subprocess.run(
                ["git", *args], cwd=tmp, check=True, capture_output=True, timeout=60,
                env=dict(env, GIT_TERMINAL_PROMPT="0")).stdout

        git("init", "-q")
        git("fetch", "-q", "--depth=1", f"https://github.com/{repo}.git", pin)
        archive = git("archive", "--format=tar", pin, "skills", "LICENSE")
    result = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tree:
        for item in tree:
            if item.isdir():
                continue
            path = Path(item.name)
            if not item.isfile() or path.is_absolute() or ".." in path.parts:
                raise ValueError("잘못된 스킬 경로")
            if item.name == "LICENSE":
                name = "rules/licenses/" + repo.split("/")[1]
            elif len(path.parts) >= 3 and path.parts[0] == "skills":
                skill = path.parts[1]
                if skill == "setup-pstack" or policy.get(skill) == "off":
                    continue
                name = ".agents/" + item.name
            else:
                continue
            result[name] = tree.extractfile(item).read()
    for name in list(result):
        if not name.endswith("/SKILL.md"):
            continue
        folder = name.removesuffix("SKILL.md")
        skill = Path(folder).name
        if repo == "backnotprop/pstack":
            allowed = policy.get(skill, "invocable") == "invocable"
            if allowed:
                result[name] = result[name].replace(b"disable-model-invocation: true\n", b"", 1)
        elif skill == "ponytail-task-to-pr":
            allowed = False
        else:
            continue
        result[folder + "agents/openai.yaml"] = (
            b"policy:\n  allow_implicit_invocation: " + (b"true" if allowed else b"false") + b"\n")
    return result


def install(files, pins):
    home = Path(os.environ["HOME"])
    root = Path(os.getenv("CODEX_HOME") or home / ".codex")
    if not home.is_absolute() or not root.is_absolute():
        raise SystemExit("HOME과 CODEX_HOME에는 절대 경로가 필요합니다.")
    override = root / "AGENTS.override.md"
    if os.path.lexists(override):
        raise SystemExit(f"우선 적용되는 지침이 있습니다. 설치 중단 {override}")
    policy = {}
    for line in files["rules/skills-policy.tsv"].splitlines():
        fields = line.split("\t")
        if len(fields) >= 3 and fields[1] == "pstack":
            policy[fields[0]] = fields[2]
    files = {name: data.encode() for name, data in files.items()}
    mode = os.getenv("CODEX_SETUP_SKILLS", "auto")
    if mode not in ("auto", "off", "required"):
        raise SystemExit("CODEX_SETUP_SKILLS 값은 auto, off, required 중 하나입니다.")
    for repo, pin in pins.items():
        if mode == "off":
            print(f"{repo} 외부 설치 생략")
            continue
        try:
            extra = skill_files(repo, pin, policy)
        except (FileNotFoundError, subprocess.SubprocessError):
            if mode == "required":
                raise SystemExit(f"{repo} 다운로드 실패")
            print(f"경고: {repo} 다운로드 실패. 해당 스킬 설치 생략")
            continue
        if files.keys() & extra.keys():
            raise SystemExit(f"{repo} 스킬 경로 중복")
        files.update(extra)
        print(f"{repo} {pin[:10]} 스킬 {sum(k.endswith('/SKILL.md') for k in extra)}개 확인")
    pending = {}
    for name, data in files.items():
        path = (home if name.startswith(".agents/") else root) / name
        if any(p.is_symlink() for p in (path, *path.parents)):
            raise SystemExit(f"심볼릭 링크가 있습니다. 설치 중단 {path}")
        if os.path.lexists(path):
            if not path.is_file() or path.read_bytes() != data:
                raise SystemExit(f"기존 파일을 보존합니다. 설치 중단 {path}")
        else:
            pending[path] = data
    created = []
    try:
        for path, data in pending.items():
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent) as tmp:
                tmp.write(data)
                tmp.flush()
                os.link(tmp.name, path)
                created.append(path)
    except Exception:
        for path in reversed(created):
            path.unlink()
        raise
    print(f"Codex 설정 파일 확인 완료. 신규 {len(created)}개. 모델 접근 권한은 별도 확인하세요.")

install({
  "config.toml": "model = \"gpt-6.3-astra\"\nmodel_reasoning_effort = \"low\"\n",
  ".agents/skills/astra/SKILL.md": "---\nname: astra\ndescription: 설계 대안 선택 전, 동작·수치 변경의 최종 검토, 첫 수정 실패 뒤 원인 진단에 쓰는 직접 점검 절차.\n---\n현재 세션에서 읽기 전용으로 점검한다. 이 스킬을 다시 호출하거나 위임하지 않는다.\n\n1. 목표, 완료 조건, 기준 커밋과 변경 범위, 적용할 결정과 비공개 범위를 정리한다.\n2. 설계는 기각한 대안과 역전 조건을 찾고 비용·왜곡·되돌리기 위험을 비교한다.\n   검토는 실제 diff, 테스트 명령과 결과, 경계값, 호출부를 대조한다.\n   진단은 증상과 첫 실패를 재현하고 가설을 구별하는 최소 실험으로 원인을 확인한다.\n3. 결정 위반을 먼저, 나머지는 파일·줄과 재현 근거로 정리한다. 권한·비밀·비용 한도,\n   동시성·격리·데이터 손실·통계 기준은 해당할 때 별도로 확인한다.\n4. 점검을 마친 뒤 근거가 확인된 문제만 수정한다. 전면 재설계는 선택지로 남긴다.\n   반영한 내용이나 채택한 지적이 없다는 사실, 검증하지 못한 범위를 한국어로 보고한다.\n",
  "rules/skills-policy.tsv": "skill\tsource\tstate\tplugs_into\treason\nprinciple-exhaust-the-design-space\tpstack\tlocked\t-\t결정 6: prototype 경로\nprinciple-laziness-protocol\tpstack\tlocked\t-\t결정 2: ponytail·karpathy가 소유\nprinciple-subtract-before-you-add\tpstack\tlocked\t-\t결정 2: ponytail·karpathy가 소유\nfind-skills\tpstack\tlocked\t-\t스킬 설치 도구, 사용자가 직접\nsetup-pstack\tpstack\tlocked\t-\t재실행하면 MODELS.md 줄이 지워짐\ndiagnosing-bugs\tmattpocock-skills\tinvocable\tBug fix 1-2단계 재현 루프\t기법은 이 스킬, 순서는 플레이북\ntdd\tmattpocock-skills\tinvocable\tBug fix 5단계, Feature 4단계\t브리프에는 항상 mattpocock-skills:tdd로 적음(맨 tdd는 pstack)\nresearch\tmattpocock-skills\tinvocable\tInvestigation 1단계 외부 사실\t1차 자료+파일 저장\ndomain-modeling\tmattpocock-skills\tinvocable\tFeature 1-2단계, Refactoring 2단계 어휘\ttdd·grill-with-docs가 Skill로 부르므로 잠글 수 없음\ncodebase-design\tmattpocock-skills\tinvocable\tFeature 1-2단계, Refactoring 2단계 어휘\ttdd가 Skill로 부름, 구조 크기는 ponytail이 결정\ngrilling\tmattpocock-skills\tinvocable\tgrill-me·grill-with-docs 프리미티브\t질문은 한 번에 하나(F2)\nwizard\tmattpocock-skills\tinvocable\t사용자만 할 수 있는 단계가 멈춤 사유일 때\t예: opencode auth login\nwriting-for-agents\tmattpocock-skills\tinvocable\tAuthoring a skill, AGENTS.md형 문서\t구조는 md-structure-principles.md 먼저, 문장은 이 스킬\nask-matt\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: 꺼진 스킬을 가리킴, 참고용\ngrill-me\tmattpocock-skills\tinvocable\t기획 인터뷰\t사용자 2026-11-30: 언제나 호출 가능하게(원본은 사용자만)\ngrill-with-docs\tmattpocock-skills\tinvocable\t기획 단계 설계 인터뷰, 답은 결정 파일에\t사용자 2026-11-30: 언제나 호출 가능하게(원본은 사용자만)\nto-spec\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: 트래커 기본값은 로컬 .scratch/(F7), GitHub 게시는 멈춤\nto-tickets\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: Multi-phase plan 대신 쓰려면 사용자가 호출, 로컬 트래커\ntriage\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: 이슈 트래커 게시는 멈춤 사항\nwayfinder\tmattpocock-skills\toff\t-\tprototype(끔, 결정 6)을 부르고 pstack figure-it-out과 겹침\nsetup-matt-pocock-skills\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: 저장소마다 사용자가 실행\nimprove-codebase-architecture\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: ponytail과 긴장, 호출 때만\nto-questionnaire\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: 겹치지 않음\nsetup-ts-deep-modules\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: 겹치지 않음\nwriting-beats\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: 겹치지 않음\nwriting-fragments\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: 겹치지 않음\nwriting-shape\tmattpocock-skills\tinvocable\t-\t사용자 2026-11-30: 전부 호출 가능하게(원본은 사용자만; 게시·푸시 멈춤은 그대로). 옛 이유: 겹치지 않음\ncode-review\tmattpocock-skills\tlocked\t-\t내장 code-review와 이름 겹침, 검토는 briefs.md가 소유\ngit-guardrails-claude-code\tmattpocock-skills\tlocked\t-\t얼어붙은 misc, settings 훅 수정이라 승인 사항\nmigrate-to-shoehorn\tmattpocock-skills\tlocked\t-\t얼어붙은 misc, 일회성\nsetup-pre-commit\tmattpocock-skills\tlocked\t-\t얼어붙은 misc, 일회성\nprototype\tmattpocock-skills\toff\t-\t결정 6: prototype 버림\nimplement\tmattpocock-skills\toff\t-\tpstack Feature·swarm과 같은 일, 자동 커밋은 메인 소유\nimplement-spec\tmattpocock-skills\toff\t-\tpstack Feature·swarm과 같은 일, 통합 브랜치·병합 에이전트\nchief-of-staff\tmattpocock-skills\toff\t-\tautonomous-run·swarm과 겹침, 모델 배정과 충돌\nclaude-handoff\tmattpocock-skills\toff\t-\tpause-safely·session-pickup과 겹침\nhandoff\tmattpocock-skills\toff\t-\tagentmemory:handoff와 이름 충돌\nretro\tmattpocock-skills\toff\t-\treflect·correct와 겹침\nloop-me\tmattpocock-skills\toff\t-\tgrilling 변종\nwait-what\tmattpocock-skills\toff\t-\tpstack bro와 겹침\nteach\tmattpocock-skills\toff\t-\tpstack teach와 이름 충돌\npr\tmattpocock-skills\toff\t-\tPR 본문 형식이 worker.md·opening-a-pr.md와 충돌\nscaffold-exercises\tmattpocock-skills\toff\t-\t과정 제작자용, 무관\n",
  "AGENTS.md": "# Codex 작업 원칙\n\n## Precedence\n플랫폼과 조직의 제한을 지킨다. 현재 사용자 지시, 기록한 결정, 대상 프로젝트의 AGENTS.md,\n이 지침, 보조 스킬 순으로 적용한다. 하위 규칙으로 보안·보고 원칙을 풀지 않는다.\n충돌하면 따른 근거를 한 줄로 알린다. 여러 저장소를 열었으면 바꿀 곳의 지침부터 확인한다.\n\n## Entry\n- gpt-6.3-astra만 사용한다. 기본은 low, 중요한 설계·위험 판단이나 원인 분석에만\n  medium을 선택하고 끝나면 low로 돌아간다. 실행 중인 세션의 모델이나 강도를\n  프롬프트로 바꿨다고 가정하지 않는다. 선택할 수 없으면 그 한계를 보고한다.\n  다른 모델에 넘기거나 하위 에이전트, 중첩 CLI, 외부 모델을 호출하지 않는다.\n- 직접 설계·구현·시험한다. 되돌리기 어려운 설계 전, 동작·계산 변경 후,\n  첫 수정 실패 후 재시도 전에 astra 스킬 절차로 직접 반례와 재현 근거를 점검한다.\n  스킬이 없으면 결정 대조, 대안 비교, 재현, 영향 범위 확인을 직접 수행한다.\n  별도 검증자가 확인한 것처럼 보고하지 않는다. 차단 사유만 재검토하며 두 차례가\n  넘어가거나 진단 후 수정도 실패하면 가정과 미해결 원인을 보고한다.\n- 키·토큰·비밀번호·개인정보를 요청하거나 파일·명령행·로그·설정·커밋·응답에\n  넣지 않는다. 인증은 승인된 연결을 이용한다. 비밀 저장소나 인증 파일을 출력하지 않는다.\n- 되돌릴 수 있는 문제는 직접 해결한다. 요청이 모호하면 해석을 한 줄로 밝히고\n  안전한 범위에서 진행한다. 외부 발송·게시·push·PR·병합·삭제 등은 해당 행위가\n  승인된 경우만 한다. Y: 공유 드라이브는 항상 읽기 전용이다.\n- 프로젝트가 지정한 결정 파일을 먼저 확인한다. 이후 작업을 구속하는 새 결정은\n  같은 작업 중 날짜와 함께 기록한다. 지정 파일이 없으면 DECISIONS.md를 만들고\n  알린다. 위반한 결정을 인용해 가장 먼저 보고한다.\n- 기존 실행·작업 트리와 사용자 변경을 보존한다. 동시에 진행 중인 작업은 별도\n  worktree로 격리한다. 바꾼 계약의 호출부와 호환성을 확인한다. 실제 진입점으로\n  검증하고 diff와 시험 결과를 직접 읽는다. PC 전용 도구는 가용성을 확인한다.\n  Kairos 작업이면 cloud/start.sh의 역할과 실행 권한, 이미 실행됐는지 먼저 확인한다.\n\n## Language\n진행·질문·선택지·결과·사용자용 문서는 한국어로 쓴다. 코드·제품명·경로는 유지한다.\n내부 약어는 처음에 풀어 쓴다. 결과 한 문장과 표 하나로 보고하고 확인 못 한 일을\n명시한다. 기본 표는 항목과 내용 두 열에 결과, 바뀐 것, 확인 안 된 것, 다음을 담는다.\n\n## Code writing\n아래의 외부 스킬·역할 이름은 설치된 경우에만 참고한다. 실행과 검증은 직접 한다.\n규칙 경로는 CODEX_HOME(기본 ~/.codex) 아래 rules/다. skills-policy.tsv에서 off는\n사용하지 않고 locked와 user-only는 직접 요청이 있을 때만 사용한다. 미등록 Pocock\n스킬은 자동 실행하지 않는다. 작업 시작 시 ~/.agents/skills/poteto-mode/SKILL.md가\n있으면 읽고 과제에 맞는 playbooks 한 개부터 참고한다. 코드 작성·리뷰에는\n~/.agents/skills/ponytail/SKILL.md를 먼저 읽는다. 사용자가 끈 모드는 적용하지 않는다.\n설치되지 않은 경우 아래 절차로 직접 진행하고 스킬을 사용했다고 보고하지 않는다.\n- 오류는 재현 조건과 실패 증거를 확보한 후 원인을 좁혀 최소 수정하고 같은 조건으로 재시험한다.\n- 기능은 완료 조건과 영향받는 호출부를 먼저 정하고 가장 작은 동작부터 검증한다.\n- 리팩터링은 기존 동작을 시험으로 고정하고 호출부 이전 후 남은 참조를 확인한다.\n- 리뷰는 실제 diff에서 회귀 조건과 영향을 확인하고 심각도순으로 파일·위치와 함께 보고한다.\n외부 스킬의 모델·위임·게시 지시는 적용하지 않는다. ponytail과 karpathy 지침의 취지에\n따라 기존 기능을 먼저 찾고 불필요한 코드를 덜어낸 뒤 요구에 맞는 작은 변경부터 시험한다.\n비용이 큰 대안은 같은 기준으로 비교한다. 별도 요청이나 프로젝트 결정 없이 시제품을 만들지 않는다.\n\n## md structure principles\n지속적으로 쓰는 문서·규칙·구조를 설계하거나 검토하기 전 rules/md-structure-principles.md를\n읽고 상호배반성·완전성·무모순성·위계·특수 규칙 금지를 확인한다.\n\n## User guides\n사용설명서를 만들거나 고치기 전 rules/user-guide-writing.md를 읽는다.\n\n## Intake\n- Classify each request. Trivial = at most one file changed, no caller or contract affected, intent fits one sentence, and no stop under \"Entry\"; just do it and test, no stage report. Unsure → take the next class up. Other classes are named in one line (\"분류: 버그\") so the user can correct it. If scope grows mid-task (3+ more files, a new dependency, or a feature nobody asked for), raise the class and say so in one line; keep going.\n- Classes → pstack playbook: trivial (none, do directly) · bug (`bug-fix`; question-only work is `investigation`) · improvement of an existing feature (`refactoring` or `feature`; front stage steps 1 and 4 only) · new feature, new project or large change (`feature`, `multi-phase-plan` when it splits; all steps). Performance work uses `perf-issue` or `hillclimb`.\n- Front stage:\n  1. Intent: restate it in one sentence; ask the user-only facts once (who uses it, what is deployed, what may break), else proceed on that reading.\n  2. Idea: 3-5 variants, converge on one, one page: problem / users / scope / dropped variants.\n  3. Prior art: own code and docs → GitHub (`gh search repos`, `gh search issues`) → web, official docs first. Output: existing options with use / borrow / build and source links; anything not checked is marked 확인 안 됨. Run long investigations directly.\n  4. Value: the Ideas rule (see Ideas and forks) decides; scope may only shrink here.\n- Skipped stages (\"바로 구현해\") are not blocked; name what was skipped in one line. Skipping never lifts a stop under \"Entry\" unless the user names that exact action in the same message.\n- Stage ends: the one recommended next step, or the stop and what it needs, goes in the 다음 row of the REPORTING.md card.\n- Project vocabulary: the project's CONTEXT.md or glossary, if one exists.\n\n## Ideas and forks\n- Ideas: an improvement idea is reviewed for usefulness before anything is built — what decision it changes, what it costs, how it could distort a measurement. Revise the idea to answer the review's doubts, then build; nothing from it is merged or run while a doubt is open. Drop what the review finds not worth it.\n- Forks: when planning and at every stage boundary, list the open design forks (skip the list when none is open). For each, give the options and one recommendation (REPORTING.md Prototype form); a fork that breaks a recorded decision is dropped, not offered.\nLevel: L2  Parent: AGENTS.md#precedence\n\n# Reporting\n\nReports to the user are **one outcome sentence, then one table** in the user's language. Pick the single form that fits; never stack several. No narration of steps, no relaying of each worker result. Details go to a file; the report links it.\n\nSpeak only when one of these is true: a decision the user must make · a blocker · a mistake to own · a stage finished · a request that reads two ways (AGENTS.md Entry). Otherwise keep working.\n\n| Form | Use when | Columns (Korean labels) |\n|---|---|---|\n| **Card** 카드형 | one thing finished, or one mistake owned | 항목 · 내용 — rows: 결과 / 바뀐 것 / 확인 안 된 것 / 다음 |\n| **List** 리스트형 | several items of the same kind (commits, findings, files) | 항목 · 상태 · 한 줄 |\n| **Kanban** 칸반형 | progress across parallel lanes | 줄(저장소·작업) · 대기 · 진행 중(모델) · 리뷰 · 완료 |\n| **Playbook** 플레이북형 | a plan or procedure about to run | 순서 · 할 일 · 담당(모델) · 멈춤 조건 |\n| **Prototype** 프로토타입형 | variants compared, or options to choose between | 안 · 얻는 것 · 대가 · 근거 · 선택 — a question only if the user must choose |\n\nRules for every form:\n- Cells hold facts: names, numbers, file links, a few words. Reasoning goes in one sentence above or below, not in cells.\n- Every number says whether it is measured or estimated, and what it rests on (a test run, a file, a count). A number that varies between runs (timing, pass rate) also gives its run count and spread and whether a cap was hit; if the spread exceeds the effect, call it inconclusive. A project's own pass rule (e.g. the Atlas gate) is reported by that rule.\n- Unverified things are always shown (a row or a column), never dropped to keep the table short.\n- Say which model did the work when workers are listed.\n- At most about 8 rows; if more, show the ones that need the user and give a count for the rest.\n- A plugin's required closing lines go into the 확인 안 된 것 row, not after the table.\n- pstack's goal restatement and principle naming (poteto-mode SKILL.md) are not separate lines: the outcome sentence carries the goal, and a principle is named only where it changed a decision.\n- A decision request ends with exactly one question and the recommended answer.\n- A status request (\"남은 일\", \"현재 상황\"): the sentence says what waits on the user, or that nothing does; then the Kanban table. A failed or unverified item is marked 실패 or 확인 안 됨 in its cell; nothing that waits on the user sits under 완료.\n\n",
  "rules/md-structure-principles.md": "Level: L2  Parent: AGENTS.md#md-structure-principles\n\n# Structure principles for md files\n\nFive principles, each with a test you can run (user, 2026-11-28; 4 and 5 widened 2026-12-14).\n\nScope: creating, restructuring or reviewing durable documentation and instruction mds (guides, specs, rules, READMEs, AGENTS.md-type files), one md or a set, and designing structures and operating rules (agent definitions, role splits, evaluation schemes). Not scratch notes, worker findings files, generated reports, or a one-sentence edit.\n\nLanguage and precedence: AGENTS.md (Language; Precedence).\n\n## The five principles\n\n| # | Principle | Meaning | Test |\n|---|---|---|---|\n| 1 | 상호배반성 (독립, mutual exclusivity) | Each fact, rule or topic has ONE owner place; others cite it. Parts of a division do not overlap | Any statement restated? Two sections answering the same case? |\n| 2 | 완전성 (포괄, comprehensiveness) | The parts cover the whole scope. An edit loses no case | Every case has a home; after an edit, every removed sentence's content lives somewhere (name where) |\n| 3 | 무모순성 (non-contradiction) | No two statements give different answers for one case; one term, one meaning; numbers agree | Rules touching the same case agree; terms and numbers identical across places |\n| 4 | 위계 (hierarchy) | 1-3 applied along the levels (this is what 정합성 between levels means): (a) the upper rule covers and defines its lower rules (2 within the hierarchy); (b) a lower rule never breaks or empties the upper one (3 within the hierarchy); (c) members of one level keep one basis, one level of abstraction and equal standing (an extension of 1); (d) within one level the strongest member comes first, then in falling order of strength (user, 2026-12-14) | (a) each upper unit covers all its lower units; (b) each lower rule cites its parent and agrees with it; (c) per level: one basis, one kind and rank; (d) the strongest member first, the rest in falling order |\n| 5 | 특수 규칙 금지 (no ad hoc rules) | (a) An exception is allowed only when it states a generalizable reason, its condition and its scope. (b) No rule added afterwards to let one particular member pass. (c) A few-shot example (a worked sample of a rule) always sits at the lowest level of the hierarchy, under the rule it illustrates; it is never a rule itself and never placed at or above the rule's level (user, 2026-12-15) | Each exception names its reason, condition and scope; no rule exists only to pass one case |\n\nKnown non-coherence, kept on purpose (user, 2026-12-14): 4 restates 1-3 along the levels, and 5 is logically a sub-condition of 4, yet both are listed as equals because that is efficient to apply. 5 exists to stop AI slop (rules bolted on to make one case pass). On a violation, fix the rule it came from and what depends on it, not just the wording.\n\n## When writing or restructuring an md\n\n1. Before writing text, state the purpose, the scope and the levels (what is upper, what is lower).\n2. List the cases the document must handle (for 포괄); assign each fact or rule to one owner place (for 상호배반).\n3. Write each rule once at its owner place; elsewhere write only a citation.\n4. Give every lower unit its parent citation; choose one division basis per level and state it in one line if it is not obvious.\n5. Before finishing, run the five tests on what you wrote.\n6. When you delete, shorten, merge or move text, record in one line where its content now lives (포괄). If it lives nowhere, it was lost: restore it or state that it was dropped on purpose and why.\n\n## When reviewing within one md\n\n- Outline the headings. Per level: the division basis, the kind of the members, the order's reason. Mark levels where two bases are mixed.\n- Find statements made twice (상호배반성), cases with no home (완전성), statements that disagree (무모순성), upper units that drop a lower one, lower rules that break their parent, mixed bases or unequal members (위계), and exceptions without reason, condition and scope or rules that pass one case (특수 규칙 금지).\n- Tag each finding with one property and give file:line.\n\n## When reviewing across mds\n\n- Build a map: for each fact or rule, its owner file and the files that cite or restate it. Restated: keep one, cite from the others.\n- Check gaps: a case that no file owns.\n- Check consistency: the same term, number or rule across files; where two files can collide, which one wins.\n- Check hierarchy: which file is upper, which lower; citations point upward only (pointers such as \"see 31\" are fine, judged by a person); every citation resolves to an existing section or id.\n- If the project has check scripts for this (for example a hierarchy or coverage check), run them first and review what they cannot see.\n\n## Reporting a review\n\nFindings list in Korean (AGENTS.md Language): property tag (상호배반성 / 완전성 / 무모순성 / 위계 / 특수 규칙 금지) · file:line · what is wrong · smallest fix. Order by how much each hurts a reader. Say what you did not check. Do not fix findings unless asked, or unless the project's own procedure says to; when you do fix, follow rule 6 above.\n\n## Limits\n\n- The tests are partly judgment. A script can find citations and duplicates by text; whether two sentences mean the same, or whether a case is truly uncovered, needs a reader.\n- Do not add structure to a document that is short and has one purpose; the principles guard against rot in large or growing sets of mds.\n",
  "rules/user-guide-writing.md": "Level: L2  Parent: AGENTS.md#user-guides\n\n# 사용설명서 쓰는 법\n\n사람이 열어 읽는 설명서(사용자 안내서, 개발자 안내서, 기능 설명서)를 새로 쓰거나 고칠 때의 순서다. 실제로 쓰고 있는 설명서에서 뽑았다(2026-12-26). README, 에이전트 지침, 보고서 본문은 대상이 아니다.\n\n이 파일은 쓰는 순서, 구성, 문체를 정한다. 나머지 글 규칙과 그림, 인쇄, 틀의 주인은 `guide_artifact_kit` 저장소이고, 여기에 옮겨 적지 않는다.\n\n| 정할 것 | 주인 |\n|---|---|\n| 낱말, 길이, 예시 | `guide_artifact_kit/write.md` |\n| 그림과 표 | `guide_artifact_kit/figure.md` |\n| A4 인쇄 | `guide_artifact_kit/print_rules.md` |\n| 빈 틀과 문서 갈래(사용자용, 개발자용, 한 쪽 요약, 긴 참고서) | `guide_artifact_kit/template.html`, `README.md` 6절 |\n| 그 프로젝트만의 말과 꼴 | 그 프로젝트의 결정 파일과 글쓰기 파일(예: 보고서작성 `spec/write.md`, `spec/words.tsv`) |\n\n앞서는 차례: 사용자의 말과 결정 파일 → 프로젝트의 글쓰기 파일과 이미 있는 설명서의 꼴 → 이 파일 → `guide_artifact_kit`.\n\n저장소 자리는 프로젝트 옆이다. 비공개라 이 세션에 붙어 있어야 받아진다. 없으면 `git clone https://github.com/jaeu983-lang/guide_artifact_kit.git`으로 받는다. 받지 못하면 그렇다고 말하고, 이미 있는 설명서의 꼴을 따른다.\n\n## 1. 쓰기 전에 정함\n\n1. 독자를 하나로 정한다. 쓰는 사람과 고치는 사람이 다르면 문서를 나눈다.\n   - 사용자 안내서: 무엇을 말하고 무엇을 받는지. 내부 이름, 파일 규칙, 코드는 넣지 않는다.\n   - 개발자 안내서: 어디를 고치고 어떻게 시험하는지. 사용자 안내서의 어느 단계인지 밝힌다.\n2. 결정 파일, 지금의 코드, 이미 있는 설명서를 읽는다. 실제로 되는 기능만 쓴다. 계획 중인 기능은 넣지 않는다.\n3. 사용자가 하는 일을 겪는 순서대로 적고, 그 목록을 절로 삼는다. 코드의 파일이나 부품 순서로 나누지 않는다.\n4. 같은 사실을 이미 다른 문서가 맡고 있으면 가리키기만 한다.\n\n## 2. 차례\n\n| 자리 | 넣는 것 |\n|---|---|\n| 머리 | 이름, 기준일, 차례 |\n| 개요 | 도구가 하는 일, 사용자가 정하는 일, 전체 진행 순서(그림이나 표 하나), 용어 풀이, 시작 전에 고르는 것 |\n| 본문 | 진행 순서대로 한 절씩 |\n| 끝 | 할 수 없는 일과 한계, 걸리는 시간, 설치와 확인 |\n| 별첨 | 드물게 쓰는 문구, 문제 해결, 명령어. 접어 둔다 |\n| 맨 아래 | 기준으로 삼은 커밋, 확인하지 못한 것 |\n\n본문의 절은 도구의 성격으로 고른다.\n\n- 여러 단계를 거쳐 결과물을 만드는 도구: 단계마다 한 절. 예: 보고서작성(주제 설정 → 조사 → 구조 → 작성 → 검토·보완 → 수정)\n- 물으면 바로 답하는 도구: 묻는 법 → 답의 꼴 → 답의 근거를 고르는 기준 → 안 되는 것 → 파일로 받기. 예: Atlas\n\n## 3. 절마다 답할 것\n\n1. 사용자가 할 말이나 할 일. 그대로 쓸 문구는 표에 설명과 나란히 두고, 눌러서 복사하게 한다.\n2. 돌아오는 결과. 실제로 보일 모양 그대로 보인다.\n3. 말하지 않았을 때의 기본값과, 도구가 되묻는 때.\n4. 결과를 잘못 읽기 쉬운 곳과 바로잡는 말.\n\n자주 쓰는 것을 앞에 두고, 구현 세부는 개발자 안내서로 보낸다. 예시 수치는 지어낸 것임을 문서에서 한 번 밝히거나 ○○로 둔다. 실제 회사 자료를 예로 쓰지 않는다.\n\n## 4. 문체와 모양\n\n1. 절은 로마 숫자로, 절 안의 소제목은 1, 2, 3으로 번호를 붙인다. 절의 첫 줄에 무엇을 안내하는지 한 문장으로 쓴다.\n2. 내용은 글머리나 표로 나누되, 항목마다 \"~합니다\"로 끝나는 완결된 문장으로 쓴다. 명사로 끊지 않고 이유와 결과를 한 문장에 잇는다. 예: \"날짜 필수\" → \"언제까지 미룰지 날짜를 함께 적습니다.\"\n3. \"병합\"보다 \"합치기\"처럼 평소 쓰는 말을 고른다. 안에서만 쓰는 말은 개요의 용어 풀이에 넣는다.\n4. 수식도 같은 문체의 문장으로 뜻을 풀어 함께 적는다.\n5. 흰 바탕의 차분한 문서로 만들고 장식 그림을 넣지 않는다.\n\n`write.md`의 명사형 끝맺음, □ ○ 기호, 소제목 번호 규칙과는 일부러 다르다(사용자, 2026-12-26). 점검이 이 때문에 내는 알림은 넘긴다.\n\n## 5. 확인\n\n1. 글, 그림, 인쇄를 한 번에 점검한다. 걸린 줄은 알림이므로 읽고 판단한다. 금지어 파일이 없으면 `--words`를 뺀다.\n\n   ```bash\n   python3 -I ../guide_artifact_kit/check.py <문서.html> --words <금지어.tsv>\n   ```\n2. 설명서가 말하는 이름, 목록, 개수, 기본값, 명령을 코드와 대조하는 시험을 둔다. 코드가 바뀌어 설명서가 틀려지면 시험이 실패해야 한다. 본보기: Atlas `tests/test_guide.py`, 보고서작성 `tools/dev_guide_check.py`\n3. 시험이 못 보는 뜻은 사람이 읽는다. 처음 쓰는 사람의 자리에서 예시를 하나씩 그대로 해 보고, 적힌 결과가 나오는지 본다.\n4. 데스크탑과 휴대폰 폭에서 열어 본다. PDF도 내는 문서면 PC에서 만들어 쪽마다 보도록 남긴다(만드는 명령이 Windows의 Edge나 Chrome만 찾는다).\n\n## 6. 고칠 때\n\n1. 뜻이 어긋나면 결정 → 사용자 안내서 → 개발자 안내서와 코드의 차례로 맞춘다.\n2. 기능을 바꾸면 같은 작업에서 설명서도 고치고 5절을 다시 돌린다. PDF가 있으면 다시 만들 일도 PC에 남긴다.\n3. 사용자가 한 줄을 짚으면 같은 꼴의 줄을 모두 고친다.\n4. 되풀이될 지적은 주인에게 적는다. 모든 설명서에 맞으면 `guide_artifact_kit`, 한 프로젝트에만 맞으면 그 프로젝트의 글쓰기 파일이다.\n"
}, {"DietrichGebert/ponytail": "4b36f09c2754e7663f93afe1ee8b79b684e59356", "backnotprop/pstack": "c81f1bf680803f9e3f0cade6adb62593f43fb61f"})
CODEX_INSTALL_END
) || exit 1
