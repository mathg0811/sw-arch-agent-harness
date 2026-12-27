# Architecture Fitness Functions (`tests/architecture/`)

이 디렉터리는 코드의 동작(Behavior)이 아니라 **저장소 전체의 구조·위상(Topology)과 계약·테스트 무결성**을
Python `ast` 정적 파싱으로 자동 감시하는 **아키텍처 적합성 함수(Fitness Functions)** 를 둔다.

## 실행 방식 (pytest 자가호스팅 우회 방지)
- **독립 실행기:** `uv run python -m tests.architecture` — pytest 및 `conftest.py` 없이 모든 검사기를 직접 실행하고 위반 시 exit 1 반환 (CI에서 pytest보다 먼저 실행).
- **CI skip 차단 래퍼:** `uv run python -m tests.architecture.ci_pytest <args>` — HIL 외 테스트에서 실패, 0건 실행, 또는 **skip 1건 이상** 발생 시 exit 1 반환.
- **머지 정책 기계 판정기:** `uv run python -m tests.architecture.check_merge_policy --base origin/main` — 변경 파일 중 보호 경로(`contracts/**`, `tests/contracts/**`, `tests/architecture/**`, `**/conftest.py`, `docs/adr/**`, `AGENTS.md`, `.agents/**`, `.github/**`, `pyproject.toml`) 포함 여부와 `.md` 헤딩 삭제(`removed-doc-heading`)를 판정해 `AUTO_MERGE_ELIGIBLE` 또는 `HUMAN_MERGE_REQUIRED`를 출력.
- `test_boundaries.py`는 독립 실행기와 동일한 검사 레지스트리(`_registry.py`)를 공유하므로 검사 누락이 발생하지 않는다.

## Coder Agent 지침
- 실패 시 에러 메시지의 `Remediation:` 안내를 먼저 따른다.
- 이 테스트를 완화하거나 우회하지 않는다. 예외가 정말 필요하면 `.github/ISSUE_TEMPLATE/architecture_drift.md`로 Git Issue를 등록해 승인을 받는다.

## 검사 항목 (`_registry.py`, `_checks.py`, `_contract_checks.py`)
1. **단일 패키지 & Allowlist 강제:** `src/<pkg>/` 단일 패키지 + `apps`/`modules`/`adapters`/`shared` 4계층만 허용, `modules/` 하위는 `_`로 시작하지 않는 패키지 폴더만 허용(`modules/_legacy/` 차단), 패키지 루트·4계층 `__init__.py`는 docstring·`__future__` 외 코드 금지
2. **Import 정규화 기반 계층·순환 참조·로컬 은신처 검사:** 상대 import 및 `from <pkg>.modules import b`까지 해석해 계층 위반·순환 참조(DFS)·`apps`/타 모듈 -> `modules/*/_*` 차단 + 저장소 루트 로컬 폴더/모듈(`toolbox/` 등) import 차단
3. **순수 계층 환경변수·외부 I/O·`print()`·동적 실행 차단:** `modules`/`shared` 내 `os.environ`/`os.getenv`(`import os as _o` 별칭 포함), `print()`, `importlib`/`__import__`/`os.system`/`os.popen`, 외부 I/O 라이브러리 및 내장 `open()`·`io.open()`·`Path(...).open()` 차단 (`valve.open()` 같은 정상 도메인 메서드는 허용)
4. **예외 삼킴 및 `# noqa` 무력화 차단:** 다중 문장 broad `except` 무재발생, `contextlib.suppress`, `# noqa` 및 파일 단위 `# ruff: noqa` 차단
5. **기계적 계약 대조:** `contracts/<m>.md`의 `contract-spec` JSON 블록과 `modules/<m>/api.py`의 함수 파라미터·**파라미터 타입(`param_types`)**·기본값·반환형·`*args`/`**kwargs` 금지·공개 심볼 재할당 금지·dataclass 필드 목록(`shared/types.py` 공용 dataclass 포함)·`__init__.py` `__all__` 및 계약 테스트 존재(1개 이상 `test_*`) 자동 대조
6. **테스트 무결성 게이트:** 테스트 **함수 단위** 계층 마커(`@pytest.mark.*` / `pytestmark`), `pytest.raises(Exception)` 광역화, HIL 외 `skip`/`skipif`/`importorskip`/`xfail` 차단, `conftest.py`의 `pytest_plugins` 차단 및 훅 Allowlist(`pytest_addoption`, `pytest_configure`만 허용) 강제
7. **비대화·연번 분할·중복·그림자 설정 브레이크:** 단일 파일 300줄 초과, `part_0` 계열 또는 동일 폴더 연속 번호 분할 파일 차단(`sha_256.py` 허용), `shared/funcs/` 동명 복제 및 모듈 `_funcs/` 간 동일 이름·동일 정규화 AST 본문 중복 차단, 그림자 도구 설정 파일(`ruff.toml`/`mypy.ini`/`pytest.ini`/`tox.ini`/`setup.cfg`) 차단, UTF-8 BOM 차단
8. **자가 회귀 테스트 (`test_gate_self_checks.py`):** 우회 공격 차단 + 정상 코드 오탐 방지 케이스를 임시 저장소에서 검증

## 정적 게이트의 한계 (Reviewer Mode A 담당 영역)
아래 항목은 오탐과 유지보수 비용 때문에 정적 AST로 억지 차단하지 않으며, **Reviewer Mode A 및 사람 PR 리뷰**로 통제한다 (`docs/adr/0002-architecture-gate-scope-and-false-positive-boundaries.md` 참조):
- 허용 오차(`atol`/`rtol`)의 미세한 완화
- 속이 빈 형식적 assertion 테스트
- 좁은 예외 타입(`except ValueError:`) 내부의 `hold-last` 우회
- 함수 이름을 바꾸고 구현을 살짝 변형한 코드 복제
