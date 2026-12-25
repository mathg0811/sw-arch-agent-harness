# Shared Contract Conventions

모든 `contracts/<module>.md`는 아래 공용 규약을 따른다. 개별 모듈 계약서에 중복 복사하지 않는다.

## 1. 기본 수치 및 단위 규약
- **시간:** `float` 초(`s`) 또는 `int` 밀리초(`ms`) — 필드명 접미사(`_s`, `_ms`) 필수
- **각도:** 라디안(`_rad`) 기본, 도(`_deg`) 사용 시 접미사 필수
- **길이/좌표:** 미터(`_m`) 또는 정규화/픽셀(`_px`) 명시 필수
- **NaN / Inf:** 명시적으로 허용하지 않은 모든 부동소수 입력에서 `InvalidInputError` 발생

## 2. 표준 에러 계층 (`src/shared/errors.py`)
| 에러 타입 | 의미 | 재시도 가능 |
| :--- | :--- | :--- |
| `InvalidInputError` | 입력 스키마·단위·범위·NaN 위반 | 불가 |
| `DependencyTimeoutError` | 어댑터/외부 I/O 타임아웃 초과 | 가능 |
| `DependencyFailureError` | 어댑터/외부 I/O 일시적 장애 | 가능 |
| `ContractViolationError` | 내부 불변식 또는 어댑터 출력 계약 깨짐 | 불가 |

## 3. 공통 비기능 규칙
- 모든 모듈은 `os.environ`을 직접 읽지 않고 `Config` 객체로 주입받는다.
- 예외 또는 타임아웃 발생 시 할당된 리소스·핸들을 해제하고 상위로 에러를 전파한다.
