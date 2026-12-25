# Contracts Guide

- 모듈 1개당 계약서 1개(`contracts/<module>.md`)만 둔다. 서브모듈 계약서는 만들지 않는다.
- 새 모듈 추가 시 반드시 **2단계 절차**를 따른다: (1) `contracts/_TEMPLATE.md` 기반 계약 초안 작성 및 사람 승인(PR/Issue) → (2) 구현 및 계약 테스트 작성.
- 모든 계약서는 기계 판독용 `contract-spec` JSON 블록을 포함해야 하며, `tests/architecture/test_boundaries.py`가 `src/<pkg>/modules/<module>/api.py`·`__init__.py`의 공개 심볼·시그니처·기본값과 실제 대조한다.
- 계약서는 코드보다 상위의 진실 원천이다. 계약 변경 시 버전(`MAJOR.MINOR.PATCH`)을 올리고 Breaking 여부를 기록하며, 반드시 PR + CI 게이트 및 사람 머지 승인을 거친다.
- **계약 단순화·폐기 (Controlled Simplification):** 계약 보호는 잘못 누적된 param·특수 분기·불필요한 단계를 영구 동결(화석화)하는 뜻이 아니다. `Reviewer Mode B`의 단순화 제안서에 대해 사람이 삭제·통합을 승인하면, 계약 `MAJOR` 버전을 올리고 해당 param·코드·전용 테스트를 합법적으로 함께 정리한다. 반대로 유지하기로 결정된 특수 예외는 `docs/adr/`에 존재 사유를 기록한다.
- 공용 수치·단위·에러 계층은 `contracts/_shared.md`를 참조하고 개별 계약서에 중복 복사하지 않는다.
