"""
네이버 기본 수집기 오류 처리 및 검증 패키지

이 패키지는 네이버 기본 수집기에 특화된 오류 처리 및 검증 기능을 독립적으로 제공합니다.
외부 의존성 없이 모든 필요한 기능을 자체적으로 구현합니다.
"""

from .handlers.base_collector_error_handler import (
    # 기본 오류 클래스
    NaverAPIError,
    NaverQuotaExceededError,
    NaverAuthError,
    NaverResponseParsingError,
    
    # 유틸리티 함수
    parse_naver_error_response,
    safe_execute,
    retry,
    
    # 기본 수집기 특화 클래스 및 함수
    NaverCategorySearchError,
    NaverBasicSearchError,
    NaverKeywordAnalysisError,
    NaverBasicCollectorConfigError,
    BasicCollectorErrorContext,
    process_basic_collector_error,
    retry_with_category_fallback,
    safe_category_lookup,
    validate_basic_collector_config
)

from .validation.base_collector_validator import (
    # 기본 검증 클래스 및 함수
    ValidationResult,
    validate_search_response,
    validate_shopping_response,
    validate_keyword_stats,
    validate_category_response,
    validate_naver_item,
    check_duplicate_items,
    generate_validation_report,
    
    # 기본 수집기 특화 검증 클래스 및 함수
    BasicCollectorValidationResult,
    validate_basic_search_params,
    validate_search_response_with_context,
    validate_category_keyword_mapping,
    validate_search_results_distribution,
    validate_basic_collector_cache,
    validate_basic_collector_data_file,
    validate_collector_output_directory,
    validate_all_search_results,
    validate_naver_basic_collector_config
)

__all__ = [
    # 기본 오류 클래스
    'NaverAPIError',
    'NaverQuotaExceededError',
    'NaverAuthError',
    'NaverResponseParsingError',
    
    # 유틸리티 함수
    'parse_naver_error_response',
    'safe_execute',
    'retry',
    
    # 기본 수집기 특화 오류 클래스 및 함수
    'NaverCategorySearchError',
    'NaverBasicSearchError',
    'NaverKeywordAnalysisError',
    'NaverBasicCollectorConfigError',
    'BasicCollectorErrorContext',
    'process_basic_collector_error',
    'retry_with_category_fallback',
    'safe_category_lookup',
    'validate_basic_collector_config',
    
    # 기본 검증 클래스 및 함수
    'ValidationResult',
    'validate_search_response',
    'validate_shopping_response',
    'validate_keyword_stats',
    'validate_category_response',
    'validate_naver_item',
    'check_duplicate_items',
    'generate_validation_report',
    
    # 기본 수집기 특화 검증 클래스 및 함수
    'BasicCollectorValidationResult',
    'validate_basic_search_params',
    'validate_search_response_with_context',
    'validate_category_keyword_mapping',
    'validate_search_results_distribution',
    'validate_basic_collector_cache',
    'validate_basic_collector_data_file',
    'validate_collector_output_directory',
    'validate_all_search_results',
    'validate_naver_basic_collector_config'
]
