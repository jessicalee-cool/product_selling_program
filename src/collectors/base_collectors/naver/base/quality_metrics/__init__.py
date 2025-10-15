"""
품질 메트릭 패키지
각 API별 품질 평가 클래스를 제공합니다.
"""

from .base import BaseQualityMetrics
from .blog import BlogQualityMetrics
from .shopping import ShoppingQualityMetrics
from .trend import TrendQualityMetrics
from .datalab import DataLabQualityMetrics
from .news import NewsQualityMetrics
from .web import WebQualityMetrics
from .shopping_insight import ShoppingInsightQualityMetrics
from .category import CategoryQualityMetrics
from .manager import IntegratedQualityManager

__all__ = [
    'BaseQualityMetrics',
    'BlogQualityMetrics',
    'ShoppingQualityMetrics',
    'TrendQualityMetrics',
    'DataLabQualityMetrics',
    'NewsQualityMetrics',
    'WebQualityMetrics',
    'ShoppingInsightQualityMetrics',
    'CategoryQualityMetrics',
    'IntegratedQualityManager',
    'get_quality_metrics',
]

def get_quality_metrics(api_type: str):
    """
    API 타입에 따른 품질 메트릭 객체 반환
    
    Args:
        api_type: API 타입 ('blog', 'shopping', 'trend', 등)
        
    Returns:
        해당 API의 품질 메트릭 클래스 또는 None
    """
    metrics_map = {
        'blog': BlogQualityMetrics,
        'shopping': ShoppingQualityMetrics,
        'trend': TrendQualityMetrics,
        'datalab': DataLabQualityMetrics,
        'news': NewsQualityMetrics,
        'web': WebQualityMetrics,
        'shopping_insight': ShoppingInsightQualityMetrics,
        'category': CategoryQualityMetrics,
    }
    return metrics_map.get(api_type.lower())
