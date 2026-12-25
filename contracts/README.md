# Contracts Guide

- 모듈 1개당 계약서 1개(`contracts/<module>.md`)만 둔다. 서브모듈 계약서는 만들지 않는다.
- 새 모듈 계약서 작성 시 `contracts/_TEMPLATE.md`를 복사해서 사용한다.
- 모든 계약서는 `src/modules/<module>/api.py` 및 `tests/contracts/test_<module>_contract.py`와 1:1로 대응해야 한다(`tests/architecture/test_boundaries.py`에서 강제).
- 계약서는 코드보다 상위의 진실 원천이다. 계약 변경 시 버전(`MAJOR.MINOR.PATCH`)을 올리고 Breaking 여부를 기록하며, `.github/CODEOWNERS` 승인(또는 Git Issue 승인)을 거친다.
- 공용 수치·단위·에러 계층은 `contracts/_shared.md`를 참조하고 개별 계약서에 중복 복사하지 않는다.
