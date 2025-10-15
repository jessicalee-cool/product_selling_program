"""
Shopping Insight API 품질 메트릭
쇼핑 인사이트 시계열 데이터의 품질을 평가하는 클래스
"""
from typing import Dict, Any
from .base import BaseQualityMetrics


class ShoppingInsightQualityMetrics(BaseQualityMetrics):
    """쇼핑 인사이트 데이터 품질 지표"""
    
    REQUIRED_FIELDS = [
        'keyword',        # 키워드
        'period',         # 기간
        'ratio',          # 비율/지수
        'clickTrend',     # 클릭 트렌드
        'deviceType'      # 디바이스 타입
    ]
    
    TREND_ANALYSIS = {
        'time_granularity': {
            'daily': 1,
            'weekly': 7,
            'monthly': 30,
            'quarterly': 90
        },
        'trend_metrics': {
            'click_trend': 'analyze_click_patterns',
            'price_trend': 'analyze_price_changes',
            'category_trend': 'analyze_category_shifts',
            'brand_trend': 'analyze_brand_performance'
        },
        'correlation_analysis': {
            'with_datalab': 0.8,  # DataLab과의 상관관계
            'with_trend': 0.7,    # Trend API와의 상관관계
            'with_news': 0.5      # News와의 상관관계
        }
    }
    
    def calculate_quality_score(self, data: Dict[str, Any]) -> float:
        """쇼핑 인사이트 품질 점수 계산 (완전 수정)"""
        score = 0.0
        
        # 1. 데이터 존재 여부 (20%)
        if data and isinstance(data, dict):
            score += 0.2
            
        # 2. status 확인 (20%)
        if data.get('status') == 'success':
            score += 0.2
                
        # 3. 실제 데이터 확인 - items 배열 체크 (30%)
        # Shopping Insight는 data.items 구조
        if 'data' in data and isinstance(data['data'], dict):
            items = data['data'].get('items', [])
            if items and len(items) > 0:
                score += 0.3
                # ratio 데이터가 있는지 추가 확인
                if items[0].get('ratio') is not None:
                    score += 0.1
        
        # 4. 메타데이터 확인 (10%)  
        if 'metadata' in data and data['metadata']:
            meta = data['metadata']
            if meta.get('source') == 'naver' and meta.get('api_type') == 'shopping_insight':
                score += 0.1
            
        # 5. 시계열 데이터 품질 (10%)
        if 'data' in data and 'items' in data['data']:
            items = data['data']['items']
            # 30일 데이터가 있으면 완벽
            if len(items) >= 28:  # 최소 4주 데이터
                score += 0.1
            elif len(items) >= 7:  # 최소 1주 데이터
                score += 0.05
            
        return self._normalize_score(score)
    
    def get_metrics_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """상세 메트릭 정보 반환"""
        items = []
        if data.get('status') == 'success' and 'data' in data:
            if 'items' in data['data']:
                items = data['data']['items']
        
        # 통계 계산
        ratios = []
        for item in items:
            if isinstance(item, dict) and 'ratio' in item:
                ratios.append(float(item['ratio']))
        
        return {
            'quality_score': self.calculate_quality_score(data),
            'status': data.get('status'),
            'data_points': len(items),
            'has_complete_month': len(items) >= 28,
            'average_ratio': sum(ratios) / len(ratios) if ratios else 0,
            'max_ratio': max(ratios) if ratios else 0,
            'min_ratio': min(ratios) if ratios else 0
        }
