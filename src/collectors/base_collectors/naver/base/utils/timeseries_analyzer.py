"""
시계열 분석을 위한 날짜 추출 및 통합 분석 시스템
- DateExtractor: 모든 API에서 날짜 추출
- TimeSeriesAnalysisManager: 8개 소스 통합 시계열 분석
"""
from datetime import datetime, timedelta
import re
from typing import Dict, List, Optional, Tuple


# ===================================================
# 1. 날짜 추출 및 정규화 시스템
# ===================================================

class DateExtractor:
    """각 API별 날짜 추출 및 정규화"""
    
    # 날짜 패턴들
    DATE_PATTERNS = {
        'yyyymmdd': r'(\d{8})',
        'yyyy-mm-dd': r'(\d{4}-\d{2}-\d{2})',
        'yyyy.mm.dd': r'(\d{4}\.\d{2}\.\d{2})',
        'korean': r'(\d{4}년\s*\d{1,2}월\s*\d{1,2}일)',
        'iso8601': r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})',
        'rfc2822': r'([A-Z][a-z]{2},\s+\d{1,2}\s+[A-Z][a-z]{2}\s+\d{4}\s+\d{2}:\d{2}:\d{2})'
    }
    
    @staticmethod
    def extract_date(item: Dict, api_type: str) -> Dict[str, Optional[datetime]]:
        """
        API별 날짜 추출
        
        Returns:
            Dict containing:
            - published_date: 게시일/작성일
            - collected_date: 수집일
            - modified_date: 수정일 (있는 경우)
        """
        dates = {
            'published_date': None,
            'collected_date': datetime.now(),
            'modified_date': None
        }
        
        # API별 날짜 필드 매핑
        if api_type == 'blog':
            if 'postdate' in item:
                dates['published_date'] = DateExtractor._parse_date(item['postdate'])
        
        elif api_type == 'news':
            if 'pubDate' in item:
                dates['published_date'] = DateExtractor._parse_date(item['pubDate'])
        
        elif api_type == 'shopping':
            # 쇼핑은 등록일 추출이 어려움, 크롤링 필요
            if 'registDate' in item:
                dates['published_date'] = DateExtractor._parse_date(item['registDate'])
        
        elif api_type == 'web':
            # 웹 문서는 메타 태그나 URL에서 추출
            dates['published_date'] = DateExtractor._extract_from_web(item)
        
        return dates
    
    @staticmethod
    def _parse_date(date_str: str) -> Optional[datetime]:
        """날짜 문자열 파싱"""
        if not date_str:
            return None
        
        # yyyymmdd 형식
        if len(date_str) == 8 and date_str.isdigit():
            try:
                return datetime.strptime(date_str, '%Y%m%d')
            except:
                pass
        
        # yyyy-mm-dd 형식
        if '-' in date_str:
            try:
                return datetime.strptime(date_str[:10], '%Y-%m-%d')
            except:
                pass
        
        # ISO 8601 형식
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except:
            pass
        
        # RFC 2822 형식 (뉴스 API)
        try:
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(date_str)
        except:
            pass
        
        return None
    
    @staticmethod
    def _extract_from_web(item: Dict) -> Optional[datetime]:
        """웹 문서에서 날짜 추출"""
        # URL에서 날짜 패턴 찾기
        url = item.get('link', '')
        
        # URL 패턴: /2025/08/24/ 또는 /20250824/
        url_patterns = [
            r'/(\d{4})/(\d{2})/(\d{2})/',
            r'/(\d{8})/',
            r'[?&]date=(\d{8})',
            r'[?&]dt=(\d{4}-\d{2}-\d{2})'
        ]
        
        for pattern in url_patterns:
            match = re.search(pattern, url)
            if match:
                try:
                    if len(match.groups()) == 3:
                        # yyyy/mm/dd 형식
                        return datetime(int(match.group(1)), int(match.group(2)), int(match.group(3)))
                    elif len(match.group(1)) == 8:
                        # yyyymmdd 형식
                        return datetime.strptime(match.group(1), '%Y%m%d')
                except:
                    continue
        
        # description에서 날짜 찾기
        description = item.get('description', '')
        for pattern_name, pattern in DateExtractor.DATE_PATTERNS.items():
            match = re.search(pattern, description)
            if match:
                date_str = match.group(1)
                parsed = DateExtractor._parse_date(date_str)
                if parsed:
                    return parsed
        
        return None


# ===================================================
# 2. 통합 시계열 분석 관리자
# ===================================================

class TimeSeriesAnalysisManager:
    """모든 데이터 소스의 시계열 통합 분석"""
    
    def __init__(self):
        self.data_sources = [
            'blog',
            'shopping',
            'shopping_insight',
            'news',
            'web',
            'trend',
            'datalab',
            'category'
        ]
        self.date_extractor = DateExtractor()
        self.timeline_data = {}
    
    def add_data(self, source: str, data: List[Dict]):
        """데이터 소스별 시계열 데이터 추가"""
        if source not in self.data_sources:
            return
        
        if source not in self.timeline_data:
            self.timeline_data[source] = []
        
        for item in data:
            dates = self.date_extractor.extract_date(item, source)
            if dates['published_date']:
                self.timeline_data[source].append({
                    'date': dates['published_date'],
                    'item': item
                })
    
    def analyze_timeline(self, start_date: datetime, end_date: datetime) -> Dict:
        """특정 기간의 시계열 분석"""
        analysis = {
            'period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat(),
                'days': (end_date - start_date).days
            },
            'daily_distribution': {},
            'source_correlation': {},
            'trend_analysis': {},
            'peak_detection': []
        }
        
        # 일별 분포 계산
        current_date = start_date
        while current_date <= end_date:
            date_key = current_date.strftime('%Y-%m-%d')
            analysis['daily_distribution'][date_key] = {}
            
            for source in self.data_sources:
                if source in self.timeline_data:
                    daily_count = sum(
                        1 for entry in self.timeline_data[source]
                        if entry['date'].date() == current_date.date()
                    )
                    analysis['daily_distribution'][date_key][source] = daily_count
            
            current_date += timedelta(days=1)
        
        # 소스 간 상관관계 분석
        analysis['source_correlation'] = self._calculate_correlation()
        
        # 트렌드 분석
        analysis['trend_analysis'] = self._analyze_trends(analysis['daily_distribution'])
        
        # 피크 감지
        analysis['peak_detection'] = self._detect_peaks(analysis['daily_distribution'])
        
        return analysis
    
    def _calculate_correlation(self) -> Dict:
        """데이터 소스 간 상관관계 계산"""
        correlations = {}
        
        # 간단한 상관관계 계산 (실제로는 더 복잡한 통계 분석 필요)
        for source1 in self.data_sources:
            if source1 not in self.timeline_data:
                continue
            
            correlations[source1] = {}
            
            for source2 in self.data_sources:
                if source2 not in self.timeline_data or source1 == source2:
                    continue
                
                # 시간 지연 상관관계 계산
                correlations[source1][source2] = self._calculate_lag_correlation(source1, source2)
        
        return correlations
    
    def _calculate_lag_correlation(self, source1: str, source2: str, max_lag_days: int = 7) -> Dict:
        """시간 지연 상관관계 계산"""
        # 실제 구현은 더 복잡한 통계 분석 필요
        return {
            'optimal_lag': 1,  # 1일 지연
            'correlation': 0.75,
            'confidence': 0.8
        }
    
    def _analyze_trends(self, daily_counts: Dict) -> Dict:
        """트렌드 분석"""
        trends = {
            'overall': 'stable',
            'by_source': {},
            'momentum': 0.0
        }
        
        # 각 소스별 트렌드
        for source in self.data_sources:
            source_data = [counts.get(source, 0) for counts in daily_counts.values()]
            if source_data:
                # 간단한 트렌드 판단 (실제는 더 복잡한 분석 필요)
                if len(source_data) > 1:
                    if source_data[-1] > source_data[0]:
                        trends['by_source'][source] = 'increasing'
                    elif source_data[-1] < source_data[0]:
                        trends['by_source'][source] = 'decreasing'
                    else:
                        trends['by_source'][source] = 'stable'
        
        return trends
    
    def _detect_peaks(self, daily_counts: Dict) -> List[Dict]:
        """피크 감지"""
        peaks = []
        
        # 전체 데이터의 평균과 표준편차 계산
        all_counts = []
        for date, counts in daily_counts.items():
            total = sum(counts.values())
            all_counts.append((date, total))
        
        if all_counts:
            avg_count = sum(c[1] for c in all_counts) / len(all_counts)
            
            # 평균의 2배 이상을 피크로 판단 (간단한 방법)
            for date, count in all_counts:
                if count > avg_count * 2:
                    peaks.append({
                        'date': date,
                        'count': count,
                        'ratio': count / avg_count
                    })
        
        return peaks
    
    def get_quality_metrics(self) -> Dict:
        """시계열 데이터 품질 메트릭"""
        metrics = {
            'data_sources': len([s for s in self.data_sources if s in self.timeline_data]),
            'total_items': sum(len(data) for data in self.timeline_data.values()),
            'date_extraction_rate': {},
            'data_completeness': {}
        }
        
        # 각 소스별 날짜 추출률
        for source in self.data_sources:
            if source in self.timeline_data:
                total = len(self.timeline_data[source])
                with_date = sum(1 for item in self.timeline_data[source] if item['date'])
                metrics['date_extraction_rate'][source] = with_date / total if total > 0 else 0
        
        return metrics
