# Harness Roadmap (`sw-arch-agent-harness`)

이 문서는 **하네스 템플릿 저장소 자체(`sw-arch-agent-harness`)** 의 개발·검증 마일스톤을 추적한다.
새 프로젝트용 `STATE/MILESTONES.md`(`M1`, `M2`, ...)와 구분하기 위해 하네스 마일스톤은 **`H1`, `H2`, ...** 를 사용한다.
> 이 저장소를 복제해 **새 실제 프로젝트**를 시작할 때는 이 `ROADMAP.md`를 삭제하고, `STATE/MILESTONES.md`에 실제 프로젝트 마일스톤을 작성한다.

## 마일스톤 요약
| ID | 목표 | 대상 버전 | 상태 | 완료일 | 기준 커밋 / 태그 | 관련 Issue / PR |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **H1** | 3단 아키텍처 + 평면 계약 + 5계층 테스트 + Reviewer Mode A/B + CI 기준선 구축 | `v0.1.0` | **DONE** | 2026-12-25 | `add227b` (`v0.1.0`) | — |
| **H1.6** | 외부 Red-Team 감사 반영: `src/app_harness/` 네임스페이스, 어댑터 DTO + 구조적 `Protocol`, Allowlist/Import 정규화/계약 AST 대조/테스트 무결성/연번분할·중복 차단 + ADR-0001 + `main` Ruleset 실전 PR 검증 | `v0.1.2` | **IN_PROGRESS** | — | — | PR 예정 |
| **H2** | 실행·운영 아키텍처 보강 (단일 Config 스키마 검증, Observability/구조화 로깅, 리소스 수명 패턴) | `v0.2.0` | **PLANNED** | — | — | — |
| **H3** | AI 추론 모델 파이프라인 계약·어댑터 격리 및 검증 전략 (텐서/버전 스키마, 비결정성, 허용 오차, 모델 해시 고정, 지연·메모리 예산) | `v0.3.0` | **PLANNED** | — | — | — |
| **H4** | 기존 대형 저장소 점진 이관 패턴 (Baseline Ratchet 허용 목록, `Reviewer Mode B` 복구 실전 가이드) | `v0.4.0` | **PLANNED** | — | — | — |

---

## H1 — 초기 3단 아키텍처 & 에이전트 하네스 기준선 (`v0.1.0`) — DONE
- **검증 증적 (`add227b`, 2026-12-25):** `ruff`, `mypy src`, `architecture`(11), `unit`(21), `contracts`(17), `integration`(2), `sil`(1) PASS

## H1.6 — Red-Team 감사 반영 및 게이트 강화 (`v0.1.2`) — IN_PROGRESS
- **완료 기준 (Exit Criteria):**
  - [x] `ROADMAP.md` (`H1~H4`) / `STATE/MILESTONES.md` (`M1~M3`) 분리
  - [x] `AGENTS.md` 문서 인덱스·4줄 선언·모순 4건 해소 및 `coder`/`reviewer`/`orchestrator` 정합화
  - [x] `src/app_harness/` 단일 패키지 네임스페이스 전환 및 `docs/adr/0001-package-namespace-and-port-isolation.md` 작성
  - [x] 참조 구현 계약 위반 버그 수정 + 어댑터 DTO(`AdapterInferenceResult`) + 구조적 `Protocol` + `main.py` 어댑터 주입
  - [x] `tests/architecture/` 전면 보강(Allowlist, Import 정규화, I/O 차단, `contract-spec` AST 대조, 테스트 무결성, 연번분할·중복 헬퍼 차단) + 자가 회귀 테스트
  - [x] CI `uv sync --locked`, `mypy src tests`, `HIL_BENCH_READY=1`, 개인 레포 `CODEOWNERS` 정리 및 `protect-main` Ruleset 활성화
  - [ ] `feat/h1-6-hardening` PR에서 CI 통과 및 `main` 머지 완료
