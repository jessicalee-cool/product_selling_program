"""
DataLab API 품질 메트릭
데이터랩의 통계 데이터 품질을 평가하는 클래스
"""
from typing import Dict, Any
from .base import BaseQualityMetrics


class DataLabQualityMetrics(BaseQualityMetrics):
    """데이터랩 품질 지표"""
    
    REQUIRED_FIELDS = [
        'startDate',
        'endDate',
        'timeUnit',
        'keywordGroups'
    ]
    
    DEMOGRAPHIC_ANALYSIS = {
        'age_groups': ['10', '20', '30', '40', '50', '60'],
        'gender': ['m', 'f'],
        'device': ['pc', 'mo'],
        'confidence_level': 0.95  # 95% 신뢰구간
    }
    
    @staticmethod
    def validate_statistics(data):
        """통계 데이터 유효성 검증"""
        # 키워드 그룹 존재 여부
        if not data.get('keywordGroups'):
            return False
        
        # 결과 데이터 존재 여부
        if not data.get('results'):
            return False
        
        return True
    
    def calculate_quality_score(self, data: Dict[str, Any]) -> float:
        """데이터랩 품질 점수 계산"""
        score = 0.0
        
        # 데이터 존재 여부 (20%)
        if not data or not isinstance(data, dict):
            return 0.0
        
        # 필수 필드 완전성 (30%)
        if all(field in data for field in DataLabQualityMetrics.REQUIRED_FIELDS):
            score += 0.3
        
        # 통계 데이터 유효성 (30%)
        if DataLabQualityMetrics.validate_statistics(data):
            score += 0.3
        
        # 결과 데이터 품질 (20%)
        if 'results' in data and data['results']:
            results = data['results']
            if isinstance(results, list) and len(results) > 0:
                score += 0.2
        
        return self._normalize_score(score)
    
    def get_metrics_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """상세 메트릭 정보 반환"""
        results = data.get('results', [])
        
        # 통계 계산
        periods = [r.get('period') for r in results if r.get('period')]
        values = [float(r.get('ratio', 0)) for r in results if r.get('ratio')]
        
        return {
            'quality_score': self.calculate_quality_score(data),
            'data_points': len(results),
            'start_date': data.get('startDate'),
            'end_date': data.get('endDate'),
            'time_unit': data.get('timeUnit'),
            'average_value': sum(values) / len(values) if values else 0,
            'max_value': max(values) if values else 0,
            'min_value': min(values) if values else 0
        }
