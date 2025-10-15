# base_collector_error_handler.py

## 파일 정보
- **위치**: /src/collectors/base_collectors/naver/utils/errors/handlers/base_collector_error_handler.py
- **역할**: 네이버 기본 수집기 전용 오류 처리 모듈 (특화 계층)
- **담당자**: 네이버 수집기 팀

## 개요
`base_collector_error_handler.py`는 네이버 기본 수집기에 특화된 오류 처리 기능을 제공하는 모듈입니다. 중간 계층의 네이버 오류 처리 모듈(`utils/core/errors_utils/errors/naver/naver_error_handler.py`)을 확장하여 기본 수집기에만 필요한 특화된 기능을 추가합니다. 이 모듈은 기본 수집기의 특정 상황과 요구사항에 맞게 설계된 오류 처리 메커니즘을 제공합니다.

## 주요 구성 요소

### 기본 수집기 특화 예외 클래스
- `NaverBasicSearchError`: 네이버 기본 검색 수집기 특화 오류
- `NaverKeywordAnalysisError`: 네이버 키워드 분석 관련 오류
- `NaverCategorySearchError`: 네이버 카테고리 검색 관련 오류
- `NaverBasicCollectorConfigError`: 네이버 기본 수집기 설정 오류

### 특화 오류 처리 함수
- `process_basic_collector_error`: 네이버 기본 수집기 응답에서 오류를 감지하고 적절한 예외를 생성
- `retry_with_category_fallback`: 카테고리 폴백 전략이 포함된 재시도 데코레이터
- `validate_basic_collector_config`: 네이버 기본 수집기 설정 유효성 검증
- `safe_category_lookup`: 카테고리 ID를 안전하게 조회

### 오류 컨텍스트 관리
- `BasicCollectorErrorContext`: 네이버 기본 수집기 오류 컨텍스트 관리 클래스
  - 컨텍스트 정보 수집 및 로깅
  - 오류 진단 및 디버깅 지원
  - 오류 컨텍스트 저장 기능

## 사용 패턴

### 오류 처리 예시
```python
from src.collectors.base_collectors.naver.utils.errors.handlers.base_collector_error_handler import (
    process_basic_collector_error, NaverBasicSearchError
)

# API 응답에서 오류 감지
response = naver_api.search("검색어", category="BLOG")
error = process_basic_collector_error(
    response, 
    endpoint="search", 
    context={"query": "검색어", "category": "BLOG", "min_results": 5}
)

if error:
    # 오류 처리
    print(f"오류 발생: {error}")
    # 적절한 복구 전략 수행
```

### 카테고리 폴백 재시도 예시
```python
from src.collectors.base_collectors.naver.utils.errors.handlers.base_collector_error_handler import (
    retry_with_category_fallback
)

@retry_with_category_fallback(
    max_attempts=2,
    fallback_categories=["ALL", "BOOK", "SHOP"]
)
def search_with_category(keyword, category="BLOG"):
    return naver_api.search(keyword, category=category)

# 사용 예
# BLOG 카테고리 검색 실패 시 ALL, BOOK, SHOP 순으로 시도
results = search_with_category("검색어")
```

### 오류 컨텍스트 관리 예시
```python
from src.collectors.base_collectors.naver.utils.errors.handlers.base_collector_error_handler import (
    BasicCollectorErrorContext
)

# 컨텍스트 관리자를 사용한 작업 수행
with BasicCollectorErrorContext("BlogCollector", "fetch_posts") as context:
    # 컨텍스트에 매개변수 추가
    context.add_parameter("keyword", "검색어")
    context.add_parameter("category", "BLOG")
    
    # API 호출 정보 추가
    context.add_api_call("search", "GET")
    
    # 작업 수행 (오류 발생 시 컨텍스트에 자동 기록)
    response = naver_api.search("검색어", category="BLOG")
    # 결과 처리
```

## 관리 포인트

### 유지보수 고려사항
1. **상위 계층 변경 대응**: 상위 계층 `naver_error_handler.py`가 변경될 경우 적절히 대응해야 합니다.

2. **오류 컨텍스트 저장 경로**: 오류 컨텍스트를 저장하는 경로(`logs/errors/naver/basic_collector`)가 올바르게, 관리되어야 합니다.

3. **카테고리 폴백 전략**: 실패 시 대체 카테고리를 사용하는 폴백 전략이 최신 API 동작과 일치하도록 유지해야 합니다.

4. **설정 검증 로직**: 수집기 설정 구조가 변경될 경우 `validate_basic_collector_config` 함수도 업데이트해야 합니다.

5. **오류 로깅 일관성**: 오류 메시지와 로깅 형식을 일관되게 유지해야 합니다.

### 의존성 관리
- **상위 모듈 의존성**: 중간 계층 네이버 오류 처리 모듈(`utils.core.errors_utils.errors.naver`)에 의존합니다.
- **하위 모듈 의존성**: 네이버 기본 수집기(`naver_collector.py`)가 이 모듈에 의존합니다.

## 확장 가이드라인

### 새로운 예외 클래스 추가
1. 적절한 상위 예외 클래스 선택 및 상속
2. 기본 수집기 특화 속성 및 컨텍스트 정보 포함
3. 명확한 오류 메시지 형식 유지

### 새로운 오류 처리 전략 추가
1. 기존 함수와 일관된 인터페이스 사용
2. 상세한 문서화 및 예제 제공
3. 오류 로깅 및 컨텍스트 저장 메커니즘 활용

### 카테고리 폴백 전략 확장
1. 상황별 최적의 폴백 카테고리 목록 구성
2. 재시도 간격 및 횟수 최적화
3. 결과 품질 검증 로직 추가

## 관련 모듈
- **상위 모듈**: `utils.core.errors_utils.errors.naver.naver_error_handler`
- **동일 계층**: `src.collectors.base_collectors.naver.utils.errors.validation.base_collector_validator`
- **하위 모듈**: 없음

## 참고 사항
- 이 모듈은 네이버 기본 수집기 특화 오류 처리에 집중하며, 상위 계층의 일반적인 네이버 오류 처리 기능을 확장합니다.
- 오류 컨텍스트 관리 및 저장 기능을 통해 디버깅 효율성을 크게 향상시킵니다.
- 카테고리 폴백 전략은 네이버 검색 API의 특성을 고려하여 설계되었으며, 검색 성공률을 높이는 데 기여합니다.
- 네이버 API 변경에 따른 오류 패턴 변화에 주기적으로 대응해야 합니다.
