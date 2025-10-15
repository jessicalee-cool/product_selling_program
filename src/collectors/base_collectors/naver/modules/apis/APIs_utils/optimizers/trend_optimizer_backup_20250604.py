"""
트렌드 API 최적화 모듈

이 모듈은 네이버 검색어 트렌드 API 요청을 최적화하기 위한 유틸리티를 제공합니다.
주요 기능:
- 날짜 범위 최적화
- 데이터 단위(time_unit) 최적화
- 키워드 그룹 구성
"""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
from utils.common.logging_utils import get_logger

from ..config_loader import load_config

# 로거 설정
logger = get_logger("apis_utils.optimizers.trend")

# 로그 오버플로우 방지 설정 제거
# setup_optimized_logging("apis_utils.optimizers.trend")

def optimize_trend_params(keywords: Union[str, List[str]], category_params: Dict = None, **kwargs) -> Dict[str, Any]:
    """
    트렌드 API 파라미터 최적화
    
    Args:
        keywords: 검색 키워드 또는 키워드 리스트
        category_params: 카테고리별 최적화 설정 (선택사항)
            - search_params: 검색 파라미터
            - demographics: 인구통계 정보
        **kwargs: 추가 파라미터
            - start_date: 시작 날짜 (YYYY-MM-DD)
            - end_date: 종료 날짜 (YYYY-MM-DD)
            - time_unit: 시간 단위 (date, week, month)
            - gender: 성별 필터
            - ages: 연령대 필터
            
    Returns:
        Dict: 최적화된 파라미터
    """
    start_time = datetime.now()
    try:
        # 최적화 설정 로드
        optimization_config = load_config("mapping", "naver", "search_optimization")
        trend_settings = optimization_config.get("api_settings", {}).get("trend", {})
        
        # 카테고리별 인구통계 정보 적용
        demographics = {}
        if category_params and "demographics" in category_params:
            demographics = category_params.get("demographics", {})
        
        # 키워드 처리
        if isinstance(keywords, str):
            keyword_list = [keywords]
            group_name = kwargs.get('group_name', keywords)
        else:
            keyword_list = keywords
            group_name = kwargs.get('group_name', '키워드 그룹')
        
        # 날짜 처리
        today = datetime.now()
        
        if not kwargs.get('end_date'):
            end_date = today.strftime("%Y-%m-%d")
        else:
            end_date = kwargs.get('end_date')
        
        if not kwargs.get('start_date'):
            # 기본 기간 설정 (트렌드 특성에 맞게)
            default_period = int(trend_settings.get("default_period_days", 30))
            start_date_obj = today - timedelta(days=default_period)
            start_date = start_date_obj.strftime("%Y-%m-%d")
        else:
            start_date = kwargs.get('start_date')
        
        # 시간 단위 최적화
        time_unit = kwargs.get('time_unit', 'week')  # 기본값: 주간
        
        # 날짜 차이 계산
        try:
            start_obj = datetime.strptime(start_date, "%Y-%m-%d")
            end_obj = datetime.strptime(end_date, "%Y-%m-%d")
            date_diff = (end_obj - start_obj).days
            
            # 기간에 따른 시간 단위 최적화
            if kwargs.get('time_unit') is None:  # 사용자가 명시적으로 지정하지 않은 경우만
                if date_diff <= 10:
                    time_unit = 'date'  # 10일 이하: 일간
                elif date_diff <= 90:
                    time_unit = 'week'  # 90일 이하: 주간
                else:
                    time_unit = 'month'  # 91일 이상: 월간
        except Exception as e:
            logger.warning(f"날짜 파싱 오류 (기본 시간 단위 사용): {e}")
        
        # 요청 데이터 구성
        request_data = {
            "start_date": start_date,
            "end_date": end_date,
            "time_unit": time_unit,
            "keywordGroups": [
                {
                    "groupName": group_name,  # camelCase 사용 (네이버 API 규칙)
                    "keywords": keyword_list
                }
            ]
        }
        
        # 카테고리별 최적화된 인구통계 적용
        if demographics:
            # 성별 필터
            if "gender" in demographics and not kwargs.get('gender'):
                request_data["gender"] = demographics["gender"]
                
            # 연령대 필터
            if "age" in demographics and demographics["age"] and not kwargs.get('ages'):
                request_data["ages"] = demographics["age"]
        
        # 성별 필터 적용 (있는 경우 - 직접 지정이 우선)
        if 'gender' in kwargs:
            request_data["gender"] = kwargs.get('gender')
        
        # 연령대 필터 적용 (있는 경우 - 직접 지정이 우선)
        if 'ages' in kwargs:
            request_data["ages"] = kwargs.get('ages')
        elif trend_settings.get("use_default_ages", True) and "ages" not in request_data:
            # 기본 연령대 적용 (모든 연령대)
            request_data["ages"] = ["1", "2", "3", "4", "5", "6"]
        
        # 기기 필터 적용 (있는 경우)
        if 'device' in kwargs:
            request_data["device"] = kwargs.get('device')
        
        # 카테고리별 최적화된 검색 파라미터 적용
        if category_params and "search_params" in category_params:
            search_params = category_params.get("search_params", {})
            # 직접 지정되지 않은 항목만 적용
            for key, value in search_params.items():
                if key not in request_data and key not in ["keywordGroups", "keywords"]:
                    request_data[key] = value
        
        # 모든 추가 파라미터 병합 (네이버 API 호환 파라미터만)
        allowed_params = ["timeframe", "gender", "ages", "device", "division"]
        for key, value in kwargs.items():
            if key in allowed_params and key not in request_data:
                request_data[key] = value
        
        logger.debug(f"트렌드 검색 최적화 파라미터: {request_data}")
        
        # 최적화 파라미터에 인구통계 정보 포함
        if demographics:
            request_data["demographics"] = demographics
            
        return request_data
        
    except Exception as e:
        logger.error(f"트렌드 파라미터 최적화 실패: {str(e)}")
        # 기본 파라미터 반환
        return {
            "start_date": (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"),
            "end_date": datetime.now().strftime("%Y-%m-%d"),
            "time_unit": "week",
            "keywordGroups": [
                {
                    "groupName": "기본 그룹",
                    "keywords": keywords if isinstance(keywords, list) else [keywords]
                }
            ]
        }
    finally:
        # 성능 로깅
        elapsed = (datetime.now() - start_time).total_seconds() * 1000
        if elapsed > 50:  # 50ms 이상 걸리면 로깅
            logger.info(f"트렌드 파라미터 최적화 소요시간: {elapsed:.2f}ms")