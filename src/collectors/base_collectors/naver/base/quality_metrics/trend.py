"""
Trend API 품질 메트릭
트렌드 데이터의 품질을 평가하는 클래스
"""
from typing import Dict, Any
from .base import BaseQualityMetrics


class TrendQualityMetrics(BaseQualityMetrics):
    """트렌드 데이터 품질 지표"""
    
    REQUIRED_FIELDS = [
        'startDate',      # 시작일
        'endDate',        # 종료일
        'timeUnit',       # 시간 단위
        'results'         # 결과 데이터
    ]
    
    ANALYSIS_METRICS = {
        'trend_direction': {
            'calculate': 'linear_regression',  # 상승/하락 트렌드
            'periods': ['week', 'month', 'quarter']
        },
        'volatility': {
            'calculate': 'standard_deviation',
            'threshold': 0.3  # 30% 이상 변동성
        },
        'seasonality': {
            'detect': 'autocorrelation',
            'lags': [7, 30, 365]  # 주간, 월간, 연간 패턴
        },
        'outliers': {
            'method': 'z_score',
            'threshold': 3.0
        },
        'data_completeness': {
            'check': lambda x: len(x.get('data', [])) > 0,
            'min_points': 7  # 최소 7개 데이터 포인트
        }
    }
    
    @staticmethod
    def calculate_trend_score(data):
        """트렌드 품질 점수 계산"""
        score = 0.0
        
        # 데이터 존재 여부 (30%)
        if not data or not isinstance(data, dict):
            return 0.0
        
        # results 필드 체크 (20%)
        if 'results' in data:
            score += 0.2
            results = data['results']
            
            # 데이터 포인트 수 (30%)
            if isinstance(results, list):
                if len(results) >= 30:
                    score += 0.3
                elif len(results) >= 14:
                    score += 0.2
                elif len(results) >= 7:
                    score += 0.1
        
        # 필수 필드 완전성 (20%)
        if all(field in data for field in TrendQualityMetrics.REQUIRED_FIELDS):
            score += 0.2
            
        return self._normalize_score(score)
    
    def get_metrics_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """상세 메트릭 정보 반환"""
        results = data.get('results', [])
        
        # 평균 ratio 계산
        avg_ratio = 0
        if results:
            total_ratio = sum(float(r.get('ratio', 0)) for r in results)
            avg_ratio = total_ratio / len(results)
        
        return {
            'quality_score': self.calculate_quality_score(data),
            'data_points': len(results),
            'has_complete_period': len(results) >= 30,
            'average_ratio': avg_ratio,
            'has_title': bool(data.get('title')),
            'keywords_count': len(data.get('keywords', [])) if data.get('keywords') else 0
        }
    
    def calculate_quality_score(self, data: Dict[str, Any]) -> float:
        """품질 점수 계산 (통합 인터페이스)"""
        return TrendQualityMetrics.calculate_trend_score(data)
