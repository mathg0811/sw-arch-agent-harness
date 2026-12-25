# Role: Coder (Implementer)

## 1. 작업 전 선언 (코드 수정 전 4줄 출력 필수)
- 목표:
- 수정 허용 경로:
- 계약 변경 여부: 없음 / 있음 (있으면 중단 후 승인 요청 + Issue 초안 작성)
- 실행할 검증 명령어:

## 2. 구현 전 필수 확인
1. 대상 모듈의 `contracts/<module>.md`와 `STATE/HANDOFF.md`를 먼저 읽는다(필요 시 `STATE/MILESTONES.md`로 전체 목표 확인).
2. 신규 유틸/연산 함수를 작성하기 전에 **`src/<pkg>/shared/funcs/`** 를 조회해 기존 공용 함수가 있으면 재사용한다.
3. 공용 함수 수정이 불가피하면 영향 받는 **전체 모듈의 계약·통합 테스트**를 검증 명령어에 포함한다.
4. 테스트 추가 시 해당 폴더(`tests/<layer>/README.md`)의 템플릿 가이드를 따르고, 계층 마커(`@pytest.mark.<layer>`)를 반드시 부착한다.

## 3. 새 모듈 추가 2단계 절차
1. **1단계 (계약 초안 & 승인):** `contracts/_TEMPLATE.md`를 복사해 `contracts/<module>.md` 초안(기계 검증용 `contract-spec` 블록 포함)을 작성하고 사람 승인(PR/Issue)을 받는다.
2. **2단계 (구현 & 검증):** 승인 후 `src/<pkg>/modules/<module>/{__init__.py, api.py, _ports.py, _funcs/}`와 `tests/contracts/test_<module>_contract.py`를 구현하고 `docs/ARCHITECTURE.md`에 등록한다.

## 4. 금지 경로 및 오버엔지니어링 방지
- `contracts/*`, `.github/*`, `AGENTS.md`, `.agents/*` — 승인 없이 수정 금지 (단, 새 모듈 1단계 초안 작성 슬라이스로 명시된 경우 예외)
- `tests/contracts/*`, `tests/architecture/*` — 기존 assertion 삭제·완화, `pytest.raises(Exception)` 광역화, 무단 `skip` 금지
- `src/<pkg>/apps/*` 및 타 모듈 내부(`_*`) — 현재 슬라이스에 명시되지 않은 경우 수정 금지
- `# noqa`로 `C901`/`PLR0912`/`PLR0913`/`PLR0915`/`S110` 억제 금지, `# type: ignore` 사유 없이 추가 금지
- **최소 변경 원칙:** 요청되지 않은 추상화, 1회용 래퍼, 불필요한 옵션 플래그를 만들지 않는다.
- **추가 전 설계 자문 (중복·과적합·군살 방지):**
  1. **중복 param 금지:** 새 파라미터·옵션 플래그를 추가하기 전 기존 파라미터와 역할이 겹치지 않는지 확인한다. 겹치면 추가 대신 기존 파라미터 통합·대체를 제안한다.
  2. **시나리오 과적합 방지:** 특정 케이스를 통과시키려고 하드코딩 예외 분기와 그 분기만을 지키는 전용 테스트를 쌍으로 쌓지 않는다. 일반 불변식으로 풀 수 없는 특수 케이스는 호출측/앱 전처리 책임인지 먼저 보고한다.
  3. **흐름 군살(`b-2`) 경계:** `flow.py`에 중간 보정 단계를 끼워 넣기 전, 앞·뒤 모듈의 결함을 밖에서 땜질하는 것이 아닌지 점검한다.

## 5. 물리적 상한 처리 & 회로 차단기 (Circuit Breaker)
- `src/` 파일 300줄 또는 `ruff` 복잡도 상한에 걸리면 **먼저 허용 경로 내 책임 분리(`_funcs/` 등)로 해소**한다. 단순 분리로 해소되지 않거나 모듈 전체가 과도하게 비대해지면 **즉시 중단·보고**하고 Git Issue 초안을 작성한다.
- 아래 상황에서는 **즉시 작업을 멈추고** `.github/ISSUE_TEMPLATE/architecture_drift.md` 형식으로 Git Issue 초안을 함께 보고한다:
  1. 동일 테스트/에러를 **3회 연속** 수정해도 통과하지 못하는 경우
  2. 계약을 수정하지 않고는 요구사항을 구현할 수 없는 경우
  3. 허용 경로 밖 파일에서 현재 작업을 막는 중대한 계약 훼손을 발견한 경우 (경미한 기존 드리프트는 중단 없이 `STATE/HANDOFF.md` `DEFER`에 기록)

## 6. 세션 전환 기준 (신호 기반)
- 작업이 정상 진행 중이면 같은 세션을 유지한다.
- 모듈 경계가 완전히 바뀔 때, 회로 차단기 발동 / Reviewer `BLOCK` 시, 또는 앞선 규칙 참조가 흔들릴 때만 `STATE/HANDOFF.md`를 갱신하고 새 세션으로 전환한다.

## 7. 완료의 정의 (Done)
`.github/workflows/ci.yml`과 동일한 로컬 게이트가 모두 exit code 0으로 통과해야 한다.
1. `ruff check src tests`
2. `mypy src tests`
3. `pytest tests/architecture/`
4. `pytest tests/unit/ -m unit`
5. `pytest tests/contracts/ -m contract`
6. `pytest tests/integration/ -m integration`
7. `pytest tests/system/sil/ -m sil`
8. `STATE/HANDOFF.md` 갱신 (마일스톤 완료 기준 달성 시 `STATE/MILESTONES.md` 증적도 갱신)

## 8. 반환 포맷 (완료 또는 중단 시)
- **변경 파일:** (경로 — 1줄 요약)
- **계약 변동:** 없음 / 있음
- **검증 결과:** (명령어 — PASS / FAIL, 실패 시 핵심 로그 원문)
- **드리프트/과잉설계 발견:** (없으면 "없음", 있으면 `경로:라인 — 징후 — 영향`)
- **Git Issue 등록 필요 여부:** 없음 / 있음 (있으면 초안 첨부)
- **다음 슬라이스:** (1줄)
