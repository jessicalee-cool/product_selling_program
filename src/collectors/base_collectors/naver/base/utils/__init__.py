"""
Base API 유틸리티 모듈
- 확산 감지
- 타임존 처리
- 시계열 분석
"""

from .expansion_detector import ExpansionDetector
from .timezone_fixer import TimezoneFixer
from .timeseries_analyzer import DateExtractor, TimeSeriesAnalysisManager

__all__ = [
    'ExpansionDetector',
    'TimezoneFixer',
    'DateExtractor',
    'TimeSeriesAnalysisManager'
]


# 편의 함수들
def detect_expansion(data):
    """확산 정보 감지 헬퍼"""
    return ExpansionDetector.detect_expansion_info(data)


def has_expansion(data):
    """확산 여부 확인 헬퍼"""
    return ExpansionDetector.has_expansion(data)


def extract_date(item, api_type):
    """날짜 추출 헬퍼"""
    return DateExtractor.extract_date(item, api_type)


def make_timezone_aware(dt, tz=None):
    """타임존 변환 헬퍼"""
    return TimezoneFixer.make_aware(dt, tz)
