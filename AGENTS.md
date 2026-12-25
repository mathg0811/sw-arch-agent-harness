# AGENTS.md

세션 길이·모델 변경과 무관하게 모든 에이전트가 따르는 불변 규칙이다.

## 1. 3단 계층 원칙 (평면 1단계 계약)
- `src/apps/<app>/`: [앱] 요구사항 대응, 설정 주입, 모듈 흐름(`flow.py`)·진입점(`main.py`) 조립. 도메인 연산 금지.
- `src/modules/<mod>/`: [모듈] `contracts/<mod>.md`가 최상위 진실 원천인 독립 단위.
  - `api.py`: 외부 공개 진입점(계약서와 1:1). `__init__.py`는 계약된 심볼만 re-export.
  - `_funcs/`: 해당 모듈 전용 내부 함수 공간 (타 모듈 참조 금지).
  - `_ports.py`: 외부 어댑터에 요구하는 `Protocol` 정의 (필요 시).
- `src/adapters/<adp>/`: 외부 SDK, DB, 하드웨어, 모델 런타임, 파일/네트워크 I/O 격리.
- `src/shared/`: [공용] 순수 `errors.py`, `types.py`, `funcs/` (안정적 공용 순수 함수). 도메인 정책·외부 I/O 금지.
- 서브모듈 계약 금지. 교체 단위면 독립 모듈로 승격하고, 아니면 `_funcs/` 내부 파일로만 나눈다.

## 2. 의존성 및 중복 방지 규칙
- 허용 방향: `apps` -> `modules` / `adapters` -> `shared` (`modules <-> adapters` 직접 import 및 모듈 간 순환 참조 금지).
- 금지: 역방향 import, 타 모듈 내부(`_*`) 직접 참조, `os.environ` / `os.getenv` 직접 읽기.
- **공용 함수 선조회:** 신규 유틸/연산 함수를 작성하기 전에 `src/shared/funcs/`를 먼저 확인해 중복 생성을 막는다.
- 상속보다 합성(Composition). 서로 다른 도메인 요구를 옵션 플래그로 한 함수에 뭉치지 않는다.

## 3. 절대 금지 (위반 필요 시 즉시 중단 후 보고)
1. 승인 없는 `contracts/*` 및 공개 시그니처·endpoint·단위·좌표계·에러 코드 변경
2. 예외를 삼키고 기본값(`None`, `0`, `""`, `[]`, `{}`)으로 치환하는 임시 fallback 및 `hold-last` 우회
3. 기존 테스트의 assertion 삭제, 예외 타입 광역화, 허용 오차(`atol`/`rtol`) 임의 완화
4. 선언한 허용 경로 밖의 파일 수정·리팩터링 및 PR/CI·아키텍처 게이트 우회

## 4. 오버엔지니어링 브레이크 & 회로 차단기 (Circuit Breaker)
- **최소 변경 원칙:** 요청되지 않은 추상화, 1회용 래퍼, 불필요한 옵션 플래그를 추가하지 않는다.
- **물리적 상한:** `src/` 파일 300줄, 순환복잡도(`C901`) 10, 함수 분기(`PLR0912`) 12, 인자(`PLR0913`) 6 초과 금지.
- **회로 차단기:** 동일 실패를 **3회** 연속 수정해도 해결되지 않거나 물리적 상한에 걸리면 즉시 중단하고, 원인과 대안을 사용자에게 보고한 뒤 `.github/ISSUE_TEMPLATE/architecture_drift.md` 형식으로 Git Issue 등록을 제안한다.

## 5. 작업 전·후 계약 점검, CI 준수 & 드리프트 처리
- 코드 수정 전: 대상 `contracts/<module>.md`와 `STATE/HANDOFF.md`를 확인하고 4줄 선언을 출력한다.
- 모든 작업은 `.github/workflows/ci.yml`에 정의된 전 계층 게이트(`ruff`, `mypy`, `architecture`, `unit`, `contracts`, `integration`, `sil`)를 통과해야 완료로 인정한다.
- 작업 중 접근 파일에서 계약 위반·중복 함수·오버엔지니어링을 스캔한다. 수정 범위 내이면 즉시 정리하고, 범위 밖이면 고치지 말고 `STATE/HANDOFF.md` 부채 표에 기록(필요 시 Git Issue화)한다.
- 반복되는 드리프트는 문장 추가 대신 `tests/architecture/` 또는 `pyproject.toml` 린트 규칙으로 승격한다.
