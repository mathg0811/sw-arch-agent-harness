# Architecture

## 1. 3단 개발 단위 및 폴더 가시성 구조
이 저장소는 **앱 (`App`) > 모듈 (`Module`) > 코드 함수 (`Function`: 공용 / 모듈 전용)** 의 3단 단위를 폴더 구조에 그대로 투영한다.

```text
src/
├── apps/<app>/                 # [1단: 앱] 요구사항 대응, 설정 주입, 모듈 흐름(flow.py)·진입점(main.py)
├── modules/<mod>/              # [2단: 모듈] contracts/<mod>.md와 1:1 대응하는 핵심 책임 단위
│   ├── __init__.py             #   계약된 공개 심볼만 re-export
│   ├── api.py                  #   모듈 진입점 (공개 API / Endpoint)
│   ├── _ports.py               #   외부 어댑터에 요구하는 Protocol (필요 시)
│   └── _funcs/                 #   해당 모듈 전용 내부 함수 공간 (타 모듈 import 차단)
├── adapters/<adp>/             # 외부 SDK·DB·하드웨어·모델 런타임·I/O 격리
└── shared/                     # [3단 공용] 안정적 공용 프리미티브
    ├── errors.py               #   표준 에러 계층
    ├── types.py                #   공용 순수 타입·단위 별칭
    └── funcs/                  #   공용 순수 함수 공간 (모듈 간 중복 구현 방지)
```

## 2. 모듈 & 어댑터 매트릭스
| 이름 | 계층 | 책임 | 계약서 | 허용 의존성 |
| :--- | :--- | :--- | :--- | :--- |
| `sample_app` | `App` | (참조 예시) `sample_adapter`와 `sample_module` 조립·실행 흐름 | — (앱 요구사항/SIL 검증) | `modules`, `adapters`, `shared` |
| `sample_module` | `Module` | (참조 예시) 정규화 벡터 검증 및 어댑터 결과 도메인 스키마 변환 | `contracts/sample_module.md` | `shared`, 주입된 `AdapterProtocol` |
| `sample_adapter` | `Adapter` | (참조 예시) 외부 런타임/I/O 경계를 모사하는 어댑터 구현체 | — (`AdapterProtocol` 구조적 구현) | `shared` |

## 3. 금지 의존성 및 물리적 브레이크 (`tests/architecture/test_boundaries.py` + `pyproject.toml` 강제)
- `src/modules/**` -> `src/apps/**` 금지
- `src/modules/**` -> `src/adapters/**` 금지 (모듈은 구현체가 아니라 `_ports.py` `Protocol` 주입에만 의존)
- `src/adapters/**` -> `src/apps/**`, `src/modules/**` 금지 (`Protocol` 구조적 서브타이핑으로 조립은 `apps`에서 수행)
- `src/shared/**` -> `src/apps/**`, `src/modules/**`, `src/adapters/**` 금지
- `src/modules/<A>/**` <-> `src/modules/<B>/**` **순환 참조(Circular Dependency)** 금지
- `src/modules/<A>/**` -> `src/modules/<B>/_*` (타 모듈 내부 `_funcs/` 등) 금지
- `src/modules/**` 내 `os.environ` / `os.getenv` 직접 접근 금지
- `src/**` 단일 `.py` 파일 **300줄 초과** 금지, 함수 순환복잡도(`C901` <= 10)·분기(`PLR0912` <= 12)·인자(`PLR0913` <= 6) 상한 준수

## 4. 테스트 5계층
| 계층 | 경로 | 검증 대상 | PR CI 포함 |
| :--- | :--- | :--- | :--- |
| 구조 적합성 | `tests/architecture/` | 의존성 방향, 순환 참조, 계약 매핑, 300줄 브레이크, BOM | 필수 |
| 함수 단위 | `tests/unit/` | `shared/funcs/` 및 `modules/*/_funcs/` 순수 연산 | 필수 |
| 모듈 계약 | `tests/contracts/` | 단일 모듈 계약(Golden·경계값·결함주입·어댑터 적합성) | 필수 |
| 모듈 통합 | `tests/integration/` | 다중 모듈 간 데이터 플로우 및 실제 어댑터 연동 | 필수 |
| 앱/시스템 | `tests/system/sil/` · `hil/` | 빌드된 앱 시뮬레이션(SIL) / 실장비(HIL) 검증 | SIL 필수 / HIL 벤치 분리 |

## 5. 다중 앱 시스템 조합 원칙
- 여러 독립 앱을 하나의 상위 시스템으로 묶을 때는 하위 앱의 내부 소스를 직접 수정·참조하지 않고, **버전이 고정된 공개 API / 패키지(또는 읽기 전용 태그 고정 `git submodule`)** 로만 소비한다.

## 6. ADR 목록
- `docs/adr/0000-template.md`
