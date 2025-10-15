"""
API 요청 최적화 유틸리티 패키지

이 패키지는 각 API 유형별 최적화 기능을 제공합니다.
주요 기능:
- 각 API에 적합한 요청 파라미터 최적화
- 성능 및 품질 밸런싱
- 리소스 사용량 제어

API 매니저와 연동되어 최적의 API 요청을 구성합니다.

Version: 2.0
Last Updated: 2025-05-21
"""

from utils.common.logging_utils import get_logger
from .shopping_optimizer import ShoppingOptimizer, optimize_shopping_params
from .blog_optimizer import optimize_blog_params
from .trend_optimizer import optimize_trend_params

# 최적화 유틸리티 팩토리
# @log_errors()
# @performance_log(threshold_ms=20)
def get_optimizer(api_type):
    """
    API 유형에 맞는 최적화 유틸리티 반환
    
    Args:
        api_type: API 유형 (shopping, blog, trend, ...)
        
    Returns:
        Object: 최적화 유틸리티 객체 또는 함수
    """
    optimizers = {
        "shopping": ShoppingOptimizer(),
        "shop": ShoppingOptimizer(),
        "blog": optimize_blog_params,
        "trend": optimize_trend_params,
        "search_trend": optimize_trend_params,
        "news": optimize_blog_params,  # 블로그와 유사한 최적화 사용
        "datalab": optimize_trend_params  # 트렌드와 유사한 최적화 사용
    }
    
    return optimizers.get(api_type)
