# Module Contract Tests Guide (`tests/contracts/`)

[2단: 모듈] `contracts/<module>.md`와 1:1 대응하며, 모듈의 공개 진입점(`src/modules/<m>/api.py`)이
약속된 계약을 절대적으로 지키는지 검증한다.

## Coder Agent 필수 4대 구성 요소 (모든 `test_<module>_contract.py`에 포함)
1. **Golden 정상 입력 (Golden Vector):** 대표 입력에 대한 출력 스키마·단위·고정 허용 오차(`atol`/`rtol`) 검증
2. **경계값·비정상 입력 (Boundary & Negative):** 빈 입력, 범위 초과, `NaN`/`Inf`, 잘못된 타입 -> `InvalidInputError`
3. **결함 주입 (Fault Injection):** 타임아웃 어댑터 -> `DependencyTimeoutError`, 손상된 출력 -> `ContractViolationError`
4. **불변식 & 어댑터 적합성 (Invariants & Adapter Compliance):**
   - 호출 간 상태 독립성(무상태 불변식) 확인
   - Fake/Mock뿐 아니라 **실제 어댑터 구현체(`src/adapters/`)** 를 주입했을 때도 계약을 만족하는지 교차 검증

## 금지 사항
- 모든 테스트에 `@pytest.mark.contract` 마커를 반드시 부착한다.
- 기존 assertion 삭제, `atol`/`rtol` 완화, 예외 타입 광역화는 절대 금지한다.
