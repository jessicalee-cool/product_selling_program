"""
Historical Manager - 과거 데이터 수집 관리자 (재구현 버전)
- BaseNaverAPI 기반
- 간단한 날짜 주입 메커니즘
- 배치 처리 지원
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging

# BaseNaverAPI 기반 API들
from .api_orchestrator import get_api_orchestrator


class HistoricalManager:
    """
    과거 데이터 수집 관리자
    - 특정 기간의 데이터 수집
    - 날짜별 배치 처리
    - 진행 상황 추적
    """
    
    def __init__(self, **kwargs):
        """
        Historical Manager 초기화
        
        Args:
            **kwargs: API 초기화 매개변수
        """
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # API Orchestrator 활용
        self.orchestrator = get_api_orchestrator(**kwargs)
        
        # 수집 통계
        self.stats = {
            'total_periods': 0,
            'completed_periods': 0,
            'failed_periods': 0,
            'total_items': 0
        }
        
        self.logger.info("HistoricalManager initialized")
    
    def collect_historical(
        self,
        api_type: str,
        keyword: str,
        start_date: str,
        end_date: str,
        **options
    ) -> Dict[str, Any]:
        """
        과거 데이터 수집 (단일 기간)
        
        Args:
            api_type: API 타입 (datalab, shopping_insight 등)
            keyword: 검색 키워드
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            **options: 추가 옵션
            
        Returns:
            수집된 데이터
        """
        # 날짜 파라미터 주입
        options['start_date'] = start_date
        options['end_date'] = end_date
        
        self.logger.info(f"Collecting historical data: {api_type} for '{keyword}' ({start_date} ~ {end_date})")
        
        try:
            # API 호출
            response = self.orchestrator.search(api_type, keyword, **options)
            
            # 통계 업데이트
            self.stats['completed_periods'] += 1
            if 'items' in response:
                self.stats['total_items'] += len(response['items'])
            
            return response
            
        except Exception as e:
            self.stats['failed_periods'] += 1
            self.logger.error(f"Failed to collect historical data: {e}")
            raise
    
    def collect_batch(
        self,
        api_type: str,
        keyword: str,
        start_date: str,
        end_date: str,
        period_days: int = 30,
        **options
    ) -> List[Dict[str, Any]]:
        """
        배치 수집 (기간을 나누어 수집)
        
        Args:
            api_type: API 타입
            keyword: 검색 키워드
            start_date: 전체 시작일
            end_date: 전체 종료일
            period_days: 각 배치 기간 (일)
            **options: 추가 옵션
            
        Returns:
            기간별 수집 결과 리스트
        """
        results = []
        
        # 날짜 파싱
        current_start = datetime.strptime(start_date, '%Y-%m-%d')
        final_end = datetime.strptime(end_date, '%Y-%m-%d')
        
        # 기간별 수집
        while current_start <= final_end:
            # 현재 배치의 종료일 계산
            current_end = min(
                current_start + timedelta(days=period_days - 1),
                final_end
            )
            
            # 기간 수집
            try:
                period_data = self.collect_historical(
                    api_type,
                    keyword,
                    current_start.strftime('%Y-%m-%d'),
                    current_end.strftime('%Y-%m-%d'),
                    **options
                )
                
                # 기간 정보 추가
                period_data['collection_period'] = {
                    'start': current_start.strftime('%Y-%m-%d'),
                    'end': current_end.strftime('%Y-%m-%d'),
                    'days': (current_end - current_start).days + 1
                }
                
                results.append(period_data)
                
            except Exception as e:
                self.logger.warning(f"Failed to collect period {current_start} ~ {current_end}: {e}")
                results.append({
                    'error': str(e),
                    'collection_period': {
                        'start': current_start.strftime('%Y-%m-%d'),
                        'end': current_end.strftime('%Y-%m-%d')
                    }
                })
            
            # 다음 기간으로 이동
            current_start = current_end + timedelta(days=1)
            self.stats['total_periods'] += 1
        
        self.logger.info(f"Batch collection completed: {len(results)} periods")
        return results
    
    def collect_multi_keywords(
        self,
        api_type: str,
        keywords: List[str],
        start_date: str,
        end_date: str,
        **options
    ) -> Dict[str, Any]:
        """
        여러 키워드 과거 데이터 수집
        
        Args:
            api_type: API 타입
            keywords: 키워드 리스트
            start_date: 시작일
            end_date: 종료일
            **options: 추가 옵션
            
        Returns:
            키워드별 수집 결과
        """
        results = {}
        
        for keyword in keywords:
            try:
                results[keyword] = self.collect_historical(
                    api_type,
                    keyword,
                    start_date,
                    end_date,
                    **options
                )
            except Exception as e:
                self.logger.warning(f"Failed to collect for '{keyword}': {e}")
                results[keyword] = {'error': str(e)}
        
        return results
    
    def get_stats(self) -> Dict[str, Any]:
        """
        수집 통계 조회
        
        Returns:
            통계 정보
        """
        stats = self.stats.copy()
        
        # 성공률 계산
        if self.stats['total_periods'] > 0:
            stats['success_rate'] = (
                self.stats['completed_periods'] / self.stats['total_periods'] * 100
            )
        else:
            stats['success_rate'] = 0
        
        return stats
    
    def reset_stats(self):
        """통계 초기화"""
        self.stats = {
            'total_periods': 0,
            'completed_periods': 0,
            'failed_periods': 0,
            'total_items': 0
        }
        self.logger.info("Historical collection stats reset")


def get_historical_manager(**kwargs) -> HistoricalManager:
    """
    HistoricalManager 인스턴스 팩토리 함수
    
    Args:
        **kwargs: 초기화 매개변수
        
    Returns:
        HistoricalManager 인스턴스
    """
    return HistoricalManager(**kwargs)
