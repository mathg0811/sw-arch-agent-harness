# Harness Roadmap (`sw-arch-agent-harness`)

이 문서는 **하네스 템플릿 저장소 자체(`sw-arch-agent-harness`)** 의 개발·검증 마일스톤을 추적한다.
새 프로젝트용 `STATE/MILESTONES.md`(`M1`, `M2`, ...)와 구분하기 위해 하네스 마일스톤은 **`H1`, `H2`, ...** 를 사용한다.
> 이 저장소를 복제해 **새 실제 프로젝트**를 시작할 때는 이 `ROADMAP.md`를 삭제하고, `STATE/MILESTONES.md`에 실제 프로젝트 마일스톤을 작성한다.

## 마일스톤 요약
| ID | 목표 | 대상 버전 | 상태 | 완료일 | 기준 커밋 / PR |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **H1** | 3단 아키텍처 + 평면 계약 + 5계층 테스트 + 독립 아키텍처 게이트 + Reviewer Mode A/B + Pre-Mortem + Dry-Run 가이드 + 2단 머지 정책 + 운영 지식 보존·리팩터링 가이드 기준선 완성 (`ADR-0001`~`0003`) | `v0.1.6` | **DONE** | 2026-12-26 | `v0.1.0` + PR #1, #3, #4, #5, #6, #9 |
| **H2** | 실행·운영 아키텍처 보강 (`AppConfig` Fail-Fast 로딩·검증, 경량 구조화 JSON 로깅 기본 옵션, `modules`/`shared` `print()` 차단, `Reviewer Mode B` 레벨 스코프 정교화) | `v0.2.0` | **DONE** | 2026-12-27 | PR #11 |
| **H4** | 기존 대형 저장소 점진 이관 패턴 (Baseline Ratchet 허용 목록 + `baseline.json` 보호 경로 남용 방지, `Reviewer Mode B` 실전 복구 검증) — 범용 템플릿 완성 단계 | `v0.3.0` | **PLANNED** | — | — |
| **H3** | AI 추론 모델 파이프라인 계약·어댑터 격리 및 검증 전략 (텐서/버전 스키마, 비결정성, 허용 오차, 모델 해시 고정, 지연·메모리 예산) — AI/Vision 특화 확장 | `v0.4.0` | **PLANNED** | — | — |

---

## H1 — 3단 아키텍처 & AI 에이전트 하네스 1차 기준선 (`v0.1.0` → `v0.1.6`) — DONE
- **주요 완료 항목:**
  - `H1.0` (`add227b`, `v0.1.0`): 3단 아키텍처, 평면 계약, 5계층 테스트, Reviewer Mode A/B, GitHub Actions CI 구축
  - `H1.6` (`b68e812`, PR #1): `src/app_harness/` 단일 네임스페이스, 어댑터 DTO + 구조적 `Protocol`, Allowlist/Import 정규화/계약 AST 대조 + `ADR-0001`
  - `H1.7` (`6bbe610`, PR #3): pytest 독립 실행기(`python -m tests.architecture`), CI skip 0건 강제(`ci_pytest`), 오탐 3건 수정, 단순화·가지치기 & Top-Down 3단계 리팩터링 잠금 + `ADR-0002`
  - `H1.8` (`6ecaeb5`, PR #4): 문서 중복·불일치 정비 + Pre-Mortem 5종(`.gitattributes`, PR 템플릿, `_shared.md` 의미/스키마 규약, `--durations=5`)
  - `H1.9` (`8ad1f6d`, PR #5): Walking Skeleton·Atomic PR 계약 전파 규약 및 `docs/AGENT_DRY_RUN.md`
  - `H1.10` (`1faf031`, PR #6): 영역별 2단 머지 정책(`ADR-0003`), `conftest.py` 훅 Allowlist, `shared/types.py` 공용 dataclass 조회, `AGENTS.md` Dry-Run 링크 분리
  - `H1.11` (PR #9, Issue #7·#8 반영): 그림자 도구 설정 차단(`NO_SHADOW_TOOL_CONFIGS`), `contract-spec` `param_types` AST 검증, 보호 경로(`**/conftest.py`, `docs/adr/**`) 확장 + `check_merge_policy` 기계 판정기, `docs/LEGACY_MIGRATION.md` + `STATE/_REFACTORING_MILESTONES_TEMPLATE.md` 운영 지식 보존·리팩터링 가이드, `Reviewer Mode A` 허용 경로 입력 보강
- **다음 단계:** 이론상 재감사 루프를 종료하고, **실제 프로젝트 적용(또는 `docs/AGENT_DRY_RUN.md` 실전 테스트)** 및 **H2(실행·운영 아키텍처)** 로 전환한다.

## H2 — 실행·운영 아키텍처 (`v0.2.0`) — DONE
- **완료 기준 (Exit Criteria):**
  - [x] `apps/sample_app/config.py` 단일 `AppConfig` 로딩·`schema_version`·Fail-Fast 검증 표준 패턴 및 단위 테스트(`tests/unit/test_app_config.py`)
  - [x] `shared/logging.py` 경량 구조화 JSON 로깅 기본 옵션(`apps/`·`adapters/` 경계 로깅, 외부 싱크 확장 개방) 및 `modules`/`shared` `print()` 차단 게이트
  - [x] `Reviewer Mode B`를 작업 레벨별 스코프 감사로 정교화 (리소스 해제 패턴은 언어·앱별 차이 및 오버엔지니어링 방지를 위해 초기 정형화하지 않음)

## H4 — 기존 대형 저장소 점진 이관 패턴 (`v0.3.0`, 범용 템플릿 완성) — PLANNED
- **완료 기준 (Exit Criteria):**
  - [x] 운영 지식 보존 가이드(`docs/LEGACY_MIGRATION.md`) 및 리팩터링 전용 마일스톤 템플릿(`STATE/_REFACTORING_MILESTONES_TEMPLATE.md`) 작성 (H1.11 선행 반영)
  - [ ] 기존 위반을 동결하고 신규 위반만 0건으로 막는 Baseline Ratchet 허용 목록 구현 (`tests/architecture/` + `baseline.json`을 `check_merge_policy.py` 보호 경로에 포함해 에이전트 우회 남용 차단)
  - [ ] `Reviewer Mode B` 레벨별 감사 → 정리 제안서 → Issue 승인 → 단계적 리팩터링 실전 워크플로우 검증

## H3 — AI 추론 모델 파이프라인 계약 및 테스트 (`v0.4.0`, AI/Vision 특화 확장) — PLANNED
- **완료 기준 (Exit Criteria):**
  - [ ] 모델 런타임 어댑터 격리 및 모델 버전·가중치 해시·입출력 텐서/수치 규약 계약 템플릿
  - [ ] 비결정성·수치 허용 오차(`atol`/`rtol`)·지연/메모리 예산·골든 데이터셋 회귀 검증 템플릿
