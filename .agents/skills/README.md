# 프로젝트 과학 Skill

Codex는 이 폴더를 읽고, Claude Code는 이 폴더를 가리키는 `.claude/skills/`의 심볼릭 링크를 읽는다. 언제 쓰는지는 [AGENTS.md](../../AGENTS.md#수학통계예측-기능-개발)에 있다.

## 출처

- 원본: https://github.com/K-Dense-AI/scientific-agent-skills
- 커밋: `cf1d86a151032053f89089b79f24642240b754cb` (2026-12-28)
- 저장소 라이선스: MIT, Copyright (c) 2025 K-Dense Inc. ([전문](LICENSE-scientific-agent-skills.md))
- Skill 파일은 원본 그대로다. 아래 트리 해시가 원본의 `skills/<이름>` 트리와 같다.

Skill마다 앞머리의 `license` 값이 따로 있고, 원본은 라이선스 전문을 함께 주지 않는다. Apache-2.0 전문은 [LICENSE-Apache-2.0.txt](LICENSE-Apache-2.0.txt)에 따로 두었다. BSD 계열의 전문과 저작권 표시는 원본에 없어 각 라이브러리 저장소를 확인해야 한다.

| Skill | `license` 값 | 트리 해시 | 안내된 작업을 실행할 때의 의존성 |
|---|---|---|---|
| `aeon` | BSD-3-Clause | `4cce1063a14400094c240a973ed70e2ef15889ae` | Python 3.11-3.14, aeon 1.6.0 |
| `experimental-design` | MIT | `c4bc6dfbccdcc8452d6ea8ab9d7ce4e47b11f8b3` | Python 3.12+, numpy, pandas, pydoe 1.5.0 |
| `hypothesis-generation` | MIT | `4ad4a8776adf382204473a26d3b9967541409e85` | Python 3.11+ 표준 라이브러리 |
| `pymc` | Apache-2.0 | `77cbb1dd10b5fc08d1f98ac2e05e13358cb2bdca` | Python 3.12+, PyMC 6.3.2, PyTensor, ArviZ |
| `scientific-critical-thinking` | MIT | `a658236e69d700577a095bccf8d87fe7391bd22d` | 없음 |
| `scikit-learn` | BSD-3-Clause | `864a5d3dc115c9b45b2b120da6f519f684276ddc` | Python 3.11+, scikit-learn 1.9.1 (동봉 스크립트는 pandas, matplotlib 추가) |
| `shap` | MIT | `6bff165ee8d997a948ca4e88ccdc10b58f9e4a20` | Python 3.12+, shap 0.52.0 |
| `statistical-analysis` | MIT | `d952f1decb93143a120f963d95fdd210a8a681d1` | Python 3.12+, scipy, statsmodels, pingouin (베이즈 분석은 pymc, arviz) |
| `statistical-power` | MIT | `a40da7de71f939c5f7f134c776894f8080b63792` | Python 3.12+, statsmodels, scipy, numpy, pandas, matplotlib |
| `statsmodels` | BSD-3-Clause | `af8508891ba878efa76f91b26677e416b46c5f29` | Python 3.10+, statsmodels 0.15.0 |
| `sympy` | [SymPy 라이선스](https://github.com/sympy/sympy/blob/master/LICENSE) | `6905f43603d98b572f2cd8d80b305b5e4b4ba0dc` | Python 3.9+, SymPy 1.14.0 |
| `uncertainty-and-units` | MIT | `283ed83bd1093ab0c0e3b8e70ba761626a5776f3` | Python 3.12+, pint, uncertainties, numpy, scipy |
| `pytorch-lightning` | Apache-2.0 | `96de643634a688a0a42c998f016dd2239cc25cff` | Python 3.10+, lightning 2.6.6, PyTorch |
| `transformers` | Apache-2.0 | `5d20c4c3519dfd14d390c87535362e861c06a56b` | Python 3.10+, PyTorch 2.5+, transformers 5.18.0 (모델은 Hub에서 내려받음, 비공개·제한 모델은 HF 토큰) |
| `torch-geometric` | MIT | `5272619aaef1f1f6b65cc8f4ef64c7c2eabe130a` | Python 3.10+, PyTorch 2.9+, torch-geometric 2.8.0.post1 |
| `stable-baselines3` | MIT | `bd7ded709b3585269840fd0aa6b25b6b1d53091c` | Python 3.10+, PyTorch 2.8+, stable-baselines3 2.9.0 |
| `pufferlib` | MIT | `e615784aed12baad6dc22f582f22e95f5961024a` | Python 3.10+, PufferLib (학습은 C/CUDA 도구 필요) |
| `scientific-brainstorming` | MIT | `79691529803f49d952985de98a30f67861b19007` | Python 3.11+ 표준 라이브러리 |
| `pymoo` | Apache-2.0 | `2a06177adf0649ee603cea9790d2a4d3aa62d0ec` | Python 3.10+, pymoo 0.6.2 |
| `scikit-survival` | MIT | `72bfb55036e631e04cc64accf76a15451d2a0c81` | Python 3.11+, scikit-survival 0.28.0 |
| `umap-learn` | BSD-3-Clause | `18d50838d712bfc6099ab3cb9170a9abfcfecf79` | Python 3.9+, umap-learn |
| `peer-review` | MIT | `c490df78961197e52fd2f1649853e62568b429ca` | Python 3.11+ 표준 라이브러리 |
| `paper-lookup` | MIT | `4bcb431dc0046ed25fbadc6cbca861d0a71af310` | Python 3.11+ 표준 라이브러리, curl, 네트워크 (대부분 키 없이 동작, CORE 전문은 키, Unpaywall은 이메일 필요) |

읽기만 할 때는 설치할 것이 없다. 셋업은 위 라이브러리를 설치하지 않는다. 동봉 스크립트 중 `paper-lookup`은 공개 학술 API에 접속한다. 나머지에서는 네트워크 호출과 외부 명령 실행 코드를 찾지 못했다. `pufferlib`의 성능 측정 스크립트는 선택하면 작업 프로세스를 띄운다(문자열 검색이며 전체 코드 감사는 아니다).

23개 모두 산출물에 K-Dense 논문 인용을 넣으라는 절(`Citing Scientific Agent Skills`)이 있다. 지침은 사용자가 요청할 때만 넣도록 제한한다.

## 제외한 관련 Skill

원본 177개의 이름과 설명을 훑고 고른 결과다. 본문 전체를 읽고 판단하지는 않았다.

| 제외 | 이유 |
|---|---|
| `literature-review` | 일부 단계가 OpenRouter, Parallel 같은 외부 유료 서비스를 요구 |
| `research-lookup`, `exa-search`, `parallel-web`, `bgpt-paper-search`, `paperclip`, `paperzilla` | 외부 계정·키·MCP가 필요하거나 권장됨. 논문 검색은 `paper-lookup`으로 충분 |
| `timesfm-forecasting` | 모델 가중치 내려받기가 필요 |
| `hypogenic` | 외부 LLM 호출이 필요한 특정 패키지용 |
| `what-if-oracle` | CC BY-NC-SA 4.0 (비상업 조건) |
| `exploratory-data-analysis`, `scholar-evaluation`, `consciousness-council`, `arbor` | 파일 형식 검사 중심이거나 고른 Skill·기존 작업 절차와 겹침 |
| `matlab`, `networkx`, 시각화 Skill | 요청한 분야의 중심이 아님 |
| 생명과학·화학·임상·양자 등 분야 Skill | 요청한 분야 밖 |

## 갱신

커밋을 바꿀 때는 `plugins/catalog.json`의 `scientific_agent_skills`, 이 폴더의 파일과 위 표를 함께 바꾸고 `python3 -m build`를 실행한다. Skill을 더하거나 뺄 때는 `common/skills-policy.tsv`의 `scientific-agent-skills` 행과 `.claude/skills/`의 링크도 함께 바꾼다.

## 호환성 주의

- 전역 셋업이 같은 23개를 사용자 스킬 폴더에도 설치한다. 이 저장소에서 Claude Code는 같은 이름이면 사용자 사본을 읽고, Codex는 두 사본이 모두 목록에 보일 수 있다.
- 사용자 스킬 폴더에 이름이 같고 내용이 다른 Skill이 이미 있으면 셋업은 아무것도 쓰지 않고 중단한다(pstack과 같은 동작).
- Windows에서 `core.symlinks=false`로 받으면 `.claude/skills/`의 링크가 일반 텍스트 파일이 되어 Claude Code가 읽지 못한다. 클라우드(Linux)는 해당하지 않는다.
