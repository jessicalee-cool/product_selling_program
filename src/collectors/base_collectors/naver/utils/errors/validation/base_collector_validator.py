#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
네이버 기본 수집기 전용 데이터 검증 모듈

이 모듈은 네이버 기본 수집기에 특화된 데이터 검증 기능을 제공합니다.
외부 의존성 없이 네이버 기본 수집기를 위한 검증 기능을 독자적으로 구현합니다.
"""

import os
import sys
import json
import logging
import datetime
import re
import time
from typing import Any, Dict, List, Optional, Tuple, Union, Set

# 기본 수집기 모듈 가져오기
from src.collectors.base_collectors.naver.utils.errors.handlers.base_collector_error_handler import (
    NaverBasicCollectorConfigError,
    NaverBasicSearchError,
    NaverCategorySearchError,
    NaverKeywordAnalysisError
)

# 로깅 설정
logger = logging.getLogger(__name__)

# 네이버 기본 수집기 검증을 위한 기본 클래스
class ValidationResult:
    """검증 결과 기본 클래스"""
    
    def __init__(self, valid: bool = True, message: Optional[str] = None):
        """
        ValidationResult 초기화
        
        Args:
            valid: 검증 성공 여부
            message: 검증 결과 메시지
        """
        self.valid = valid
        self.message = message or ("Valid" if valid else "Invalid")
        self.details = {}  # 상세 정보
    
    def add_detail(self, key: str, value: Any) -> 'ValidationResult':
        """
        검증 결과에 상세 정보 추가
        
        Args:
            key: 상세 정보 키
            value: 상세 정보 값
            
        Returns:
            자기 자신 (메서드 체이닝 지원)
        """
        self.details[key] = value
        return self
    
    def to_dict(self) -> Dict[str, Any]:
        """
        검증 결과를 딕셔너리로 변환
        
        Returns:
            결과 딕셔너리
        """
        return {
            "valid": self.valid,
            "message": self.message,
            "details": self.details
        }
    
    @staticmethod
    def success(message: Optional[str] = None) -> 'ValidationResult':
        """
        성공 결과 생성
        
        Args:
            message: 성공 메시지
            
        Returns:
            성공 결과 인스턴스
        """
        return ValidationResult(True, message or "Validation successful")
    
    @staticmethod
    def failure(message: str) -> 'ValidationResult':
        """
        실패 결과 생성
        
        Args:
            message: 실패 메시지
            
        Returns:
            실패 결과 인스턴스
        """
        return ValidationResult(False, message)

# 기본 검증 함수들 (외부 의존성 없이 직접 구현)

def validate_search_response(data: Dict[str, Any]) -> ValidationResult:
    """
    네이버 검색 응답 검증
    
    Args:
        data: 검증할 검색 응답 데이터
        
    Returns:
        ValidationResult 인스턴스
    """
    # 필수 필드 확인
    required_fields = ["lastBuildDate", "total", "start", "display", "items"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        return ValidationResult.failure(
            f"Missing required search response fields: {', '.join(missing_fields)}"
        )
    
    # 항목 개수 일관성 확인
    items = data.get("items", [])
    display = data.get("display", 0)
    
    if len(items) != display:
        return ValidationResult.failure(
            f"Inconsistent display count ({display}) and actual items count ({len(items)})"
        )
    
    # 페이지네이션 일관성 확인
    start = data.get("start", 1)
    total = data.get("total", 0)
    
    if start > total and total > 0:
        return ValidationResult.failure(
            f"Invalid pagination: start ({start}) is greater than total ({total})"
        )
    
    # 성공
    result = ValidationResult.success("Search response validation successful")
    result.add_detail("total_results", total)
    result.add_detail("displayed_items", len(items))
    
    return result

def validate_shopping_response(data: Dict[str, Any]) -> ValidationResult:
    """
    네이버 쇼핑 응답 검증
    
    Args:
        data: 검증할 쇼핑 응답 데이터
        
    Returns:
        ValidationResult 인스턴스
    """
    # 필수 필드 확인
    required_fields = ["lastBuildDate", "total", "start", "display", "items"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        return ValidationResult.failure(
            f"Missing required shopping response fields: {', '.join(missing_fields)}"
        )
    
    # 항목 개수 일관성 확인
    items = data.get("items", [])
    display = data.get("display", 0)
    
    if len(items) != display:
        return ValidationResult.failure(
            f"Inconsistent display count ({display}) and actual items count ({len(items)})"
        )
    
    # 쇼핑 항목 검증
    for i, item in enumerate(items):
        # 필수 쇼핑 항목 필드 확인
        shopping_fields = ["title", "link", "image", "lprice", "hprice", "mallName", "productId"]
        missing_item_fields = [field for field in shopping_fields if field not in item]
        
        if missing_item_fields:
            return ValidationResult.failure(
                f"Item {i+1} is missing required fields: {', '.join(missing_item_fields)}"
            )
        
        # 가격 유효성 확인
        try:
            lprice = int(item.get("lprice", 0))
            hprice = int(item.get("hprice", 0))
            
            if lprice < 0 or hprice < 0:
                return ValidationResult.failure(
                    f"Item {i+1} has negative price: lprice={lprice}, hprice={hprice}"
                )
            
            if hprice > 0 and lprice > hprice:
                return ValidationResult.failure(
                    f"Item {i+1} has inconsistent prices: lprice={lprice} > hprice={hprice}"
                )
                
        except (ValueError, TypeError):
            return ValidationResult.failure(
                f"Item {i+1} has invalid price format: lprice={item.get('lprice')}, hprice={item.get('hprice')}"
            )
    
    # 성공
    result = ValidationResult.success("Shopping response validation successful")
    result.add_detail("total_products", data.get("total", 0))
    result.add_detail("displayed_products", len(items))
    
    return result

def validate_keyword_stats(data: Dict[str, Any]) -> ValidationResult:
    """
    네이버 키워드 통계 검증
    
    Args:
        data: 검증할 키워드 통계 데이터
        
    Returns:
        ValidationResult 인스턴스
    """
    # 필수 필드 확인
    required_fields = ["startDate", "endDate", "timeUnit", "results"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        return ValidationResult.failure(
            f"Missing required keyword stats fields: {', '.join(missing_fields)}"
        )
    
    # 결과 필드 확인
    results = data.get("results", [])
    if not results:
        return ValidationResult.failure(
            "Empty keyword stats results"
        )
    
    # 통계 항목 검증
    for i, result in enumerate(results):
        # 필수 결과 필드 확인
        result_fields = ["title", "keyword", "data"]
        missing_result_fields = [field for field in result_fields if field not in result]
        
        if missing_result_fields:
            return ValidationResult.failure(
                f"Result {i+1} is missing required fields: {', '.join(missing_result_fields)}"
            )
        
        # 데이터 유효성 확인
        data_items = result.get("data", [])
        if not data_items:
            return ValidationResult.failure(
                f"Result {i+1} has empty data"
            )
            
        for j, data_item in enumerate(data_items):
            # 필수 데이터 필드 확인
            data_fields = ["period", "ratio"]
            missing_data_fields = [field for field in data_fields if field not in data_item]
            
            if missing_data_fields:
                return ValidationResult.failure(
                    f"Result {i+1}, data item {j+1} is missing required fields: {', '.join(missing_data_fields)}"
                )
    
    # 성공
    result = ValidationResult.success("Keyword stats validation successful")
    result.add_detail("result_count", len(results))
    result.add_detail("time_unit", data.get("timeUnit"))
    result.add_detail("date_range", f"{data.get('startDate')} to {data.get('endDate')}")
    
    return result

def validate_category_response(data: Dict[str, Any]) -> ValidationResult:
    """
    네이버 카테고리 응답 검증
    
    Args:
        data: 검증할 카테고리 응답 데이터
        
    Returns:
        ValidationResult 인스턴스
    """
    # 필수 필드 확인
    if "categories" not in data:
        return ValidationResult.failure(
            "Missing required 'categories' field in category response"
        )
    
    categories = data.get("categories", [])
    
    # 카테고리 항목 검증
    for i, category in enumerate(categories):
        # 필수 카테고리 필드 확인
        category_fields = ["id", "name"]
        missing_category_fields = [field for field in category_fields if field not in category]
        
        if missing_category_fields:
            return ValidationResult.failure(
                f"Category {i+1} is missing required fields: {', '.join(missing_category_fields)}"
            )
    
    # 성공
    result = ValidationResult.success("Category response validation successful")
    result.add_detail("category_count", len(categories))
    
    return result

def validate_naver_item(item: Dict[str, Any], item_type: str = "search") -> ValidationResult:
    """
    개별 네이버 항목 검증
    
    Args:
        item: 검증할 항목 데이터
        item_type: 항목 유형 ("search", "shopping", "news", "blog" 등)
        
    Returns:
        ValidationResult 인스턴스
    """
    # 모든 항목 유형에 공통적인 필수 필드 확인
    common_fields = ["title", "link"]
    missing_common_fields = [field for field in common_fields if field not in item]
    
    if missing_common_fields:
        return ValidationResult.failure(
            f"Item is missing required common fields: {', '.join(missing_common_fields)}"
        )
    
    # 항목 유형별 특화 필드 확인
    if item_type == "search":
        # 검색 결과 항목에 특화된 검증
        pass  # 기본 필드만 검증
        
    elif item_type == "shopping":
        # 쇼핑 항목에 특화된 검증
        shopping_fields = ["image", "lprice", "hprice", "mallName", "productId"]
        missing_shopping_fields = [field for field in shopping_fields if field not in item]
        
        if missing_shopping_fields:
            return ValidationResult.failure(
                f"Shopping item is missing required fields: {', '.join(missing_shopping_fields)}"
            )
            
    elif item_type == "news":
        # 뉴스 항목에 특화된 검증
        news_fields = ["originallink", "description", "pubDate"]
        missing_news_fields = [field for field in news_fields if field not in item]
        
        if missing_news_fields:
            return ValidationResult.failure(
                f"News item is missing required fields: {', '.join(missing_news_fields)}"
            )
            
    elif item_type == "blog":
        # 블로그 항목에 특화된 검증
        blog_fields = ["description", "bloggername", "bloggerlink", "postdate"]
        missing_blog_fields = [field for field in blog_fields if field not in item]
        
        if missing_blog_fields:
            return ValidationResult.failure(
                f"Blog item is missing required fields: {', '.join(missing_blog_fields)}"
            )
    
    # 공통 필드 유효성 검증
    title = item.get("title", "")
    if not title or len(title.strip()) == 0:
        return ValidationResult.failure("Item has empty title")
    
    link = item.get("link", "")
    if not link or len(link.strip()) == 0:
        return ValidationResult.failure("Item has empty link")
    
    # URL 유효성 검증 (간단한 형식 검증)
    link_pattern = r'^https?://[\w\-\.]+\.[a-zA-Z]{2,}(/[\w\-\./?%&=]*)?$'
    if not re.match(link_pattern, link):
        return ValidationResult.failure(f"Item has invalid link format: {link}")
    
    # 성공
    return ValidationResult.success(f"{item_type.capitalize()} item validation successful")

def check_duplicate_items(items: List[Dict[str, Any]], key_fields: List[str] = None) -> ValidationResult:
    """
    중복 항목 확인
    
    Args:
        items: 검증할 항목 목록
        key_fields: 중복 확인에 사용할 필드 목록 (기본값: ["link"])
        
    Returns:
        ValidationResult 인스턴스
    """
    if key_fields is None:
        key_fields = ["link"]
    
    if not items:
        return ValidationResult.success("No items to check for duplicates")
    
    # 키 추출 함수
    def extract_key(item):
        return tuple(str(item.get(field, "")) for field in key_fields)
    
    # 항목 키 및 인덱스 수집
    seen_keys = {}
    duplicates = []
    
    for i, item in enumerate(items):
        key = extract_key(item)
        if key in seen_keys:
            duplicates.append((i, seen_keys[key], key))
        else:
            seen_keys[key] = i
    
    # 중복 항목 처리
    if duplicates:
        duplicate_details = [
            {
                "index1": idx1,
                "index2": idx2,
                "key": list(key)
            } for idx1, idx2, key in duplicates
        ]
        
        result = ValidationResult.failure(
            f"Found {len(duplicates)} duplicate items"
        )
        result.add_detail("duplicate_count", len(duplicates))
        result.add_detail("duplicate_items", duplicate_details)
        
        return result
    
    # 성공
    result = ValidationResult.success("No duplicate items found")
    result.add_detail("item_count", len(items))
    result.add_detail("unique_count", len(seen_keys))
    
    return result

def generate_validation_report(results: Dict[str, ValidationResult]) -> Dict[str, Any]:
    """
    검증 결과로부터 보고서 생성
    
    Args:
        results: 검증 결과 딕셔너리 (검증명: 결과)
        
    Returns:
        보고서 데이터
    """
    valid_results = {}
    invalid_results = {}
    
    for name, result in results.items():
        if result.valid:
            valid_results[name] = result.to_dict()
        else:
            invalid_results[name] = result.to_dict()
    
    return {
        "timestamp": datetime.datetime.now().isoformat(),
        "summary": {
            "total": len(results),
            "valid": len(valid_results),
            "invalid": len(invalid_results),
            "success_rate": len(valid_results) / len(results) if results else 0
        },
        "valid_results": valid_results,
        "invalid_results": invalid_results
    }

class BasicCollectorValidationResult(ValidationResult):
    """기본 수집기 전용 검증 결과 클래스"""
    
    def __init__(self, valid: bool = True, message: Optional[str] = None):
        """
        BasicCollectorValidationResult 초기화
        
        Args:
            valid: 검증 성공 여부
            message: 검증 결과 메시지
        """
        super().__init__(valid, message)
        self.warnings = []  # 경고 메시지 목록
        self.stats = {}     # 검증 통계
    
    def add_warning(self, warning: str) -> 'BasicCollectorValidationResult':
        """
        검증 결과에 경고 추가
        
        Args:
            warning: 경고 메시지
            
        Returns:
            자기 자신 (메서드 체이닝 지원)
        """
        self.warnings.append(warning)
        return self
    
    def add_stat(self, key: str, value: Any) -> 'BasicCollectorValidationResult':
        """
        검증 결과에 통계 추가
        
        Args:
            key: 통계 키
            value: 통계 값
            
        Returns:
            자기 자신 (메서드 체이닝 지원)
        """
        self.stats[key] = value
        return self
    
    def to_dict(self) -> Dict[str, Any]:
        """
        검증 결과를 딕셔너리로 변환
        
        Returns:
            결과 딕셔너리
        """
        result = super().to_dict()
        
        if self.warnings:
            result["warnings"] = self.warnings
            
        if self.stats:
            result["stats"] = self.stats
            
        return result
    
    @staticmethod
    def success(message: Optional[str] = None) -> 'BasicCollectorValidationResult':
        """
        성공 결과 생성
        
        Args:
            message: 성공 메시지
            
        Returns:
            성공 결과 인스턴스
        """
        return BasicCollectorValidationResult(True, message or "Validation successful")
    
    @staticmethod
    def failure(message: str) -> 'BasicCollectorValidationResult':
        """
        실패 결과 생성
        
        Args:
            message: 실패 메시지
            
        Returns:
            실패 결과 인스턴스
        """
        return BasicCollectorValidationResult(False, message)
    
    @staticmethod
    def from_validation_result(result: ValidationResult) -> 'BasicCollectorValidationResult':
        """
        기본 ValidationResult에서 변환
        
        Args:
            result: 변환할 ValidationResult 인스턴스
            
        Returns:
            BasicCollectorValidationResult 인스턴스
        """
        basic_result = BasicCollectorValidationResult(result.valid, result.message)
        for key, value in result.details.items():
            basic_result.add_detail(key, value)
        return basic_result

# 기본 수집기 특화 검증 함수
def validate_basic_search_params(
    params: Dict[str, Any]
) -> BasicCollectorValidationResult:
    """
    네이버 기본 검색 매개변수 검증
    
    Args:
        params: 검증할 검색 매개변수
        
    Returns:
        BasicCollectorValidationResult 인스턴스
    """
    # 필수 매개변수 확인
    required_params = ["query"]
    missing_params = [param for param in required_params if param not in params]
    
    if missing_params:
        return BasicCollectorValidationResult.failure(
            f"Missing required search parameters: {', '.join(missing_params)}"
        )
    
    # query 검증
    query = params.get("query", "")
    if not query or not isinstance(query, str):
        return BasicCollectorValidationResult.failure(
            f"Invalid query parameter: {query}"
        )
    
    if len(query) < 2:
        return BasicCollectorValidationResult.failure(
            f"Query too short (minimum 2 characters): {query}"
        ).add_warning("Short queries may return irrelevant results")
    
    # display 검증
    if "display" in params:
        try:
            display = int(params["display"])
            if display < 1 or display > 100:
                return BasicCollectorValidationResult.failure(
                    f"Invalid display parameter (must be between 1 and 100): {display}"
                )
        except (ValueError, TypeError):
            return BasicCollectorValidationResult.failure(
                f"Invalid display parameter (must be an integer): {params['display']}"
            )
    
    # start 검증
    if "start" in params:
        try:
            start = int(params["start"])
            if start < 1 or start > 1000:
                return BasicCollectorValidationResult.failure(
                    f"Invalid start parameter (must be between 1 and 1000): {start}"
                )
        except (ValueError, TypeError):
            return BasicCollectorValidationResult.failure(
                f"Invalid start parameter (must be an integer): {params['start']}"
            )
    
    # sort 검증
    if "sort" in params:
        valid_sort_values = ["sim", "date", "asc", "desc"]
        if params["sort"] not in valid_sort_values:
            return BasicCollectorValidationResult.failure(
                f"Invalid sort parameter (must be one of {valid_sort_values}): {params['sort']}"
            )
    
    # 성공
    return BasicCollectorValidationResult.success("Search parameters validation successful")

def validate_basic_collector_cache(
    cache_data: Dict[str, Any],
    cache_key: str,
    max_age_seconds: int = 3600
) -> BasicCollectorValidationResult:
    """
    네이버 기본 수집기 캐시 데이터 검증
    
    Args:
        cache_data: 검증할 캐시 데이터
        cache_key: 캐시 키
        max_age_seconds: 최대 캐시 수명 (초)
        
    Returns:
        BasicCollectorValidationResult 인스턴스
    """
    # 캐시 데이터 존재 확인
    if not cache_data:
        return BasicCollectorValidationResult.failure(
            f"Empty cache data for key: {cache_key}"
        )
    
    # 필수 캐시 메타데이터 확인
    required_meta = ["timestamp", "data"]
    missing_meta = [field for field in required_meta if field not in cache_data]
    
    if missing_meta:
        return BasicCollectorValidationResult.failure(
            f"Missing cache metadata: {', '.join(missing_meta)}"
        )
    
    # 타임스탬프 검증
    try:
        timestamp = cache_data["timestamp"]
        if not isinstance(timestamp, (int, float)):
            return BasicCollectorValidationResult.failure(
                f"Invalid cache timestamp type: {type(timestamp).__name__}"
            )
        
        # 캐시 수명 확인
        cache_age = time.time() - timestamp
        if cache_age > max_age_seconds:
            return BasicCollectorValidationResult.failure(
                f"Cache expired: age {cache_age:.2f} seconds > max {max_age_seconds} seconds"
            ).add_detail("cache_age_seconds", cache_age)
            
    except Exception as e:
        return BasicCollectorValidationResult.failure(
            f"Error validating cache timestamp: {str(e)}"
        )
    
    # 캐시 데이터 검증
    cached_data = cache_data.get("data")
    if cached_data is None:
        return BasicCollectorValidationResult.failure(
            "Cache data is None"
        )
    
    # 성공
    result = BasicCollectorValidationResult.success(
        f"Cache validation successful (age: {cache_age:.2f} seconds)"
    )
    result.add_stat("cache_age_seconds", cache_age)
    result.add_stat("max_age_seconds", max_age_seconds)
    result.add_stat("freshness_percentage", 100 * (1 - cache_age / max_age_seconds))
    
    return result

def validate_search_response_with_context(
    data: Dict[str, Any],
    query: str,
    category: Optional[str] = None,
    min_relevance_score: float = 0.3
) -> BasicCollectorValidationResult:
    """
    검색 컨텍스트를 고려한 네이버 검색 응답 검증
    
    Args:
        data: 검증할 검색 응답 데이터
        query: 검색 쿼리
        category: 검색 카테고리
        min_relevance_score: 최소 관련성 점수
        
    Returns:
        BasicCollectorValidationResult 인스턴스
    """
    # 기본 검색 응답 검증
    base_result = validate_search_response(data)
    if not base_result.valid:
        return BasicCollectorValidationResult.from_validation_result(base_result)
    
    # 검색 결과 검증
    items = data.get("items", [])
    if not items:
        return BasicCollectorValidationResult.failure(
            f"No search results found for query: {query}"
        ).add_detail("query", query).add_detail("category", category)
    
    # 검색어 관련성 검증
    relevance_scores = []
    
    for item in items:
        # 제목에서 검색어 출현 확인
        title = item.get("title", "")
        # HTML 태그 제거
        title = re.sub(r'<[^>]+>', '', title)
        
        # 간단한 관련성 점수 계산 (실제로는 더 복잡한 알고리즘 사용 가능)
        query_terms = set(query.lower().split())
        title_terms = set(title.lower().split())
        
        if not query_terms or not title_terms:
            relevance_scores.append(0)
            continue
            
        # 자카드 유사도
        intersection = len(query_terms.intersection(title_terms))
        union = len(query_terms.union(title_terms))
        
        if union == 0:
            relevance_scores.append(0)
        else:
            relevance_scores.append(intersection / union)
    
    # 평균 관련성 점수
    avg_relevance = sum(relevance_scores) / len(relevance_scores) if relevance_scores else 0
    
    if avg_relevance < min_relevance_score:
        result = BasicCollectorValidationResult.failure(
            f"Low relevance search results (score: {avg_relevance:.2f} < {min_relevance_score:.2f})"
        )
        result.add_detail("avg_relevance", avg_relevance)
        result.add_detail("min_relevance", min_relevance_score)
        result.add_warning("Search results may not be relevant to the query")
        return result
    
    # 성공
    result = BasicCollectorValidationResult.success(
        f"Search response validation successful (relevance: {avg_relevance:.2f})"
    )
    result.add_stat("result_count", len(items))
    result.add_stat("avg_relevance", avg_relevance)
    
    return result

def validate_basic_collector_data_file(
    file_path: str,
    collector_type: str = "search",
    query: Optional[str] = None,
    category: Optional[str] = None
) -> BasicCollectorValidationResult:
    """
    네이버 기본 수집기 데이터 파일 검증
    
    Args:
        file_path: 검증할 파일 경로
        collector_type: 수집기 유형 (예: "search", "shopping", "trend")
        query: 검색 쿼리 (있는 경우)
        category: 검색 카테고리 (있는 경우)
        
    Returns:
        BasicCollectorValidationResult 인스턴스
    """
    # 파일 존재 확인
    if not os.path.exists(file_path):
        return BasicCollectorValidationResult.failure(
            f"File not found: {file_path}"
        )
    
    # 파일 확장자 확인
    _, ext = os.path.splitext(file_path)
    if ext.lower() != ".json":
        return BasicCollectorValidationResult.failure(
            f"Unsupported file format: {ext} (only JSON is supported)"
        )
    
    try:
        # 파일 크기 확인
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            return BasicCollectorValidationResult.failure(
                f"Empty file: {file_path}"
            )
        
        # 파일 수정 시간 확인
        mtime = os.path.getmtime(file_path)
        file_age = time.time() - mtime
        
        # 파일 로드
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
    except json.JSONDecodeError as e:
        return BasicCollectorValidationResult.failure(
            f"Invalid JSON format in {file_path}: {str(e)}"
        )
    except Exception as e:
        return BasicCollectorValidationResult.failure(
            f"Error reading file {file_path}: {str(e)}"
        )
    
    # 수집기 유형별 검증
    if collector_type == "search":
        if query:
            # 검색 컨텍스트를 고려한 검증
            result = validate_search_response_with_context(data, query, category)
        else:
            # 기본 검색 응답 검증
            base_result = validate_search_response(data)
            result = BasicCollectorValidationResult.from_validation_result(base_result)
    
    elif collector_type == "shopping":
        base_result = validate_shopping_response(data)
        result = BasicCollectorValidationResult.from_validation_result(base_result)
    
    elif collector_type == "trend":
        base_result = validate_keyword_stats(data)
        result = BasicCollectorValidationResult.from_validation_result(base_result)
    
    else:
        # 기본 검증 - 데이터 형식만 확인
        if not isinstance(data, dict):
            return BasicCollectorValidationResult.failure(
                f"Invalid data format: expected dictionary, got {type(data).__name__}"
            )
        
        result = BasicCollectorValidationResult.success(
            f"Basic format validation successful for {collector_type} data"
        )
    
    # 파일 메타데이터 추가
    result.add_detail("file_path", file_path)
    result.add_detail("file_size", file_size)
    result.add_detail("file_age_seconds", file_age)
    result.add_detail("file_mtime", datetime.datetime.fromtimestamp(mtime).isoformat())
    
    return result

def validate_category_keyword_mapping(
    mapping_data: Dict[str, List[str]],
    min_keywords_per_category: int = 5
) -> BasicCollectorValidationResult:
    """
    카테고리-키워드 매핑 검증
    
    Args:
        mapping_data: 검증할 매핑 데이터
        min_keywords_per_category: 카테고리당 최소 키워드 수
        
    Returns:
        BasicCollectorValidationResult 인스턴스
    """
    if not mapping_data:
        return BasicCollectorValidationResult.failure(
            "Empty category-keyword mapping"
        )
    
    # 카테고리 수 확인
    category_count = len(mapping_data)
    if category_count == 0:
        return BasicCollectorValidationResult.failure(
            "No categories found in mapping"
        )
    
    # 키워드 유효성 확인
    categories_with_few_keywords = []
    empty_categories = []
    keyword_counts = {}
    
    for category, keywords in mapping_data.items():
        # 빈 키워드 목록 확인
        if not keywords:
            empty_categories.append(category)
            continue
            
        # 키워드 수 저장
        keyword_count = len(keywords)
        keyword_counts[category] = keyword_count
        
        # 최소 키워드 수 확인
        if keyword_count < min_keywords_per_category:
            categories_with_few_keywords.append(category)
    
    # 결과 생성
    if empty_categories:
        return BasicCollectorValidationResult.failure(
            f"Found {len(empty_categories)} categories with no keywords"
        ).add_detail("empty_categories", empty_categories)
    
    if categories_with_few_keywords:
        result = BasicCollectorValidationResult.failure(
            f"Found {len(categories_with_few_keywords)} categories with fewer than {min_keywords_per_category} keywords"
        )
        result.add_detail("categories_with_few_keywords", categories_with_few_keywords)
        result.add_warning("Categories with few keywords may not provide comprehensive results")
        return result
    
    # 성공
    result = BasicCollectorValidationResult.success(
        f"Category-keyword mapping validation successful ({category_count} categories)"
    )
    result.add_stat("category_count", category_count)
    result.add_stat("total_keyword_count", sum(keyword_counts.values()))
    result.add_stat("avg_keywords_per_category", sum(keyword_counts.values()) / category_count)
    result.add_stat("min_keywords_in_category", min(keyword_counts.values()) if keyword_counts else 0)
    result.add_stat("max_keywords_in_category", max(keyword_counts.values()) if keyword_counts else 0)
    
    return result

def validate_collector_output_directory(
    output_dir: str,
    min_files: int = 1,
    max_age_hours: int = 24
) -> BasicCollectorValidationResult:
    """
    수집기 출력 디렉토리 검증
    
    Args:
        output_dir: 검증할 출력 디렉토리 경로
        min_files: 최소 파일 수
        max_age_hours: 최대 파일 수명 (시간)
        
    Returns:
        BasicCollectorValidationResult 인스턴스
    """
    # 디렉토리 존재 확인
    if not os.path.exists(output_dir):
        return BasicCollectorValidationResult.failure(
            f"Output directory not found: {output_dir}"
        )
    
    if not os.path.isdir(output_dir):
        return BasicCollectorValidationResult.failure(
            f"Not a directory: {output_dir}"
        )
    
    # 디렉토리 내 JSON 파일 목록
    json_files = [f for f in os.listdir(output_dir) if f.endswith('.json')]
    file_count = len(json_files)
    
    if file_count < min_files:
        return BasicCollectorValidationResult.failure(
            f"Not enough output files: {file_count} < {min_files}"
        ).add_detail("file_count", file_count)
    
    # 파일 수명 확인
    current_time = time.time()
    max_age_seconds = max_age_hours * 3600
    
    old_files = []
    file_ages = {}
    
    for filename in json_files:
        file_path = os.path.join(output_dir, filename)
        try:
            mtime = os.path.getmtime(file_path)
            file_age = current_time - mtime
            
            file_ages[filename] = file_age
            
            if file_age > max_age_seconds:
                old_files.append({
                    "filename": filename,
                    "age_hours": file_age / 3600
                })
        except Exception as e:
            logger.warning(f"Error checking file age for {filename}: {str(e)}")
    
    if old_files:
        result = BasicCollectorValidationResult.failure(
            f"Found {len(old_files)} files older than {max_age_hours} hours"
        )
        result.add_detail("old_files", old_files)
        result.add_warning("Old output files may contain outdated data")
        return result
    
    # 성공
    result = BasicCollectorValidationResult.success(
        f"Output directory validation successful ({file_count} files)"
    )
    result.add_stat("file_count", file_count)
    result.add_stat("newest_file_age_hours", min(file_ages.values()) / 3600 if file_ages else 0)
    result.add_stat("oldest_file_age_hours", max(file_ages.values()) / 3600 if file_ages else 0)
    result.add_stat("avg_file_age_hours", sum(file_ages.values()) / len(file_ages) / 3600 if file_ages else 0)
    
    return result

def validate_search_results_distribution(
    search_results: List[Dict[str, Any]],
    min_fields: Optional[List[str]] = None
) -> BasicCollectorValidationResult:
    """
    검색 결과 분포 검증
    
    Args:
        search_results: 검증할 검색 결과 목록
        min_fields: 최소 분포를 확인할 필드 목록
        
    Returns:
        BasicCollectorValidationResult 인스턴스
    """
    if not search_results:
        return BasicCollectorValidationResult.failure(
            "Empty search results"
        )
    
    # 기본 필드 설정
    if min_fields is None:
        min_fields = ["title", "link", "description"]
    
    # 필드 분포 확인
    field_counts = {}
    for field in min_fields:
        field_counts[field] = sum(1 for item in search_results if field in item)
    
    # 필드 커버리지 계산
    result_count = len(search_results)
    field_coverage = {field: count / result_count for field, count in field_counts.items()}
    
    # 낮은 커버리지 필드 확인
    low_coverage_fields = [field for field, coverage in field_coverage.items() if coverage < 0.8]
    
    if low_coverage_fields:
        result = BasicCollectorValidationResult.failure(
            f"Low coverage for fields: {', '.join(low_coverage_fields)}"
        )
        result.add_detail("field_coverage", field_coverage)
        result.add_warning("Low field coverage may indicate inconsistent data")
        return result
    
    # 제목 길이 분포
    title_lengths = [len(item.get("title", "")) for item in search_results if "title" in item]
    if title_lengths:
        avg_title_length = sum(title_lengths) / len(title_lengths)
        min_title_length = min(title_lengths)
        max_title_length = max(title_lengths)
        
        # 비정상적으로 짧은 제목 확인
        if min_title_length < 5:
            result = BasicCollectorValidationResult.failure(
                f"Some titles are too short (minimum: {min_title_length} characters)"
            )
            result.add_detail("min_title_length", min_title_length)
            result.add_warning("Very short titles may indicate truncated or invalid data")
            return result
    
    # 성공
    result = BasicCollectorValidationResult.success(
        f"Search results distribution validation successful ({result_count} results)"
    )
    result.add_stat("result_count", result_count)
    result.add_stat("field_coverage", field_coverage)
    
    if title_lengths:
        result.add_stat("avg_title_length", avg_title_length)
        result.add_stat("min_title_length", min_title_length)
        result.add_stat("max_title_length", max_title_length)
    
    return result

def validate_all_search_results(
    results_dir: str,
    detailed: bool = False
) -> Dict[str, BasicCollectorValidationResult]:
    """
    모든 검색 결과 파일 일괄 검증
    
    Args:
        results_dir: 검색 결과 디렉토리 경로
        detailed: 상세 검증 수행 여부
        
    Returns:
        파일명을 키로 하는 BasicCollectorValidationResult 딕셔너리
    """
    # 디렉토리 존재 확인
    if not os.path.exists(results_dir) or not os.path.isdir(results_dir):
        logger.error(f"Results directory not found: {results_dir}")
        return {}
    
    # JSON 파일 찾기
    json_files = [f for f in os.listdir(results_dir) if f.endswith(".json")]
    
    # 검색 쿼리 추출 정규식
    query_pattern = re.compile(r'search_([^_]+)_\d+\.json')
    
    results = {}
    for filename in json_files:
        file_path = os.path.join(results_dir, filename)
        
        try:
            # 검색 쿼리 추출
            query = None
            match = query_pattern.match(filename)
            if match:
                query = match.group(1)
            
            # 파일 유형 결정
            collector_type = "search"
            if "shopping" in filename:
                collector_type = "shopping"
            elif "trend" in filename:
                collector_type = "trend"
            
            # 파일 검증
            result = validate_basic_collector_data_file(
                file_path, 
                collector_type=collector_type,
                query=query
            )
            
            # 상세 검증 (필요 시)
            if detailed and result.valid and collector_type == "search":
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    items = data.get("items", [])
                    if items:
                        # 검색 결과 분포 검증
                        dist_result = validate_search_results_distribution(items)
                        if not dist_result.valid:
                            # 원래 결과를 경고로 변환
                            result = BasicCollectorValidationResult.success(
                                "Base validation successful but distribution issues found"
                            )
                            result.add_warning(dist_result.message)
                            for key, value in dist_result.details.items():
                                result.add_detail(key, value)
                            for warning in dist_result.warnings:
                                result.add_warning(warning)
                except Exception as e:
                    logger.warning(f"Error during detailed validation of {filename}: {str(e)}")
            
            results[filename] = result
            
            # 로깅
            log_func = logger.info if result.valid else logger.error
            status = "✓" if result.valid else "✗"
            log_func(f"Validation {status} {filename}: {result.message}")
            
            if result.warnings:
                for warning in result.warnings:
                    logger.warning(f"Warning for {filename}: {warning}")
            
        except Exception as e:
            results[filename] = BasicCollectorValidationResult.failure(f"Error during validation: {str(e)}")
            logger.error(f"Error validating {filename}: {str(e)}")
    
    return results

def validate_naver_basic_collector_config(
    config_file: str
) -> BasicCollectorValidationResult:
    """
    네이버 기본 수집기 설정 파일 검증
    
    Args:
        config_file: 설정 파일 경로
        
    Returns:
        BasicCollectorValidationResult 인스턴스
    """
    # 파일 존재 확인
    if not os.path.exists(config_file):
        return BasicCollectorValidationResult.failure(
            f"Config file not found: {config_file}"
        )
    
    try:
        # 파일 로드
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        return BasicCollectorValidationResult.failure(
            f"Invalid JSON format in config file: {str(e)}"
        )
    except Exception as e:
        return BasicCollectorValidationResult.failure(
            f"Error reading config file: {str(e)}"
        )
    
    # 필수 섹션 확인
    required_sections = ["api", "search", "collectors", "cache", "output"]
    missing_sections = [section for section in required_sections if section not in config]
    
    if missing_sections:
        return BasicCollectorValidationResult.failure(
            f"Missing required config sections: {', '.join(missing_sections)}"
        ).add_detail("missing_sections", missing_sections)
    
    # API 설정 검증
    api_config = config.get("api", {})
    if not api_config.get("client_id"):
        return BasicCollectorValidationResult.failure(
            "Missing API client_id in config"
        )
    
    if not api_config.get("client_secret"):
        return BasicCollectorValidationResult.failure(
            "Missing API client_secret in config"
        )
    
    # 검색 설정 검증
    search_config = config.get("search", {})
    if "default_display" not in search_config:
        return BasicCollectorValidationResult.failure(
            "Missing default_display in search config"
        )
    
    # 출력 설정 검증
    output_config = config.get("output", {})
    if "base_dir" not in output_config:
        return BasicCollectorValidationResult.failure(
            "Missing base_dir in output config"
        )
    
    # 캐시 설정 검증
    cache_config = config.get("cache", {})
    if "enabled" not in cache_config:
        return BasicCollectorValidationResult.failure(
            "Missing enabled flag in cache config"
        )
    
    if cache_config.get("enabled") and "ttl_seconds" not in cache_config:
        return BasicCollectorValidationResult.failure(
            "Missing ttl_seconds in enabled cache config"
        )
    
    # 수집기 설정 검증
    collectors_config = config.get("collectors", {})
    if not collectors_config:
        return BasicCollectorValidationResult.failure(
            "Empty collectors configuration"
        )
    
    # 성공
    result = BasicCollectorValidationResult.success(
        "Basic collector configuration validation successful"
    )
    
    # 경고: 환경 변수 참조 확인
    env_var_pattern = re.compile(r'\${([^}]+)}')
    config_str = json.dumps(config)
    env_vars = set(env_var_pattern.findall(config_str))
    
    missing_env_vars = [var for var in env_vars if os.environ.get(var) is None]
    if missing_env_vars:
        result.add_warning(
            f"Configuration references {len(missing_env_vars)} undefined environment variables"
        ).add_detail("missing_env_vars", missing_env_vars)
    
    return result

# 간단한 사용 예제
if __name__ == "__main__":
    # 설정 파일 검증 예제
    import sys
    
    if len(sys.argv) > 1:
        config_file = sys.argv[1]
        print(f"Validating Naver basic collector config: {config_file}")
        
        result = validate_naver_basic_collector_config(config_file)
        
        if result.valid:
            print(f"✓ Config validation successful: {result.message}")
            
            if result.warnings:
                print("\nWarnings:")
                for warning in result.warnings:
                    print(f"  ! {warning}")
            
            sys.exit(0)
        else:
            print(f"✗ Config validation failed: {result.message}")
            
            if result.details:
                print("\nDetails:")
                for key, value in result.details.items():
                    print(f"  - {key}: {value}")
            
            sys.exit(1)
    else:
        print("Usage: python base_collector_validator.py <config_file>")
        sys.exit(1)
