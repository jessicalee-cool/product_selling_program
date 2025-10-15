"""
Shopping API 품질 메트릭
쇼핑 데이터의 품질을 평가하는 클래스
"""
from typing import Dict, Any
from .base import BaseQualityMetrics


class ShoppingQualityMetrics(BaseQualityMetrics):
    """쇼핑 데이터 품질 지표"""
    
    REQUIRED_FIELDS = [
        'title',          # 상품명
        'link',           # 상품 링크
        'image',          # 이미지
        'lprice',         # 최저가
        'hprice',         # 최고가
        'mallName',       # 쇼핑몰
        'productId',      # 상품 ID
        'productType'     # 상품 타입
    ]
    
    PRICE_VALIDATION = {
        'min_price': 100,
        'max_price': 100000000,  # 1억
        'suspicious_threshold': 50000000  # 5천만원
    }
    
    TRUSTED_MALLS = [
        '네이버', '쿠팡', 'G마켓', '11번가', '옥션',
        'SSG', '롯데ON', '위메프', '티몬', '인터파크'
    ]
    
    CATEGORY_ANALYSIS = {
        'category_depth': {
            'optimal': 4,  # category1~4 모두 있으면 최적
            'check': lambda x: sum(1 for i in range(1, 5) if f'category{i}' in x)
        },
        'review_count': {
            'extract': lambda x: x.get('reviewCount', 0)
        }
    }
    
    @staticmethod
    def validate_price(item):
        """가격 정보 검증"""
        try:
            lprice = int(item.get('lprice', 0))
            if lprice <= 0:
                return False, "Invalid price"
            if lprice > 100000000:  # 1억원 이상
                return False, "Suspicious price"
            return True, "Valid"
        except:
            return False, "Price parsing error"
    
    def calculate_quality_score(self, data: Dict[str, Any]) -> float:
        """쇼핑 상품 품질 점수 계산"""
        item = data
        score = 0.0
        
        # 필수 필드 완전성 (30%)
        if all(field in item for field in self.REQUIRED_FIELDS):
            score += 0.3
        
        # 가격 유효성 (20%)
        is_valid, _ = ShoppingQualityMetrics.validate_price(item)
        if is_valid:
            score += 0.2
        
        # 신뢰할 수 있는 쇼핑몰 (20%)
        mall = item.get('mallName', '')
        if any(trusted in mall for trusted in ShoppingQualityMetrics.TRUSTED_MALLS):
            score += 0.2
        
        # 카테고리 완전성 (20%)
        category_depth = sum(1 for i in range(1, 5) if f'category{i}' in item)
        if category_depth >= 3:
            score += 0.2
        elif category_depth >= 2:
            score += 0.1
        
        # 이미지 존재 (10%)
        if item.get('image'):
            score += 0.1
        
        return self._normalize_score(score)
    
    def get_metrics_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """상세 메트릭 정보 반환"""
        item = data
        try:
            price = int(item.get('lprice', 0))
        except:
            price = 0
        
        return {
            'quality_score': self.calculate_quality_score(item),
            'has_required_fields': all(field in item for field in self.REQUIRED_FIELDS),
            'price': price,
            'review_count': int(item.get('review_count', 0)) if item.get('review_count') else 0,
            'is_power_product': item.get('category4', '') == '파워상품',
            'is_naverpay': item.get('naverpay', '') == 'Y',
            'mall_name': item.get('mallName', 'Unknown')
        }
