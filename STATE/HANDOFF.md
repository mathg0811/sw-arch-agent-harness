# HANDOFF

- **최종 갱신:** 2026-12-25
- **현재 슬라이스:** H1.9 (`feat/h1-9-dryrun-and-skeleton`) — Walking Skeleton·계약 변경 전파 규약 및 `docs/AGENT_DRY_RUN.md` 가이드 추가 완료

## 1. 다음 작업 (Scope Lock)
- **목표:** PR #5 머지 → 사용자가 전체 문서 직접 검토 및 `docs/AGENT_DRY_RUN.md` 기준 Cold-Start 행동 검증 → H2(실행·운영 아키텍처) / H3(AI 추론 파이프라인) 착수
- **허용 경로:** 검토 피드백에 따라 결정
- **금지 경로:** 승인 없는 `contracts/*` 변경, 에이전트의 PR 직접 머지

## 2. 보류 드리프트 / 참고 (`DEFER`)
| 위치 | 징후 / 안건 | Git Issue |
| :--- | :--- | :--- |
| `.pytest_cache/` | 로컬 기존 폴더 Windows ACL 접근 거부 경고 (수동 삭제 필요) | — |
