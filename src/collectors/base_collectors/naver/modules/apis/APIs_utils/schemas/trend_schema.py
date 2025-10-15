"""
트렌드 API 스키마 모듈

이 모듈은 네이버 검색어 트렌드 API의 요청 및 응답 데이터 구조를 정의합니다.
주요 기능:
- 트렌드 요청 데이터 구조 정의
- 트렌드 응답 데이터 구조 정의
- 데이터 유효성 검증
"""

from typing import Dict, List, Any, Optional, Union
from datetime import datetime, timedelta
from utils.common.logging_utils import get_logger
import json

# 로거 설정
logger = get_logger("apis_utils.schemas.trend")

class TrendKeywordGroup:
    """검색어 트렌드 키워드 그룹 정의"""
    
    def __init__(self, group_name: str, keywords: List[str]):
        """
        키워드 그룹 초기화
        
        Args:
            group_name (str): 그룹 이름
            keywords (List[str]): 키워드 목록
        """
        self.group_name = group_name
        self.keywords = keywords
        
    def to_dict(self) -> Dict[str, Any]:
        """
        API 요청용 딕셔너리 반환
        
        Returns:
            Dict[str, Any]: API 요청 형식 딕셔너리
        """
        return {
            "groupName": self.group_name,
            "keywords": self.keywords
        }

class TrendRequestData:
    """검색어 트렌드 API 요청 데이터 구조"""
    
    def __init__(self, 
                 keyword_groups: List[TrendKeywordGroup] = None,
                 start_date: str = None, 
                 end_date: str = None,
                 time_unit: str = 'week',
                 device: str = 'pc',
                 gender: str = 'a',
                 ages: List[str] = None):
        """
        트렌드 요청 데이터 초기화
        
        Args:
            keyword_groups (List[TrendKeywordGroup], optional): 키워드 그룹 목록
            start_date (str, optional): 시작 날짜 (YYYY-MM-DD)
            end_date (str, optional): 종료 날짜 (YYYY-MM-DD)
            time_unit (str): 시간 단위 (date, week, month)
            device (str): 기기 유형 (pc, mo)
            gender (str): 성별 (m, f, a)
            ages (List[str], optional): 연령대 코드 목록
        """
        self.keyword_groups = keyword_groups or []
        
        # 날짜 기본값 설정
        if not end_date:
            self.end_date = datetime.now().strftime("%Y-%m-%d")
        else:
            self.end_date = end_date
            
        if not start_date:
            self.start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        else:
            self.start_date = start_date
            
        self.time_unit = time_unit
        self.device = device
        self.gender = gender
        self.ages = ages or ["3", "4", "5", "6", "7", "8"]  # 기본값: 20-49세
        
    def add_keyword_group(self, group_name: str, keywords: Union[str, List[str]]):
        """
        키워드 그룹 추가
        
        Args:
            group_name (str): 그룹 이름
            keywords (Union[str, List[str]]): 키워드 또는 키워드 목록
        """
        if isinstance(keywords, str):
            keyword_list = [keywords]
        else:
            keyword_list = keywords
            
        self.keyword_groups.append(TrendKeywordGroup(group_name, keyword_list))
        
    def to_dict(self) -> Dict[str, Any]:
        """
        API 요청용 딕셔너리 반환
        
        Returns:
            Dict[str, Any]: API 요청 형식 딕셔너리
        """
        return {
            "startDate": self.start_date,
            "endDate": self.end_date,
            "timeUnit": self.time_unit,
            "keywordGroups": [group.to_dict() for group in self.keyword_groups],
            "device": self.device,
            "gender": self.gender,
            "ages": self.ages
        }
        
    def validate(self) -> List[str]:
        """
        요청 데이터 유효성 검증
        
        Returns:
            List[str]: 오류 메시지 목록 (비어있으면 검증 성공)
        """
        errors = []
        
        # 키워드 그룹 검증
        if not self.keyword_groups:
            errors.append("최소 하나 이상의 키워드 그룹이 필요합니다.")
        
        # 날짜 형식 검증
        try:
            start = datetime.strptime(self.start_date, "%Y-%m-%d")
            end = datetime.strptime(self.end_date, "%Y-%m-%d")
            
            # 시작일이 종료일보다 이후인 경우
            if start > end:
                errors.append(f"시작 날짜({self.start_date})가 종료 날짜({self.end_date})보다 이후입니다.")
                
            # 최대 기간 검증 (1년)
            if (end - start).days > 365:
                errors.append("최대 검색 기간은 1년입니다.")
        except ValueError:
            errors.append("날짜 형식이 올바르지 않습니다. YYYY-MM-DD 형식이어야 합니다.")
        
        # 시간 단위 검증
        if self.time_unit not in ["date", "week", "month"]:
            errors.append(f"유효하지 않은 시간 단위: {self.time_unit} (date, week, month 중 하나여야 함)")
        
        # 성별 검증
        if self.gender not in ["m", "f", "a"]:
            errors.append(f"유효하지 않은 성별 코드: {self.gender} (m, f, a 중 하나여야 함)")
        
        # 연령대 검증
        valid_age_codes = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"]
        for age in self.ages:
            if age not in valid_age_codes:
                errors.append(f"유효하지 않은 연령대 코드: {age}")
        
        return errors

class TrendResponseData:
    """검색어 트렌드 API 응답 데이터 구조"""
    
    def __init__(self, response_data: Dict[str, Any]):
        """
        트렌드 응답 데이터 초기화
        
        Args:
            response_data (Dict[str, Any]): API 응답 데이터
        """
        self.original_data = response_data
        self.start_date = response_data.get("startDate")
        self.end_date = response_data.get("endDate")
        self.time_unit = response_data.get("timeUnit")
        self.results = response_data.get("results", [])
        
    def get_trend_data(self, group_index: int = 0) -> List[Dict[str, Any]]:
        """
        특정 그룹의 트렌드 데이터 조회
        
        Args:
            group_index (int): 그룹 인덱스
            
        Returns:
            List[Dict[str, Any]]: 트렌드 데이터 목록
        """
        if not self.results or group_index >= len(self.results):
            return []
            
        return self.results[group_index].get("data", [])
        
    def get_group_info(self, group_index: int = 0) -> Dict[str, Any]:
        """
        특정 그룹 정보 조회
        
        Args:
            group_index (int): 그룹 인덱스
            
        Returns:
            Dict[str, Any]: 그룹 정보
        """
        if not self.results or group_index >= len(self.results):
            return {}
            
        group_data = self.results[group_index]
        return {
            "title": group_data.get("title"),
            "keywords": group_data.get("keywords", [])
        }
        
    def get_all_periods(self) -> List[str]:
        """
        모든 기간 목록 조회
        
        Returns:
            List[str]: 기간 목록
        """
        periods = set()
        
        for result in self.results:
            for data_point in result.get("data", []):
                period = data_point.get("period")
                if period:
                    periods.add(period)
        
        return sorted(list(periods))
        
    def to_dict(self) -> Dict[str, Any]:
        """
        응답 데이터를 딕셔너리로 반환
        
        Returns:
            Dict[str, Any]: 응답 데이터 딕셔너리
        """
        return self.original_data
        
    def to_json(self) -> str:
        """
        응답 데이터를 JSON 문자열로 반환
        
        Returns:
            str: JSON 문자열
        """
        return json.dumps(self.original_data, ensure_ascii=False)


def validate_trend_params(params: Dict[str, Any]) -> List[str]:
    """
    트렌드 파라미터 유효성 검증 (독립 함수)
    
    Args:
        params (Dict[str, Any]): 검증할 파라미터
        
    Returns:
        List[str]: 오류 메시지 목록
    """
    errors = []
    
    # 필수 카테고리 정보 확인
    if not (params.get('keywords') or params.get('keyword_groups') or params.get('keywordGroups')):
        errors.append("keywords 또는 keyword_groups 중 하나는 필요합니다.")
    
    # 날짜 범위 검증
    start_date = params.get('start_date') or params.get('startDate')
    end_date = params.get('end_date') or params.get('endDate')
    
    if start_date and end_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            
            # 시작일이 종료일보다 이후인 경우
            if start > end:
                errors.append(f"시작 날짜({start_date})가 종료 날짜({end_date})보다 이후입니다.")
                
            # 최대 기간 검증 (1년)
            if (end - start).days > 365:
                errors.append("최대 검색 기간은 1년입니다.")
        except ValueError:
            errors.append("날짜 형식이 올바르지 않습니다. YYYY-MM-DD 형식이어야 합니다.")
    
    # 시간 단위 검증
    time_unit = params.get('time_unit') or params.get('timeUnit', 'week')
    if time_unit not in ["date", "week", "month"]:
        errors.append(f"유효하지 않은 시간 단위: {time_unit} (date, week, month 중 하나여야 함)")
    
    # 성별 검증
    gender = params.get('gender', 'a')
    if gender and gender not in ["m", "f", "a"]:
        errors.append(f"유효하지 않은 성별 코드: {gender} (m, f, a 중 하나여야 함)")
    
    # 연령대 검증
    ages = params.get('ages')
    if ages:
        valid_age_codes = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"]
        for age in ages:
            if age not in valid_age_codes:
                errors.append(f"유효하지 않은 연령대 코드: {age}")
    
    return errors


def create_trend_request(params: Dict[str, Any]) -> TrendRequestData:
    """
    트렌드 요청 객체 생성
    
    Args:
        params (Dict[str, Any]): 요청 파라미터
        
    Returns:
        TrendRequestData: 트렌드 요청 객체
    """
    # 기본 파라미터 추출
    start_date = params.get('start_date') or params.get('startDate')
    end_date = params.get('end_date') or params.get('endDate')
    time_unit = params.get('time_unit') or params.get('timeUnit', 'week')
    device = params.get('device', 'pc')
    gender = params.get('gender', 'a')
    ages = params.get('ages', ["3", "4", "5", "6", "7", "8"])
    
    # 요청 객체 생성
    request_data = TrendRequestData(
        start_date=start_date,
        end_date=end_date,
        time_unit=time_unit,
        device=device,
        gender=gender,
        ages=ages
    )
    
    # 키워드 그룹 처리
    if 'keyword_groups' in params or 'keywordGroups' in params:
        keyword_groups = params.get('keyword_groups') or params.get('keywordGroups', [])
        
        for group in keyword_groups:
            if isinstance(group, dict):
                group_name = group.get('groupName') or group.get('group_name', '그룹')
                keywords = group.get('keywords', [])
                if keywords:
                    request_data.add_keyword_group(group_name, keywords)
    
    # 단일 키워드/키워드 리스트 처리
    elif 'keywords' in params:
        keywords = params['keywords']
        group_name = params.get('group_name', '키워드 그룹')
        request_data.add_keyword_group(group_name, keywords)
    
    return request_data


def parse_trend_response(response_data: Dict[str, Any]) -> TrendResponseData:
    """
    트렌드 응답 데이터 파싱
    
    Args:
        response_data (Dict[str, Any]): API 응답 데이터
        
    Returns:
        TrendResponseData: 파싱된 트렌드 응답 객체
    """
    return TrendResponseData(response_data)
