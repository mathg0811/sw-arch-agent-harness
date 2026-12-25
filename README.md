# sw-arch-agent-harness

계약 최우선(Contract-First) 3단 소프트웨어 아키텍처(`App > Module > Function`)와 AI 에이전트 작업 통제 하네스 표준 템플릿입니다.

## 핵심 철학
- **3단 계층 구조:**
  - `src/apps/<app>/` — 요구사항 대응, 설정 주입, 모듈 흐름(`flow.py`)·진입점(`main.py`) 조립
  - `src/modules/<mod>/` — `contracts/<mod>.md`가 최상위 진실 원천인 독립 단위 (`api.py`, `_ports.py`, `_funcs/`)
  - `src/adapters/<adp>/` — 외부 SDK·DB·하드웨어·모델 런타임·I/O 격리
  - `src/shared/` — 안정적인 공용 `errors.py`, `types.py`, `funcs/`
- **기계적 게이트 우선:** 문서 지침에만 의존하지 않고 `ruff`(순환복잡도·분기·인자 제한), `mypy --strict`, `tests/architecture/`(AST 의존성·순환 참조·300줄 브레이크·계약 1:1 매핑), GitHub Actions CI, `CODEOWNERS`로 구조를 강제합니다.
- **에이전트 역할 분리:**
  - `AGENTS.md` — 전 에이전트 공통 불변 헌장
  - `.agents/coder.md` — 작업 전 4줄 선언, 공용 함수 선조회, 최소 변경, 회로 차단기(3회 실패 시 중단 + Issue 초안)
  - `.agents/reviewer.md` — **Mode A (수정 전·후 리뷰)** + **Mode B (전수 감사·폭주 복구·리팩터링 진단)**
  - `.agents/orchestrator.md` — 선택적 멀티에이전트 병렬 작업 및 `git worktree` 격리 규칙

## 빠른 검증 실행

```powershell
uv sync --group dev
uv run ruff check src tests
uv run mypy src
uv run pytest tests/architecture/
uv run pytest tests/unit/ -m unit
uv run pytest tests/contracts/ -m contract
uv run pytest tests/integration/ -m integration
uv run pytest tests/system/sil/ -m sil
```

## 테스트 5계층
| 계층 | 경로 | 설명 |
| :--- | :--- | :--- |
| 구조 적합성 | `tests/architecture/` | 계층 방향, 순환 참조, 계약 매핑, 300줄 상한, BOM 정적 검사 |
| 함수 단위 | `tests/unit/` | `shared/funcs/` 및 `modules/*/_funcs/` 순수 함수 검증 |
| 모듈 계약 | `tests/contracts/` | 단일 모듈 Golden·경계값·결함 주입·어댑터 적합성 검증 |
| 모듈 통합 | `tests/integration/` | 다중 모듈 데이터 플로우 및 실제 어댑터 연동 검증 |
| 앱 / 시스템 | `tests/system/sil/` · `hil/` | 가상 시뮬레이션(SIL, CI 포함) 및 실장비 벤치(HIL, 별도 분리) |
