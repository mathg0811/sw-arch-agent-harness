# Architecture

## 1. 시스템 목적 & 비책임
- **목적:** 단일 프로젝트 패키지(`src/app_harness/`, 새 프로젝트 복제 시 `src/<project>/`로 변경) 안에서 **앱(`App`) > 모듈(`Module`) > 코드 함수(`Function`)** 3단 구조와 계약 최우선 게이트를 시연·제공하는 표준 기준선이다.
- **비책임 (Non-Goals):** 특정 도메인의 비즈니스 로직, 런타임 프레임워크 종속성, 전역 상태 관리.

## 2. 계층 구조 & 모듈 매트릭스
```text
src/<pkg>/                       # 단일 패키지 네임스페이스 (타 프로젝트 패키지와 이름 충돌 방지)
├── apps/<app>/                  # [1단: 앱] 설정 로딩·검증(config.py), 어댑터 조립(main.py), 흐름(flow.py)
├── modules/<mod>/               # [2단: 모듈] contracts/<mod>.md와 1:1 대응
│   ├── __init__.py              #   계약된 공개 심볼만 __all__로 re-export
│   ├── api.py                   #   모듈 진입점 (공개 API / Endpoint)
│   ├── _ports.py                #   외부 어댑터에 요구하는 구조적 Protocol
│   └── _funcs/                  #   해당 모듈 전용 내부 함수 공간 (타 모듈·앱 참조 차단)
├── adapters/<adp>/              # 외부 SDK·DB·하드웨어·모델 런타임·I/O 격리 (자체 DTO 반환)
└── shared/                      # [3단 공용] errors.py, types.py, logging.py, funcs/ (순수 공용 함수)
```

| 이름 | 계층 | 책임 | 계약서 | 허용 의존성 |
| :--- | :--- | :--- | :--- | :--- |
| `sample_app` | `App` | (참조 예시) 어댑터 조립(`main.py`) 및 모듈 실행 흐름(`flow.py`) | — (SIL 검증) | `modules`, `adapters`, `shared` |
| `sample_module` | `Module` | (참조 예시) 입력 벡터 검증, 어댑터 결과 스키마 변환, 예외 정규화 | `contracts/sample_module.md` | `shared`, 주입된 `AdapterProtocol` |
| `sample_adapter` | `Adapter` | (참조 예시) 외부 런타임/I/O 경계 모사 및 `AdapterInferenceResult` 반환 | — (구조적 구현) | `shared` |

## 3. 핵심 실행 흐름 (Key Runtime Flow)
```text
apps/sample_app/main.py  [앱 시작 시 어댑터 1회 조립(build_default_adapter)]
   └─▶ apps/sample_app/flow.py  [주입받은 adapter와 입력을 모듈에 전달]
          └─▶ modules/sample_module/api.py (run_sample)
                 ├─ 1) _funcs/validation.py + shared/funcs/numeric.py 입력 검증
                 ├─ 2) adapter.infer(...) 호출 (AdapterProtocol) -> adapters/sample_adapter/adapter.py
                 └─ 3) AdapterInferenceResult 불변식 검증 후 SampleOutput 반환 (비계약 예외 정규화)
```

## 4. 금지 의존성 & 운영 경계
- **의존성 (`tests/architecture/test_boundaries.py` 강제):** `modules <-> adapters` 직접 import 금지, `modules`/`adapters` -> `apps` 금지, `shared` -> 상위 금지, 모듈 간 순환 참조 금지, `apps`/타 모듈 -> `modules/*/_*` 금지.
- **설정(Config) & 환경변수:** `apps/<app>/config.py`에서만 설정 파일(`schema_version` 검증)과 환경변수를 읽어 불변 `AppConfig`로 Fail-Fast 검증 후 주입한다(`modules/`·`shared/` 내 `os.environ`/`os.getenv` 차단).
- **구조화 로깅 & 에러 경계:** `shared/logging.py`의 경량 JSON 로거를 기본 옵션으로 두며(프로젝트별 `structlog`/OpenTelemetry 교체 가능), 구조화 로그는 `apps/`(진입·종료·실패)와 `adapters/`(외부 호출 경계)에서 남긴다. `modules/`·`shared/` 내 `print()` 직접 호출을 차단하며 예외는 삼키지 않고 상위로 전파한다.
- **외부 I/O 격리:** DB·네트워크·프로세스·파일 I/O는 `adapters/`에만 둔다(`modules/`·`shared/` 직접 호출 차단).
- **리소스 수명 & 타임아웃:** 무거운 어댑터·모델 런타임은 요청마다 생성하지 않고 앱 진입점에서 조립해 주입한다. 구체적인 자원 해제 패턴과 타임아웃 정책은 각 실제 앱의 요구에 맞춰 적용하며 초기 템플릿에서 과도하게 정형화하지 않는다.
- **물리적 브레이크:** 단일 파일 300줄, 함수 복잡도(`C901<=10`, `PLR0912<=12`, `PLR0913<=6`, `PLR0915<=50`), 연번 분할 파일명(`part_0.py` 등), 중복 헬퍼 함수 차단.

## 5. 다중 앱 조합 원칙 & ADR 목록
- 여러 독립 앱을 하나의 상위 시스템으로 조합할 때는 각 앱이 고유 패키지 네임스페이스(`src/<project>/`)를 가지며, **버전이 고정된 공개 패키지 / API**로만 소비한다.
- **ADR 목록:**
  - `docs/adr/0000-template.md`
  - `docs/adr/0001-package-namespace-and-port-isolation.md`
  - `docs/adr/0002-architecture-gate-scope-and-false-positive-boundaries.md`
  - `docs/adr/0003-tiered-merge-policy-and-h1-closure.md`
