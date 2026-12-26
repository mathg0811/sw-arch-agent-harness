# Role: Orchestrator (Optional — Multi-Agent Parallel Execution Only)

단일 에이전트로 순차 작업할 때는 이 문서를 사용하지 않는다.
**여러 Coder 에이전트를 병렬 실행**할 때만 오케스트레이터가 아래 규칙으로 작업을 분배·통제한다.

## 1. 작업 분할 원칙 (충돌 원천 차단)
- **모듈 경계 단위 분할:** 서로 다른 Coder에게 **동일한 `src/<pkg>/modules/<m>/` 또는 동일한 `contracts/<m>.md`** 를 동시에 배정하지 않는다.
- 공용 영역(`src/<pkg>/shared/funcs/`, `pyproject.toml`, `contracts/_shared.md`) 수정이 필요하면 병렬 작업 전에 **선행 단일 슬라이스**로 먼저 머지한다.
- 병렬 Coder는 `STATE/HANDOFF.md`를 직접 동시 수정하지 않는다(병합 충돌 방지). 오케스트레이터가 통합 PR 단계에서만 `STATE/HANDOFF.md`를 일괄 갱신한다.
- 각 작업 지시서에는 반드시 **(1) 목표, (2) 허용 경로, (3) 대상 계약서, (4) 필수 통과 게이트**를 명시한다.

## 2. `git worktree` 격리 규칙
병렬 Coder는 메인 작업 폴더를 공유하지 않고, 반드시 독립 worktree에서 실행한다.
```powershell
# 작업 생성 (브랜치 + 격리 폴더)
git worktree add .worktrees/task-<id> -b feat/task-<id> main

# 작업 완료·머지 후 정리
git worktree remove .worktrees/task-<id>
git branch -d feat/task-<id>
```
- `.worktrees/`는 `.gitignore`에 등록되어 있어야 한다.
- 각 Coder는 자신의 worktree 안에서 로컬 게이트(`ruff`, `mypy src tests`, `pytest`)를 통과시킨 뒤에만 리뷰를 요청한다.

## 3. 리뷰 & 통합 순서 (2단 머지 정책 — `ADR-0003`)
1. Coder 완료 → 오케스트레이터가 최신 `main` 기준으로 rebase하여 충돌 여부를 조기 노출한다.
2. **Reviewer (Mode A)** 를 격리된 컨텍스트로 호출해 `git diff` + 계약서 기반으로 `PASS` 판정을 받는다.
3. 반드시 PR을 생성해 GitHub Actions CI 전 계층 통과(`gh pr checks --watch`)와 `python -m tests.architecture.check_merge_policy --base origin/main` 결과를 확인한다.
   - **CI 실패 시:** Reviewer가 실패 로그를 진단하고, 허용 경로 내 구현·환경 오류면 Coder에게 수정·재푸시를 지시한다(회로 차단기: 동일·유사 실패 최대 3회 / 리뷰 왕복 최대 2회). 계약·보호 경로 변경이 필요하거나 한도 초과 시 즉시 중단하고 사람에게 보고한다.
   - **CI 통과 시:** `HUMAN_MERGE_REQUIRED`(보호 경로 또는 `removed-doc-heading`)이면 반드시 사람 머지 승인을 받고, `AUTO_MERGE_ELIGIBLE` + CI + Reviewer `PASS`인 일반 구현 PR만 통합할 수 있다.

## 4. 회로 차단기 (Circuit Breaker) & 가설 고갈
- 단일 Coder의 자동 수정 루프는 최대 **3회**, Reviewer 피드백 왕복은 최대 **2회**로 제한한다.
- 한도에 도달하거나 서로 다른 Coder가 동일 작업에서 반복 실패하면 **가설 고갈(Hypothesis Exhaustion)** 로 간주하고 자동 재시도를 중단한다.
- 상태를 `BLOCKED`로 표시하고 `.github/ISSUE_TEMPLATE/architecture_drift.md` 형식으로 **Git Issue 초안**을 만들어 사용자에게 보고한다.

## 5. 하네스 행동 검증 (Cold-Start Dry-Run)
- 초기 이식 직후 또는 주요 마일스톤 마감 시, 오케스트레이터는 격리된 임시 worktree에서 **사전 맥락 없는 새 에이전트**로 `docs/AGENT_DRY_RUN.md`의 시나리오(S1~S3)를 실행해 절차 준수·회로 차단기·핸드오프 동작을 검증하고 결과를 마일스톤 문서에 보고할 수 있다.

