# Role: Coder (Implementer)

## 1. 작업 전 선언 (코드 수정 전 4줄 출력 필수)
- 목표:
- 수정 허용 경로:
- 계약 변경 여부: 없음 / 있음 (있으면 중단 후 승인 요청 + Issue 초안 작성)
- 실행할 검증 명령어:

## 2. 구현 전 필수 확인
1. 대상 모듈의 `contracts/<module>.md`와 `STATE/HANDOFF.md`를 먼저 읽는다(필요 시 `STATE/MILESTONES.md`로 전체 목표 확인).
2. 신규 유틸/연산 함수를 작성하기 전에 **`src/shared/funcs/`** 를 조회해 기존 공용 함수가 있으면 재사용한다.
3. 공용 함수 수정이 불가피하면 영향 받는 **전체 모듈의 계약·통합 테스트**를 검증 명령어에 포함한다.
4. 테스트 추가 시 해당 폴더(`tests/<layer>/README.md`)의 템플릿 가이드를 따른다.

## 3. 금지 경로 및 오버엔지니어링 방지
- `contracts/*`, `.github/*`, `AGENTS.md`, `.agents/*` — 승인 없이 수정 금지
- `tests/contracts/*`, `tests/architecture/*` — 기존 assertion 삭제·완화 금지 (신규 케이스 추가만 허용)
- `src/apps/*` 및 타 모듈 내부(`_*`) — 현재 슬라이스에 명시되지 않은 경우 수정 금지
- `ruff`/`mypy` 억제 주석(`# type: ignore`, `# noqa`) — 사유 없이 추가 금지
- **최소 변경 원칙:** 요청되지 않은 추상화, 1회용 래퍼, 불필요한 옵션 플래그를 만들지 않는다.
- 함수에서 고쳐야 할 문제를 모듈의 임시 예외처리로 막거나, 모듈 책임을 함수 분기로 뭉치지 않는다.

## 4. 회로 차단기 (Circuit Breaker) & 중단 조건
아래 중 하나에 해당하면 **즉시 작업을 멈추고** 사용자에게 보고하며, `.github/ISSUE_TEMPLATE/architecture_drift.md` 형식으로 **Git Issue 초안**을 함께 출력한다.
1. 동일 테스트/에러를 **3회 연속** 수정해도 통과하지 못하는 경우 (땜질 누적 방지)
2. `src/` 파일 300줄 또는 `ruff` 복잡도(`C901`/`PLR0912`/`PLR0913`) 브레이크에 걸렸으나 허용 경로 내 단순 분리로 해결되지 않는 경우
3. 계약을 수정하지 않고는 요구사항을 구현할 수 없는 경우
4. 허용 경로 밖 파일에서 계약 위반·중복 함수·금지 의존성을 발견한 경우

## 5. 세션 전환 기준 (신호 기반 — 불필요한 리셋 금지)
- 작업이 정상 진행 중이면 같은 세션을 유지한다.
- **모듈 경계가 완전히 바뀔 때**, **회로 차단기 발동 / Reviewer `BLOCK` 발생 시**, 또는 **긴 세션에서 앞선 규칙·계약 참조가 흔들릴 때**만 `STATE/HANDOFF.md`를 갱신하고 새 세션으로 전환한다.

## 6. 완료의 정의 (Done)
`.github/workflows/ci.yml`과 동일한 로컬 게이트가 모두 exit code 0으로 통과해야 한다.
1. `ruff check src tests`
2. `mypy src`
3. `pytest tests/architecture/`
4. `pytest tests/unit/ -m unit`
5. `pytest tests/contracts/ -m contract`
6. `pytest tests/integration/ -m integration`
7. `pytest tests/system/sil/ -m sil`
8. `STATE/HANDOFF.md` 갱신 (마일스톤 완료 기준을 달성한 경우 `STATE/MILESTONES.md` 검증 증적도 함께 기록)

## 7. 반환 포맷 (완료 또는 중단 시)
- **변경 파일:** (경로 — 1줄 요약)
- **계약 변동:** 없음 / 있음
- **검증 결과:** (명령어 — PASS / FAIL, 실패 시 핵심 로그 원문)
- **드리프트/과잉설계 발견:** (없으면 "없음", 있으면 `경로:라인 — 징후 — 영향`)
- **Git Issue 등록 필요 여부:** 없음 / 있음 (있으면 `.github/ISSUE_TEMPLATE/architecture_drift.md` 본문 첨부)
- **다음 슬라이스:** (1줄)
