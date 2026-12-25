# Integration Tests Guide (`tests/integration/`)

두 개 이상의 실제 모듈 간 **데이터 플로우**, 또는 **모듈 + 실제 어댑터 조립(`src/<pkg>/apps/<app>/flow.py`)** 경계를 검증한다.

## Coder Agent 필수 작성 요소
1. 모든 테스트에 `@pytest.mark.integration` 마커를 부착한다.
2. **검증 대상 경계(모듈 A -> 모듈 B 또는 모듈 -> 어댑터)를 Mock으로 대체하지 않는다.**
3. 필수 포함 케이스:
   - 실제 파이프라인 흐름에서 앞단 출력 스키마가 뒷단 입력 계약과 손실 없이 연결되는지 확인
   - 앞단/어댑터에서 발생한 표준 에러(`InvalidInputError`, `DependencyTimeoutError` 등)가 삼켜지지 않고 흐름 상위로 정확히 전파되는지 확인
   - 다중 호출 시 상태 오염이나 데이터 공유 변형(aliasing)이 없는지 확인
