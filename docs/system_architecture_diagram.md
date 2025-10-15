# 구매대행분석 프로젝트 구조도 및 파일 관계도

## 1. 전체 디렉토리 구조

```
D:\구매대행분석\
├── config/
│   ├── apis/                    # API 키 및 설정
│   │   ├── naver/
│   │   ├── kakao/
│   │   └── claude/
│   │
│   ├── paths/                   ⭐ [중앙 설정 관리]
│   │   ├── search_trend_config.json      # 메인 매니저 (중앙 통제)
│   │   ├── advanced_settings.json        # 고급 분석 설정 (새로 추가)
│   │   ├── ingredient_loader.py          # 성분 DB 로더
│   │   ├── integrated_config_loader.py   # 통합 로더 (새로 추가)
│   │   └── ingredients/                  # 성분 DB 폴더
│   │       ├── cosmetics.json           # 화장품 성분 (200개+)
│   │       ├── health_supplements.json   # 건강기능식품 성분 (200개+)
│   │       ├── herbs_foods.json         # 약초/건강식품 재료 (200개+)
│   │       └── trends_2025.json         # 2025년 트렌드 키워드
│   │
│   ├── mapping/                 # 매핑 설정
│   │   ├── naver/
│   │   └── kakao/
│   │
│   └── logging/                 # 로깅 설정
│
├── src/
│   ├── collectors/              # 데이터 수집기
│   │   ├── base_collectors/     # 기본 수집기
│   │   │   ├── naver/
│   │   │   └── kakao/
│   │   ├── extended_collectors/ # 확장 수집기
│   │   └── integrated_collector.py
│   │
│   ├── extractors/              # 데이터 추출기
│   └── processors/              # 데이터 처리기
│
├── data/                        # 수집 데이터
├── logs/                        # 로그 파일
├── reports/                     # 분석 리포트
├── tests/                       # 테스트 스크립트
└── utils/                       # 유틸리티
```

## 2. 파일 간 관계도

```mermaid
graph TB
    %% 스타일 정의
    classDef mainFile fill:#ff9999,stroke:#333,stroke-width:3px
    classDef newFile fill:#99ff99,stroke:#333,stroke-width:3px
    classDef dbFile fill:#9999ff,stroke:#333,stroke-width:2px
    classDef collector fill:#ffcc99,stroke:#333,stroke-width:2px
    
    %% 메인 매니저
    A[search_trend_config.json]:::mainFile
    
    %% 새로 추가된 파일
    B[advanced_settings.json]:::newFile
    C[integrated_config_loader.py]:::newFile
    
    %% 기존 파일
    D[ingredient_loader.py]
    
    %% 성분 DB 파일들
    E[cosmetics.json]:::dbFile
    F[health_supplements.json]:::dbFile
    G[herbs_foods.json]:::dbFile
    H[trends_2025.json]:::dbFile
    
    %% 수집기들
    I[naver_collector]:::collector
    J[kakao_collector]:::collector
    K[integrated_collector]:::collector
    
    %% 관계 정의
    A -->|고급 설정 참조| B
    A -->|성분 DB 참조| D
    D -->|로드| E
    D -->|로드| F
    D -->|로드| G
    D -->|로드| H
    
    C -->|통합 관리| A
    C -->|통합 관리| B
    C -->|통합 관리| D
    
    I -->|설정 사용| C
    J -->|설정 사용| C
    K -->|설정 사용| C
    
    %% 범례
    L[범례]
    L --> M[빨강: 메인 매니저]
    L --> N[초록: 새로 추가]
    L --> O[파랑: 성분 DB]
    L --> P[주황: 수집기]
```

## 3. 상세 관계 설명

### A. search_trend_config.json (메인 매니저) 🔴
```json
{
    "search_types": {...},           // 기본 검색 설정
    "data_sources": {...},           // 데이터 소스 설정
    "ingredient_modules": {...},     // 성분 DB 관리
    "advanced_settings": {           // 고급 설정 연결 (새로 추가)
        "enabled": true,
        "config_file": "./advanced_settings.json"
    }
}
```
- **역할**: 전체 시스템의 중앙 통제
- **관리 대상**: 
  - 6개 카테고리 검색 설정
  - 성분 DB 파일 경로
  - 고급 설정 연결

### B. advanced_settings.json (고급 설정) 🟢
```json
{
    "category_attributes": {...},     // 카테고리별 상세 속성
    "trend_analysis_settings": {...}, // 트렌드 분석 설정
    "collection_intervals": {...},    // 수집 주기 전략
    "alert_thresholds": {...}        // 알림 임계값
}
```
- **역할**: 고급 분석 기능 제공
- **새로운 기능**:
  - 카테고리별 세부 속성 관리
  - 시계열/상관관계 분석
  - 지능적 수집 전략
  - 실시간 알림 시스템

### C. integrated_config_loader.py (통합 로더) 🟢
```python
class IntegratedConfigLoader:
    def __init__(self):
        self.base_config = {}        # search_trend_config.json
        self.advanced_config = {}    # advanced_settings.json
        self.ingredient_loader = None # ingredient_loader
```
- **역할**: 모든 설정을 통합하여 제공
- **기능**:
  - 3개 설정 파일 통합 관리
  - 카테고리별 통합 설정 제공
  - 수집기에 필요한 모든 정보 제공

### D. ingredient_loader.py (성분 로더)
```python
class IngredientLoader:
    def load_module(self, module_name):
        # ingredients/ 폴더의 JSON 파일 로드
```
- **역할**: 성분 DB 동적 로드
- **관리 대상**: 4개 JSON 파일 (총 660개+ 성분/재료)

## 4. 데이터 흐름

```
1. 수집기 시작
   ↓
2. integrated_config_loader 호출
   ↓
3. 세 가지 설정 통합
   - search_trend_config.json (기본 설정)
   - advanced_settings.json (고급 분석)
   - ingredients/*.json (성분 DB)
   ↓
4. 카테고리별 최적화된 설정으로 데이터 수집
   ↓
5. 트렌드 분석 및 알림
```

## 5. 기존 파일과의 관계

### 변경 없이 그대로 사용:
- ✅ 모든 수집기 (naver, kakao 등)
- ✅ 기존 매핑 설정
- ✅ API 설정

### 업그레이드된 부분:
- ⬆️ search_trend_config.json (advanced_settings 연결 추가)
- 🆕 advanced_settings.json (새로 생성)
- 🆕 integrated_config_loader.py (새로 생성)

### 사용 예시:
```python
# 기존 방식 (여전히 작동)
from naver_trend_config_loader import load_trend_config

# 새로운 통합 방식 (더 많은 기능)
from integrated_config_loader import get_category_full_config
config = get_category_full_config("화장품")
```

## 6. 장점

1. **하위 호환성**: 기존 코드 그대로 작동
2. **점진적 업그레이드**: 필요한 부분만 새 기능 사용
3. **중앙 집중 관리**: search_trend_config.json이 모든 것을 통제
4. **모듈화**: 각 기능이 독립적으로 관리됨
