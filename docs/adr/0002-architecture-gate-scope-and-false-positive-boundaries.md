# ADR-0002: 아키텍처 게이트 범위, 오탐 방지 및 정적 검사 한계 기준

- **날짜:** `2026-12-25`
- **상태:** Accepted
- **영향 범위:** `contracts` | `tests/architecture` | `ci`

## 1. 배경 (Context)
H1.6 이후 외부 Red-Team 재감사에서 다음 두 가지가 동시에 드러났다.
1. **실제 게이트 사각지대:** `conftest.py` 훅으로 pytest 전체를 skip할 수 있는 자가호스팅 허점, 공개 API의 `*args`/`**kwargs`·반환형 변경·dataclass 필드 추가·심볼 재할당, `modules/_legacy/` 누락, 패키지 루트 `__init__.py` 은신처, 루트 로컬 폴더(`toolbox/`) 우회, `# ruff: noqa`, 함수 단위 마커 누락, `import os as _o` 별칭.
2. **정상 코드 오탐:** `sha_256.py`(숫자 접미사), `valve.open()`(메서드명 `open`), 서로 다른 모듈의 같은 이름·다른 본문 헬퍼(`validate_module_inputs`).

동시에, 모든 우회를 정적 AST로 과도하게 막으려 하면 `pyproject.toml` 배포명-import명 매핑 지옥이나 Python 타입 전체의 JSON 이중 관리 같은 심각한 유지보수 비용이 발생한다.

## 2. 결정 (Decision)
1. **pytest 독립 실행 + CI skip 0건 강제:** 아키텍처 게이트는 `python -m tests.architecture`로 pytest와 분리해 CI에서 먼저 실행하고, HIL 외 pytest 스위트는 `python -m tests.architecture.ci_pytest`로 `skipped > 0` 또는 `tests == 0`이면 즉시 실패시킨다. `conftest.py`에서는 `pytest_plugins`와 skip/xfail 주입 훅(`pytest_collection_modifyitems` 등)만 차단해 `pytest_addoption` 같은 정상 fixture/옵션 훅은 허용한다.
2. **계약 AST 검증의 적정선:** `contract-spec` JSON은 `exports`, `functions`(`params`, `defaults`, `returns`, `*args`/`**kwargs` 및 재할당 금지), `dataclasses`(공개 입출력 필드 목록)를 대조한다. Protocol 멤버 전체 시그니처는 JSON에 중복 복제하지 않고 `mypy --strict`에 위임한다.
3. **로컬 은신처 차단(매핑 테이블 배제):** 서드파티 패키지명↔import명 매핑 테이블을 두는 대신, **저장소 루트에 존재하는 로컬 폴더/모듈(`toolbox/` 등)을 `src/`가 import하는 행위만 차단**하고, 패키지 루트·4계층 `__init__.py`의 코드 은닉 및 `modules`/`shared`의 `importlib`/`__import__`/`os.system`/`os.popen`을 금지한다.
4. **오탐 3건 정교화:** 연번 분할 파일명은 `part_0` 계열 또는 같은 폴더 내 동일 접두사 연속 번호(`foo_0.py`+`foo_1.py`)일 때만 차단하고(`sha_256.py` 허용), 파일 I/O는 내장 `open()`·`io.open()`·`Path(...).open()`만 차단하며(`valve.open()` 허용), 모듈 간 동명 헬퍼는 정규화한 AST 본문까지 동일할 때만 중복으로 차단한다.
5. **정적 검사 vs Reviewer Mode A 경계 명시:** 허용 오차(`atol`/`rtol`) 완화, 속이 빈 assertion 테스트, 좁은 예외의 `hold-last`, 이름을 바꾼 코드 복제는 정적 게이트로 억지 차단하지 않고 **Reviewer Mode A**와 사람 PR 리뷰의 책임으로 명확히 남긴다.

## 3. 기각한 대안 (Alternatives Rejected)
- **모든 `conftest.py`에서 `pytest_*` 훅 전면 금지:** `--run-hil` 같은 정상 CLI 옵션 등록(`pytest_addoption`)까지 막혀 실무 확장이 불편해짐.
- **Protocol 멤버 시그니처·전체 타입 문자열의 JSON 복제:** 코드와 JSON을 이중 관리하게 되어 사소한 타입 alias 변경마다 계약 테스트가 깨짐.
- **`pyproject.toml` 기반 서드파티 import 전면 화이트리스트:** `opencv-python`→`cv2`, `pyyaml`→`yaml`, `pillow`→`PIL` 등 수동 매핑 유지 비용이 과도함.

## 4. 결과 및 재검토 조건 (Consequences)
- **얻는 것:** pytest 자가호스팅 우회·계약 변조·로컬 은신처를 낮은 비용으로 차단하면서, 정상 도메인 코드(`sha_256.py`, `valve.open()`, 서드파티 라이브러리)의 오탐을 제거.
- **재검토 조건:** 보안 규제가 매우 엄격한 프로덕션 레포에서 미승인 서드파티 패키지 유입까지 정적 차단해야 할 경우 별도 의존성 감사 도구(예: `pip-audit`, `deptry`)를 CI에 추가한다.
