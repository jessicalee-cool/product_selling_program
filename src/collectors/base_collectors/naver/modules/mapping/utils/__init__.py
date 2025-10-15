"""
네이버 매핑 모듈 유틸리티 패키지

이 패키지는 매핑 모듈에서 사용하는 공통 유틸리티를 제공합니다.
"""

__version__ = '0.1.0'

# 편의를 위한 직접 임포트 제공
from .mapping_cache import MappingCache
from .confidence_calculator import ConfidenceCalculator

__all__ = [
    'MappingCache',
    'ConfidenceCalculator',
]
