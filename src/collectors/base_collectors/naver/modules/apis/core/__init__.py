"""
네이버 API Core 모듈
"""

from .blog_api import BlogAPI
from .category_api import CategoryAPI
from .datalab_api import DataLabAPI
from .shopping_api import ShoppingAPI
from .shopping_insight_api import ShoppingInsightAPI
from .trend_api import TrendAPI
from .news_api import NewsAPI
from .web_api import WebAPI

# 팩토리 함수들
def get_blog_api(**kwargs):
    return BlogAPI(**kwargs)

def get_category_api(**kwargs):
    return CategoryAPI(**kwargs)

def get_datalab_api(**kwargs):
    return DataLabAPI(**kwargs)

def get_shopping_api(**kwargs):
    return ShoppingAPI(**kwargs)

def get_shopping_insight_api(**kwargs):
    return ShoppingInsightAPI(**kwargs)

def get_trend_api(**kwargs):
    return TrendAPI(**kwargs)

def get_news_api(**kwargs):
    return NewsAPI(**kwargs)

def get_web_api(**kwargs):
    return WebAPI(**kwargs)

__all__ = [
    'BlogAPI',
    'CategoryAPI',
    'DataLabAPI',
    'ShoppingAPI',
    'ShoppingInsightAPI',
    'TrendAPI',
    'NewsAPI',
    'WebAPI',
    'get_blog_api',
    'get_category_api',
    'get_datalab_api',
    'get_shopping_api',
    'get_shopping_insight_api',
    'get_trend_api',
    'get_news_api',
    'get_web_api',
]
