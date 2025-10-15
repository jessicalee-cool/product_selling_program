"""
네이버 API 표준 메타데이터 모듈
- 모든 API에서 공통으로 사용하는 메타데이터 구조 정의
- 일관된 메타데이터 생성 및 관리
- AI 분석 준비도 100% 보장
- 실제 API 응답 구조 반영 (expansion_info는 data 레벨)
"""
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging


class StandardMetadata:
    """모든 네이버 API 공통 메타데이터 표준"""
    
    # API 타입 상수
    API_TYPES = {
        'blog': 'blog_search',
        'shopping': 'shopping_search', 
        'trend': 'trend_search',
        'datalab': 'datalab_trend',
        'news': 'news_search',
        'web': 'web_search'
    }
    
    # 확산 타입 상수
    EXPANSION_TYPES = {
        'none': '일반',
        'ingredient': '성분확산',
        'keyword_expansion': '키워드확산'
    }
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @staticmethod
    def create_response_with_metadata(
        api_type: str,
        keyword: str,
        data: Dict[str, Any],
        expansion_type: str = "none",
        **kwargs
    ) -> Dict[str, Any]:
        """
        실제 API 응답 구조에 맞춘 메타데이터 생성
        
        Args:
            api_type: API 타입
            keyword: 검색 키워드
            data: API 응답 데이터
            expansion_type: 확산 타입
            **kwargs: 추가 메타데이터
            
        Returns:
            Dict: 표준화된 응답 구조
        """
        
        # 현재 시간
        current_time = datetime.now().isoformat()
        timestamp = time.time()
        
        # 기본 메타데이터 (실제 구조에 맞춤)
        basic_metadata = {
            "search_time": current_time,
            "query_type": api_type,
            "keyword": keyword,
            "collector_id": kwargs.get("collector_id", "naver_collector"),
            "collector_version": kwargs.get("collector_version", "1.0.0"),
            "api_module": kwargs.get("api_module", f"naver_{api_type}_api")
        }
        
        # 시계열 메타데이터 추가 (2025-01-07 보강)
        temporal_metadata = {
            "published_date": kwargs.get("published_date"),  # 콘텐츠 작성/게시일
            "collected_date": current_time,  # 데이터 수집일시
            "modified_date": kwargs.get("modified_date"),  # 콘텐츠 수정일
            "time_granularity": kwargs.get("time_granularity", "day"),  # day/hour/minute
            "timezone": "KST",  # 한국 표준시
            "date_confidence": kwargs.get("date_confidence", "high")  # high/medium/low
        }
        basic_metadata["temporal_metadata"] = temporal_metadata
        
        # API 응답에 메타데이터 추가
        if 'metadata' not in data:
            data['metadata'] = basic_metadata
        else:
            data['metadata'].update(basic_metadata)
        
        # expansion_info는 data 레벨에 추가 (실제 구조)
        if expansion_type != "none":
            data['expansion_info'] = {
                "type": expansion_type,
                "expanded_from": kwargs.get("expanded_from"),
                "group_name": kwargs.get("group_name"),
                "group_count": kwargs.get("group_count", 0),
                "expanded_count": kwargs.get("expanded_count", 0),
                "source_keyword": kwargs.get("source_keyword", keyword)
            }
        
        # multi_call_info도 data 레벨에 추가 (Trend API 등)
        if kwargs.get("multi_call_enabled"):
            data['multi_call_info'] = {
                "enabled": True,
                "total_calls": kwargs.get("total_calls", 1),
                "calls_per_group": kwargs.get("calls_per_group", 1),
                "total_groups": kwargs.get("total_groups", 1)
            }
        
        # 통계 정보 (data 레벨)
        if 'items' in data:
            data['total_items'] = len(data['items'])
        
        return data
    
    @staticmethod
    def extract_metadata_from_response(response: Dict) -> Dict[str, Any]:
        """
        실제 API 응답에서 메타데이터 추출
        
        Args:
            response: API 응답
            
        Returns:
            Dict: 추출된 메타데이터
        """
        metadata = {}
        
        # 기본 메타데이터 추출
        if 'metadata' in response:
            metadata['basic'] = response['metadata']
            
            # temporal_metadata 추출 (2025-01-07 추가)
            if 'temporal_metadata' in response['metadata']:
                metadata['temporal'] = response['metadata']['temporal_metadata']
        
        # expansion_info 추출 (data 레벨)
        if 'expansion_info' in response:
            metadata['expansion'] = response['expansion_info']
        
        # multi_call_info 추출 (data 레벨)
        if 'multi_call_info' in response:
            metadata['multi_call'] = response['multi_call_info']
        
        # 통계 정보
        stats = {
            'total_items': response.get('total_items', 0),
            'has_items': 'items' in response,
            'api_calls': response.get('api_calls', 1)
        }
        metadata['stats'] = stats
        
        return metadata
    
    @staticmethod
    def validate_response_structure(response: Dict) -> tuple[bool, List[str]]:
        """
        실제 응답 구조 검증
        
        Args:
            response: API 응답
            
        Returns:
            tuple: (유효성 여부, 문제점 리스트)
        """
        issues = []
        
        # 필수 필드 확인
        if 'metadata' not in response:
            issues.append("metadata 필드 없음")
        else:
            meta = response['metadata']
            required = ['keyword', 'query_type', 'search_time']
            for field in required:
                if field not in meta:
                    issues.append(f"metadata.{field} 없음")
            
            # temporal_metadata 확인 (2025-01-07 추가)
            if 'temporal_metadata' in meta:
                temporal = meta['temporal_metadata']
                if not temporal.get('collected_date'):
                    issues.append("temporal_metadata.collected_date 없음")
                if temporal.get('time_granularity') not in ['day', 'hour', 'minute', None]:
                    issues.append(f"잘못된 time_granularity: {temporal.get('time_granularity')}")
                if temporal.get('date_confidence') not in ['high', 'medium', 'low', None]:
                    issues.append(f"잘못된 date_confidence: {temporal.get('date_confidence')}")
        
        # expansion_info 위치 확인 (data 레벨이어야 함)
        if 'expansion_info' in response.get('metadata', {}):
            issues.append("expansion_info가 잘못된 위치(metadata 내부)에 있음")
        
        return len(issues) == 0, issues


def get_metadata_creator(api_type: str):
    """API 타입별 메타데이터 생성기 반환 (호환성 유지)"""
    # StandardMetadata는 정적 메서드만 제공하므로 클래스 자체를 반환
    return StandardMetadata
