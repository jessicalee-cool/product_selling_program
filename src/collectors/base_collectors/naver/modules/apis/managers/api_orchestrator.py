"""
API Orchestrator - 새로운 통합 API 관리자
- 재구현된 8개 API 모듈 통합 관리
- BaseNaverAPI 기반 일관된 인터페이스
- 간결하고 효율적인 구조
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging

# Core API 모듈 import
from ..core import (
    get_web_api,
    get_blog_api,
    get_shopping_api,
    get_news_api,
    get_datalab_api,
    get_trend_api,
    get_shopping_insight_api,
    get_category_api
)

# Health Monitor 통합
from .api_health_monitor import APIHealthMonitor


class APIOrchestrator:
    """
    새로운 네이버 API 통합 관리자
    - 8개 API를 통합 관리
    - 일관된 인터페이스 제공
    - 모니터링 및 통계 통합
    """
    
    def __init__(self, **kwargs):
        """
        Orchestrator 초기화
        
        Args:
            **kwargs: 각 API 초기화 매개변수
                - high_quality_mode: 고품질 모드
                - debug: 디버그 모드
                - enable_monitoring: 모니터링 활성화
        """
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # 모니터링 시스템
        self.enable_monitoring = kwargs.get('enable_monitoring', True)
        self.health_monitor = APIHealthMonitor() if self.enable_monitoring else None
        
        # API 인스턴스 생성
        self.apis = {
            'web': get_web_api(**kwargs),
            'blog': get_blog_api(**kwargs),
            'shopping': get_shopping_api(**kwargs),
            'news': get_news_api(**kwargs),
            'datalab': get_datalab_api(**kwargs),
            'trend': get_trend_api(**kwargs),
            'shopping_insight': get_shopping_insight_api(**kwargs),
            'category': get_category_api(**kwargs)
        }
        
        # 통합 통계
        self.global_stats = {
            'total_calls': 0,
            'success_calls': 0,
            'failed_calls': 0,
            'api_usage': {api: 0 for api in self.apis.keys()}
        }
        
        self.logger.info(f"APIOrchestrator initialized with {len(self.apis)} APIs")
    
    def search(self, api_type: str, keyword: str, **options) -> Dict[str, Any]:
        """
        통합 검색 인터페이스
        
        Args:
            api_type: API 타입 (web, blog, shopping 등)
            keyword: 검색 키워드
            **options: API별 추가 옵션
            
        Returns:
            API 응답 데이터
        """
        if api_type not in self.apis:
            raise ValueError(f"Unknown API type: {api_type}. Available: {list(self.apis.keys())}")
        
        start_time = datetime.now()
        
        try:
            # API 호출
            response = self.apis[api_type].execute({
                'keyword': keyword,
                **options
            })
            
            # 통계 업데이트
            self.global_stats['total_calls'] += 1
            self.global_stats['success_calls'] += 1
            self.global_stats['api_usage'][api_type] += 1
            
            # 모니터링
            if self.health_monitor:
                elapsed_time = (datetime.now() - start_time).total_seconds()
                self.health_monitor.record_success(api_type, elapsed_time)
            
            return response
            
        except Exception as e:
            # 오류 처리
            self.global_stats['total_calls'] += 1
            self.global_stats['failed_calls'] += 1
            
            if self.health_monitor:
                self.health_monitor.record_failure(api_type, str(e))
            
            self.logger.error(f"API call failed for {api_type}: {e}")
            raise
    
    def multi_search(self, api_types: List[str], keyword: str, **options) -> Dict[str, Any]:
        """
        여러 API 동시 검색
        
        Args:
            api_types: API 타입 리스트
            keyword: 검색 키워드
            **options: 공통 옵션
            
        Returns:
            각 API 응답을 담은 딕셔너리
        """
        results = {}
        
        for api_type in api_types:
            try:
                results[api_type] = self.search(api_type, keyword, **options)
            except Exception as e:
                self.logger.warning(f"Failed to search {api_type}: {e}")
                results[api_type] = {'error': str(e)}
        
        return results
    
    def get_api(self, api_type: str):
        """
        특정 API 인스턴스 직접 접근
        
        Args:
            api_type: API 타입
            
        Returns:
            API 인스턴스
        """
        if api_type not in self.apis:
            raise ValueError(f"Unknown API type: {api_type}")
        
        return self.apis[api_type]
    
    def get_stats(self) -> Dict[str, Any]:
        """
        통합 통계 조회
        
        Returns:
            전체 통계 정보
        """
        stats = self.global_stats.copy()
        
        # 각 API별 상세 통계
        api_stats = {}
        for api_type, api_instance in self.apis.items():
            api_stats[api_type] = api_instance.stats
        
        stats['api_details'] = api_stats
        
        # 모니터링 통계
        if self.health_monitor:
            stats['health'] = self.health_monitor.get_health_report()
        
        return stats
    
    def reset_stats(self):
        """통계 초기화"""
        self.global_stats = {
            'total_calls': 0,
            'success_calls': 0,
            'failed_calls': 0,
            'api_usage': {api: 0 for api in self.apis.keys()}
        }
        
        # 각 API 통계도 초기화
        for api_instance in self.apis.values():
            api_instance.stats = {
                'api_calls': 0,
                'success_calls': 0,
                'failed_calls': 0,
                'total_items': 0,
                'cache_hits': 0
            }
        
        self.logger.info("All statistics reset")


def get_api_orchestrator(**kwargs) -> APIOrchestrator:
    """
    APIOrchestrator 인스턴스 팩토리 함수
    
    Args:
        **kwargs: 초기화 매개변수
        
    Returns:
        APIOrchestrator 인스턴스
    """
    return APIOrchestrator(**kwargs)
