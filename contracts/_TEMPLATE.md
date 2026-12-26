# Contract: <module_name>

> 새 모듈을 추가할 때 이 파일을 `contracts/<module_name>.md`로 복사해 채운다.
> 이 문서는 해당 모듈의 **최상위 진실 원천**이며, 아래 `contract-spec` 블록은 `tests/architecture/test_boundaries.py`가 `api.py`·`__init__.py`와 자동 대조한다.

- **경로:** `src/<pkg>/modules/<module_name>/` (공개 진입점: `api.py`)
- **버전:** `v1.0.0` (공용 규약: `contracts/_shared.md`)
- **계약 테스트:** `tests/contracts/test_<module_name>_contract.py`
- **소유자 / 승인자:** `@mathg0811`

## 0. 기계 검증 스펙 (`contract-spec`)
```json
{
  "module": "<module_name>",
  "version": "1.0.0",
  "exports": ["<InputType>", "<OutputType>", "<entry_fn>"],
  "dataclasses": {
    "<InputType>": ["values"],
    "<OutputType>": ["result"]
  },
  "functions": {
    "<entry_fn>": {
      "params": ["payload", "timeout_ms"],
      "param_types": {
        "payload": "<InputType>",
        "timeout_ms": "Milliseconds"
      },
      "defaults": {"timeout_ms": "1000"},
      "returns": "<OutputType>"
    }
  },
  "errors": ["InvalidInputError"]
}
```

## 1. 책임 / 비책임 (Scope Boundary)
- **In Scope:** (이 모듈이 반드시 책임지는 핵심 변환·연산·검증)
- **Out of Scope:** (이 모듈에 절대 넣지 말아야 할 것 — 외부 I/O, 재시도 정책, 전역 상태, UI/CLI 포맷 등)

## 2. 의존성 규칙
- **허용:** 표준 라이브러리(외부 I/O 모듈 제외), `shared/`, 주입받는 `_ports.py` Protocol
- **금지:** `apps/*`, `adapters/*` 직접 import, 타 모듈 내부(`_*`), 순환 의존성, `os.environ`/`os.getenv` 직접 접근, 외부 I/O 직접 호출

## 3. 공개 인터페이스 / Endpoint (`api.py`, `__init__.py`)
| 심볼 | 종류 | 시그니처 / 필드 | 입력 제약 (단위·범위·NaN) | 출력 보장 |
| :--- | :--- | :--- | :--- | :--- |
| `<InputType>` | Dataclass | `...` | ... | 불변(`frozen=True`) |
| `<OutputType>` | Dataclass | `...` | ... | 불변(`frozen=True`) |
| `<entry_fn>` | Function | `<entry_fn>(...) -> <OutputType>` | `timeout_ms > 0`, `NaN`/`Inf` 금지 등 | 유한 `float`, non-null 등 |

## 4. 에러 의미 (Error Semantics)
| 에러 타입 | 발생 조건 | 재시도 가능 |
| :--- | :--- | :--- |
| `InvalidInputError` | 입력 스키마·단위·범위·오버플로·`NaN`/`Inf` 위반 | 불가 |
| `DependencyTimeoutError` | 주입된 어댑터 호출이 `timeout_ms` 초과 (어댑터 없으면 해당 없음 명시) | 가능 |
| `DependencyFailureError` | 어댑터/외부 런타임 일시적 장애 (어댑터 없으면 해당 없음 명시) | 가능 |
| `ContractViolationError` | 어댑터 출력 또는 내부 불변식 위반 | 불가 |

## 5. 불변식 (Invariants)
- 호출 간 내부 가변 상태 유지 여부: (기본: 무상태 / 상태 필요 시 전이 규칙 명시)
- 예외·타임아웃 발생 시 부분 상태 잔류 금지 및 리소스 해제 원칙

## 6. 필수 테스트 벡터 (`tests/contracts/test_<module_name>_contract.py`)
1. **Golden 정상 입력:** 대표 입력과 기대 출력(수치 허용 오차 `atol`/`rtol` 명시)
2. **경계값·비정상 입력:** 빈 입력, 음수/0 타임아웃, 비정상 타입/오버플로, `NaN`/`Inf` -> `InvalidInputError`
3. **결함 주입 (Fault Injection):** 어댑터 타임아웃 -> `DependencyTimeoutError`, 비계약 어댑터 장애 -> `DependencyFailureError`, 손상된 출력 -> `ContractViolationError` *(어댑터 없는 순수 연산 모듈은 "해당 없음 — 사유" 명시 허용)*
4. **불변식 & 어댑터 적합성:** 무상태성 검증 + 실제 어댑터 구현체(`src/<pkg>/adapters/`) 교차 검증
