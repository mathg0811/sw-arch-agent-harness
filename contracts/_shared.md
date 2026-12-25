# Shared Contract Conventions

모든 `contracts/<module>.md`는 아래 공용 규약을 따른다. 개별 모듈 계약서에 중복 복사하지 않는다.

## 1. 기본 수치 · 단위 · 의미 규약 (모듈 간 암묵적 불일치 방지)
- **시간:** `float` 초(`_s`) 또는 `int` 밀리초(`_ms`) 접미사 필수. 시계 기준이 중요할 때는 **벽시계(`_utc_ms`)와 단조 시계(`_mono_ms`)를 구분**한다.
- **각도:** 라디안(`_rad`) 기본, 도(`_deg`) 사용 시 접미사 필수.
- **길이 / 좌표계:** 미터(`_m`) 또는 정규화/픽셀(`_px`) 명시 필수. 다중 좌표계가 존재하는 도메인은 **기준 프레임(`frame_id`, 예: camera vs world)** 을 계약에 명시한다.
- **이미지 / 텐서 레이아웃:** 채널 순서(`RGB` vs `BGR`), 축 순서(`HWC` vs `CHW`), 인덱스 기준(`0-based` vs `1-based`) 및 `dtype`을 계약에 명시한다.
- **NaN / Inf:** 명시적으로 허용하지 않은 모든 부동소수 입력에서 `InvalidInputError` 발생.
- **모듈 간 공유 경계 DTO:** 두 모듈 이상이 주고받는 핵심 경계 데이터 구조는 양쪽이 따로 정의하지 않고 `src/<pkg>/shared/types.py`에 단일 정의해 param·타입 불일치를 방지한다.

## 2. 표준 에러 계층 (`src/<pkg>/shared/errors.py`)
| 에러 타입 | 의미 | 재시도 가능 |
| :--- | :--- | :--- |
| `InvalidInputError` | 입력 스키마·단위·범위·오버플로·`NaN`/`Inf` 위반 | 불가 |
| `DependencyTimeoutError` | 어댑터/외부 I/O 타임아웃 초과 | 가능 |
| `DependencyFailureError` | 어댑터/외부 I/O 일시적 장애 | 가능 |
| `ContractViolationError` | 내부 불변식 또는 어댑터 출력 계약 깨짐 | 불가 |

## 3. 영속 데이터 · 설정 파일 스키마 진화 규약
- 디스크에 저장되거나 외부로 교환되는 설정(YAML/JSON)·결과·캐시·체크포인트 파일은 최상위에 **`schema_version`** 필드를 둔다.
- 포맷이 변경되면 구버전 파일에 대해 **명시적 마이그레이션 경로** 또는 **명확한 버전 불일치 `InvalidInputError`** 를 보장한다(조용히 기본값으로 덮어쓰기 금지).

## 4. 공통 비기능 규칙
- 모든 모듈은 `os.environ` / `os.getenv`를 직접 읽지 않고 `apps/`에서 조립한 불변 `Config` 객체로 주입받는다.
- 예외 또는 타임아웃 발생 시 할당된 리소스·핸들을 해제하고 상위로 표준 에러를 전파한다.
