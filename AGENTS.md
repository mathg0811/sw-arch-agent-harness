# AGENTS.md

세션 길이·모델 변경과 무관하게 모든 에이전트가 따르는 불변 규칙이다.

## 0. 작업별 필독 문서 인덱스
- 구현·디버깅: `.agents/coder.md` + 대상 `contracts/<mod>.md` + `STATE/HANDOFF.md`
- 리뷰·전수 감사·복구: `.agents/reviewer.md` (Mode A / Mode B)
- 병렬 멀티에이전트: `.agents/orchestrator.md` (단일 순차 작업 시 미사용)
- 구조·테스트 기준: `docs/ARCHITECTURE.md`, `tests/<layer>/README.md`, `STATE/MILESTONES.md`
- 기존 프로젝트 리팩터링·운영 지식 보존: `docs/LEGACY_MIGRATION.md`, `STATE/_REFACTORING_MILESTONES_TEMPLATE.md`

## 1. 3단 계층 원칙 (단일 패키지 `src/<pkg>/` + 평면 1단계 계약)
`src/` 아래에는 단일 프로젝트 패키지 폴더(`src/<pkg>/`, 현재 `src/app_harness/`)만 두며 그 하위는 아래 4계층만 허용한다.
- `apps/<app>/`: [앱] 요구사항 대응, **유일한 환경변수·설정 로딩 경계**, 어댑터 조립(`main.py`)·모듈 흐름(`flow.py`). 도메인 연산 금지.
- `modules/<mod>/`: [모듈] `contracts/<mod>.md`가 최상위 진실 원천인 독립 단위.
  - `api.py`: 외부 공개 진입점(계약서의 `contract-spec` 블록과 1:1 기계 검증). `__init__.py`는 계약된 심볼만 `__all__`로 re-export.
  - `_funcs/`: 해당 모듈 전용 내부 함수 공간 (앱 및 타 모듈 참조 금지).
  - `_ports.py`: 외부 어댑터에 요구하는 구조적 `Protocol` 정의 (필요 시).
- `adapters/<adp>/`: 외부 SDK, DB, 하드웨어, 모델 런타임, 파일/네트워크 I/O 격리. 자체 이름 있는 출력 DTO를 제공한다.
- `shared/`: [공용] 순수 `errors.py`, `types.py`, `funcs/`. 도메인 정책·외부 I/O 금지.
- 서브모듈 계약은 금지한다.

## 2. 의존성 및 중복 방지 규칙
- 허용 방향: `apps` -> `modules` / `adapters` -> `shared` (`modules <-> adapters` 직접 import, 모듈 간 순환 참조, `apps -> modules/*/_*` 금지).
- 환경변수(`os.environ`, `os.getenv`): `apps/` 진입점에서만 읽어 불변 `Config`로 주입한다. `modules/`·`shared/` 내 직접 읽기 금지.
- 외부 I/O(`sqlite3`, `urllib`, `requests`, `socket`, `subprocess`, 파일 쓰기 등): `adapters/`에만 허용하며 `modules/`·`shared/` 내 직접 호출 금지.
- **공용 함수 선조회:** 신규 유틸/연산 작성 전 `shared/funcs/`를 먼저 확인해 중복 생성을 막는다.

## 3. 절대 금지 (위반 필요 시 즉시 중단 후 보고)
1. 승인 없는 `contracts/*` 및 공개 시그니처·endpoint·단위·좌표계·에러 코드 변경
2. **계약에 명시되지 않은** 임시 fallback(예외 삼킴 후 `None`/`0`/`""`/`[]`/`{}` 치환), `contextlib.suppress`, 무단 `hold-last` 우회
3. 기존 테스트의 assertion 삭제, `pytest.raises(Exception)` 광역화, 허용 오차(`atol`/`rtol`) 완화, 무단 `skip`/`skipif`/`importorskip`, `# noqa` / `# ruff: noqa`로 복잡도·예외 규칙 억제
4. 선언한 허용 경로 밖의 파일 수정, PR/CI·아키텍처 게이트 우회, 및 **보호 경로(`contracts/**`, `tests/contracts/**`, `tests/architecture/**`, `**/conftest.py`, `docs/adr/**`, `AGENTS.md`, `.agents/**`, `.github/**`, `pyproject.toml`)가 포함된 PR의 에이전트 직접 머지** (판정은 `python -m tests.architecture.check_merge_policy`로 기계 확인)

## 4. 오버엔지니어링 브레이크 & 회로 차단기
- **최소 변경 원칙:** 요청되지 않은 추상화, 1회용 래퍼, 불필요한 옵션 플래그를 추가하지 않는다.
- **물리적 상한:** `src/` 단일 파일 300줄, 순환복잡도(`C901`) 10, 분기(`PLR0912`) 12, 인자(`PLR0913`) 6, 문장(`PLR0915`) 50 초과 금지. `part_0.py` 같은 의미 없는 연번 분할 파일명 및 중복 헬퍼 함수 생성 금지.
  - 상한 도달 시 **1차로 허용 경로 내 의미 있는 책임 분리(`_funcs/` 등)로 해소**하고, 단순 분리로 해소되지 않으면 **즉시 중단·보고** 후 `.github/ISSUE_TEMPLATE/architecture_drift.md`로 Git Issue를 제안한다.
- **회로 차단기:** 동일 실패를 **3회** 연속 수정해도 해결되지 않으면 즉시 중단·보고 후 Git Issue를 제안한다.

## 5. 작업 전 4줄 선언, 새 모듈 절차 & 드리프트 처리
- 코드 수정 전 아래 4줄을 출력한다:
  - `목표:` / `수정 허용 경로:` / `계약 변경 여부:` / `실행할 검증 명령어:`
- **새 모듈 추가 2단계:** (1) `contracts/_TEMPLATE.md` 기반 계약 초안 작성 및 사람 승인 → (2) `src/<pkg>/modules/<m>/` 및 `tests/contracts/test_<m>_contract.py` 구현.
- 범위 밖 기존 파일에서 드리프트 발견 시 수정하지 말고 `STATE/HANDOFF.md` `DEFER`에 기록(중대한 계약 훼손이면 즉시 중단·보고).
- 모든 작업은 `.github/workflows/ci.yml`의 전 계층 게이트(`python -m tests.architecture`, `ruff`, `mypy src tests`, `architecture`, `unit`, `contracts`, `integration`, `sil`)를 통과해 PR로 제출한다. **2단 머지 정책(`ADR-0003`):** 보호 경로(계약·게이트·헌장·CI) 변경 PR은 반드시 사람이 검토 후 머지하며, 보호 경로 변경이 0건인 일반 구현 PR은 CI 전 계층 PASS + `Reviewer Mode A` `PASS` 시 에이전트 머지를 허용한다.
