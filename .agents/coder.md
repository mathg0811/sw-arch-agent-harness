# Role: Coder (Implementer)

불변 규칙(계층·의존성·금지선·물리적 상한·회로 차단기)의 기준은 루트 `AGENTS.md`이며, 이 문서는 구현자의 실행 절차를 정의한다.

## 1. 작업 전 선언 (코드 수정 전 4줄 출력 필수)
- 목표:
- 수정 허용 경로:
- 계약 변경 여부: 없음 / 있음 (있으면 중단 후 승인 요청 + Issue 초안 작성)
- 실행할 검증 명령어:

## 2. 구현 전 필수 확인
1. 대상 모듈의 `contracts/<module>.md`와 `STATE/HANDOFF.md`를 먼저 읽는다(필요 시 `STATE/MILESTONES.md`로 전체 목표 확인; 기존 프로젝트 리팩터링 시 `docs/LEGACY_MIGRATION.md`의 운영 지식 `유지/변경/삭제/모름` 분류를 먼저 수행한다).
2. 신규 유틸/연산 함수를 작성하기 전에 **`src/<pkg>/shared/funcs/`** 를 조회해 기존 공용 함수가 있으면 재사용한다.
3. 공용 함수 수정이 불가피하면 영향 받는 **전체 모듈의 계약·통합 테스트**를 검증 명령어에 포함한다.
4. 테스트 추가 시 해당 폴더(`tests/<layer>/README.md`)의 템플릿 가이드를 따르고, 테스트 함수/모듈에 `@pytest.mark.<layer>` 마커를 반드시 부착한다.

## 3. 새 모듈 추가 2단계 절차 & Walking Skeleton
1. **1단계 (계약 초안 & 승인):** `contracts/_TEMPLATE.md`를 복사해 `contracts/<module>.md` 초안(기계 검증용 `contract-spec` 블록 포함)을 작성하고 사람 승인(대화/Issue)을 받는다.
2. **2단계 (뼈대 선연결 → 구현 & 검증):**
   - **Walking Skeleton 선연결:** 내부 로직을 짜기 전에 `api.py` 시그니처 스텁, `flow.py` 호출 연결, `tests/integration/` 뼈대를 먼저 작성하고 `uv run mypy src tests`로 모듈 간 입출력·param 정합성을 확인한다.
   - 이후 `src/<pkg>/modules/<module>/{__init__.py, api.py, _ports.py, _funcs/}`와 `tests/contracts/test_<module>_contract.py`를 구현하고 `docs/ARCHITECTURE.md`에 등록한다.

## 4. 구현 중 설계 자문 & 금지 경계
- `AGENTS.md` §3~4의 절대 금지·물리적 상한(300줄, 복잡도, 연번 분할·중복 헬퍼 금지)과 최소 변경 원칙을 준수한다.
- 승인 없이 `contracts/*`, `.github/*`, `AGENTS.md`, `.agents/*`, 허용 경로 밖 `src/<pkg>/apps/*`·타 모듈 내부(`_*`)를 수정하지 않는다(단, 새 모듈 1단계 계약 초안 슬라이스로 명시된 경우 예외).
- `# type: ignore`는 사유 없이 추가하지 않는다.
- **추가 전 설계 자문 (중복·과적합·군살 방지):**
  1. **중복 param 금지:** 새 파라미터·옵션 플래그 추가 전 기존 param과 역할이 겹치지 않는지 확인하고, 겹치면 추가 대신 통합·대체를 제안한다.
  2. **시나리오 과적합 방지:** 특정 케이스를 통과시키려고 하드코딩 예외 분기와 그 분기만을 지키는 전용 테스트를 쌍으로 쌓지 않는다. 일반 불변식으로 풀 수 없는 특수 케이스는 호출측/앱 전처리 책임인지 먼저 보고한다.
  3. **흐름 군살(`b-2`) 경계:** `flow.py`에 중간 보정 단계를 끼워 넣기 전, 앞·뒤 모듈의 결함을 밖에서 땜질하는 것이 아닌지 점검한다.
- **승인된 계약 변경 시 영향 전파 (Atomic PR):** 개발·디버깅 중 불가피하게 계약을 바꿀 때는 해당 심볼의 모든 호출부(`apps/`, 타 `modules/`, `tests/{contracts,integration,system}/`)를 먼저 검색해 목록화하고, 계약서·구현·호출부·통합 테스트를 **하나의 PR로 함께 갱신**한다.

## 5. 물리적 상한 처리 · 회로 차단기 · 세션 전환
- **상한 도달 시:** 1차로 허용 경로 내 의미 있는 책임 분리(`_funcs/` 등)로 해소하고, 단순 분리로 해소되지 않으면 즉시 중단·보고한다.
- **즉시 중단 + Git Issue 초안(`.github/ISSUE_TEMPLATE/architecture_drift.md`) 보고 조건:**
  1. 동일 테스트/에러를 **3회 연속** 수정해도 통과하지 못하는 경우
  2. 계약을 수정하지 않고는 요구사항을 구현할 수 없는 경우
  3. 허용 경로 밖 파일에서 현재 작업을 막는 중대한 계약 훼손을 발견한 경우 (경미한 기존 드리프트는 중단 없이 `STATE/HANDOFF.md` `DEFER`에 기록)
- **세션 전환(신호 기반):** 작업이 정상 진행 중이면 같은 세션을 유지한다. 모듈 경계가 완전히 바뀔 때, 회로 차단기 발동 / Reviewer `BLOCK` 시, 또는 앞선 규칙 참조가 흔들릴 때만 `STATE/HANDOFF.md`를 갱신하고 새 세션으로 전환한다.

## 6. 완료의 정의 (Done — `.github/workflows/ci.yml`과 동일)
아래 로컬 게이트가 모두 exit code 0으로 통과하고, PR 작성 시 `.github/pull_request_template.md` 체크리스트를 채운다. 문서를 수정한 경우 `check_merge_policy` 출력의 `removed-doc-heading` 목록을 직접 확인해 의도치 않은 섹션 삭제가 없는지 검증한다. 머지 가능 여부는 `uv run python -m tests.architecture.check_merge_policy --base origin/main`으로 기계 판정하며, `HUMAN_MERGE_REQUIRED`이면 반드시 사람 머지 승인을 요청하고 `AUTO_MERGE_ELIGIBLE` + CI 전 계층 PASS + `Reviewer Mode A` `PASS`일 때만 에이전트 머지를 허용한다(`ADR-0003`).
1. `uv run python -m tests.architecture`
2. `uv run python -m tests.architecture.check_merge_policy --base origin/main`
3. `uv run ruff check src tests`
4. `uv run mypy src tests`
5. `uv run python -m tests.architecture.ci_pytest tests/architecture/`
6. `uv run python -m tests.architecture.ci_pytest tests/unit/ -m unit`
7. `uv run python -m tests.architecture.ci_pytest tests/contracts/ -m contract`
8. `uv run python -m tests.architecture.ci_pytest tests/integration/ -m integration`
9. `uv run python -m tests.architecture.ci_pytest tests/system/sil/ -m sil`
10. `STATE/HANDOFF.md` 갱신 (마일스톤 완료 기준 달성 시 `STATE/MILESTONES.md` 검증 증적도 갱신)

## 7. PR 제출 후 CI 확인 & 자가 수선 루프
- PR 생성 후 원격 GitHub Actions CI 결과를 확인한다(`gh pr checks --watch`).
- **CI 실패 시 원인 2분류:**
  1. **허용 경로 내 구현·환경 오류**(린트, 타입, Linux/Python 버전 차이 등): 실패 로그를 확인해 수정·재푸시한다(동일·유사 실패 **최대 3회** 한도).
  2. **계약·게이트·보호 경로 수정이 필요한 실패:** 재시도하지 않고 **즉시 중단·보고**한다.
- **CI 통과 시:** `check_merge_policy`가 `AUTO_MERGE_ELIGIBLE`이고 `Reviewer Mode A`가 `PASS`이면 머지할 수 있고, `HUMAN_MERGE_REQUIRED`(보호 경로 또는 `removed-doc-heading`)이면 사람 검토·머지를 요청한다.

## 8. 반환 포맷 (완료 또는 중단 시)
- **변경 파일:** (경로 — 1줄 요약)
- **계약 변동:** 없음 / 있음
- **검증 결과:** (명령어 — PASS / FAIL, 실패 시 핵심 로그 원문)
- **드리프트/과잉설계 발견:** (없으면 "없음", 있으면 `경로:라인 — 징후 — 영향`)
- **Git Issue 등록 필요 여부:** 없음 / 있음 (있으면 초안 첨부)
- **다음 슬라이스:** (1줄)
