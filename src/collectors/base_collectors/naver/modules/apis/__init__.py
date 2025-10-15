"""
네이버 API 모듈 패키지

이 패키지는 네이버의 다양한 API 클라이언트를 제공합니다.
"""

# 세부 API 클라이언트 (core 폴더에 있음)
from .core.blog_api import BlogAPI
from .core.category_api import CategoryAPI
from .core.shopping_api import ShoppingAPI
from .core.shopping_insight_api import ShoppingInsightAPI
from .core.trend_api import TrendAPI
from .core.news_api import NewsAPI
from .core.web_api import WebAPI

# 팩토리 함수 (있으면 import, 없으면 생략)
try:
    from .core.blog_api import get_blog_api
except ImportError:
    def get_blog_api(**kwargs):
        return BlogAPI(**kwargs)

try:
    from .core.category_api import get_category_api
except ImportError:
    def get_category_api(**kwargs):
        return CategoryAPI(**kwargs)

try:
    from .core.shopping_api import get_shopping_api
except ImportError:
    def get_shopping_api(**kwargs):
        return ShoppingAPI(**kwargs)

try:
    from .core.shopping_insight_api import get_shopping_insight_api
except ImportError:
    def get_shopping_insight_api(**kwargs):
        return ShoppingInsightAPI(**kwargs)

try:
    from .core.trend_api import get_trend_api
except ImportError:
    def get_trend_api(**kwargs):
        return TrendAPI(**kwargs)

try:
    from .core.news_api import get_news_api
except ImportError:
    def get_news_api(**kwargs):
        return NewsAPI(**kwargs)

try:
    from .core.web_api import get_web_api
except ImportError:
    def get_web_api(**kwargs):
        return WebAPI(**kwargs)

__all__ = [
    # 클래스
    'BlogAPI',
    'CategoryAPI', 
    'ShoppingAPI',
    'ShoppingInsightAPI',
    'TrendAPI',
    'NewsAPI',
    'WebAPI',
    
    # 팩토리 함수
    'get_blog_api',
    'get_category_api',
    'get_shopping_api',
    'get_shopping_insight_api',
    'get_trend_api',
    'get_news_api',
    'get_web_api',
]
