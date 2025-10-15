"""
타임존 문제 해결을 위한 유틸리티
"""
from datetime import datetime, timezone
import pytz


class TimezoneFixer:
    """타임존 관련 문제 해결"""
    
    @staticmethod
    def make_aware(dt: datetime, tz=None) -> datetime:
        """naive datetime을 aware datetime으로 변환"""
        if dt.tzinfo is not None:
            return dt  # 이미 aware
        
        if tz is None:
            tz = pytz.timezone('Asia/Seoul')  # 기본 한국 시간대
            
        return tz.localize(dt)
    
    @staticmethod
    def make_naive(dt: datetime) -> datetime:
        """aware datetime을 naive datetime으로 변환"""
        if dt.tzinfo is None:
            return dt  # 이미 naive
            
        return dt.replace(tzinfo=None)
    
    @staticmethod
    def safe_compare(dt1: datetime, dt2: datetime) -> int:
        """타임존 안전 비교
        Returns: -1 if dt1 < dt2, 0 if equal, 1 if dt1 > dt2
        """
        # 둘 다 naive로 변환하여 비교
        dt1_naive = TimezoneFixer.make_naive(dt1)
        dt2_naive = TimezoneFixer.make_naive(dt2)
        
        if dt1_naive < dt2_naive:
            return -1
        elif dt1_naive > dt2_naive:
            return 1
        else:
            return 0
    
    @staticmethod
    def parse_date_string(date_str: str) -> datetime:
        """다양한 날짜 문자열 파싱"""
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%S.%f',
            '%Y-%m-%dT%H:%M:%S%z',
            '%Y-%m-%dT%H:%M:%S.%f%z',
            '%Y%m%d',
            '%Y-%m-%d',
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return TimezoneFixer.make_aware(dt)
            except ValueError:
                continue
                
        # 모든 형식 실패 시 현재 시간 반환
        return TimezoneFixer.make_aware(datetime.now())
