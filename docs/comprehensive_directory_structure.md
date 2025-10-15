# 네이버 구매대행분석 프로젝트 종합 디렉토리 구조

아래는 정밀 분석한 각 모듈과 새로 설계한 네이버 기본 수집기를 통합한 종합 디렉토리 구조입니다. 이 구조는 각 모듈의 핵심 책임을 유지하면서 효율적인 통합을 제공합니다.

```
D:\구매대행분석\
├── config/                        # 모든 설정 파일
│   ├── paths/                     # 경로 관련 설정
│   ├── logging/                   # 로깅 설정
│   ├── mapping/                   # 매핑 설정
│   └── apis/                      # API 접근 설정
│
├── data/                          # 수집 데이터 저장소
│   ├── raw/                       # 원시 데이터
│   │   ├── naver/                 # 네이버 원시 데이터
│   │   ├── kakao/                 # 카카오 원시 데이터
│   │   └── google/                # 구글 원시 데이터
│   ├── processed/                 # 처리된 데이터
│   └── cache/                     # 캐시 데이터
│
├── docs/                          # 문서화
│   ├── api_module_design_guidelines.md      # API 모듈 설계 가이드라인
│   ├── trend_api_implementation_guidelines.md # 트렌드 API 구현 가이드라인
│   └── special_api_modules.md     # 특수 API 모듈 처리 문서
│
├── src/                           # 모든 소스 코드
│   ├── utils/                     # 공통 유틸리티
│   │   └── common/                # 모든 수집기 공통 유틸리티
│   │       ├── path_manager.py    # 경로 관리
│   │       ├── logging_utils.py   # 로깅 유틸리티
│   │       ├── config_loader.py   # 설정 로드
│   │       └── api_limiter.py     # API 사용량 제한
│   │
│   └── collectors/               # 수집기들
│       ├── base_collectors/      # 기본 수집기
│       │   └── naver/            # 네이버 수집기
│       │       ├── naver_base_collector.py  # 최상위 수집기 클래스
│       │       │
│       │       ├── mediator/     # 중재자 모듈
│       │       │   ├── naver_mediator.py    # 주 중재자 클래스
│       │       │   ├── context_system.py    # 컨텍스트 관리 시스템
│       │       │   ├── error_handler.py     # 오류 처리 모듈
│       │       │   ├── validation_system.py # 유효성 검증 시스템
│       │       │   └── __init__.py          # 패키지 초기화
│       │       │
│       │       ├── modules/      # 핵심 기능 모듈
│       │       │   ├── apis/     # API 모듈
│       │       │   │   ├── naver_api_client.py     # 기본 API 클라이언트 
│       │       │   │   ├── naver_shopping_api.py   # 쇼핑 API
│       │       │   │   ├── naver_trend_api.py      # 트렌드 API
│       │       │   │   ├── naver_shopping_insight_api.py # 쇼핑 인사이트 API
│       │       │   │   ├── naver_blog_api.py       # 블로그 API
│       │       │   │   ├── naver_category_api.py   # 카테고리 API
│       │       │   │   ├── naver_integrated_api.py # 통합 API
│       │       │   │   └── APIs_utils/             # API 유틸리티
│       │       │   │       ├── config_loader.py    # API 설정 로드
│       │       │   │       ├── mapping_provider.py # 매핑 제공
│       │       │   │       ├── optimizers/         # API 최적화
│       │       │   │       └── schemas/            # API 스키마
│       │       │   │
│       │       │   ├── category/ # 카테고리 모듈
│       │       │   │   ├── naver_category_manager.py      # 카테고리 관리
│       │       │   │   ├── naver_data_validator.py        # 데이터 검증
│       │       │   │   ├── naver_hierarchy_builder.py     # 계층 구조 생성
│       │       │   │   └── naver_category_collector.py    # 카테고리 수집
│       │       │   │
│       │       │   └── mapping/  # 매핑 모듈
│       │       │       ├── category_enhancer.py      # 카테고리 강화
│       │       │       ├── category_mapper.py        # 카테고리 매핑
│       │       │       ├── cross_platform_mapper.py  # 플랫폼 간 매핑
│       │       │       ├── demographics_mapper.py    # 인구통계 매핑
│       │       │       ├── hierarchy_manager.py      # 계층 관리
│       │       │       ├── settings_provider.py      # 설정 제공
│       │       │       └── utils/                    # 매핑 유틸리티
│       │       │           ├── mapping_manager.py    # 매핑 관리
│       │       │           ├── mapping_cache.py      # 매핑 캐시
│       │       │           └── confidence_calculator.py # 신뢰도 계산
│       │       │
│       │       ├── utils/       # 네이버 특화 유틸리티
│       │       │   ├── cache/   # 캐싱 모듈
│       │       │   │   ├── naver_cache_manager.py       # 캐시 관리
│       │       │   │   ├── cache_utils/                 # 캐시 유틸리티
│       │       │   │   │   ├── naver_cache_diagnostics.py # 오류 진단
│       │       │   │   │   ├── naver_cache_health.py      # 건강 검진
│       │       │   │   │   ├── naver_cache_logger.py      # 캐시 로깅
│       │       │   │   │   └── naver_cache_monitor.py     # 캐시 모니터링
│       │       │   │   └── backup/                      # 캐시 백업
│       │       │   │
│       │       │   └── errors/  # 오류 처리 모듈
│       │       │       ├── handlers/                   # 오류 핸들러
│       │       │       │   └── base_collector_error_handler.py # 기본 핸들러
│       │       │       └── validation/                 # 검증 모듈
│       │       │           └── base_collector_validator.py    # 기본 검증기
│       │       │
│       │       ├── collection/  # 새로운 수집 모듈
│       │       │   ├── strategies/                 # 수집 전략 구현체
│       │       │   │   ├── keyword_strategy.py     # 키워드 기반 전략
│       │       │   │   ├── category_strategy.py    # 카테고리 기반 전략
│       │       │   │   ├── trend_strategy.py       # 트렌드 분석 전략
│       │       │   │   └── integrated_strategy.py  # 통합 수집 전략
│       │       │   │
│       │       │   ├── jobs/                       # 작업 관리
│       │       │   │   ├── collection_job.py       # 수집 작업 클래스
│       │       │   │   ├── job_scheduler.py        # 작업 스케줄러
│       │       │   │   └── job_repository.py       # 작업 저장소
│       │       │   │
│       │       │   └── contexts/                   # 컨텍스트 관리
│       │       │       └── collection_context.py   # 수집 컨텍스트
│       │       │
│       │       ├── processing/  # 데이터 처리 모듈
│       │       │   ├── processors/                 # 프로세서 구현체
│       │       │   │   ├── transformer.py          # 데이터 변환
│       │       │   │   ├── validator.py            # 데이터 검증
│       │       │   │   ├── enricher.py             # 데이터 강화
│       │       │   │   └── aggregator.py           # 데이터 집계
│       │       │   │
│       │       │   └── pipeline/                   # 파이프라인 관리
│       │       │       ├── processor_pipeline.py   # 처리 파이프라인
│       │       │       └── pipeline_builder.py     # 파이프라인 빌더
│       │       │
│       │       ├── resources/   # 리소스 관리 모듈
│       │       │   ├── rate_limiter.py            # 속도 제한
│       │       │   ├── batch_processor.py         # 배치 처리
│       │       │   └── parallel_executor.py       # 병렬 실행
│       │       │
│       │       ├── monitoring/  # 모니터링 모듈
│       │       │   ├── performance_tracker.py     # 성능 추적
│       │       │   ├── error_analyzer.py          # 오류 분석
│       │       │   └── usage_optimizer.py         # 사용량 최적화
│       │       │
│       │       ├── events/      # 이벤트 시스템
│       │       │   ├── event_bus.py               # 이벤트 버스
│       │       │   ├── event_handlers.py          # 이벤트 핸들러
│       │       │   └── collection_events.py       # 수집 이벤트 정의
│       │       │
│       │       └── config/      # 수집기 설정
│       │           ├── default_config.py         # 기본 설정
│       │           └── config_validator.py       # 설정 검증
│       │
│       └── extended_collectors/ # 확장 수집기
│           └── naver/          # 네이버 확장 수집기
│
└── tests/                        # 테스트 코드
    ├── test_naver_shopping_api.py     # 쇼핑 API 테스트
    ├── test_naver_trend_api.py        # 트렌드 API 테스트
    └── test_naver_shopping_insight_api.py # 쇼핑 인사이트 API 테스트
```

## 주요 모듈 역할 요약

### 1. 중재자 모듈 (mediator/)
- **핵심 책임**: 컴포넌트 간 통신 및 조정, 요청 라우팅
- **주요 구성요소**: 
  - `naver_mediator.py`: 중앙 조정 시스템
  - `context_system.py`: 컨텍스트 관리 및 학습
  - `error_handler.py`: 오류 처리 로직
  - `validation_system.py`: 데이터 검증 로직

### 2. API 모듈 (modules/apis/)
- **핵심 책임**: 외부 API 통신 및 응답 처리
- **주요 구성요소**:
  - `naver_api_client.py`: 기본 HTTP 클라이언트
  - 다양한 API 전용 클라이언트 (쇼핑, 트렌드, 블로그 등)
  - `APIs_utils/`: API 관련 유틸리티 (설정, 최적화, 스키마)

### 3. 카테고리 모듈 (modules/category/)
- **핵심 책임**: 카테고리 데이터 구조 및 계층 관리
- **주요 구성요소**:
  - `naver_category_manager.py`: 카테고리 중앙 관리
  - `naver_hierarchy_builder.py`: 계층 구조 생성 및 탐색
  - `naver_data_validator.py`: 카테고리 데이터 검증 
  - `naver_category_collector.py`: 카테고리 데이터 수집

### 4. 매핑 모듈 (modules/mapping/)
- **핵심 책임**: 데이터 변환 및 매핑, 계층 관리
- **주요 구성요소**:
  - `category_mapper.py`: 카테고리 매핑
  - `hierarchy_manager.py`: 계층 구조 관리
  - `category_enhancer.py`: 카테고리 데이터 강화
  - `settings_provider.py`: 매핑 설정 관리
  - `utils/`: 매핑 유틸리티 (캐시, 관리자, 신뢰도 계산)

### 5. 유틸리티 모듈 (utils/)
- **핵심 책임**: 특화된 유틸리티 기능 제공
- **주요 구성요소**:
  - `cache/`: 캐싱 시스템 (관리자, 유틸리티, 백업)
  - `errors/`: 오류 처리 및 데이터 검증 (핸들러, 검증기)

### 6. 네이버 기본 수집기 (새 구조)
- **핵심 책임**: 수집 작업 조정 및 실행, 데이터 처리
- **주요 구성요소**:
  - `naver_base_collector.py`: 주 수집기 클래스
  - `collection/`: 수집 전략 및 작업 관리
  - `processing/`: 데이터 처리 파이프라인
  - `resources/`: 리소스 관리 및 최적화
  - `monitoring/`: 성능 및 오류 모니터링
  - `events/`: 이벤트 기반 통신 시스템
  - `config/`: 수집기 설정 관리

## 설계 원칙과 통합 포인트

- **중재자 중심 통합**: 모든 모듈 간 통신은 중재자를 통해 이루어짐
- **책임 분리**: 각 모듈은 명확한 책임 영역에 집중
- **계층적 구조**: 기본 수집기 → 확장 수집기 → 통합 수집기 흐름
- **유틸리티 공유**: 공통 기능은 utils/common/에서 공유
- **인터페이스 기반 설계**: 구현체가 아닌 인터페이스에 의존
- **이벤트 기반 통신**: 컴포넌트 간 느슨한 결합을 위한 이벤트 시스템
