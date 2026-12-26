# Refactoring Milestones Template (Existing / Runaway Codebase)

> 기존 프로젝트를 이 아키텍처로 리팩터링할 때 이 파일을 `STATE/MILESTONES.md`로 복사해 사용한다.
> 상세 원칙과 운영 지식 보존 표 양식은 `docs/LEGACY_MIGRATION.md`를 따른다.
> **Top-Down 잠금:** 이전 Phase가 사람에게 승인되기 전에 다음 Phase의 미시 코드 수정(300줄 정리, 함수 분리 등)을 시작하지 않는다.

## 마일스톤 요약
| Phase | 목표 | 상태 | 완료일 | 기준 커밋 / PR | 관련 Issue |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **R0** | 리팩터링 경로 확정 (경로 A: 제자리 개선 vs 경로 B: 새 구조 Clean-Room 이전) | `PLANNED` | — | — | — |
| **R1** | 거시 흐름·모듈 경계 지도(`docs/ARCHITECTURE.md`) + 운영 지식 목록(`유지/변경/삭제/모름`) 작성 및 `모름` 항목 사람 답변 완료 | `PLANNED` | — | — | — |
| **R2** | 핵심 모듈 1개씩 특성 테스트(Characterization Test) + `contracts/<m>.md` 계약 확정 (운영 지식 `유지` 항목 계약 편입) | `PLANNED` | — | — | — |
| **R3** | 계약 확정된 모듈 내부 이전/정리 (`_funcs/`, `shared/funcs/`, 어댑터 격리, 통합·SIL 검증) | `PLANNED` | — | — | — |

---

## R0 — 경로 확정 & 조사 범위 잠금
- **완료 기준 (Exit Criteria):**
  - [ ] 앱 전체 실행 흐름 설명 가능 여부 평가 → 경로 A(제자리) 또는 경로 B(조사/구현 세션 분리 이전) 선택
  - [ ] (경로 A 선택 시) 기존 레거시 위반 동결(Baseline Ratchet) 준비 확인

## R1 — 거시 경계 지도 & 운영 지식 보존 (미시 코드 수정 금지)
- **Coder 수행 / Reviewer Mode B 감사 / 사람 승인:**
  - [ ] 앱 진입점, 전체 시퀀스 흐름, 독립 모듈 후보(3~7개), 어댑터(외부 I/O·SDK·모델) 분리 지점 도출 → `docs/ARCHITECTURE.md` 초안
  - [ ] 대상 모듈의 예외처리·재시도·임계값·안전 동작·로그·알림을 근거와 함께 목록화(`유지 / 변경 / 삭제 / 모름`)
  - [ ] **`모름` 항목 전체에 대해 사람 답변 확보** (미응답 항목 임의 삭제 금지)
  - [ ] 이관 우선순위(변경 빈도·장애 영향도 순) 확정

## R2 — 핵심 모듈 1개씩 특성 테스트 & 계약 고정 (모듈별 반복)
- **대상 모듈:** `<module_name>`
- **완료 기준 (Exit Criteria):**
  - [ ] 현재 운영 입출력 스냅샷 기반 특성 테스트(Characterization Test) 확보
  - [ ] R1에서 `유지`로 확정된 운영 지식(예외·임계값·안전 동작·로그/알림 경계)을 반영한 `contracts/<module_name>.md` 작성 및 사람 승인

## R3 — 계약 확정 모듈 구현·이전 & 검증 (모듈별 반복)
- **완료 기준 (Exit Criteria):**
  - [ ] (경로 B 시) 새 구현 세션에서 옛 코드 대신 계약·운영 지식 목록·입출력 샘플만 보고 구현
  - [ ] Walking Skeleton 선연결(`mypy src tests`) → 구현 → 전 계층 게이트(`architecture`, `ruff`, `mypy`, `unit`, `contracts`, `integration`, `sil`) 통과
  - [ ] `Reviewer Mode A` `PASS` 및 사람 실동작·방향 최종 확인
