# HANDOFF

- **최종 갱신:** 2026-12-26
- **현재 상태:** H1 기준선(`v0.1.5`, `ADR-0001`~`0003`) 완성 — 이론상 재감사 종료

## 1. 다음 작업 (Scope Lock)
- **목표:** 사용자가 전체 문서 검토 후 ① 실제 프로젝트 이식/Dry-Run 실전 검증 또는 ② H2(실행·운영 아키텍처) / H3(AI 추론 파이프라인) 착수
- **허용 경로:** 다음 마일스톤 합의 후 결정
- **금지 경로:** 보호 경로(`contracts/**`, `tests/contracts/**`, `tests/architecture/**`, `**/conftest.py`, `docs/adr/**`, `AGENTS.md`, `.agents/**`, `.github/**`, `pyproject.toml`)의 승인 없는 변경 및 에이전트 직접 머지 (`python -m tests.architecture.check_merge_policy` 판정 준수)

## 2. 보류 드리프트 / 참고 (`DEFER`)
| 위치 | 징후 / 안건 | Git Issue |
| :--- | :--- | :--- |
| `.pytest_cache/` | 로컬 기존 폴더 Windows ACL 접근 거부 경고 (수동 삭제 필요) | — |
