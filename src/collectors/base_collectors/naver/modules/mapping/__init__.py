"""
네이버 매핑 모듈 패키지

이 패키지는 네이버 설정 파일과 1대1로 대응하는 매핑 모듈을 제공합니다.
데이터-카테고리 매핑 및 플랫폼 간 매핑을 효율적으로 처리합니다.
"""

__version__ = '0.1.1'

# 편의를 위한 직접 임포트 제공
from .mapping_manager import MappingManager, get_mapping_manager
from .category_mapper import CategoryMapper
from .cross_platform_mapper import CrossPlatformMapper
from .search_config_provider import SearchConfigProvider
from .search_optimizer import SearchOptimizer
from .demographics_mapper import DemographicsMapper, get_demographics_mapper
from .price_range_mapper import PriceRangeMapper, get_price_range_mapper

# 4단계 모듈 추가
from .hierarchy_manager import HierarchyManager, get_hierarchy_manager
from .category_enhancer import CategoryEnhancer, get_category_enhancer
from .settings_provider import SettingsProvider, get_settings_provider

__all__ = [
    'MappingManager', 'get_mapping_manager',
    'CategoryMapper', 'CrossPlatformMapper',
    'SearchConfigProvider', 'SearchOptimizer',
    'DemographicsMapper', 'get_demographics_mapper',
    'PriceRangeMapper', 'get_price_range_mapper',
    'HierarchyManager', 'get_hierarchy_manager',
    'CategoryEnhancer', 'get_category_enhancer',
    'SettingsProvider', 'get_settings_provider',
]
