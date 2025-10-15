# 네이버 매핑 모듈 설계 지침

## 1. 목적 및 개요

본 문서는 구매대행분석 프로젝트의 네이버 매핑 모듈 설계 지침을 제공합니다. 매핑 모듈은 네이버 설정 파일(D:\구매대행분석\config\mapping\naver\)과 1대1로 대응하는 구조로 설계되며, 데이터-카테고리 매핑 및 플랫폼 간 매핑을 효율적으로 처리하기 위한 목적을 가집니다.

### 1.1 주요 목표

- **1대1 대응 원칙**: 각 설정 파일에 대응하는 전용 모듈 구현
- **책임 분리**: 각 모듈이 명확한 단일 책임을 가지도록 설계
- **중복 방지**: 기존 카테고리 모듈과의 중복 없이 기능 확장
- **확장성 확보**: 새로운 매핑 유형이나 기능 추가에 유연한 구조
- **일관성 유지**: 표준화된 인터페이스와 패턴 적용

### 1.2 배경 및 필요성

네이버 플랫폼 설정 파일들은 다음과 같은 특성을 가집니다:

- 각 파일이 고유한 역할과 책임 보유
- 구조적 특성이 각기 다름 (신뢰도 점수, API 파라미터, 인구통계 등)
- 파일 간 상호 참조와 연관성 존재
- 향후 확장 및 유지보수를 고려한 설계 필요

이러한 특성을 고려할 때, 1대1 매핑 모듈 구조가 가장 효과적인 접근법이라 판단됩니다.

## 2. 디렉토리 구조

```
D:\구매대행분석\src\collectors\base_collectors\naver\modules\mapping\
├── __init__.py                 # 패키지 초기화 및 공개 인터페이스
├── mapping_manager.py          # 매핑 관리 중앙 컴포넌트
├── category_mapper.py          # naver_categories.json 처리
├── hierarchy_manager.py        # naver_category_hierarchy.json 처리
├── cross_platform_mapper.py    # naver_category_mapping.json 처리
├── demographics_mapper.py      # naver_demographics.json 처리 
├── price_range_mapper.py       # naver_price_ranges.json 처리
├── search_config_provider.py   # naver_search_config.json 처리
├── category_enhancer.py        # naver_category_enhancement.json 처리
├── search_optimizer.py         # naver_search_optimization.json 처리
├── settings_provider.py        # naver_settings.json 처리
└── utils/                      # 매핑 전용 유틸리티
    ├── __init__.py
    ├── mapping_cache.py        # 매핑 전용 캐싱 메커니즘
    └── confidence_calculator.py # 매핑 신뢰도 계산 로직
```

## 3. 모듈별 책임 및 역할

### 3.1 mapping_manager.py

**목적**: 매핑 시스템 중앙 관리 컴포넌트

**주요 책임**:
- 모든 매핑 모듈의 통합 인터페이스 제공
- 매핑 모듈 간 조율 및 상호작용 관리
- 외부 시스템(미디에이터 등)과의 단일 접점 역할

**주요 기능**:
- 매핑 모듈 초기화 및 설정
- 통합 인터페이스 메서드 제공
- 모듈 간 데이터 변환 및 전달

**설계 패턴**: 퍼사드(Facade) 패턴, 싱글톤(Singleton) 패턴

### 3.2 category_mapper.py

**목적**: 데이터와 네이버 카테고리 간 매핑 처리

**대응 설정 파일**: `naver_categories.json`

**주요 책임**:
- 텍스트/키워드 기반 카테고리 할당
- 카테고리 검색 및 조회
- 카테고리 메타데이터 관리

**주요 기능**:
- `assign_category(data)`: 데이터 분석하여 카테고리 할당
- `search_by_keywords(keywords)`: 키워드로 카테고리 검색
- `get_category_metadata(category_id)`: 카테고리 메타데이터 조회

**기존 카테고리 모듈과의 협력**:
- 카테고리 기본 정보는 기존 카테고리 매니저에서 가져옴
- 매핑 관련 로직만 구현하여 중복 최소화

### 3.3 hierarchy_manager.py

**목적**: 카테고리 계층 구조 관리

**대응 설정 파일**: `naver_category_hierarchy.json`

**주요 책임**:
- 카테고리 계층 구조 구축 및 탐색
- 상위/하위 카테고리 관계 관리
- 계층 경로 및 깊이 처리

**주요 기능**:
- `get_parent_category(category_id)`: 상위 카테고리 조회
- `get_subcategories(category_id)`: 하위 카테고리 목록 조회
- `get_full_path(category_id)`: 루트부터 현재까지 전체 경로 조회
- `get_siblings(category_id)`: 동일 부모를 가진 형제 카테고리 조회

### 3.4 cross_platform_mapper.py

**목적**: 네이버와 타 플랫폼 간 카테고리 매핑

**대응 설정 파일**: `naver_category_mapping.json`

**주요 책임**:
- 네이버↔카카오 카테고리 매핑
- 네이버↔구글 카테고리 매핑
- 매핑 신뢰도 관리

**주요 기능**:
- `map_to_platform(naver_id, platform)`: 네이버→타 플랫폼 매핑
- `map_from_platform(platform_id, platform)`: 타 플랫폼→네이버 매핑
- `get_mapping_confidence(naver_id, platform)`: 매핑 신뢰도 조회
- `find_best_mapping(naver_id, platform_list)`: 최적 매핑 찾기

### 3.5 demographics_mapper.py

**목적**: 카테고리별 인구통계 정보 매핑

**대응 설정 파일**: `naver_demographics.json`

**주요 책임**:
- 카테고리별 타겟 인구통계 정보 관리
- 연령 및 성별 코드 변환
- 인구통계 기반 검색 최적화

**주요 기능**:
- `get_target_demographics(category_id)`: 카테고리 타겟 인구통계 조회
- `convert_age_to_code(age_group)`: 연령대를 API 코드로 변환
- `convert_gender_to_code(gender)`: 성별을 API 코드로 변환
- `get_advanced_metrics(category_id)`: 고급 인구통계 지표 조회

### 3.6 price_range_mapper.py

**목적**: 카테고리별 가격대 정보 매핑

**대응 설정 파일**: `naver_price_ranges.json`

**주요 책임**:
- 카테고리별 가격 범위 관리
- 가격대 분류 및 필터링 제공
- 가격 추세 정보 관리

**주요 기능**:
- `get_price_range(category_id)`: 카테고리 가격 범위 조회
- `classify_price_tier(category_id, price)`: 가격을 등급으로 분류(저가/중가/고가)
- `get_price_trend(category_id)`: 가격 추세 정보 조회
- `get_min_max_price(category_id)`: 최소/최대 가격 조회

### 3.7 search_config_provider.py

**목적**: 카테고리별 최적화된 검색 설정 제공

**대응 설정 파일**: `naver_search_config.json`

**주요 책임**:
- 카테고리별 최적 검색 파라미터 관리
- 검색 정렬, 필터, 표시 개수 등 구성
- API 요청 최적화 설정 제공

**주요 기능**:
- `get_search_config(category_id)`: 카테고리 검색 설정 조회
- `get_api_parameters(category_id)`: API 요청 파라미터 구성
- `get_sort_option(category_id)`: 최적 정렬 옵션 조회
- `get_item_count(category_id)`: 최적 표시 개수 조회
- `get_advanced_options(category_id)`: 고급 검색 옵션 조회

### 3.8 category_enhancer.py

**목적**: 카테고리 분류 정확도 향상

**대응 설정 파일**: `naver_category_enhancement.json`

**주요 책임**:
- 카테고리 분류 정확도 향상을 위한 보조 기능
- 키워드 가중치 관리
- 컨텍스트 기반 분류 개선

**주요 기능**:
- `enhance_category_detection(data, candidates)`: 카테고리 분류 개선
- `get_keyword_weights(category_id)`: 키워드 가중치 조회
- `analyze_context(data)`: 데이터 컨텍스트 분석
- `rerank_categories(candidates, context)`: 컨텍스트 기반 순위 재조정

### 3.9 search_optimizer.py

**목적**: 검색 최적화 설정 관리

**대응 설정 파일**: `naver_search_optimization.json`

**주요 책임**:
- 검색 쿼리 최적화
- 검색 구문 생성 및 변환
- 검색 결과 필터링 규칙 관리

**주요 기능**:
- `optimize_query(query, category_id)`: 카테고리별 검색어 최적화
- `generate_search_syntax(terms, options)`: 검색 구문 생성
- `apply_filters(results, category_id)`: 검색 결과 필터링
- `get_exclusion_rules(category_id)`: 제외 규칙 조회

### 3.10 settings_provider.py

**목적**: 네이버 API 및 기본 설정 관리

**대응 설정 파일**: `naver_settings.json`

**주요 책임**:
- 네이버 API 연결 설정 관리
- 기본 요청 설정 제공
- 네이버 플랫폼 특화 설정 관리

**주요 기능**:
- `get_api_settings()`: API 연결 설정 조회
- `get_request_limits()`: API 요청 제한 조회
- `get_endpoint(endpoint_name)`: API 엔드포인트 URL 조회
- `get_platform_settings()`: 네이버 플랫폼 특화 설정 조회

### 3.11 utils/mapping_cache.py

**목적**: 매핑 전용 캐싱 메커니즘

**주요 책임**:
- 매핑 결과 캐싱 관리
- 캐시 무효화 및 업데이트
- 메모리 사용 최적화

**주요 기능**:
- `set(key, value)`: 캐시 항목 설정
- `get(key)`: 캐시 항목 조회
- `invalidate(key)`: 특정 캐시 항목 무효화
- `clear()`: 모든 캐시 초기화
- `resize(max_size)`: 캐시 크기 조정

### 3.12 utils/confidence_calculator.py

**목적**: 매핑 신뢰도 계산 로직

**주요 책임**:
- 다양한 매핑에 대한 신뢰도 점수 계산
- 신뢰도 임계값 관리
- 신뢰도 기반 필터링 제공

**주요 기능**:
- `calculate_mapping_confidence(source, target)`: 매핑 신뢰도 계산
- `is_reliable_mapping(confidence)`: 신뢰도 적합성 판단
- `compare_confidences(conf1, conf2)`: 신뢰도 비교
- `adjust_confidence(base_conf, factors)`: 컨텍스트 기반 신뢰도 조정

## 4. 모듈 간 상호작용

### 4.1 매핑 매니저를 통한 중앙화된 접근

```python
# 사용 예시
from naver.modules.mapping import MappingManager

mapping_manager = MappingManager()

# 데이터를 카테고리에 매핑
category_info = mapping_manager.categorize_data(data)

# 플랫폼 간 매핑
kakao_id = mapping_manager.get_platform_equivalent(naver_id, 'kakao')

# 검색 설정 획득
search_config = mapping_manager.get_search_config(category_id)
```

### 4.2 기존 카테고리 모듈과의 협력

```python
# mapping_manager.py 내부 구현 예시
def __init__(self):
    # 기존 카테고리 매니저 참조
    from ..category.naver_category_manager import NaverCategoryManager
    self.category_manager = NaverCategoryManager()
    
    # 매핑 모듈 초기화 - 카테고리 매니저 의존성 주입
    self.category_mapper = CategoryMapper(self.category_manager)
    self.hierarchy_manager = HierarchyManager(self.category_manager)
    # 기타 모듈...
```

### 4.3 네이버 미디에이터와의 통합

```python
# naver_mediator.py 예시
def __init__(self):
    # 필요한 모듈 초기화
    self.category_manager = self._init_category_manager()
    self.mapping_manager = self._init_mapping_manager()
    self.api_client = self._init_api_client()
    
def get_category_with_cross_platform_data(self, category_id):
    """카테고리 정보와 플랫폼 간 매핑 정보 통합 제공"""
    return self.mapping_manager.get_category_with_metadata(category_id)
```

## 5. 구현 가이드라인

### 5.1 코드 스타일 및 패턴

- **일관된 네이밍 컨벤션**: 
  - 클래스: PascalCase (CategoryMapper)
  - 메서드/함수: snake_case (get_category_info)
  - 상수: UPPER_SNAKE_CASE (MAX_CACHE_SIZE)

- **문서화**:
  - 모든 클래스와 공개 메서드에 docstring 제공
  - 매개변수, 반환값, 예외 정보 포함
  - 복잡한 로직에는 인라인 주석 추가

- **설계 패턴**:
  - 싱글톤: 매핑 매니저, 캐시 관리자 등
  - 전략: 다양한 매핑 알고리즘에 적용
  - 데코레이터: 캐싱, 로깅 등 횡단 관심사 처리
  - 팩토리: 다양한 매퍼 인스턴스 생성

### 5.2 오류 처리

- **명확한 예외 계층**:
  ```python
  class MappingError(Exception): pass
  class CategoryNotFoundError(MappingError): pass
  class InvalidMappingError(MappingError): pass
  class ConfigurationError(MappingError): pass
  ```

- **방어적 프로그래밍**:
  - 입력 검증 철저히 수행
  - 기본값 및 폴백 메커니즘 제공
  - 경계 조건 테스트

- **로깅**:
  - utils/common/logging_utils.py 활용
  - 적절한 로그 레벨 사용 (INFO, WARNING, ERROR)
  - 충분한 컨텍스트 정보 포함

### 5.3 캐싱 전략

- **다층 캐싱**:
  - 인메모리 캐시: 자주 접근하는 매핑 정보
  - 파일 캐시: 대용량 매핑 데이터

- **캐시 무효화 정책**:
  - 시간 기반: TTL (Time To Live) 설정
  - 이벤트 기반: 설정 파일 변경 시 무효화
  - 용량 기반: LRU (Least Recently Used) 정책

- **최적화 기법**:
  - 지연 로딩: 필요 시점에 데이터 로드
  - 사전 계산: 자주 사용되는 결과 미리 계산
  - 부분 업데이트: 전체가 아닌 변경된 부분만 갱신

### 5.4 설정 파일 로딩

```python
def load_config(self, config_name):
    """설정 파일 로드 - 공통 유틸리티 사용"""
    from utils.common.config_loader import load_config
    from utils.common.path_manager import get_path_manager
    
    path_manager = get_path_manager()
    config_path = path_manager.get_path(f'naver_{config_name}_config')
    
    return load_config(config_path)
```

## 6. 확장 및 유지보수 지침

### 6.1 새로운 매핑 유형 추가

1. 해당 설정 파일 생성 (D:\구매대행분석\config\mapping\naver\)
2. 대응하는 매핑 모듈 생성
3. 매핑 매니저에 새 모듈 등록
4. 통합 인터페이스 메서드 추가

### 6.2 모듈 업데이트 절차

1. 설정 파일 변경 사항 확인
2. 해당 모듈 수정
3. 단위 테스트 실행
4. 매핑 매니저 통합 테스트
5. 버전 정보 업데이트

### 6.3 설정 변경 감지 및 적용

```python
def reload_if_changed(self, config_name):
    """설정 파일 변경 시 리로드"""
    current_timestamp = os.path.getmtime(self.config_path)
    if current_timestamp > self.last_loaded_timestamp:
        self.config = self.load_config(config_name)
        self.last_loaded_timestamp = current_timestamp
        self.cache.clear()  # 캐시 초기화
        return True
    return False
```

### 6.4 테스트 전략

- **단위 테스트**:
  - 각 매핑 모듈별 테스트 케이스 작성
  - 설정 파일 변경에 따른 영향 테스트

- **통합 테스트**:
  - 매핑 매니저를 통한 전체 기능 테스트
  - 카테고리 모듈과의 협력 테스트

- **성능 테스트**:
  - 대용량 데이터 처리 시 성능 측정
  - 캐싱 효과 검증

## 7. 구현 우선순위 및 단계

### 7.1 1단계: 핵심 모듈

1. mapping_manager.py
2. category_mapper.py
3. cross_platform_mapper.py
4. utils/mapping_cache.py

### 7.2 2단계: 검색 관련 모듈

1. search_config_provider.py
2. search_optimizer.py

### 7.3 3단계: 메타데이터 모듈

1. demographics_mapper.py
2. price_range_mapper.py

### 7.4 4단계: 보조 및 향상 모듈

1. hierarchy_manager.py
2. category_enhancer.py
3. settings_provider.py
4. utils/confidence_calculator.py

## 8. 결론

본 설계 지침은 네이버 매핑 모듈의 1대1 대응 구조에 대한 상세한 안내를 제공합니다. 각 설정 파일에 대응하는 전용 모듈을 구현하고, 기존 카테고리 모듈과 효과적으로 협력하는 구조를 통해 유지보수성과 확장성이 뛰어난 시스템을 구축할 수 있습니다.

이 설계는 대화가 중단되더라도 독립적으로 구현을 진행할 수 있도록 충분한 상세 정보를 포함하고 있습니다. 각 모듈의 명확한 책임과 인터페이스 정의를 통해 일관성 있는 구현이 가능할 것입니다.
