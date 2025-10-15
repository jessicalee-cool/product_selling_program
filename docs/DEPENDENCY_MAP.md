# 🗺️ 네이버 수집기 전체 의존성 관계도
**생성일**: 2025-08-25  
**버전**: 2.0 아키텍처

## 📊 계층 구조 Overview

```
┌─────────────────────────────────────────────────────────┐
│                    사용자 진입점                          │
│                NaverBaseCollector                        │
│                  (257줄, 신규)                           │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┴────────────┬──────────────┐
        ▼                         ▼              ▼
┌──────────────┐      ┌──────────────────┐  ┌────────────┐
│ Orchestrator │      │ ExpansionManager │  │HealthMon   │
│   (213줄)    │      │    (233줄)       │  │  (298줄)   │
└──────┬───────┘      └──────────────────┘  └────────────┘
       │
       ▼
┌──────────────────────────────────────────────────────┐
│                  8개 Core APIs                        │
│  Web, Blog, Shopping, News, DataLab, Trend,          │
│  ShoppingInsight, Category (각 150-375줄)            │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│                   BaseNaverAPI                        │
│                    (446줄, 신규)                      │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│                    APIs_utils                         │
│              (기존, 100% 활용)                        │
└───────────────────────────────────────────────────────┘
```

## 🔗 상세 의존성 맵

### 1️⃣ **NaverBaseCollector** (중심 컴포넌트)
```python
NaverBaseCollector (신규 전면개편)
├── 직접 의존 (imports)
│   ├── 📦 APIs_utils/
│   │   ├── get_api_utils_manager()      # 유틸 매니저
│   │   ├── BasicCollectorErrorContext   # 에러 처리
│   │   └── schemas.validate_search_response  # 검증
│   │
│   ├── 📦 modules/apis/managers/ (신규)
│   │   ├── api_orchestrator.get_api_orchestrator()
│   │   ├── expansion_manager.get_expansion_manager()
│   │   └── api_health_monitor.APIHealthMonitor
│   │
│   ├── 📦 base/ (신규)
│   │   └── standard_metadata.create_standard_metadata()
│   │
│   └── 📦 utils/common/ (기존)
│       ├── logging_utils.get_logger()
│       └── path_manager.get_path_manager()
│
└── 간접 의존 (managers 통해)
    └── 8개 Core APIs (직접 호출 안함)
```

### 2️⃣ **API Orchestrator** (통합 관리자)
```python
APIOrchestrator (신규 - 213줄)
├── 관리 대상
│   ├── WebAPI (153줄)
│   ├── BlogAPI (171줄)
│   ├── ShoppingAPI (248줄)
│   ├── NewsAPI (254줄)
│   ├── DataLabAPI (245줄)
│   ├── TrendAPI (299줄)
│   ├── ShoppingInsightAPI (355줄)
│   └── CategoryAPI (375줄)
│
└── 기능
    ├── search_all() - 8개 API 동시 호출
    ├── search_single() - 개별 API 호출
    └── get_stats() - 통계 수집
```

### 3️⃣ **BaseNaverAPI** (추상 클래스)
```python
BaseNaverAPI (신규 - 446줄)
├── 모든 API의 부모 클래스
│   └── 템플릿 메서드 패턴 적용
│
├── 필수 구현 메서드
│   ├── _get_endpoint()
│   ├── _prepare_params()
│   ├── _parse_response()
│   └── _check_required_fields()
│
├── 자동 제공 기능
│   ├── APIs_utils 100% 활용
│   ├── 표준 메타데이터
│   ├── 3단계 검증
│   └── 에러 처리
│
└── 상속받는 클래스들
    ├── WebAPI
    ├── BlogAPI
    ├── ShoppingAPI
    ├── NewsAPI
    ├── DataLabAPI
    ├── TrendAPI
    ├── ShoppingInsightAPI
    └── CategoryAPI
```

### 4️⃣ **APIs_utils** (공통 유틸리티)
```python
APIs_utils/ (기존 - 100% 활용)
├── 📄 __init__.py
│   ├── get_api_utils_manager()
│   └── BasicCollectorErrorContext
│
├── 📦 optimizers/
│   ├── cache_optimizer.py    # 캐싱
│   ├── batch_optimizer.py    # 배치 처리
│   └── rate_limiter.py       # API 제한
│
├── 📦 schemas/
│   ├── response_schema.py    # 응답 스키마
│   ├── request_schema.py     # 요청 스키마
│   └── validation.py         # 검증 로직
│
└── 📦 validators/
    └── validate_search_response()
```

### 5️⃣ **Quality Metrics** (품질 평가)
```python
base/quality_metrics/ (신규)
├── 📄 base.py (BaseQualityMetrics)
├── 📄 manager.py (IntegratedQualityManager)
└── API별 metrics
    ├── blog.py (BlogQualityMetrics)
    ├── shopping.py (ShoppingQualityMetrics)
    ├── web.py (WebQualityMetrics)
    ├── news.py (NewsQualityMetrics)
    ├── datalab.py (DataLabQualityMetrics)
    ├── trend.py (TrendQualityMetrics)
    ├── shopping_insight.py
    └── category.py
```

### 6️⃣ **Config & Utils** (인프라)
```python
config/ (기존)
├── 📦 apis/
│   └── naver_api.yaml        # API 설정
├── 📦 mapping/
│   └── category_map.json     # 카테고리 매핑
└── 📦 expansion/
    └── *.json                 # 확산 설정들

utils/common/ (기존)
├── logging_utils.py          # 로깅
├── path_manager.py           # 경로 관리
├── config_loader.py          # 설정 로더
├── file_utils.py             # 파일 처리
└── date_utils.py             # 날짜 처리
```

## 🔄 데이터 흐름도

```
사용자 요청
    │
    ▼
NaverBaseCollector.collect_by_keyword()
    │
    ├─► ExpansionManager.detect_expansion_type()
    │       └─► 확산 타입 판별 (일반/성분/키워드)
    │
    ├─► create_standard_metadata()
    │       └─► 표준 메타데이터 생성
    │
    ├─► Orchestrator.search_all()
    │       │
    │       ├─► WebAPI.search()
    │       ├─► BlogAPI.search()
    │       ├─► ShoppingAPI.search()
    │       ├─► NewsAPI.search()
    │       ├─► DataLabAPI.search()
    │       ├─► TrendAPI.search()
    │       ├─► ShoppingInsightAPI.search()
    │       └─► CategoryAPI.search()
    │               │
    │               └─► 각 API는 BaseNaverAPI 상속
    │                       │
    │                       └─► APIs_utils 활용
    │
    ├─► ExpansionManager.enrich_metadata()
    │       └─► 메타데이터 보강
    │
    ├─► 3단계 검증
    │   ├─► APIs_utils 검증
    │   ├─► 필수 필드 검증
    │   └─► 품질 점수 검증
    │
    ├─► HealthMonitor.record_call()
    │       └─► 통계 기록
    │
    └─► PathManager로 저장
            └─► data/naver/integrated/
```

## 📈 개선 효과 시각화

### 코드량 비교
```
구 버전:  ████████████████████████████████ 1,386줄
신 버전:  ██████                             257줄
          81% 감소 ↓
```

### 의존성 비교
```
구 버전:  30+ 개별 파일 직접 의존 (복잡)
신 버전:  10개 매니저 통한 간접 의존 (단순)
          67% 감소 ↓
```

### APIs_utils 활용도
```
구 버전:  ██         10%
신 버전:  ████████████████████ 100%
          10배 향상 ↑
```

## 🎯 핵심 개선 포인트

### ✅ 새로 만든 것 (638-639)
- BaseNaverAPI (템플릿 패턴)
- 8개 Core APIs (BaseNaverAPI 상속)
- 4개 Managers (통합 관리)
- StandardMetadata (표준화)
- QualityMetrics (품질 평가)

### ✅ 100% 활용하는 것
- APIs_utils (기존 10% → 100%)
- optimizers (캐싱, 배치, 제한)
- schemas (검증, 스키마)
- validators (응답 검증)

### ✅ 그대로 유지하는 것
- config/ (설정 파일들)
- utils/common/ (공통 유틸)
- 데이터 저장 구조
- 로깅 체계

## 🚀 사용 가이드

### 기본 사용법
```python
from naver_base_collector import NaverBaseCollector

# 초기화
collector = NaverBaseCollector()

# 키워드 수집
result = collector.collect_by_keyword("비타민")

# 결과 구조
{
    'keyword': '비타민',
    'expansion_type': 'ingredient',  # 성분확산 감지
    'data': {
        'web': {...},
        'blog': {...},
        'shopping': {...},
        # ... 8개 API 결과
    },
    'metadata': {...},
    'save_path': 'data/naver/integrated/비타민_20250825_123456.json'
}
```

### 통계 확인
```python
stats = collector.get_stats()
# orchestrator 통계, health 모니터링, collector 정보
```

## 📝 Notes

1. **NaverHistoricalCollector**는 독립적으로 운영 (1회성)
2. **모든 API는 BaseNaverAPI 상속 필수**
3. **APIs_utils는 모든 컴포넌트에서 공통 사용**
4. **Config는 utils_manager 통해서만 접근**
5. **3단계 검증은 자동으로 적용됨**
