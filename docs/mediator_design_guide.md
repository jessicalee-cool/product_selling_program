# 네이버 중재자(Mediator) 모듈 설계 지침서

## 1. 개요

### 1.1 목적
이 문서는 `D:\구매대행분석\src\collectors\base_collectors\naver\mediator` 모듈의 설계 원칙, 구조, 책임 분배를 정의합니다. 중재자 패턴의 효과적인 적용과 기능 분산을 통한 유지보수성 향상을 목표로 합니다.

### 1.2 배경
중재자 모듈은 네이버 기본 수집기의 핵심 컴포넌트로서 카테고리 매니저, 매핑 매니저 등의 서비스 간 통신을 조정합니다. 그러나 모듈이 발전하면서 다양한 책임이 추가되어 "신 객체(God Object)" 안티패턴 징후가 나타났습니다. 이 설계 지침은 책임을 적절히 분산하면서도 불필요한 복잡성은 피하기 위한 전략을 제시합니다.

### 1.3 핵심 원칙
- **단일 책임 원칙**: 각 컴포넌트는 명확한, 단일 책임을 가집니다.
- **관심사 분리**: 라우팅, 컨텍스트 관리, 오류 처리, 검증 등의 관심사를 분리합니다.
- **균형 잡힌 모듈화**: 과도한 분리는 피하고 관련 기능은 함께 유지합니다.
- **외부 인터페이스 안정성**: 내부 구조 변경이 외부 API에 영향을 미치지 않습니다.
- **코드 재사용**: 기존 유틸리티와 인프라를 최대한 활용합니다.

## 2. 중재자 모듈 구조

### 2.1 디렉토리 구조
```
D:\구매대행분석\src\collectors\base_collectors\naver\mediator\
├── __init__.py                  # 진입점 및 싱글톤 인스턴스 제공
├── naver_mediator.py            # 중재자 핵심 로직 (간소화)
├── context_system.py            # 컨텍스트 관리와 학습 시스템
├── error_handler.py             # 오류 처리 및 안전한 실행
└── validation_system.py         # 요청 및 응답 검증 시스템
```

### 2.2 분리 정책의 목적과 의도
1. **코드 응집성 향상**: 관련 기능은 함께 유지하여 이해하기 쉽게 합니다.
2. **테스트 용이성**: 작은 컴포넌트는 독립적으로 테스트하기 쉽습니다.
3. **책임 명확화**: 각 파일이 담당하는 책임 범위를 명확히 합니다.
4. **확장성 개선**: 단일 책임을 가진 컴포넌트는 수정 없이 확장이 용이합니다.
5. **과도한 분리 방지**: 불필요한 복잡성과 탐색 어려움을 피합니다.

## 3. 주요 컴포넌트와 책임

### 3.1 naver_mediator.py
**주요 책임**: 외부 인터페이스 제공 및 요청 흐름 조정

이 파일은 중재자 패턴의 핵심을 구현하며, 다른 컴포넌트 간의 협력을 조정합니다. 주요 기능:
- 매니저 초기화 및 참조
- 요청 라우팅 (RequestRouter 포함)
- 매니저 간 작업 위임

```python
class RequestRouter:
    """요청 유형에 따른 라우팅 책임"""
    def route_request(self, request_type, parameters):
        # 매니저 유형, 메서드, 처리된 파라미터 반환
        pass

class NaverMediator:
    """네이버 카테고리 및 매핑 작업을 조정하는 중재자"""
    def __init__(self, category_manager=None, mapping_manager=None, config=None):
        # 매니저 및 컴포넌트 초기화
        # 다른 시스템(컨텍스트, 오류 처리, 검증) 참조
        pass
        
    def process_request(self, request_type, parameters):
        """주요 요청 처리 및 조정 메서드"""
        # 1. 검증
        # 2. 최적화
        # 3. 라우팅
        # 4. 위임
        # 5. 결과 처리
        pass
```

### 3.2 context_system.py
**주요 책임**: 컨텍스트 관리 및 학습 기반 최적화

이 컴포넌트는 사용 패턴을 학습하고 요청을 최적화하는 시스템입니다:
- 컨텍스트 저장/로드
- 최적 전략 선택
- 학습 기반 파라미터 최적화

```python
class ContextSystem:
    """컨텍스트 관리 및 학습 시스템"""
    def __init__(self, context_path=None):
        # 컨텍스트 초기화
        pass
        
    def optimize_request(self, request_type, parameters):
        """컨텍스트 기반 요청 최적화"""
        pass
        
    def update_context(self, request_type, parameters, success, result=None):
        """컨텍스트 업데이트 및 학습"""
        pass
```

### 3.3 error_handler.py
**주요 책임**: 오류 처리 및 안전한 실행 보장

이 컴포넌트는 기존의 오류 처리 유틸리티(`D:\구매대행분석\src\collectors\base_collectors\naver\utils\errors\handlers`)를 래핑하여 중재자 맥락에 맞게 제공합니다:
- 기존 유틸리티를 통한 함수의 안전한 실행
- 오류 컨텍스트 수집 및 관리
- 재시도 전략 적용

```python
# 기존 오류 처리 유틸리티 활용
from src.collectors.base_collectors.naver.utils.errors.handlers.base_collector_error_handler import (
    NaverAPIError, NaverQuotaExceededError, CollectorError, 
    BasicCollectorErrorContext, retry, safe_execute
)

class ErrorHandler:
    """오류 처리 래퍼 - 기존 유틸리티를 중재자 맥락에 맞게 래핑"""
    def execute_safely(self, func, fallback=None, error_context=None):
        """안전한 함수 실행 - 기존 safe_execute 활용"""
        return safe_execute(func, fallback, error_context)
        
    def retry_with_fallback(self, primary_func, fallback_func, max_retries=3):
        """재시도 후 폴백 전략 - 기존 retry 메커니즘 활용"""
        # 기존 retry 기능 래핑
        retries = 0
        while retries < max_retries:
            try:
                return primary_func()
            except Exception as e:
                retries += 1
                # 재시도 로직...
        return fallback_func()
        
    def create_error_context(self, component, operation):
        """오류 컨텍스트 생성 - 기존 BasicCollectorErrorContext 활용"""
        return BasicCollectorErrorContext(component, operation)
```

### 3.4 validation_system.py
**주요 책임**: 요청 및 응답 데이터 검증

이 컴포넌트는 기존의 검증 유틸리티(`D:\구매대행분석\src\collectors\base_collectors\naver\utils\errors\validation`)를 래핑하여 중재자에 필요한 통합 검증 인터페이스를 제공합니다:
- 기존 검증 함수를 활용한 요청 파라미터 검증
- 기존 검증 함수를 활용한 응답 데이터 검증
- 요청 유형별 적절한 검증 함수 선택

```python
# 기존 검증 유틸리티 활용
from src.collectors.base_collectors.naver.utils.errors.validation.base_collector_validator import (
    validate_search_response, validate_shopping_response,
    validate_search_response_with_context, validate_basic_search_params,
    BasicCollectorValidationResult
)

class ValidationSystem:
    """검증 시스템 래퍼 - 기존 유틸리티를 중재자 맥락에 맞게 래핑"""
    def validate_request_params(self, request_type, parameters):
        """요청 파라미터 검증 - 요청 유형에 맞는 기존 검증 함수 호출"""
        if request_type == 'search':
            return validate_basic_search_params(parameters)
        elif request_type == 'map':
            # 매핑 파라미터 검증 함수 호출
            pass
        # 다른 유형 검증...
        return BasicCollectorValidationResult(valid=True)
        
    def validate_response(self, request_type, response, context=None):
        """응답 데이터 검증 - 응답 유형에 맞는 기존 검증 함수 호출"""
        if request_type == 'search':
            return validate_search_response_with_context(response, context)
        elif request_type == 'shop':
            return validate_shopping_response(response)
        # 다른 유형 검증...
        return BasicCollectorValidationResult(valid=True)
```

## 4. 구현 가이드라인

### 4.1 중재자 구현

중재자는 라우팅과 위임에 집중하고, 복잡한 로직은 다른 컴포넌트에 위임합니다:

```python
def process_request(self, request_type, parameters):
    """주요 요청 처리 메서드"""
    try:
        # 요청 파라미터 검증
        validation_result = self.validator.validate_request_params(request_type, parameters)
        if not validation_result.valid:
            return {"error": validation_result.message, "code": "INVALID_PARAMETERS"}
            
        # 컨텍스트 기반 최적화
        optimized_params = self.context_system.optimize_request(request_type, parameters)
        
        # 라우팅
        manager_type, method, params = self.router.route_request(request_type, optimized_params)
        
        # 매니저 위임 (안전한 실행)
        result = self.error_handler.execute_safely(
            lambda: self._delegate_to_manager(manager_type, method, params),
            error_context=self.error_handler.create_error_context("NaverMediator", "process_request")
        )
        
        # 응답 검증
        if result:
            response_validation = self.validator.validate_response(
                request_type, result, parameters
            )
            if not response_validation.valid:
                self.logger.warning(f"응답 검증 경고: {response_validation.message}")
        
        # 컨텍스트 업데이트
        self.context_system.update_context(request_type, parameters, bool(result), result)
        
        return result
        
    except Exception as e:
        self.logger.error(f"요청 처리 중 오류: {str(e)}", exc_info=True)
        return {"error": str(e), "code": "PROCESSING_ERROR"}
```

### 4.2 기존 유틸리티 활용 원칙

에러 처리 및 검증 모듈은 기존 유틸리티를 재사용하여 코드 중복을 방지합니다:

1. **기존 코드 래핑**: 
   - 새로운 구현보다는 기존 유틸리티 래핑을 우선
   - 기존 인터페이스를 중재자 맥락에 맞게 조정

2. **코드 재사용 장점**:
   - **일관성**: 네이버 수집기 전체에서 동일한 오류 처리 및 검증 패턴 유지
   - **유지보수성**: 기본 유틸리티가 개선되면 중재자도 자동으로 혜택 
   - **테스트 감소**: 이미 테스트된 코드를 활용하여 테스트 부담 감소

3. **임포트 예시**:
```python
# 오류 처리 유틸리티 임포트
from src.collectors.base_collectors.naver.utils.errors.handlers.base_collector_error_handler import (
    NaverAPIError, NaverQuotaExceededError, retry, safe_execute, BasicCollectorErrorContext
)

# 검증 유틸리티 임포트
from src.collectors.base_collectors.naver.utils.errors.validation.base_collector_validator import (
    validate_search_response, validate_basic_search_params, BasicCollectorValidationResult
)
```

### 4.3 컴포넌트 통합 패턴

컴포넌트 간 통합은 간단한 의존성 주입 방식을 사용합니다:

```python
# 중재자 클래스에서
def __init__(self, category_manager=None, mapping_manager=None, config=None):
    # ...
    
    # 컴포넌트 초기화
    self.router = RequestRouter()
    self.context_system = ContextSystem(self.config.get('context_path'))
    self.error_handler = ErrorHandler()
    self.validator = ValidationSystem()
    
    # ...
```

### 4.3 확장 가이드라인

새로운 기능 추가 시 고려사항:
1. **새 기능의 분류**: 어떤 컴포넌트에 속하는지 결정
2. **중복 기능 확인**: 유사한 기능이 다른 컴포넌트에 있는지 확인
3. **인터페이스 안정성**: 외부 API를 변경하지 않도록 주의
4. **컴포넌트 확장**: 기존 컴포넌트 확장이 적절한지 평가
5. **새 컴포넌트 추가**: 필요한 경우에만 신중하게 추가

## 5. 중재자와 외부 시스템 상호작용

### 5.1 카테고리 매니저와의 상호작용
중재자는 카테고리 매니저에 다음 작업을 위임합니다:
- 카테고리 검색
- 카테고리 정보 조회
- 계층별 카테고리 조회

### 5.2 매핑 매니저와의 상호작용
중재자는 매핑 매니저에 다음 작업을 위임합니다:
- 키워드-카테고리 매핑
- 다중 키워드 매핑
- 매핑 신뢰도 계산

### 5.3 복합 작업 처리
중재자의 핵심 가치 중 하나는 여러 매니저를 조합하는 복합 작업의 처리입니다:
- 검색 및 매핑 통합
- 결과 집계 및 순위 조정
- 전략 최적화 및 적용

## 6. 예제 시나리오

### 6.1 기본 검색 시나리오
```python
# 외부 코드
mediator = get_naver_mediator()
result = mediator.process_request('search', {'keyword': '노트북'})

# 내부 흐름
# 1. 검증 시스템: 파라미터 검증
# 2. 컨텍스트 시스템: 최적화 및 전략 선택
# 3. 요청 라우터: 'category', 'search_categories' 결정
# 4. 오류 핸들러: 안전한 실행으로 카테고리 매니저 호출
# 5. 검증 시스템: 응답 검증
# 6. 컨텍스트 시스템: 결과에 따른 컨텍스트 업데이트
```

### 6.2 오류 처리 시나리오
```python
# 외부 코드
mediator = get_naver_mediator()
result = mediator.process_request('map', {'keyword': ''})  # 빈 키워드

# 내부 흐름
# 1. 검증 시스템: 빈 키워드 감지, 검증 오류 반환
# 2. 중재자: 오류 응답 리턴 {"error": "키워드는 필수 항목입니다", "code": "INVALID_PARAMETERS"}
```

### 6.3 복합 작업 시나리오
```python
# 외부 코드
mediator = get_naver_mediator()
result = mediator.process_request('search_and_map', {'keyword': '아이패드'})

# 내부 흐름
# 1. 검증 시스템: 파라미터 검증
# 2. 컨텍스트 시스템: 학습된 최적 매핑 전략 선택
# 3. 요청 라우터: 'composite', 'search_and_map' 결정
# 4. 오류 핸들러: 병렬 처리로 검색 및 매핑 실행
# 5. 중재자: 검색 결과와 매핑 결과 통합
# 6. 검증 시스템: 통합 결과 검증
# 7. 컨텍스트 시스템: 결과에 따른 컨텍스트 업데이트 및 학습
```

## 7. 성능 및 확장성 고려사항

### 7.1 성능 최적화
- **지연 로딩**: 매니저 및 컴포넌트는 필요 시점에 초기화
- **캐싱 활용**: 매니저의 캐싱 시스템 활용
- **컨텍스트 최적화**: 학습된 전략으로 요청 효율성 향상

### 7.2 확장성 고려사항
- **새 매니저 추가**: 라우터에 새 매니저 유형 추가 가능
- **새 요청 유형**: 라우팅 로직에 새 요청 유형 추가
- **기능 확장**: 각 컴포넌트는 기존 인터페이스를 유지하며 확장 가능

### 7.3 이벤트 기반 확장 고려
향후 확장을 위한 이벤트 기반 아키텍처 전환 가능성:
- **이벤트 발행/구독**: 컴포넌트 간 직접 의존성 제거
- **비동기 처리**: 복잡한 작업의 비동기 처리
- **확장성**: 새 이벤트 유형 추가로 쉬운 확장

## 8. 결론

네이버 중재자 모듈의 설계는 단일 책임 원칙과 균형 잡힌 모듈화를 지향합니다. 중재자의 핵심 목적인 컴포넌트 간 상호작용 조정에 충실하면서도, 기능은 적절한 컴포넌트로 분산하여 유지보수성과 확장성을 확보합니다.

이 설계는 "신 객체" 안티패턴을 피하면서도 과도한 분리로 인한 복잡성은 최소화하는 균형점을 제시합니다. 모든 기능 변경과 확장은 여기에 제시된 원칙과 구조를 준수해야 합니다.
