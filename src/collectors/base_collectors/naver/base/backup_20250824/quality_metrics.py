"""
API 모듈별 고품질 데이터 수집 사양서
작성일: 2025-08-24
목적: 각 API의 특성에 맞는 고품질 데이터 수집 보장
"""

# ===================================================
# 1. Blog API - 콘텐츠 품질 및 신뢰도
# ===================================================

class BlogQualityMetrics:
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
    
    @staticmethod
    def calculate_quality_score(item):
        """블로그 포스트 품질 점수 계산"""
        score = 0.0
        
        # 필수 필드 완전성
        if all(field in item for field in BlogQualityMetrics.REQUIRED_FIELDS):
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
        ad_keywords = BlogQualityMetrics.QUALITY_FACTORS['not_advertisement']['keywords']
        if not any(keyword in description for keyword in ad_keywords):
            score += 0.2
        
        return score


# ===================================================
# 2. Shopping API - 가격 정확성 및 판매자 신뢰도
# ===================================================

class ShoppingQualityMetrics:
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


# ===================================================
# 3. Trend API - 시계열 데이터 완전성 및 트렌드 분석
# ===================================================

class TrendQualityMetrics:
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
        if not data.get('results'):
            return 0.0
        
        score = 0.0
        results = data['results']
        
        # 데이터 포인트 수
        if len(results) >= 30:
            score += 0.3
        elif len(results) >= 14:
            score += 0.2
        elif len(results) >= 7:
            score += 0.1
        
        # 시간 범위
        # 변동성 분석
        # 이상치 검출
        
        return score


# ===================================================
# 4. DataLab API - 통계 정확성 및 인구통계 분석
# ===================================================

class DataLabQualityMetrics:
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


# ===================================================
# 5. News API - 언론사 신뢰도 및 시의성
# ===================================================

class NewsQualityMetrics:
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
    
    @staticmethod
    def check_recency(pub_date_str):
        """최신성 체크"""
        # RFC 2822 형식 파싱
        from email.utils import parsedate_to_datetime
        from datetime import datetime, timedelta
        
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


# ===================================================
# 6. Web API - 도메인 권위도 및 관련성
# ===================================================

class WebQualityMetrics:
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


# ===================================================
# 7. Shopping Insight API - 시계열 트렌드 분석
# ===================================================

class ShoppingInsightQualityMetrics:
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
    
    @staticmethod
    def calculate_quality_score(data):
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
            
        return min(score, 1.0)


# ===================================================
# 8. Category API - 카테고리 분류 및 계층 구조
# ===================================================

class CategoryQualityMetrics:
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
        
        return len(issues) == 0, issues


# ===================================================
# 9. 통합 품질 관리 시스템
# ===================================================

class IntegratedQualityManager:
    """모든 API의 품질을 통합 관리"""
    
    API_QUALITY_THRESHOLDS = {
        'blog': 0.6,            # 60% 이상 품질 점수
        'shopping': 0.7,        # 70% 이상 (가격 정확성 중요)
        'trend': 0.8,           # 80% 이상 (통계 정확성 중요)
        'datalab': 0.8,         # 80% 이상
        'news': 0.6,            # 60% 이상
        'web': 0.5,             # 50% 이상
        'shopping_insight': 0.7, # 70% 이상
        'category': 0.6         # 60% 이상
    }
    
    QUALITY_METRICS_MAP = {
        'blog': BlogQualityMetrics,
        'shopping': ShoppingQualityMetrics,
        'trend': TrendQualityMetrics,
        'datalab': DataLabQualityMetrics,
        'news': NewsQualityMetrics,
        'web': WebQualityMetrics,
        'shopping_insight': ShoppingInsightQualityMetrics,
        'category': CategoryQualityMetrics
    }
    
    @staticmethod
    def generate_quality_report(api_type, data):
        """API별 품질 보고서 생성"""
        report = {
            'api_type': api_type,
            'total_items': len(data.get('items', [])),
            'quality_scores': [],
            'average_score': 0.0,
            'passed_items': 0,
            'failed_items': 0,
            'issues': []
        }
        
        # API별 품질 평가
        metrics_class = IntegratedQualityManager.QUALITY_METRICS_MAP.get(api_type)
        threshold = IntegratedQualityManager.API_QUALITY_THRESHOLDS.get(api_type, 0.5)
        
        if metrics_class and hasattr(metrics_class, 'calculate_quality_score'):
            items = data.get('items', [data])  # 단일 항목인 경우도 처리
            
            for item in items:
                score = metrics_class.calculate_quality_score(item)
                report['quality_scores'].append(score)
                
                if score >= threshold:
                    report['passed_items'] += 1
                else:
                    report['failed_items'] += 1
            
            if report['quality_scores']:
                report['average_score'] = sum(report['quality_scores']) / len(report['quality_scores'])
        
        return report
