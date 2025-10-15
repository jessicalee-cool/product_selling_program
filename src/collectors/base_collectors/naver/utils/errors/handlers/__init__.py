"""
네이버 기본 수집기 특화 오류 클래스들
"""

from .base_collector_error_handler import (
    NaverCategorySearchError,
    NaverBasicSearchError,
    NaverKeywordAnalysisError,
    NaverBasicCollectorConfigError,
    BasicCollectorErrorContext,
    process_basic_collector_error,
    retry_with_category_fallback,
    safe_category_lookup
)

__all__ = [
    'NaverCategorySearchError',
    'NaverBasicSearchError',
    'NaverKeywordAnalysisError',
    'NaverBasicCollectorConfigError',
    'BasicCollectorErrorContext',
    'process_basic_collector_error',
    'retry_with_category_fallback',
    'safe_category_lookup'
]
