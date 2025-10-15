"""
네이버 기본 수집기 특화 검증 함수들
"""

from .base_collector_validator import (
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
