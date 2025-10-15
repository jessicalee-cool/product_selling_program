#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
네이버 기본 수집기 전용 오류 처리 모듈

이 모듈은 네이버 기본 수집기에 특화된 오류 처리 기능을 제공합니다.
외부 의존성 없이 네이버 기본 수집기를 위한 오류 처리 기능을 독자적으로 구현합니다.
"""

import os
import time
import json
import logging
import functools
import requests
import random
from typing import Any, Callable, Dict, List, Optional, Type, TypeVar, Union, Tuple

# 로깅 설정
logger = logging.getLogger(__name__)

# 함수 반환 타입
T = TypeVar('T')

# 기본 네이버 API 오류 클래스
class NaverAPIError(Exception):
    """네이버 API 기본 오류 클래스"""
    
    def __init__(self, message: str, query: Optional[str] = None, 
                 status_code: Optional[int] = None, response: Any = None, 
                 endpoint: str = "unknown"):
        """
        NaverAPIError 초기화
        
        Args:
            message: 오류 메시지
            query: 쿼리 문자열 (있는 경우)
            status_code: HTTP 상태 코드 (있는 경우)
            response: API 응답 객체 (있는 경우)
            endpoint: API 엔드포인트 (기본값: "unknown")
        """
        super().__init__(message)
        self.query = query
        self.status_code = status_code
        self.response = response
        self.endpoint = endpoint
        self.timestamp = time.time()
    
    def __str__(self) -> str:
        """문자열 표현 반환"""
        parts = [f"NaverAPIError: {super().__str__()}"]
        
        if self.endpoint != "unknown":
            parts.append(f"Endpoint: {self.endpoint}")
            
        if self.query:
            parts.append(f"Query: {self.query}")
            
        if self.status_code:
            parts.append(f"Status: {self.status_code}")
            
        return " | ".join(parts)

# 특정 API 오류 유형
class NaverQuotaExceededError(NaverAPIError):
    """API 할당량 초과 오류"""
    
    def __init__(self, message: str = "API 할당량 초과", 
                 query: Optional[str] = None, status_code: Optional[int] = None, 
                 response: Any = None, endpoint: str = "unknown", 
                 reset_time: Optional[float] = None):
        """
        NaverQuotaExceededError 초기화
        
        Args:
            message: 오류 메시지
            query: 쿼리 문자열 (있는 경우)
            status_code: HTTP 상태 코드 (있는 경우)
            response: API 응답 객체 (있는 경우)
            endpoint: API 엔드포인트
            reset_time: 할당량 초기화 시간 (Unix 타임스탬프)
        """
        super().__init__(message, query, status_code, response, endpoint)
        self.reset_time = reset_time
    
    def time_until_reset(self) -> Optional[float]:
        """
        할당량 초기화까지 남은 시간 (초)
        
        Returns:
            초기화 시간이 있으면 남은 시간(초), 없으면 None
        """
        if self.reset_time:
            return max(0, self.reset_time - time.time())
        return None
    
    def __str__(self) -> str:
        """문자열 표현 반환"""
        base = super().__str__()
        if self.reset_time:
            time_left = self.time_until_reset()
            if time_left:
                return f"{base} | Reset in: {time_left:.1f} seconds"
        return base

class NaverAuthError(NaverAPIError):
    """인증 관련 오류"""
    
    def __init__(self, message: str = "API 인증 오류", 
                 query: Optional[str] = None, status_code: Optional[int] = None, 
                 response: Any = None, endpoint: str = "unknown"):
        """
        NaverAuthError 초기화
        
        Args:
            message: 오류 메시지
            query: 쿼리 문자열 (있는 경우)
            status_code: HTTP 상태 코드 (있는 경우)
            response: API 응답 객체 (있는 경우)
            endpoint: API 엔드포인트
        """
        super().__init__(message, query, status_code, response, endpoint)

class NaverResponseParsingError(NaverAPIError):
    """응답 파싱 오류"""
    
    def __init__(self, message: str = "API 응답 파싱 오류", 
                 query: Optional[str] = None, status_code: Optional[int] = None, 
                 response: Any = None, endpoint: str = "unknown", 
                 parser_error: Optional[Exception] = None):
        """
        NaverResponseParsingError 초기화
        
        Args:
            message: 오류 메시지
            query: 쿼리 문자열 (있는 경우)
            status_code: HTTP 상태 코드 (있는 경우)
            response: API 응답 객체 (있는 경우)
            endpoint: API 엔드포인트
            parser_error: 원본 파서 오류 (있는 경우)
        """
        super().__init__(message, query, status_code, response, endpoint)
        self.parser_error = parser_error

# 기본 수집기 특화 예외 클래스
class NaverBasicSearchError(NaverAPIError):
    """네이버 기본 검색 수집기 특화 오류"""
    
    def __init__(self, message: str, query: Optional[str] = None, 
                category: Optional[str] = None, status_code: Optional[int] = None, 
                response: Any = None):
        """
        NaverBasicSearchError 초기화
        
        Args:
            message: 오류 메시지
            query: 오류가 발생한 검색 쿼리
            category: 검색 카테고리
            status_code: HTTP 상태 코드 (선택)
            response: API 응답 (선택)
        """
        super().__init__(message, query, status_code, response, endpoint="search")
        self.category = category

class NaverKeywordAnalysisError(NaverAPIError):
    """네이버 키워드 분석 관련 오류"""
    
    def __init__(self, message: str, keyword: Optional[str] = None, 
                status_code: Optional[int] = None, response: Any = None):
        """
        NaverKeywordAnalysisError 초기화
        
        Args:
            message: 오류 메시지
            keyword: 오류가 발생한 키워드
            status_code: HTTP 상태 코드 (선택)
            response: API 응답 (선택)
        """
        super().__init__(message, keyword, status_code, response, endpoint="keyword")
        self.keyword = keyword

class NaverCategorySearchError(NaverAPIError):
    """네이버 카테고리 검색 관련 오류"""
    
    def __init__(self, message: str, category_id: Optional[str] = None, 
                status_code: Optional[int] = None, response: Any = None):
        """
        NaverCategorySearchError 초기화
        
        Args:
            message: 오류 메시지
            category_id: 오류가 발생한 카테고리 ID
            status_code: HTTP 상태 코드 (선택)
            response: API 응답 (선택)
        """
        super().__init__(message, None, status_code, response, endpoint="category")
        self.category_id = category_id

class CollectorError(Exception):
    """네이버 수집기 기본 오류 클래스"""
    
    def __init__(self, message: str, collector_type: str = "unknown", 
                operation: Optional[str] = None, context: Optional[Dict[str, Any]] = None):
        """
        CollectorError 초기화
        
        Args:
            message: 오류 메시지
            collector_type: 수집기 유형 (base, extended, integrated 등)
            operation: 오류가 발생한 작업
            context: 추가 컨텍스트 정보
        """
        super().__init__(message)
        self.collector_type = collector_type
        self.operation = operation
        self.context = context or {}
        self.timestamp = time.time()
    
    def __str__(self) -> str:
        """문자열 표현 반환"""
        parts = [f"CollectorError: {super().__str__()}"]
        
        if self.collector_type != "unknown":
            parts.append(f"Type: {self.collector_type}")
            
        if self.operation:
            parts.append(f"Operation: {self.operation}")
            
        if self.context:
            context_summary = ", ".join(f"{k}={v}" for k, v in 
                                       list(self.context.items())[:3])
            if len(self.context) > 3:
                context_summary += f" (외 {len(self.context) - 3}개)"
            parts.append(f"Context: {context_summary}")
            
        return " | ".join(parts)

class NaverBasicCollectorConfigError(Exception):
    """네이버 기본 수집기 설정 오류"""
    
    def __init__(self, message: str, config_file: Optional[str] = None):
        """
        NaverBasicCollectorConfigError 초기화
        
        Args:
            message: 오류 메시지
            config_file: 오류가 발생한 설정 파일
        """
        super().__init__(message)
        self.config_file = config_file

# 유틸리티 함수
def parse_naver_error_response(response: Union[requests.Response, Dict[str, Any]]) -> Tuple[str, int]:
    """
    네이버 API 오류 응답 파싱
    
    Args:
        response: API 응답 객체 또는 응답 데이터
        
    Returns:
        (오류 메시지, 상태 코드) 튜플
    """
    try:
        # requests.Response 객체인 경우
        if isinstance(response, requests.Response):
            status_code = response.status_code
            try:
                data = response.json()
            except (ValueError, TypeError):
                # JSON 파싱 실패
                return response.text[:200], status_code
        else:
            # 이미 파싱된 데이터인 경우
            data = response
            status_code = data.get("errorCode", 0)
            
        # 네이버 API 오류 응답 형식에서 메시지 추출
        if "errorMessage" in data:
            message = data["errorMessage"]
        elif "error" in data and "message" in data["error"]:
            message = data["error"]["message"]
        elif "message" in data:
            message = data["message"]
        else:
            message = str(data)
            
        return message, status_code
    
    except Exception as e:
        # 파싱 실패
        logger.debug(f"네이버 오류 응답 파싱 실패: {str(e)}")
        if isinstance(response, requests.Response):
            return response.text[:200], response.status_code
        return str(response)[:200], 0

def safe_execute(func: Callable[..., T], *args, **kwargs) -> Tuple[Optional[T], Optional[Exception]]:
    """
    안전하게 함수 실행
    
    Args:
        func: 실행할 함수
        *args: 함수에 전달할 위치 인자
        **kwargs: 함수에 전달할 키워드 인자
        
    Returns:
        (결과, 예외) 튜플 - 성공 시 (결과, None), 실패 시 (None, 예외)
    """
    try:
        result = func(*args, **kwargs)
        return result, None
    except Exception as e:
        return None, e

def retry(max_attempts: int = 3, initial_delay: float = 1.0, 
          backoff_factor: float = 2.0, jitter: float = 0.1,
          exceptions_to_catch: Optional[Union[Type[Exception], Tuple[Type[Exception], ...]]] = None) -> Callable:
    """
    재시도 데코레이터
    
    Args:
        max_attempts: 최대 시도 횟수 (기본값: 3)
        initial_delay: 초기 지연 시간(초) (기본값: 1.0)
        backoff_factor: 백오프 배수 (기본값: 2.0)
        jitter: 지연 시간 무작위성 계수 (기본값: 0.1)
        exceptions_to_catch: 잡을 예외 유형 (기본값: Exception)
        
    Returns:
        데코레이터 함수
    """
    if exceptions_to_catch is None:
        exceptions_to_catch = Exception
        
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            delay = initial_delay
            
            while attempts < max_attempts:
                try:
                    return func(*args, **kwargs)
                except exceptions_to_catch as e:
                    attempts += 1
                    remaining_attempts = max_attempts - attempts
                    
                    # 마지막 시도에서 실패하면 예외 전파
                    if remaining_attempts <= 0:
                        logger.error(f"함수 {func.__name__} 호출 실패 (최대 시도 횟수 초과): {str(e)}")
                        raise
                    
                    # 지연 시간에 무작위성 추가
                    jitter_amount = delay * jitter * (random.random() * 2 - 1)
                    sleep_time = delay + jitter_amount
                    
                    logger.warning(
                        f"함수 {func.__name__} 호출 실패 (시도 {attempts}/{max_attempts}): {str(e)}. "
                        f"{sleep_time:.2f}초 후 재시도..."
                    )
                    
                    time.sleep(sleep_time)
                    delay *= backoff_factor
            
            # 제어가 여기에 도달하지 않지만, 타입 검사를 위해 추가
            raise RuntimeError("Unexpected control flow in retry decorator")
        
        return wrapper
    
    return decorator

# 기본 수집기 특화 오류 처리 함수
def process_basic_collector_error(
    response: Any, 
    endpoint: str = "search", 
    context: Optional[Dict[str, Any]] = None
) -> Optional[NaverAPIError]:
    """
    네이버 기본 수집기 응답에서 오류를 감지하고 적절한 예외를 생성
    
    Args:
        response: API 응답 객체
        endpoint: API 엔드포인트 이름
        context: 추가 컨텍스트 정보
        
    Returns:
        예외 인스턴스 또는 None (오류가 없을 경우)
    """
    # 기본 오류 처리
    error = None
    if response and hasattr(response, 'status_code') and response.status_code >= 400:
        error = NaverAPIError(f"API error: {response.status_code}", status_code=response.status_code, response=response)
    
    # 추가적인 기본 수집기 특화 오류 처리
    if error is None and response:
        # 응답이 있지만 process_naver_api_error가 감지하지 못한 오류 상황 확인
        try:
            if hasattr(response, 'json') and callable(response.json):
                data = response.json()
            else:
                data = response
                
            # 기본 수집기 특화 오류 확인
            if endpoint == "search" and isinstance(data, dict):
                # 검색 결과는 있지만 특정 조건에서 오류로 처리하는 경우
                if 'items' in data and len(data['items']) == 0:
                    if context and context.get('category') and context.get('min_results', 0) > 0:
                        # 최소 결과 수가 있지만 결과가 없는 경우
                        return NaverBasicSearchError(
                            "No search results found, but minimum results expected",
                            query=context.get('query'),
                            category=context.get('category')
                        )
                
                # 다른 특수 오류 조건 확인
                if 'display' in data and data['display'] == 0 and 'total' in data and data['total'] > 0:
                    # 전체 결과는 있지만 표시할 항목이 없는 경우 (페이지네이션 문제)
                    return NaverBasicSearchError(
                        "Pagination error: total results exist but no items displayed",
                        query=context.get('query'),
                        category=context.get('category')
                    )
            
            # 카테고리 검색 특화 오류
            elif endpoint == "category" and isinstance(data, dict):
                if 'categories' in data and len(data['categories']) == 0:
                    if context and context.get('category_id'):
                        return NaverCategorySearchError(
                            "Category not found or empty",
                            category_id=context.get('category_id')
                        )
            
            # 키워드 분석 특화 오류
            elif endpoint == "keyword" and isinstance(data, dict):
                if 'stats' in data and len(data['stats']) == 0:
                    if context and context.get('keyword'):
                        return NaverKeywordAnalysisError(
                            "No keyword statistics available",
                            keyword=context.get('keyword')
                        )
        
        except Exception as e:
            # 추가 처리 중 오류 발생
            logger.debug(f"기본 수집기 특화 오류 처리 중 예외 발생: {str(e)}")
    
    return error

def retry_with_category_fallback(
    max_attempts: int = 3, 
    fallback_categories: Optional[List[str]] = None
) -> Callable:
    """
    카테고리 폴백 전략이 포함된 재시도 데코레이터
    
    검색 실패 시 대체 카테고리로 시도하는 기능 제공
    
    Args:
        max_attempts: 카테고리별 최대 시도 횟수 (기본값: 3)
        fallback_categories: 폴백 카테고리 목록 (기본값: None)
        
    Returns:
        데코레이터 함수
        
    Examples:
        @retry_with_category_fallback(
            max_attempts=2,
            fallback_categories=["ALL", "BOOK", "SHOP"]
        )
        def search_with_category(keyword, category="BLOG"):
            return naver_api.search(keyword, category=category)
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            # 원본 카테고리 저장
            original_category = kwargs.get('category', None)
            
            # 사용할 카테고리 목록 준비
            categories = [original_category]
            if fallback_categories:
                for cat in fallback_categories:
                    if cat != original_category:
                        categories.append(cat)
            
            last_error = None
            
            # 각 카테고리로 시도
            for category in categories:
                if category is not None:
                    kwargs['category'] = category
                
                # 현재 카테고리로 재시도
                retry_decorator = retry(max_attempts=max_attempts, exceptions_to_catch=NaverAPIError)
                category_func = retry_decorator(func)
                
                try:
                    result = category_func(*args, **kwargs)
                    
                    # 결과가 없으면 다음 카테고리 시도
                    if not result or (isinstance(result, dict) and 'items' in result and len(result['items']) == 0):
                        logger.info(f"카테고리 '{category}'에서 결과가 없음, 다음 카테고리로 시도")
                        continue
                    
                    # 결과가 있으면 반환
                    logger.info(f"카테고리 '{category}'에서 성공적으로 결과 찾음")
                    return result
                    
                except Exception as e:
                    last_error = e
                    logger.warning(f"카테고리 '{category}'에서 검색 실패: {str(e)}")
            
            # 모든 카테고리 시도 실패
            if last_error:
                logger.error(f"모든 카테고리 시도 실패, 마지막 오류: {str(last_error)}")
                raise last_error
            else:
                logger.warning("모든 카테고리에서 결과를 찾지 못함")
                return None
        
        return wrapper
    
    return decorator

def validate_basic_collector_config(config: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    """
    네이버 기본 수집기 설정 유효성 검증
    
    Args:
        config: 검증할 설정 딕셔너리
        
    Returns:
        (성공 여부, 오류 메시지) 튜플
    """
    # 필수 루트 필드 확인
    required_root_fields = ["api", "search", "cache", "categories"]
    for field in required_root_fields:
        if field not in config:
            return False, f"Missing required root field: {field}"
    
    # API 설정 검증
    api_config = config.get("api", {})
    if not api_config.get("client_id"):
        return False, "Missing API client_id"
    if not api_config.get("client_secret"):
        return False, "Missing API client_secret"
    
    # 검색 설정 검증
    search_config = config.get("search", {})
    if "default_display" not in search_config:
        return False, "Missing default_display in search configuration"
    if "max_start" not in search_config:
        return False, "Missing max_start in search configuration"
    
    # 캐시 설정 검증
    cache_config = config.get("cache", {})
    if "enabled" not in cache_config:
        return False, "Missing cache enabled flag"
    if "ttl_seconds" not in cache_config:
        return False, "Missing cache TTL setting"
    
    # 카테고리 설정 검증
    categories_config = config.get("categories", {})
    if not categories_config:
        return False, "Empty categories configuration"
    
    # 검증 성공
    return True, None

def safe_category_lookup(
    category_id: str,
    category_map: Dict[str, Any],
    fallback: Optional[str] = None
) -> str:
    """
    카테고리 ID를 안전하게 조회
    
    Args:
        category_id: 조회할 카테고리 ID
        category_map: 카테고리 매핑 딕셔너리
        fallback: 찾지 못할 경우 사용할 대체 카테고리 ID
        
    Returns:
        카테고리 이름 또는 원본 ID
    """
    # 카테고리 매핑에서 조회
    if category_id in category_map:
        return category_map[category_id]
    
    # 대체 카테고리로 대체
    if fallback:
        logger.warning(f"카테고리 ID '{category_id}'를 찾을 수 없음, 대체 카테고리 '{fallback}' 사용")
        if fallback in category_map:
            return category_map[fallback]
    
    # 매핑이 없으면 원본 ID 반환
    logger.warning(f"카테고리 ID '{category_id}'에 대한 매핑을 찾을 수 없음")
    return category_id

class BasicCollectorErrorContext:
    """
    네이버 기본 수집기 오류 컨텍스트 관리
    
    기본 수집기 작업 중 중요한 컨텍스트 정보를 수집하고 로깅하여
    오류 진단 및 디버깅을 용이하게 합니다.
    """
    
    def __init__(self, collector_name: str, operation: str):
        """
        BasicCollectorErrorContext 초기화
        
        Args:
            collector_name: 수집기 이름
            operation: 수행 중인 작업
        """
        self.collector_name = collector_name
        self.operation = operation
        self.start_time = time.time()
        self.context_data = {
            "collector": collector_name,
            "operation": operation,
            "start_time": self.start_time,
            "parameters": {}
        }
        self.logger = logging.getLogger(f"{__name__}.{collector_name}")
    
    def add_parameter(self, key: str, value: Any) -> 'BasicCollectorErrorContext':
        """
        컨텍스트에 매개변수 추가
        
        Args:
            key: 매개변수 키
            value: 매개변수 값
            
        Returns:
            자기 자신 (메서드 체이닝 지원)
        """
        self.context_data["parameters"][key] = value
        return self
    
    def add_api_call(self, endpoint: str, method: str = "GET") -> 'BasicCollectorErrorContext':
        """
        컨텍스트에 API 호출 정보 추가
        
        Args:
            endpoint: API 엔드포인트
            method: HTTP 메서드
            
        Returns:
            자기 자신 (메서드 체이닝 지원)
        """
        self.context_data["api_endpoint"] = endpoint
        self.context_data["api_method"] = method
        return self
        
    def add_exception(self, exception: Exception) -> 'BasicCollectorErrorContext':
        """
        컨텍스트에 예외 정보 추가
        
        Args:
            exception: 추가할 예외 객체
            
        Returns:
            자기 자신 (메서드 체이닝 지원)
        """
        if "exceptions" not in self.context_data:
            self.context_data["exceptions"] = []
            
        # 예외 정보 추출
        exception_info = {
            "type": exception.__class__.__name__,
            "message": str(exception),
            "timestamp": time.time()
        }
        
        # 예외별 추가 정보 수집
        if hasattr(exception, "status_code"):
            exception_info["status_code"] = exception.status_code
            
        if hasattr(exception, "response"):
            response = exception.response
            if hasattr(response, "status_code"):
                exception_info["response_status_code"] = response.status_code
            if hasattr(response, "text"):
                # 응답 텍스트가 너무 길 수 있으므로 요약
                exception_info["response_text"] = response.text[:200] + "..." if len(response.text) > 200 else response.text
                
        # 예외 목록에 추가
        self.context_data["exceptions"].append(exception_info)
        
        # 로깅
        self.logger.debug(f"예외 추가: {exception.__class__.__name__} - {str(exception)}")
        
        return self
    
    def __enter__(self):
        """컨텍스트 진입 시 호출"""
        self.logger.debug(f"시작: {self.operation} ({self.collector_name})")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """컨텍스트 종료 시 호출"""
        duration = time.time() - self.start_time
        self.context_data["duration"] = duration
        
        if exc_type is not None:
            # 오류 발생 시
            self.context_data["error"] = {
                "type": exc_type.__name__,
                "message": str(exc_val)
            }
            
            # 상세 로깅
            self.logger.error(
                f"오류 발생: {self.operation} ({self.collector_name}), "
                f"유형: {exc_type.__name__}, 메시지: {str(exc_val)}, "
                f"소요 시간: {duration:.2f}초"
            )
            
            # 오류 컨텍스트 저장
            try:
                error_log_dir = os.path.join("logs", "errors", "naver", "basic_collector")
                os.makedirs(error_log_dir, exist_ok=True)
                
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"error_{self.collector_name}_{timestamp}.json"
                filepath = os.path.join(error_log_dir, filename)
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(self.context_data, f, ensure_ascii=False, indent=2, default=str)
                
                self.logger.info(f"오류 컨텍스트 저장: {filepath}")
            
            except Exception as e:
                self.logger.warning(f"오류 컨텍스트 저장 실패: {str(e)}")
        
        else:
            # 성공 시
            self.logger.debug(f"완료: {self.operation} ({self.collector_name}), 소요 시간: {duration:.2f}초")
