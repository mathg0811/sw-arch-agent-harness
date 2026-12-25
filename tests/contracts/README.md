# Module Contract Tests Guide (`tests/contracts/`)

[2단: 모듈] `contracts/<module>.md`와 1:1 대응하며, 모듈의 공개 진입점(`src/<pkg>/modules/<m>/api.py`)이
약속된 계약을 절대적으로 지키는지 검증한다.

## Coder Agent 필수 4대 구성 요소 (모든 `test_<module>_contract.py`에 포함)
1. **Golden 정상 입력 (Golden Vector):** 대표 입력에 대한 출력 스키마·단위·고정 허용 오차(`atol`/`rtol`) 검증
2. **경계값·비정상 입력 (Boundary & Negative):** 빈 입력, 범위 초과, `NaN`/`Inf`, 잘못된 타입 -> `InvalidInputError`
3. **결함 주입 (Fault Injection):** 타임아웃 어댑터 -> `DependencyTimeoutError`, 비계약 장애 -> `DependencyFailureError`, 손상된 출력 -> `ContractViolationError` *(어댑터 없는 순수 연산 모듈은 계약서에 "해당 없음 — 사유" 명시 허용)*
4. **불변식 & 어댑터 적합성 (Invariants & Adapter Compliance):**
   - 호출 간 상태 독립성(무상태 불변식) 확인
   - Fake/Mock뿐 아니라 **실제 어댑터 구현체(`src/<pkg>/adapters/`)** 를 주입했을 때도 계약을 만족하는지 교차 검증

## 금지 사항 및 품질 기준
- 모든 테스트에 `@pytest.mark.contract` 마커를 반드시 부착한다.
- 기존 assertion 삭제, `atol`/`rtol` 완화, 예외 타입 광역화, 무단 `skip`은 절대 금지한다.
- **동어반복 테스트 금지:** 구현 로직을 그대로 복사해 기대값을 계산하지 말고, 계약서에 정의된 독립적인 입력-출력 기댓값과 불변식으로 검증한다.
- **실행 시간 예산:** 계약 테스트는 어댑터를 Fake/인메모리로 격리해 빠르게 유지한다(`pytest --durations=5`로 지연 회귀 감시).
