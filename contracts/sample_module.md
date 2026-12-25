# Contract: sample_module

- **경로:** `src/modules/sample_module/` (공개 진입점: `api.py`)
- **버전:** `v1.0.0` (공용 규약: `contracts/_shared.md`)
- **계약 테스트:** `tests/contracts/test_sample_module_contract.py`

## 1. 책임 / 비책임 (Scope Boundary)
- **In Scope:** 정규화된 입력 벡터를 검증하고 주입된 어댑터 결과를 도메인 스키마로 변환한다.
- **Out of Scope:** 파일/네트워크 I/O, 재시도 백오프 정책, 전역 상태 저장, CLI 출력 포맷팅.

## 2. 의존성 규칙
- **허용:** 표준 라이브러리, `src/shared/` (`errors.py`, `types.py`, `funcs/`), 주입받는 `AdapterProtocol`
- **금지:** `src/apps/*`, `src/adapters/*` 직접 import, 타 모듈 내부(`_*`), `os.environ`/`os.getenv` 직접 읽기

## 3. 공개 인터페이스 / Endpoint (`api.py`)
| 심볼 / Endpoint | 시그니처 | 입력 제약 (단위·범위·NaN) | 출력 보장 |
| :--- | :--- | :--- | :--- |
| `run_sample` | `run_sample(payload: SampleInput, adapter: AdapterProtocol, timeout_ms: int = 1000) -> SampleOutput` | `timeout_ms > 0` (`int`), `values` 비어 있지 않으며 `NaN`/`Inf` 금지 | `score` 유한 `float`, `items` non-null 유한 `list[float]` |

## 4. 에러 의미 (Error Semantics)
| 에러 타입 | 발생 조건 | 재시도 가능 |
| :--- | :--- | :--- |
| `InvalidInputError` | 입력 스키마·범위·`NaN`/`Inf` 위반 | 불가 |
| `DependencyTimeoutError` | 어댑터 호출이 `timeout_ms` 초과 | 가능 |
| `ContractViolationError` | 어댑터 출력이 스키마/불변식 위반 | 불가 |

## 5. 불변식 (Invariants)
- 내부 가변 상태 없음(호출 간 독립).
- 예외·타임아웃 발생 시 부분 상태 잔류 금지.

## 6. 필수 테스트 벡터
1. **Golden 정상 입력:** 정상 벡터 입력 시 유한 `score` 및 `items` 반환 (`atol=1e-9`)
2. **경계값·비정상 입력:** `timeout_ms <= 0`, `bool` 타임아웃, 빈 `values`, `NaN`, `Inf`, `-Inf` -> `InvalidInputError`
3. **결함 주입:** 어댑터 타임아웃 -> `DependencyTimeoutError`, 잘못된/유한하지 않은 어댑터 출력 -> `ContractViolationError`
4. **불변식 & 어댑터 적합성:** 연속 호출 독립성 + 실제 `InMemorySampleAdapter` 계약 준수 검증
