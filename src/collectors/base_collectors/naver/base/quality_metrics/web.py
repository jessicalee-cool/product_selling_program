"""
Web API 품질 메트릭
웹 문서의 품질을 평가하는 클래스
"""
from typing import Dict, Any
from .base import BaseQualityMetrics


class WebQualityMetrics(BaseQualityMetrics):
    """웹 문서 품질 지표"""
    
    REQUIRED_FIELDS = [
        'title',
        'link',
        'description'
    ]
    
    DOMAIN_AUTHORITY = {
        'high': ['wikipedia.org', 'naver.com', 'daum.net', 'google.com'],
        'medium': ['tistory.com', 'github.com', 'medium.com'],
        'score': {
            'high': 0.9,
            'medium': 0.6,
            'low': 0.3
        }
    }
    
    @staticmethod
    def check_https(url):
        """HTTPS 사용 여부"""
        return url.startswith('https://')
    
    def calculate_quality_score(self, data: Dict[str, Any]) -> float:
        """웹 문서 품질 점수 계산"""
        item = data
        score = 0.0
        
        # 필수 필드 완전성 (30%)
        if all(field in item for field in self.REQUIRED_FIELDS):
            score += 0.3
        
        # HTTPS 사용 (20%)
        if 'link' in item and WebQualityMetrics.check_https(item['link']):
            score += 0.2
        
        # 도메인 권위도 (30%)
        link = item.get('link', '')
        for domain_level, domains in [('high', WebQualityMetrics.DOMAIN_AUTHORITY['high']),
                                       ('medium', WebQualityMetrics.DOMAIN_AUTHORITY['medium'])]:
            if any(domain in link for domain in domains):
                score += 0.3 * WebQualityMetrics.DOMAIN_AUTHORITY['score'][domain_level]
                break
        else:
            score += 0.3 * WebQualityMetrics.DOMAIN_AUTHORITY['score']['low']
        
        # 설명 길이 (20%)
        description = item.get('description', '')
        if len(description) >= 200:
            score += 0.2
        elif len(description) >= 100:
            score += 0.1
        
        return self._normalize_score(score)
    
    def get_metrics_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """상세 메트릭 정보 반환"""
        item = data
        
        # 도메인 분석
        link = item.get('link', '')
        domain = link.split('/')[2] if '/' in link and len(link.split('/')) > 2 else ''
        is_official = any(d in domain for d in ['.go.kr', '.or.kr', 'wiki'])
        
        return {
            'quality_score': self.calculate_quality_score(item),
            'has_required_fields': all(field in item for field in self.REQUIRED_FIELDS),
            'content_length': len(item.get('description', '')),
            'domain': domain,
            'is_official_site': is_official,
            'title_length': len(item.get('title', ''))
        }
