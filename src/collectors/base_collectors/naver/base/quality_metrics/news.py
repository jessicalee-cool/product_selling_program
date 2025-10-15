"""
News API 품질 메트릭
뉴스 데이터의 품질을 평가하는 클래스
"""
from typing import Dict, Any
from email.utils import parsedate_to_datetime
from datetime import datetime, timedelta
from .base import BaseQualityMetrics


class NewsQualityMetrics(BaseQualityMetrics):
    """뉴스 데이터 품질 지표"""
    
    REQUIRED_FIELDS = [
        'title',
        'originallink',
        'link',
        'description',
        'pubDate'
    ]
    
    TRUSTED_SOURCES = {
        'major': ['연합뉴스', '한국경제', '매일경제', '조선일보', '중앙일보', '한겨레'],
        'it': ['블로터', '바이라인네트워크', 'IT조선', 'ZDNet Korea'],
        'score': {
            'major': 0.9,
            'it': 0.8,
            'general': 0.5
        }
    }
    
    def check_recency(self, pub_date_str):
        """최신성 체크"""
        # RFC 2822 형식 파싱
        try:
            pub_date = parsedate_to_datetime(pub_date_str)
            days_old = (datetime.now(pub_date.tzinfo) - pub_date).days
            
            if days_old <= 1:
                return 1.0  # 오늘/어제
            elif days_old <= 7:
                return 0.7  # 일주일 이내
            elif days_old <= 30:
                return 0.3  # 한 달 이내
            else:
                return 0.1
        except:
            return 0.0
    
    def calculate_quality_score(self, data: Dict[str, Any]) -> float:
        """뉴스 품질 점수 계산"""
        item = data
        score = 0.0
        
        # 필수 필드 완전성 (30%)
        if all(field in item for field in self.REQUIRED_FIELDS):
            score += 0.3
        
        # 최신성 (30%)
        if 'pubDate' in item:
            recency_score = self.check_recency(item['pubDate'])
            score += 0.3 * recency_score
        
        # 원본 링크 존재 (20%)
        if item.get('originallink'):
            score += 0.2
        
        # 설명 길이 (20%)
        description = item.get('description', '')
        if len(description) >= 100:
            score += 0.2
        elif len(description) >= 50:
            score += 0.1
        
        return self._normalize_score(score)
    
    def get_metrics_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """상세 메트릭 정보 반환"""
        item = data
        
        # 신뢰도 점수 계산
        source_score = 0.5
        for source in self.TRUSTED_SOURCES['major']:
            if source in item.get('title', ''):
                source_score = self.TRUSTED_SOURCES['score']['major']
                break
        
        return {
            'quality_score': self.calculate_quality_score(item),
            'has_required_fields': all(field in item for field in self.REQUIRED_FIELDS),
            'recency_score': self.check_recency(item['pubDate']) if 'pubDate' in item else 0.0,
            'source_credibility': source_score,
            'content_length': len(item.get('description', '')),
            'has_original_link': bool(item.get('originallink'))
        }
