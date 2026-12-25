# Harness Roadmap (`sw-arch-agent-harness`)

이 문서는 **하네스 템플릿 저장소 자체(`sw-arch-agent-harness`)** 의 개발·검증 마일스톤을 추적한다.
> 이 저장소를 복제해 **새 실제 프로젝트**를 시작할 때는 이 `ROADMAP.md`를 삭제하고, `STATE/MILESTONES.md`에 실제 프로젝트 마일스톤을 작성한다.

## 마일스톤 요약
| ID | 목표 | 대상 버전 | 상태 | 완료일 | 기준 커밋 / 태그 | 관련 Issue |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **M1** | 3단 아키텍처 + 평면 계약 + 5계층 테스트 + Reviewer Mode A/B + CI/CODEOWNERS 기준선 구축 | `v0.1.0` | **DONE** | 2026-12-25 | `add227b` (`v0.1.0`) | — |
| **M1.5** | 템플릿 문서 전수 검토·피드백 반영 및 마일스톤 추적 체계(`ROADMAP.md`, `STATE/MILESTONES.md`) 정비 | `v0.1.1` | **IN_PROGRESS** | — | — | — |
| **M2** | 실행·운영 아키텍처 보강 (단일 Config 주입 경계, Observability/구조화 로깅, 타임아웃·취소·리소스 소유권) | `v0.2.0` | **PLANNED** | — | — | — |
| **M3** | AI 추론 모델 파이프라인 계약·어댑터 격리 및 검증 전략 (비결정성, 허용 오차, 모델 버전 고정, 지연·메모리 예산) | `v0.3.0` | **PLANNED** | — | — | — |
| **M4** | 기존 대형 저장소 점진 이관 패턴 (Baseline Ratchet 허용 목록, `Reviewer Mode B` 복구 실전 가이드) | `v0.4.0` | **PLANNED** | — | — | — |

---

## M1 — 초기 3단 아키텍처 & 에이전트 하네스 기준선 (`v0.1.0`) — DONE
- **완료 기준 (Exit Criteria):**
  - [x] `AGENTS.md`, `.agents/{coder, reviewer, orchestrator}.md` 역할 분리 및 회로 차단기(3회) 반영
  - [x] 가시성 높은 `src/` 구조 (`apps/<app>/{main, flow}.py`, `modules/<m>/{api.py, _ports.py, _funcs/}`, `adapters/`, `shared/funcs/`)
  - [x] `contracts/_TEMPLATE.md`, `contracts/_shared.md`, `contracts/sample_module.md` 표준화
  - [x] 5계층 테스트(`architecture`, `unit`, `contracts`, `integration`, `system/{sil, hil}`) + 각 계층 `README.md` 가이드
  - [x] `ruff` 복잡도/분기 브레이크 + 300줄 LOC 브레이크 + 순환 참조 DFS 탐지 + `.github/workflows/ci.yml` + `CODEOWNERS` + Issue 템플릿
- **검증 증적 (`add227b`, 2026-12-25):**
  - `ruff check src tests`: PASS
  - `mypy src` (`strict = true`): PASS (18 source files)
  - `pytest`: `architecture` 11 passed, `unit` 21 passed, `contracts` 17 passed, `integration` 2 passed, `sil` 1 passed, `hil` 1 skipped

## M1.5 — 문서 전수 검토 및 마일스톤 체계 정비 (`v0.1.1`) — IN_PROGRESS
- **완료 기준 (Exit Criteria):**
  - [x] `ROADMAP.md` (하네스 자체)와 `STATE/MILESTONES.md` (새 프로젝트용 템플릿) 분리 생성
  - [ ] 사용자가 각 핵심 문서(`AGENTS.md`, `.agents/*`, `contracts/*`, `docs/ARCHITECTURE.md`, `tests/*/README.md`)를 순차 검토하고 피드백 반영 완료

## M2 — 실행·운영 아키텍처 (`v0.2.0`) — PLANNED
- **완료 기준 (Exit Criteria):**
  - [ ] `apps/` 단일 Config 로딩·스키마 검증(Fail-Fast) 표준 패턴 및 참조 구현
  - [ ] Observability(구조화 로깅·Correlation ID·에러 컨텍스트) 계층 책임 규약 및 `tests/architecture/` 규칙
  - [ ] 타임아웃·취소 전파·리소스 해제 소유권 규약 및 결함 주입 테스트

## M3 — AI 추론 모델 파이프라인 계약 및 테스트 (`v0.3.0`) — PLANNED
- **완료 기준 (Exit Criteria):**
  - [ ] 모델 런타임 어댑터 격리 및 모델 버전·가중치 해시·입출력 텐서/수치 규약 계약 템플릿
  - [ ] 비결정성·수치 허용 오차(`atol`/`rtol`)·지연/메모리 예산·골든 데이터셋 회귀 검증 템플릿

## M4 — 기존 대형 저장소 점진 이관 패턴 (`v0.4.0`) — PLANNED
- **완료 기준 (Exit Criteria):**
  - [ ] 기존 위반을 동결하고 신규 위반만 0건으로 막는 Baseline Ratchet 패턴 구현
  - [ ] `Reviewer Mode B` 전수 감사 → 정리 제안서 → Issue 승인 → 단계적 리팩터링 워크플로우 검증
