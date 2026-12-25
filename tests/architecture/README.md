# Architecture Fitness Functions (`tests/architecture/`)

이 디렉터리는 코드의 동작(Behavior)이 아니라 **저장소 전체의 구조·위상(Topology)** 을
Python `ast` 정적 파싱으로 자동 감시하는 **아키텍처 적합성 함수(Fitness Functions)** 를 둔다.

## 검사 항목
1. **계층 방향:** `modules`/`adapters` -> `apps` 금지, `modules <-> adapters` 직접 import 금지, `shared` 역방향 금지
2. **모듈 간 순환 참조(DAG):** `modules/A -> modules/B -> modules/A` 사이클 탐지
3. **모듈 내부 캡슐화:** 타 모듈의 `_*` (`_funcs/`, `_ports.py` 등) 직접·상대 import 금지
4. **환경변수 직접 읽기 금지:** `src/modules/**` 내 `os.environ`, `os.getenv`, `from os import ...` 차단
5. **조용한 예외 삼킴 차단:** broad `except`에서 `pass` 또는 `None`/`0`/`""`/`[]`/`{}` 반환 차단
6. **계약-모듈-테스트 1:1 매핑:** `contracts/<m>.md` <-> `src/modules/<m>/api.py` <-> `tests/contracts/test_<m>_contract.py`
7. **물리적 비대화 브레이크:** `src/**` 단일 `.py` 파일 **300줄 초과** 차단
8. **UTF-8 BOM 재유입 차단**

## Coder Agent 지침
- 실패 시 에러 메시지의 `Remediation:` 안내를 먼저 따른다.
- 이 테스트를 완화하거나 우회하지 않는다. 예외가 정말 필요하면 `.github/ISSUE_TEMPLATE/architecture_drift.md`로 Git Issue를 등록해 승인을 받는다.
