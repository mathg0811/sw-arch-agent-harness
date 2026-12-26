# ADR-0003: 영역별 2단 머지 정책, conftest 훅 Allowlist 및 H1 기준선 마감 결정

- **날짜:** `2026-12-26`
- **상태:** Accepted
- **영향 범위:** `governance` | `tests/architecture` | `agents`

## 1. 배경 (Context)
- 계약·아키텍처 게이트·테스트 5계층을 구축한 본래 목적은 **사람이 구현 코드를 일일이 다 읽지 않고 계약과 게이트에 집중하기 위함**이다. 모든 일반 구현 PR까지 사람 수동 머지를 강제하면 자동화 효용이 크게 떨어진다.
- 반면 에이전트가 계약(`contracts/*`), 게이트(`tests/architecture/*`, `tests/contracts/*`), CI(`.github/*`), 헌장(`AGENTS.md`, `.agents/*`, `pyproject.toml`) 자체를 수정하고 스스로 머지하면 통제 체계가 무력화된다.
- 3차 Red-Team 감사에서 `conftest.py`의 `pytest_pyfunc_call` 훅 변조 우회, `AGENTS.md` 내 Dry-Run 채점표 링크 노출, `shared/types.py` 공용 dataclass 조회 누락, `ROADMAP`/`HANDOFF`의 "PR 머지 대기" 문구 잔존이 확인되었다.

## 2. 결정 (Decision)
1. **영역별 2단 머지 정책 (Tiered Merge Policy):**
   - **보호 경로 변경 PR** (`contracts/**`, `tests/contracts/**`, `tests/architecture/**`, `**/conftest.py`, `docs/adr/**`, `AGENTS.md`, `.agents/**`, `.github/**`, `pyproject.toml` 중 1줄이라도 포함): **반드시 사람이 검토 후 직접 머지한다.**
   - **일반 구현 PR** (위 보호 경로 변경 **0건** + CI 전 계층 게이트 PASS + `Reviewer Mode A` `PASS`): **에이전트의 PR 머지(또는 Auto-Merge)를 허용한다.**
   - 보호 경로 변경 여부는 에이전트의 자기 판단이 아니라 `python -m tests.architecture.check_merge_policy`로 기계 판정하며, `ruff.toml`/`mypy.ini`/`pytest.ini` 등 그림자 설정 파일 생성은 아키텍처 게이트(`NO_SHADOW_TOOL_CONFIGS`)로 차단한다(Issue #7 반영).
2. **`conftest.py` 훅 Allowlist 전환:** 블랙리스트 대신 `pytest_addoption`, `pytest_configure`만 허용해 `pytest_pyfunc_call` 등 모든 비인가 `pytest_*` 훅을 차단한다.
3. **계약 승인 흐름 단순화 (`draft` 상태 미도입):** 새 모듈 1단계 계약 초안 합의는 대화/Issue에서 수행하고, 2단계 구현·계약 테스트와 함께 1개 PR로 머지한다.
4. **Dry-Run 채점표 분리:** `docs/AGENT_DRY_RUN.md`는 사용자·오케스트레이터용 행동 검증 기준이므로 `AGENTS.md` 인덱스에서 제거해 개발 에이전트에게 채점표가 노출되지 않게 한다.
5. **공용 dataclass 검사 확장:** 불필요한 샘플 코드는 추가하지 않되, 계약서의 `dataclasses` 항목이 `api.py`에 없으면 `src/<pkg>/shared/types.py`에서도 자동 조회한다.
6. **상태 문서 작성 규약:** `ROADMAP.md`와 `STATE/HANDOFF.md`에는 자기 PR의 "머지 대기" 문구를 적지 않고, 확정된 상태와 다음 실제 작업 목표만 기록한다.

## 3. 기각한 대안 (Alternatives Rejected)
- **모든 PR에서 에이전트 머지 전면 금지:** 사람이 일반 구현 코드까지 매번 수동 머지해야 해 하네스 도입 취지(계약 중심 관리)와 충돌.
- **계약 `"status": "draft"` 허용:** 에이전트가 계약을 `draft`로 내려 검증을 우회하는 새 구멍을 만들고 빈 계약이 `main`에 누적됨.
- **이론상 Red-Team 재감사 무한 반복:** 수확 체감 구간에 도달했으므로 H1을 마감하고 실전 적용 및 H2/H3로 전환한다.

## 4. 결과 및 재검토 조건 (Consequences)
- **얻는 것:** 사람은 계약·게이트·정책 변경만 집중 검토하고 일반 구현은 안전하게 자동화, `conftest.py` 훅 우회 차단, Dry-Run 객관성 확보.
- **재검토 조건:** 팀 협업으로 확장 시 GitHub Ruleset/CODEOWNERS로 보호 경로의 사람 승인 강제를 서버 측 규칙으로 승격한다.
