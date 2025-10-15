"""
Blog API 품질 메트릭
블로그 데이터의 품질을 평가하는 클래스
"""
from typing import Dict, Any
from .base import BaseQualityMetrics


class BlogQualityMetrics(BaseQualityMetrics):
    """블로그 데이터 품질 지표"""
    
    REQUIRED_FIELDS = [
        'title',          # 제목
        'link',           # URL
        'description',    # 요약
        'bloggername',    # 작성자
        'bloggerlink',    # 블로그 주소
        'postdate'        # 작성일
    ]
    
    QUALITY_FACTORS = {
        'content_length': {
            'weight': 0.3,
            'min_chars': 200,
            'optimal_chars': 1000
        },
        'has_images': {
            'weight': 0.2,
            'check': lambda x: '<img' in x.get('description', '')
        },
        'recency': {
            'weight': 0.2,
            'max_days': 30
        },
        'blogger_authority': {
            'weight': 0.2,
            'check': lambda x: 'blog.naver.com' in x.get('bloggerlink', '')
        },
        'not_advertisement': {
            'weight': 0.1,
            'keywords': ['광고', '협찬', '제공받아', '체험단']
        }
    }
    
    def calculate_quality_score(self, data: Dict[str, Any]) -> float:
        """블로그 포스트 품질 점수 계산"""
        # item은 단일 블로그 포스트 아이템을 가정
        item = data
        score = 0.0
        
        # 필수 필드 완전성
        if all(field in item for field in self.REQUIRED_FIELDS):
            score += 0.3
            score += 0.3
        
        # 콘텐츠 길이
        description = item.get('description', '')
        if len(description) >= 1000:
            score += 0.3
        elif len(description) >= 200:
            score += 0.15
        
        # 이미지 포함 여부
        if '<img' in description:
            score += 0.2
        
        # 광고성 콘텐츠 체크
        ad_keywords = self.QUALITY_FACTORS['not_advertisement']['keywords']
        if not any(keyword in description for keyword in ad_keywords):
            score += 0.2
        
        return self._normalize_score(score)
    
    def get_metrics_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """상세 메트릭 정보 반환"""
        item = data
        return {
            'quality_score': self.calculate_quality_score(item),
            'has_required_fields': all(field in item for field in self.REQUIRED_FIELDS),
            'content_length': len(item.get('description', '')),
            'has_images': '<img' in item.get('description', ''),
            'is_naver_blog': 'blog.naver.com' in item.get('bloggerlink', ''),
            'blogger_name': item.get('bloggername', 'Unknown')
        }
