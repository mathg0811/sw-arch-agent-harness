# Contract: sample_module

- **경로:** `src/app_harness/modules/sample_module/` (공개 진입점: `api.py`)
- **버전:** `v1.0.0` (공용 규약: `contracts/_shared.md`)
- **계약 테스트:** `tests/contracts/test_sample_module_contract.py`
- **소유자 / 승인자:** `@mathg0811`

## 0. 기계 검증 스펙 (`contract-spec`)
```json
{
  "module": "sample_module",
  "version": "1.0.0",
  "exports": [
    "AdapterProtocol",
    "AdapterResultProtocol",
    "SampleInput",
    "SampleOutput",
    "run_sample"
  ],
  "dataclasses": {
    "SampleInput": ["values"],
    "SampleOutput": ["score", "items"]
  },
  "functions": {
    "run_sample": {
      "params": ["payload", "adapter", "timeout_ms"],
      "param_types": {
        "payload": "SampleInput",
        "adapter": "AdapterProtocol",
        "timeout_ms": "Milliseconds"
      },
      "defaults": {"timeout_ms": "1000"},
      "returns": "SampleOutput"
    }
  },
  "errors": [
    "InvalidInputError",
    "DependencyTimeoutError",
    "DependencyFailureError",
    "ContractViolationError"
  ]
}
```

## 1. 책임 / 비책임 (Scope Boundary)
- **In Scope:** 정규화된 입력 벡터를 검증하고 주입된 어댑터 결과를 도메인 스키마로 변환하며, 어댑터 비계약 예외를 표준 에러 계층으로 정규화한다.
- **Out of Scope:** 파일/네트워크 I/O, 재시도 백오프 정책, 전역 상태 저장, CLI 출력 포맷팅.

## 2. 의존성 규칙
- **허용:** 표준 라이브러리(외부 I/O 모듈 제외), `shared/`, 주입받는 `AdapterProtocol`
- **금지:** `apps/*`, `adapters/*` 직접 import, 타 모듈 내부(`_*`), `os.environ`/`os.getenv` 직접 읽기, 외부 I/O 직접 호출

## 3. 공개 인터페이스 / Endpoint (`api.py`, `__init__.py`)
| 심볼 | 종류 | 시그니처 / 필드 | 입력 제약 (단위·범위·NaN) | 출력 보장 |
| :--- | :--- | :--- | :--- | :--- |
| `SampleInput` | Dataclass | `values: NormalizedVector` | 비어 있지 않은 유한 실수 시퀀스 (`NaN`/`Inf`/비정상 타입/오버플로 금지) | 불변(`frozen=True`) |
| `SampleOutput` | Dataclass | `score: FiniteFloat`, `items: list[FiniteFloat]` | — | `score` 유한 `float`, `items` non-null 유한 리스트 |
| `AdapterResultProtocol` | Protocol | `score: FiniteFloat`, `items: list[FiniteFloat]` | 이름 있는 어댑터 출력 객체 | 유한 `score`, `list[float]` `items` |
| `AdapterProtocol` | Protocol | `infer(values: Sequence[FiniteFloat], timeout_ms: Milliseconds) -> AdapterResultProtocol` | 어댑터는 `timeout_ms` 초과 시 `DependencyTimeoutError` 발생 | `AdapterResultProtocol` |
| `run_sample` | Function | `run_sample(payload: SampleInput, adapter: AdapterProtocol, timeout_ms: Milliseconds = 1000) -> SampleOutput` | `timeout_ms > 0` (`int`, `bool` 제외), `payload` 유효 | `SampleOutput` |

## 4. 에러 의미 (Error Semantics)
| 에러 타입 | 발생 조건 | 재시도 가능 |
| :--- | :--- | :--- |
| `InvalidInputError` | 입력 스키마·타입·범위·오버플로·`NaN`/`Inf` 위반 | 불가 |
| `DependencyTimeoutError` | 어댑터 호출이 `timeout_ms` 초과(또는 `TimeoutError` 발생) | 가능 |
| `DependencyFailureError` | 어댑터가 `ContractError` 외의 외부 런타임/통신 장애 예외 발생 | 가능 |
| `ContractViolationError` | 어댑터 출력이 스키마/불변식 위반 | 불가 |

## 5. 불변식 (Invariants)
- 내부 가변 상태 없음(호출 간 독립).
- 예외·타임아웃 발생 시 부분 상태 잔류 금지.

## 6. 필수 테스트 벡터
1. **Golden 정상 입력:** 정상 벡터 입력 시 유한 `score` 및 `items` 반환 (`atol=1e-9`)
2. **경계값·비정상 입력:** `timeout_ms <= 0`, `bool` 타임아웃, 빈 `values`, 비시퀀스 입력(`values=5`), `OverflowError` 대수(`10**400`), `NaN`, `Inf`, `-Inf` -> `InvalidInputError`
3. **결함 주입:** 어댑터 타임아웃(`DependencyTimeoutError` / `TimeoutError`) -> `DependencyTimeoutError`, 어댑터 외부 장애(`ConnectionError`) -> `DependencyFailureError`, 잘못된/유한하지 않은 어댑터 출력 -> `ContractViolationError`
4. **불변식 & 어댑터 적합성:** 연속 호출 독립성 + 실제 `InMemorySampleAdapter` 계약 준수(정상 및 타임아웃 동작 포함) 검증
