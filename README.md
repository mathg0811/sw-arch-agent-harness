# sw-arch-agent-harness

계약 최우선(Contract-First) 3단 소프트웨어 아키텍처(`App > Module > Function`)와 AI 에이전트 작업 통제 하네스 표준 템플릿입니다.

## 핵심 철학
- **단일 패키지 네임스페이스 + 3단 계층 구조 (`src/<pkg>/`, 기본값 `src/app_harness/`):**
  - `apps/<app>/` — 요구사항 대응, 환경변수·설정 주입, 어댑터 조립(`main.py`)·모듈 흐름(`flow.py`)
  - `modules/<mod>/` — `contracts/<mod>.md`가 최상위 진실 원천인 독립 단위 (`api.py`, `_ports.py`, `_funcs/`)
  - `adapters/<adp>/` — 외부 SDK·DB·하드웨어·모델 런타임·I/O 격리 (자체 이름 있는 출력 DTO 제공)
  - `shared/` — 안정적인 공용 `errors.py`, `types.py`, `funcs/`
- **기계적 게이트 우선:** `ruff`(순환복잡도·분기·인자·문장 제한), `mypy src tests --strict`, `tests/architecture/`(Allowlist, Import 정규화, 순환 참조, 외부 I/O 차단, `contract-spec` AST 대조, 테스트 무결성, 300줄·연번 분할·중복 헬퍼 브레이크, 자가 회귀 테스트), GitHub Actions CI, `main` 브랜치 보호 Ruleset으로 통제합니다.
- **에이전트 역할 분리:**
  - `AGENTS.md` — 전 에이전트 공통 불변 헌장 및 문서 인덱스
  - `.agents/coder.md` — 4줄 선언, 새 모듈 2단계 절차, 공용 함수 선조회, 최소 변경, 회로 차단기(3회)
  - `.agents/reviewer.md` — **Mode A (수정 전·후 리뷰)** + **Mode B (전수 감사·폭주 복구·리팩터링 진단)**
  - `.agents/orchestrator.md` — 선택적 멀티에이전트 병렬 작업 및 `git worktree` 격리 규칙

## 빠른 검증 실행

```powershell
uv sync --locked --group dev
uv run python -m tests.architecture
uv run ruff check src tests
uv run mypy src tests
uv run pytest tests/architecture/
uv run python -m tests.architecture.ci_pytest tests/unit/ -m unit
uv run python -m tests.architecture.ci_pytest tests/contracts/ -m contract
uv run python -m tests.architecture.ci_pytest tests/integration/ -m integration
uv run python -m tests.architecture.ci_pytest tests/system/sil/ -m sil
```

## 테스트 5계층
| 계층 | 경로 | 설명 |
| :--- | :--- | :--- |
| 구조 적합성 | `tests/architecture/` | Allowlist, 계층 방향, 순환 참조, 외부 I/O, 계약 AST 대조, 테스트 무결성, 300줄·분할·중복 브레이크 |
| 함수 단위 | `tests/unit/` | `shared/funcs/` 및 `modules/*/_funcs/` 순수 함수 검증 |
| 모듈 계약 | `tests/contracts/` | 단일 모듈 Golden·경계값·결함 주입·어댑터 적합성 검증 |
| 모듈 통합 | `tests/integration/` | 다중 모듈 데이터 플로우 및 실제 어댑터 연동 검증 |
| 앱 / 시스템 | `tests/system/sil/` · `hil/` | 가상 시뮬레이션(SIL, CI 포함) 및 실장비 벤치(HIL, 별도 분리) |

## 상태·마일스톤 관리
- `ROADMAP.md` — **이 하네스 저장소 자체**의 `H1~H4` 개발 로드맵 (새 프로젝트 복제 시 삭제)
- `STATE/MILESTONES.md` — **새 프로젝트용** `M1~M3` 중·장기 마일스톤 및 검증 증적표 템플릿
- `STATE/_REFACTORING_MILESTONES_TEMPLATE.md` + `docs/LEGACY_MIGRATION.md` — **기존 프로젝트 리팩터링용** 마일스톤 템플릿 및 운영 지식 보존 가이드
- `STATE/HANDOFF.md` — 단기 세션 핸드오프, Scope Lock, `DEFER` 부채 백로그

## 새 프로젝트로 이식할 때 체크리스트
1. `ROADMAP.md` 삭제 후 `STATE/MILESTONES.md`에 새 프로젝트 마일스톤 작성
2. `src/app_harness/` 폴더명을 새 패키지명(예: `src/my_app/`)으로 변경하고 `pyproject.toml`의 `project.name` 갱신 (`tests/architecture/`는 단일 패키지를 자동 탐지함)
3. `contracts/_TEMPLATE.md`를 복사해 첫 실모듈 계약서 작성 (`sample_*` 참조 파일은 필요 시 제거)
4. `docs/ARCHITECTURE.md` 모듈 매트릭스 및 `STATE/HANDOFF.md` 초기화
5. GitHub에서 `main` 브랜치 보호 Ruleset(직접 푸시 차단, PR·CI 필수)을 활성화하고, 보호 경로(계약·게이트·헌장·CI) PR은 사람이 직접 머지하는 **2단 머지 정책(`ADR-0003`)** 을 적용
6. 위 검증 명령 전체 PASS 확인 후 PR 생성·머지 (권장: 초기 이식 직후 `docs/AGENT_DRY_RUN.md`로 Cold-Start 에이전트 행동 검증 1회 수행)
