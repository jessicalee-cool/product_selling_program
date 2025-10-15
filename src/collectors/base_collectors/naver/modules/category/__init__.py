"""
네이버 카테고리 모듈

이 패키지는 네이버 쇼핑 카테고리 관련 모듈을 제공합니다.
플랫폼별 분리 마스터 플랜에 따라 네이버 전용으로 구현되었습니다.
"""

from .naver_category_manager import NaverCategoryManager
from .naver_category_collector import CategoryCollector as NaverCategoryCollector
from .naver_hierarchy_builder import HierarchyBuilder as NaverHierarchyBuilder
from .naver_data_validator import DataValidator as NaverDataValidator

__all__ = [
    'NaverCategoryManager',
    'NaverCategoryCollector',
    'NaverHierarchyBuilder',
    'NaverDataValidator'
]
