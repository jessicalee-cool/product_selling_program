"""
Category API 품질 메트릭
카테고리 데이터의 품질을 평가하는 클래스
"""
from typing import Dict, Any
from .base import BaseQualityMetrics


class CategoryQualityMetrics(BaseQualityMetrics):
    """카테고리 데이터 품질 지표"""
    
    REQUIRED_FIELDS = [
        'categoryId',     # 카테고리 ID
        'categoryName',   # 카테고리명
        'level',          # 계층 레벨
        'parentId',       # 부모 카테고리
        'path'            # 전체 경로
    ]
    
    HIERARCHY_ANALYSIS = {
        'max_depth': 5,
        'optimal_depth': 3,
        'breadcrumb_separator': ' > ',
        'completeness_check': lambda x: all(
            field in x for field in ['categoryId', 'categoryName', 'level']
        )
    }
    
    @staticmethod
    def validate_category_hierarchy(item):
        """카테고리 계층 구조 검증"""
        issues = []
        
        # 필수 필드 체크
        for field in CategoryQualityMetrics.REQUIRED_FIELDS:
            if field not in item:
                issues.append(f"Missing {field}")
        
        # 계층 깊이 체크
        if 'level' in item:
            level = item['level']
            if level > CategoryQualityMetrics.HIERARCHY_ANALYSIS['max_depth']:
                issues.append(f"Level too deep: {level}")
        
        # 경로 일관성 체크
        if 'path' in item and 'categoryName' in item:
            if item['categoryName'] not in item['path']:
                issues.append("Category name not in path")
        
        return issues
    
    def calculate_quality_score(self, data: Dict[str, Any]) -> float:
        """카테고리 품질 점수 계산"""
        item = data
        score = 0.0
        
        # 필수 필드 완전성 (40%)
        if all(field in item for field in self.REQUIRED_FIELDS):
            score += 0.4
        
        # 계층 구조 검증 (30%)
        issues = CategoryQualityMetrics.validate_category_hierarchy(item)
        if len(issues) == 0:
            score += 0.3
        elif len(issues) <= 2:
            score += 0.15
        
        # 최적 깊이 (20%)
        if 'level' in item:
            level = item['level']
            if level == CategoryQualityMetrics.HIERARCHY_ANALYSIS['optimal_depth']:
                score += 0.2
            elif 2 <= level <= 4:
                score += 0.1
        
        # 경로 완전성 (10%)
        if 'path' in item and CategoryQualityMetrics.HIERARCHY_ANALYSIS['breadcrumb_separator'] in item['path']:
            score += 0.1
        
        return self._normalize_score(score)
    
    def get_metrics_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """상세 메트릭 정보 반환"""
        item = data
        
        # 서브 카테고리 분석
        subs = item.get('subcategories', [])
        active_subs = [s for s in subs if s.get('param') and s.get('name')]
        
        return {
            'quality_score': self.calculate_quality_score(item),
            'has_required_fields': all(field in item for field in self.REQUIRED_FIELDS),
            'subcategory_count': len(subs),
            'active_subcategory_count': len(active_subs),
            'category_depth': item.get('depth', 0),
            'has_param': bool(item.get('param')),
            'category_name': item.get('name', 'Unknown')
        }
