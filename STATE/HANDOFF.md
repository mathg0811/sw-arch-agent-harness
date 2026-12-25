# HANDOFF

- **최종 갱신:** 2026-12-25
- **브랜치 / 커밋:** main / v0.1.0 (`mathg0811/sw-arch-agent-harness`)
- **현재 슬라이스:** 1차 아키텍처 템플릿(가시성 폴더 구조, 5계층 테스트 가이드·템플릿, Reviewer Mode A/B 통합, Orchestrator, CI/CODEOWNERS/Issue 템플릿) 구현 완료

## 1. 상태
- 완료:
  - 루트 헌장·거버넌스: `AGENTS.md`, `pyproject.toml`(복잡도·분기 브레이크 및 테스트 마커), `.gitignore`, `.github/workflows/ci.yml`, `.github/CODEOWNERS`, `.github/ISSUE_TEMPLATE/architecture_drift.md`
  - 에이전트 역할 지침: `.agents/coder.md`, `.agents/reviewer.md` (Mode A 수정 전후 리뷰 + Mode B 전수 감사/복구 통합), `.agents/orchestrator.md` (선택적 멀티에이전트 + `git worktree`)
  - 계약·아키텍처 문서: `contracts/_TEMPLATE.md`, `contracts/README.md`, `contracts/sample_module.md`, `docs/ARCHITECTURE.md`
  - 가시성 소스 구조: `src/shared/{errors.py, types.py, funcs/numeric.py}`, `src/modules/sample_module/{__init__.py, api.py, _ports.py, _funcs/validation.py}`, `src/adapters/sample_adapter/`, `src/apps/sample_app/{flow.py, main.py}`
  - 5계층 테스트 + 코더 가이드: `tests/{architecture, unit, contracts, integration, system/{sil, hil}}/`
- 진행/막힘: `.pytest_cache` 기존 폴더 Windows ACL 접근 거부 경고 (사용자 수동 삭제 필요)

## 2. 마지막 검증 결과
- `ruff check src tests`: PASS (`All checks passed!`)
- `mypy src`: PASS (`Success: no issues found in 18 source files`)
- `pytest tests/architecture/`: PASS (`11 passed`)
- `pytest tests/unit/ -m unit`: PASS (`21 passed`)
- `pytest tests/contracts/ -m contract`: PASS (`17 passed`)
- `pytest tests/integration/ -m integration`: PASS (`2 passed`)
- `pytest tests/system/sil/ -m sil`: PASS (`1 passed`)
- `pytest tests/system/hil/ -m hil`: PASS (`1 skipped` — `HIL_BENCH_READY=1` 미설정)

## 3. 드리프트 / Git Issue 백로그 (`DEFER`)
| 날짜 | 위치 (`파일:라인`) | 징후 / 유형 | 계약 영향 | Git Issue | 상태 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-25 | `.pytest_cache/` | 기존 생성 폴더 Windows ACL 접근 거부 경고 | 없음 | — | 수동 삭제 대기 |

## 4. 다음 세션 지시 (Scope Lock)
- **목표:** M1.5 — 사용자가 현재 템플릿의 각 문서(`AGENTS.md`, `.agents/*`, `contracts/*`, `docs/ARCHITECTURE.md`, `tests/*/README.md`)를 순차 검토·논의 후 피드백 반영 (완료 후 M2 착수)
- **허용 경로:** 사용자 검토 결과에 따라 결정
- **금지 경로:** 승인 없는 `contracts/*` 변경
