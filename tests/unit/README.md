# Unit Tests Guide (`tests/unit/`)

[3단: 코드 함수] 순수 함수(`src/<pkg>/shared/funcs/`, `src/<pkg>/modules/<m>/_funcs/`)를 빠르고 독립적으로 검증한다.

## Coder Agent 필수 작성 요소
1. 모든 테스트에 `@pytest.mark.unit` 마커를 부착한다.
2. **외부 I/O·네트워크·파일시스템·실제 어댑터 의존 금지** (단일 테스트 밀리초 단위, 전체 `unit` 스위트 수 초 이내 유지 — `pytest --durations=5`에서 느린 테스트가 보이면 I/O 혼입이나 과도한 픽스처를 의심한다).
3. 필수 포함 케이스:
   - 정상 대표 입력 (Happy path)
   - 경계값 (`0`, 음수, 빈 입력, 최대/최소 경계)
   - 비정상 타입·수치 (`bool`, `NaN`, `Inf`, `None`) -> 명시적 예외 발생 검증
4. 공용 함수(`src/<pkg>/shared/funcs/`) 수정 시, 이 단위 테스트와 영향 받는 전체 모듈 계약 테스트를 반드시 함께 실행한다.
