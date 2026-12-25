# Project Milestones & Verification Log

> **템플릿 사용법:** 새 프로젝트를 시작할 때 아래 표와 상세 섹션에 실제 프로젝트 마일스톤을 작성한다.
> - **세부 TODO는 GitHub Issues로 관리**하고, 이 문서에는 마일스톤 단위 목표·완료 기준(Exit Criteria)·검증 증적만 기록한다(Doc Rot 방지).
> - 단기 세션 작업 상태와 허용 경로는 `STATE/HANDOFF.md`에서 관리한다.
> - **갱신 시점:** 마일스톤 항목이 완료되거나 범위가 공식 변경될 때만 갱신한다.

## 마일스톤 요약
| ID | 목표 | 대상 버전 | 상태 | 완료일 | 기준 커밋 / 태그 | 관련 Issue / PR |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **M1** | (예: 핵심 도메인 모듈 1 계약·구현 및 SIL 기준선 통과) | `v0.1.0` | `PLANNED` | — | — | `#1` |
| **M2** | (예: 모듈 2 연동 및 통합 데이터 플로우 검증) | `v0.2.0` | `PLANNED` | — | — | `#2` |
| **M3** | (예: 실장비 어댑터 연결 및 HIL 벤치 검증) | `v1.0.0` | `PLANNED` | — | — | `#3` |

---

## M1 — <마일스톤 제목> (`v0.1.0`)
- **목표:** (이 마일스톤이 달성할 시스템/모듈 단위 가치 1~2줄)
- **관련 계약서:** `contracts/<module>.md`
- **완료 기준 (Exit Criteria):**
  - [ ] 대상 모듈 계약서 작성 및 승인 (PR / Issue)
  - [ ] 구현 완료 및 `ruff` / `mypy src tests --strict` / `architecture` 게이트 통과
  - [ ] `unit` / `contracts` / `integration` / `sil` 테스트 통과
  - [ ] Reviewer (`Mode A`) `PASS` 판정
  - [ ] *(초기 이식·주요 마일스톤 시)* `docs/AGENT_DRY_RUN.md` 기준 Cold-Start 에이전트 행동 검증 (사용자 또는 오케스트레이터 실행)
- **검증 증적 (완료 시 기록):**
  - **커밋 / 태그:** `(미완료)`
  - **통과 게이트 요약:** `ruff` / `mypy` / `architecture` / `unit` / `contracts` / `integration` / `sil` / (`hil`)
  - **비고 / 잔여 리스크:** (없으면 "없음", 있으면 관련 GitHub Issue 번호)
