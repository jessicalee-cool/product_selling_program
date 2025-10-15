# base_collector_validator.py

## 파일 정보
- **위치**: /src/collectors/base_collectors/naver/utils/errors/validation/base_collector_validator.py
- **역할**: 네이버 기본 수집기 전용 데이터 검증 모듈 (특화 계층)
- **담당자**: 네이버 수집기 팀

## 개요
`base_collector_validator.py`는 네이버 기본 수집기에 특화된 데이터 검증 기능을 제공하는 모듈입니다. 중간 계층의 네이버 데이터 검증 모듈(`utils/core/errors_utils/validation/naver/naver_data_validator.py`)을 확장하여 기본 수집기에만 필요한 특화된 검증 기능을 추가합니다. 이 모듈은 기본 수집기의 특정 데이터 구조와 요구사항에 맞게 설계된 검증 메커니즘을 제공합니다.

## 주요 구성 요소

### 기본 수집기 전용 검증 결과 클래스
- `BasicCollectorValidationResult`: 기본 수집기 전용 검증 결과 클래스
  - 경고 메시지 목록 관리
  - 검증 통계 정보 추적
  - 상세 정보 포함

### 특화 검증 함수
- `validate_basic_search_params`: 네이버 기본 검색 매개변수 검증
- `validate_basic_collector_cache`: 네이버 기본 수집기 캐시 데이터 검증
- `validate_search_response_with_context`: 검색 컨텍스트를 고려한 네이버 검색 응답 검증
- `validate_basic_collector_data_file`: 네이버 기본 수집기 데이터 파일 검증
- `validate_category_keyword_mapping`: 카테고리-키워드 매핑 검증
- `validate_collector_output_directory`: 수집기 출력 디렉토리 검증
- `validate_search_results_distribution`: 검색 결과 분포 검증

### 일괄 검증 기능
- `validate_all_search_results`: 모든 검색 결과 파일 일괄 검증
- `validate_naver_basic_collector_config`: 네이버 기본 수집기 설정 파일 검증

## 사용 패턴

### 기본 검증 예시
```python
from src.collectors.base_collectors.naver.utils.errors.validation.base_collector_validator import (
    validate_basic_search_params, BasicCollectorValidationResult
)

# 검색 매개변수 검증
params = {
    "query": "검색어",
    "display": 10,
    "start": 1,
    "sort": "sim"
}
result = validate_basic_search_params(params)

if result.valid:
    print(f"검증 성공: {result.message}")
    # 검색 수행
else:
    print(f"검증 실패: {result.message}")
    # 오류 처리
```

### 컨텍스트 기반 검증 예시
```python
from src.collectors.base_collectors.naver.utils.errors.validation.base_collector_validator import (
    validate_search_response_with_context
)

# 검색 컨텍스트를 고려한 검증
data = naver_api.search("검색어", category="BLOG")
result = validate_search_response_with_context(
    data,
    query="검색어",
    category="BLOG",
    min_relevance_score=0.3
)

if result.valid:
    print(f"검증 성공: {result.message}")
    # 경고 확인
    if result.warnings:
        for warning in result.warnings:
            print(f"주의: {warning}")
    # 통계 확인
    if "avg_relevance" in result.stats:
        print(f"평균 관련성 점수: {result.stats['avg_relevance']}")
else:
    print(f"검증 실패: {result.message}")
    # 오류 처리
```

### 출력 디렉토리 검증 예시
```python
from src.collectors.base_collectors.naver.utils.errors.validation.base_collector_validator import (
    validate_collector_output_directory
)

# 출력 디렉토리 검증
result = validate_collector_output_directory(
    "data/naver/blog",
    min_files=5,
    max_age_hours=24
)

if result.valid:
    print(f"출력 디렉토리 검증 성공: {result.message}")
    print(f"파일 수: {result.stats['file_count']}")
    print(f"평균 파일 수명: {result.stats['avg_file_age_hours']} 시간")
else:
    print(f"출력 디렉토리 검증 실패: {result.message}")
    # 오류 처리
```

### 일괄 검증 예시
```python
from src.collectors.base_collectors.naver.utils.errors.validation.base_collector_validator import (
    validate_all_search_results
)

# 모든 검색 결과 파일 일괄 검증
results = validate_all_search_results(
    "data/naver/search",
    detailed=True
)

# 결과 요약
valid_count = sum(1 for r in results.values() if r.valid)
total_count = len(results)
print(f"검증 완료: {valid_count}/{total_count} 파일 유효")

# 실패한 파일 목록
failed_files = [f for f, r in results.items() if not r.valid]
if failed_files:
    print("실패한 파일:")
    for file in failed_files:
        print(f" - {file}: {results[file].message}")
```

## 관리 포인트

### 유지보수 고려사항
1. **상위 계층 변경 대응**: 상위 계층 `naver_data_validator.py`가 변경될 경우 적절히 대응해야 합니다.

2. **검증 기준 일관성**: 검증 기준과 임계값(예: `min_relevance_score`)이 일관되게 유지되어야 합니다.

3. **캐시 검증 갱신**: 캐시 메커니즘이 변경될 경우 `validate_basic_collector_cache` 함수도 업데이트해야 합니다.

4. **관련성 알고리즘**: 검색 결과 관련성 계산 알고리즘(`validate_search_response_with_context` 내)이 네이버 검색 동작과 일치하도록 유지해야 합니다.

5. **경로 관리**: 출력 디렉토리 검증 시 사용되는 경로가 시스템 구성과 일치하도록 유지해야 합니다.

### 의존성 관리
- **상위 모듈 의존성**: 중간 계층 네이버 데이터 검증 모듈(`utils.core.errors_utils.validation.naver.naver_data_validator`)에 의존합니다.
- **관련 모듈 의존성**: 기본 수집기 오류 처리 모듈(`src.collectors.base_collectors.naver.utils.errors.errors.base_collector_error_handler`)과 함께 사용됩니다.
- **하위 모듈 의존성**: 네이버 기본 수집기(`naver_collector.py`)가 이 모듈에 의존합니다.

## 확장 가이드라인

### 새로운 검증 함수 추가
1. 기존 검증 함수의 패턴을 따르고 `BasicCollectorValidationResult` 객체를 반환
2. 통계 및 경고 메커니즘 활용
3. 상세한 검증 메시지 및 컨텍스트 정보 제공

### 새로운 검증 기준 추가
1. 기존 임계값 및 기준과 일관성 유지
2. 명확한 문서화 및 주석 제공
3. 경고와 오류 수준 적절히 구분

### 검증 결과 클래스 확장
1. `BasicCollectorValidationResult` 클래스에 새로운 속성이나 메서드 추가 시 호환성 유지
2. 상위 계층 `ValidationResult`와의 관계 고려
3. 메서드 체이닝 패턴 유지

## 관련 모듈
- **상위 모듈**: `utils.core.errors_utils.validation.naver.naver_data_validator`
- **동일 계층**: `src.collectors.base_collectors.naver.utils.errors.errors.base_collector_error_handler`
- **하위 모듈**: 없음

## 참고 사항
- 이 모듈은 네이버 기본 수집기 특화 데이터 검증에 집중하며, 상위 계층의 일반적인 네이버 데이터 검증 기능을 확장합니다.
- 검색 컨텍스트 기반 검증은 네이버 검색 API의 특성을 고려하여 설계되었으며, 검색 품질을 평가하는 데 유용합니다.
- `BasicCollectorValidationResult` 클래스는 기본 `ValidationResult`를 확장하여 통계 정보 추적 기능을 추가합니다.
- 모든 검증 함수는 일관된 인터페이스를 제공하여 수집기 코드와의 통합을 용이하게 합니다.
- 정기적인 검증 기준 검토 및 업데이트가 필요합니다.
