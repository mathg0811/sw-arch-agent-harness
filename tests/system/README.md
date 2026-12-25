# System / App Tests Guide (`tests/system/`)

[1단: 앱] 최종 조립·빌드된 앱이 시스템 요구사항과 비기능 기준(응답 시간, 시나리오 KPI)을 만족하는지 검증한다.

## 실행 환경별 2분류 (SIL vs HIL)
1. **`tests/system/sil/` (Software-in-the-Loop — `@pytest.mark.sil`)**
   - 가상/시뮬레이션 환경에서 빌드된 앱 진입점(`src/<pkg>/apps/<app>/main.py`)을 실행한다.
   - **PR/CI 파이프라인에 포함**되어 자동 실행된다.
   - 필수 요소: 결정론적 시나리오 명세(입력 데이터/시드), 기대 KPI + 허용 오차, 실행 시간 예산(latency budget).
2. **`tests/system/hil/` (Hardware-in-the-Loop — `@pytest.mark.hil`)**
   - 실제 장비·센서·액추에이터·하드웨어 벤치에 연결해 타이밍·신호·지연까지 검증한다.
   - 일반 PR CI에서는 제외되며, 전용 벤치 러너(`workflow_dispatch` / 릴리스 게이트)에서만 실행한다.
   - 필수 요소: 장비 연결 사전 조건 검사, 안전 타임아웃/비상 정지 정리(teardown), 실측 KPI 판정 기준.
