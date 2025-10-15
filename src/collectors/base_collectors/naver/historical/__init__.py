"""
Historical 패키지 초기화 파일

이 패키지는 과거 데이터 수집을 위한 모듈들을 포함합니다:
- data_validator: 데이터 검증 및 경고
- historical_api_manager: API Manager Wrapper (추후 이동 예정)
- naver_base_historical_collector: Historical 수집기 (추후 이동 예정)
"""

from .data_validator import HistoricalDataValidator, validate_historical_data

__all__ = [
    'HistoricalDataValidator',
    'validate_historical_data'
]
