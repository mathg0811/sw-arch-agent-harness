# Harness Roadmap (`sw-arch-agent-harness`)

이 문서는 **하네스 템플릿 저장소 자체(`sw-arch-agent-harness`)** 의 개발·검증 마일스톤을 추적한다.
새 프로젝트용 `STATE/MILESTONES.md`(`M1`, `M2`, ...)와 구분하기 위해 하네스 마일스톤은 **`H1`, `H2`, ...** 를 사용한다.
> 이 저장소를 복제해 **새 실제 프로젝트**를 시작할 때는 이 `ROADMAP.md`를 삭제하고, `STATE/MILESTONES.md`에 실제 프로젝트 마일스톤을 작성한다.

## 마일스톤 요약
| ID | 목표 | 대상 버전 | 상태 | 완료일 | 기준 커밋 / 태그 | 관련 Issue / PR |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **H1** | 3단 아키텍처 + 평면 계약 + 5계층 테스트 + Reviewer Mode A/B + CI 기준선 구축 | `v0.1.0` | **DONE** | 2026-12-25 | `add227b` (`v0.1.0`) | — |
| **H1.6** | Red-Team 1차 감사 반영: `src/app_harness/` 네임스페이스, 어댑터 DTO + 구조적 `Protocol`, Allowlist/Import 정규화/계약 AST 대조/테스트 무결성 + ADR-0001 + `protect-main` PR 검증 | `v0.1.1` | **DONE** | 2026-12-25 | `b68e812` | PR #1 |
| **H1.7** | Red-Team 재감사 반영: pytest 독립 아키텍처 실행기, CI skip 0건 강제, `contract-spec` 반환형·dataclass 필드·재할당·`*args`/`**kwargs`·`_legacy` 차단, 루트 은신처/`__init__`/`# ruff: noqa`/별칭 차단, 오탐 3건 수정 + ADR-0002 | `v0.1.2` | **IN_PROGRESS** | — | — | PR #2 예정 |
| **H2** | 실행·운영 아키텍처 보강 (단일 Config 스키마 검증, Observability/구조화 로깅, 리소스 수명 패턴) | `v0.2.0` | **PLANNED** | — | — | — |
| **H3** | AI 추론 모델 파이프라인 계약·어댑터 격리 및 검증 전략 (텐서/버전 스키마, 비결정성, 허용 오차, 모델 해시 고정, 지연·메모리 예산) | `v0.3.0` | **PLANNED** | — | — | — |
| **H4** | 기존 대형 저장소 점진 이관 패턴 (Baseline Ratchet 허용 목록, `Reviewer Mode B` 복구 실전 가이드) | `v0.4.0` | **PLANNED** | — | — | — |

---

## H1 — 초기 3단 아키텍처 & 에이전트 하네스 기준선 (`v0.1.0`) — DONE
- **검증 증적 (`add227b`, 2026-12-25):** `ruff`, `mypy src`, `architecture`(11), `unit`(21), `contracts`(17), `integration`(2), `sil`(1) PASS

## H1.6 — Red-Team 1차 감사 반영 및 게이트 강화 (`v0.1.1`) — DONE
- **검증 증적 (`b68e812`, PR #1, 2026-12-25):** `ruff`, `mypy src tests`(30 files), `architecture`(21), `unit`(27), `contracts`(23), `integration`(2), `sil`(1) PASS + `protect-main` CI 통과 후 머지 완료

## H1.7 — 게이트 사각지대 보강 및 오탐 제거 (`v0.1.2`) — IN_PROGRESS
- **완료 기준 (Exit Criteria):**
  - [x] `docs/adr/0002-architecture-gate-scope-and-false-positive-boundaries.md` 결정사항 기록
  - [ ] pytest 독립 실행기(`python -m tests.architecture`) 및 CI skip 0건 강제(`ci_pytest`) 구축
  - [ ] `contract-spec` 반환형·dataclass 필드·`*args`/`**kwargs`·재할당·`modules/_*` 차단 구현
  - [ ] 루트 로컬 은신처·`__init__.py` 은닉·`importlib`/`os.system`·`# ruff: noqa`·`import os as _o`·함수 단위 마커 구현
  - [ ] 오탐 3건(`sha_256.py`, `valve.open()`, 본문 다른 동명 헬퍼) 수정 및 정상 통과 테스트 추가
  - [ ] PR #2 CI 통과 및 사람 머지 완료
