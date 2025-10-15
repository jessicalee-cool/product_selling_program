"""
중앙 날짜 관리자 (Central Date Manager)

네이버 API 수집기들의 날짜 설정을 중앙에서 관리하는 모듈입니다.
기존 하드코딩된 날짜 문제를 해결하고 일관성 있는 날짜 제공을 목적으로 합니다.

주요 기능:
1. 동적 날짜 계산 (실시간 모드)
2. 과거 날짜 제공 (히스토리컬 모드)  
3. 사용자 정의 날짜 (커스텀 모드)
4. 환경 변수 기반 제어
5. 기존 시스템과의 호환성 보장

사용법:
    from utils.common.date_manager import get_default_start_date, get_default_end_date
    
    start_date = get_default_start_date()
    end_date = get_default_end_date()

작성일: 2025-07-22
작성자: Claude Assistant
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from pathlib import Path

# 환경 변수 설정
DEFAULT_MODE = os.getenv("NAVER_API_DATE_MODE", "realtime")
DEFAULT_RANGE_DAYS = int(os.getenv("NAVER_API_RANGE_DAYS", "30"))

# ===== 2025-07-28 과거 데이터 수집을 위한 추가 =====
# 목적: Historical 데이터 수집 시 날짜를 강제로 지정하기 위함
# 사용법: 환경변수 설정 후 수집 실행
#   - HISTORICAL_FORCE_START_DATE="2023-01-01"
#   - HISTORICAL_FORCE_END_DATE="2023-12-31"
# 제거 방법: 환경변수 삭제 또는 아래 두 줄 주석 처리
FORCE_START_DATE = os.getenv("HISTORICAL_FORCE_START_DATE")
FORCE_END_DATE = os.getenv("HISTORICAL_FORCE_END_DATE")
# ===== 수정 끝 =====


class DateManager:
    """중앙 날짜 관리 클래스"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        날짜 관리자 초기화
        
        Args:
            config_path: 설정 파일 경로 (선택사항)
        """
        self.config_path = config_path
        self.config = self._load_config()
        
    def _load_config(self) -> Dict:
        """설정 파일 로드"""
        if self.config_path and Path(self.config_path).exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        
        # 기본 설정 반환
        return {
            "realtime": {
                "mode": "dynamic",
                "range_days": DEFAULT_RANGE_DAYS,
                "description": "최근 N일간의 실시간 데이터"
            },
            "historical_2023": {
                "mode": "static", 
                "start_date": "2023-01-01",
                "end_date": "2023-12-31",
                "description": "2023년 전체 과거 데이터"
            },
            "historical_2024": {
                "mode": "static",
                "start_date": "2024-01-01", 
                "end_date": "2024-12-31",
                "description": "2024년 전체 과거 데이터"
            },
            "historical_2025": {
                "mode": "static",
                "start_date": "2025-01-01",
                "end_date": "2025-07-22", 
                "description": "2025년 현재까지 데이터"
            },
            "legacy_trend": {
                "mode": "static",
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "description": "기존 Trend API 호환"
            },
            "legacy_basic": {
                "mode": "static", 
                "start_date": "2025-04-28",
                "end_date": "2025-05-28",
                "description": "기존 기본수집기 호환"
            }
        }
    
    def get_dates(self, mode: str = None) -> Tuple[str, str]:
        """
        지정된 모드에 따른 시작/종료 날짜 반환
        
        Args:
            mode: 날짜 모드 ('realtime', 'historical_2023', 'custom' 등)
            
        Returns:
            (start_date, end_date) 튜플
        """
        # ===== 2025-07-28 과거 데이터 수집을 위한 추가 =====
        # 환경변수로 날짜가 강제 지정된 경우 우선 적용
        # 이 부분이 모든 날짜 설정보다 우선순위가 높음
        if FORCE_START_DATE and FORCE_END_DATE:
            return FORCE_START_DATE, FORCE_END_DATE
        # ===== 수정 끝 =====
        
        if mode is None:
            mode = DEFAULT_MODE
            
        config = self.config.get(mode, self.config.get("realtime"))
        
        if config["mode"] == "dynamic":
            return self._get_dynamic_dates(config)
        elif config["mode"] == "static":
            return config["start_date"], config["end_date"]
        else:
            # 기본값 (실시간)
            return self._get_dynamic_dates(self.config["realtime"])
    
    def _get_dynamic_dates(self, config: Dict) -> Tuple[str, str]:
        """동적 날짜 계산"""
        today = datetime.now()
        range_days = config.get("range_days", DEFAULT_RANGE_DAYS)
        
        end_date = today.strftime("%Y-%m-%d")
        start_date = (today - timedelta(days=range_days)).strftime("%Y-%m-%d")
        
        return start_date, end_date
    
    def get_start_date(self, mode: str = None) -> str:
        """시작 날짜만 반환"""
        start_date, _ = self.get_dates(mode)
        return start_date
    
    def get_end_date(self, mode: str = None) -> str:
        """종료 날짜만 반환"""
        _, end_date = self.get_dates(mode)
        return end_date
    
    def get_current_time(self) -> datetime:
        """
        현재 시간을 datetime 객체로 반환
        
        Returns:
            datetime: 현재 시간
        """
        return datetime.now()
    
    def get_current_time_iso(self) -> str:
        """
        현재 시간을 ISO format 문자열로 반환
        
        Returns:
            str: ISO format의 현재 시간 (예: '2024-12-26T14:30:00.000000')
        """
        return self.get_current_time().isoformat()


# 전역 인스턴스 (싱글톤 패턴)
_date_manager = None

def get_date_manager() -> DateManager:
    """날짜 관리자 싱글톤 인스턴스 반환"""
    global _date_manager
    if _date_manager is None:
        _date_manager = DateManager()
    return _date_manager


# 편의 함수들 (기존 코드와의 호환성을 위함)
def get_default_dates(mode: str = None) -> Dict[str, str]:
    """
    기본 날짜 딕셔너리 반환
    
    Args:
        mode: 날짜 모드
        
    Returns:
        {"start_date": "YYYY-MM-DD", "end_date": "YYYY-MM-DD"}
    """
    manager = get_date_manager()
    start_date, end_date = manager.get_dates(mode)
    
    return {
        "start_date": start_date,
        "end_date": end_date
    }

def get_default_start_date(mode: str = None) -> str:
    """기본 시작 날짜 반환 (기존 하드코딩 대체용)"""
    manager = get_date_manager()
    return manager.get_start_date(mode)

def get_default_end_date(mode: str = None) -> str:
    """기본 종료 날짜 반환 (기존 하드코딩 대체용)"""
    manager = get_date_manager()
    return manager.get_end_date(mode)

def get_realtime_dates() -> Dict[str, str]:
    """실시간 날짜 반환"""
    return get_default_dates("realtime")

def get_historical_dates(year: str = "2023") -> Dict[str, str]:
    """과거 연도별 날짜 반환"""
    mode = f"historical_{year}"
    return get_default_dates(mode)

def get_legacy_trend_dates() -> Dict[str, str]:
    """기존 Trend API 호환 날짜 반환"""
    return get_default_dates("legacy_trend")

def get_legacy_basic_dates() -> Dict[str, str]:
    """기존 기본수집기 호환 날짜 반환"""
    return get_default_dates("legacy_basic")


# 테스트 및 검증 함수
def test_date_manager():
    """날짜 관리자 테스트"""
    print("=== 중앙 날짜 관리자 테스트 ===")
    print()
    
    print("1. 실시간 날짜:")
    realtime = get_realtime_dates()
    print(f"   시작: {realtime['start_date']}")
    print(f"   종료: {realtime['end_date']}")
    print()
    
    print("2. 과거 데이터 (2023년):")
    historical = get_historical_dates("2023")
    print(f"   시작: {historical['start_date']}")
    print(f"   종료: {historical['end_date']}")
    print()
    
    print("3. 기존 호환 (Trend API):")
    legacy_trend = get_legacy_trend_dates()
    print(f"   시작: {legacy_trend['start_date']}")
    print(f"   종료: {legacy_trend['end_date']}")
    print()
    
    print("4. 기존 호환 (기본수집기):")
    legacy_basic = get_legacy_basic_dates()
    print(f"   시작: {legacy_basic['start_date']}")
    print(f"   종료: {legacy_basic['end_date']}")
    print()
    
    print("5. 편의 함수:")
    print(f"   기본 시작: {get_default_start_date()}")
    print(f"   기본 종료: {get_default_end_date()}")


if __name__ == "__main__":
    test_date_manager()
