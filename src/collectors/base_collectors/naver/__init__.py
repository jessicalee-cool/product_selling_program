"""
네이버 데이터 수집기 패키지
"""

# 버전 정보
__version__ = "5.0.0"

# 기본 임포트
from .naver_base_collector import NaverBaseCollector

# 편의성을 위한 기본 인스턴스 - 제거
# collector = NaverBaseCollector()  # 이 부분이 문제를 일으킴

__all__ = [
    'NaverBaseCollector',
    # 'collector'  # collector도 export 목록에서 제거
]
