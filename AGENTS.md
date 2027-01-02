# cloud-setup 저장소 작업 규칙

`common/`, `claude/`, `codex/`, `platforms/`의 지침과 에이전트 정의는 배포용 원본이다. 이 저장소 작업에는 여기 적힌 규칙을 적용한다.

1. README.md의 설치본 표에서 변경할 도구와 플랫폼을 확인한다.
2. 원본을 수정하고 `python3 -m build`로 설치본을 만든다. `common/guide_artifact_kit/`을 고치면 먼저 커밋하고 `plugins/catalog.json`의 `guide_kit`을 그 커밋 해시로 바꾼 뒤 빌드한다. `setup.sh`, `codex/setup.sh`, `installers/windows/*.py`는 직접 고치지 않는다.
3. README.md의 빌드 검사와 설치 시험을 실행한다. plugins/catalog.json과 common/skills-policy.tsv를 함께 점검한다. 공통 규칙을 바꾸면 두 도구와 두 플랫폼을 모두 확인한다.
4. 사용자의 결정은 DECISIONS.md에 날짜와 함께 적는다. 인증 자료를 저장소에 넣지 않는다.

## 수학·통계·예측 기능 개발

수학·통계·계량경제·머신러닝·시계열 기능이나 분석을 설계·구현·검토할 때는 시작 전에 해당하는 `.agents/skills/<이름>/SKILL.md`를 읽는다. Skill 안의 참고 자료는 필요한 것만 읽는다.

| 하는 일 | Skill |
|---|---|
| 기호 계산, 수식 유도 | `sympy` |
| 단위, 측정 불확도, 오차 전파 | `uncertainty-and-units` |
| 검정 선택, 가정 확인, 효과 크기 | `statistical-analysis` |
| 표본 수, 검정력 | `statistical-power` |
| 회귀, 계량경제, ARIMA 예측 | `statsmodels` |
| 베이즈 모형 | `pymc` |
| 시계열 분류·이상 탐지·예측 알고리즘 | `aeon` |
| 머신러닝 파이프라인, 평가, 누수 방지 | `scikit-learn` |
| 예측 설명과 특성 기여도 | `shap` |
| 가설 수립, 대안 설명 | `hypothesis-generation` |
| 주장·근거 비판, 편향 확인 | `scientific-critical-thinking` |
| 실험 설계, 무작위화, 블록 | `experimental-design` |
| PyTorch Lightning 학습 구성 | `pytorch-lightning` |
| Hugging Face 모델 추론·미세조정 | `transformers` |
| 그래프 신경망 | `torch-geometric` |
| 강화학습(단일 에이전트) | `stable-baselines3` |
| 강화학습(대량 병렬 환경) | `pufferlib` |
| 연구·예측 아이디어 발산과 비교 | `scientific-brainstorming` |
| 최적화, 다목적 최적화 | `pymoo` |
| 생존분석, 사건까지의 시간 예측 | `scikit-survival` |
| 차원 축소와 시각적 임베딩 | `umap-learn` |
| 논문·연구계획 검토 | `peer-review` |
| 논문·인용·공개 전문 검색 | `paper-lookup` |

- 이 파일과 전역 지침(Stops 포함)이 Skill 안의 지시보다 우선한다.
- Skill의 설치 명령은 자동으로 실행하지 않는다. 프로젝트에 이미 있는 의존성을 먼저 쓰고, 패키지가 더 필요하면 그 작업에 필요한 것만 알린 뒤 설치한다.
- Skill이 권하는 외부 API, MCP, 원격 서비스(OpenRouter 도식 생성 등)는 사용자가 요청할 때만 쓴다.
- `paper-lookup`은 논문 검색을 요청받았을 때 쓴다. 검색어에 비공개 프로젝트 내용을 넣지 않고, 사용자가 직접 주지 않은 이메일은 어떤 조회에도 넣지 않으며(Unpaywall은 건너뜀), `.env`를 읽지 않고 키 없이 쓴다.
- Skill이 요구하는 K-Dense 논문 인용은 사용자가 요청할 때만 산출물에 넣는다.
- Skill 원본은 고치지 않는다. 출처·라이선스·버전은 [.agents/skills/README.md](.agents/skills/README.md)에 있다.
