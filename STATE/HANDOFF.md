# HANDOFF

- **최종 갱신:** 2026-12-27
- **현재 상태:** H2 실행·운영 아키텍처(`AppConfig` Fail-Fast 로딩·검증, 구조화 JSON 로깅 기본 옵션, `print()` 차단 게이트) 완료

## 1. 다음 작업 (Scope Lock)
- **목표:** H4(Baseline Ratchet + `baseline.json` 보호 경로 남용 방지) 구현 → 범용 템플릿 완성 후 독립 Cloud MLOps 앱 실전 검증 및 H3(AI 추론 파이프라인) 확장
- **허용 경로:** 다음 마일스톤 합의 후 결정
- **금지 경로:** 보호 경로(`contracts/**`, `tests/contracts/**`, `tests/architecture/**`, `**/conftest.py`, `docs/adr/**`, `AGENTS.md`, `.agents/**`, `.github/**`, `pyproject.toml`)의 승인 없는 변경 및 에이전트 직접 머지 (`python -m tests.architecture.check_merge_policy` 판정 준수)

## 2. 보류 드리프트 / 참고 (`DEFER`)
| 위치 | 징후 / 안건 | Git Issue |
| :--- | :--- | :--- |
| `.pytest_cache/` | 로컬 기존 폴더 Windows NTFS 권한 잠김 (관리자 권한/탐색기에서 수동 삭제 필요) | — |
