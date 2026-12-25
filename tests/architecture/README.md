# Architecture Fitness Functions (`tests/architecture/`)

이 디렉터리는 코드의 동작(Behavior)이 아니라 **저장소 전체의 구조·위상(Topology)과 계약·테스트 무결성**을
Python `ast` 정적 파싱으로 자동 감시하는 **아키텍처 적합성 함수(Fitness Functions)** 를 둔다.

## 검사 항목 (`_checks.py` / `test_boundaries.py`)
1. **단일 패키지 & Allowlist 강제:** `src/` 아래에는 단일 프로젝트 패키지 폴더(`src/<pkg>/`, 예: `src/app_harness/`)만 허용하고, 그 하위는 `apps`, `modules`, `adapters`, `shared` 4계층만 허용
2. **Import 정규화 기반 계층·순환 참조 검사:** 상대 import 및 `from <pkg>.modules import b`까지 해석해 계층 위반·순환 참조(DFS)·`apps`/`타 모듈 -> modules/*/_*` 차단
3. **순수 계층 환경변수·외부 I/O 차단:** `modules`/`shared` 내 `os.environ`/`os.getenv`, 외부 I/O 라이브러리 및 `open()`/`.write_text()` 등 파일 I/O 차단
4. **예외 삼킴 및 `# noqa` 무력화 차단:** 다중 문장 broad `except` 무재발생, `contextlib.suppress`, `# noqa`로 복잡도/예외 규칙 억제 차단
5. **기계적 계약 대조:** `contracts/<m>.md`의 `contract-spec` JSON 블록과 `modules/<m>/api.py` 시그니처·기본값·`__all__` 및 계약 테스트 존재(1개 이상 `test_*`) 자동 대조
6. **테스트 무결성 게이트:** 계층별 `@pytest.mark.*` 마커 누락, `pytest.raises(Exception)` 광역화, 무단 `skip`/`xfail` 차단
7. **비대화·쪼개기·중복 브레이크:** 단일 파일 300줄 초과, `part_0.py`/`part_1.py` 같은 의미 없는 연번 분할 파일명 차단, `shared/funcs/` 및 모듈 `_funcs/` 간 중복 함수명 탐지, UTF-8 BOM 차단
8. **자가 회귀 테스트 (`test_gate_self_checks.py`):** 주요 우회 공격 패턴을 임시 저장소에서 실제로 탐지하는지 게이트 자체를 검증
