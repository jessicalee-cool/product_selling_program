"""
통합 품질 관리 시스템
모든 API의 품질을 통합 관리하는 매니저 클래스
"""

from .blog import BlogQualityMetrics
from .shopping import ShoppingQualityMetrics
from .trend import TrendQualityMetrics
from .datalab import DataLabQualityMetrics
from .news import NewsQualityMetrics
from .web import WebQualityMetrics
from .shopping_insight import ShoppingInsightQualityMetrics
from .category import CategoryQualityMetrics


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
    
    @staticmethod
    def get_quality_grade(score):
        """품질 점수를 등급으로 변환"""
        if score >= 0.8:
            return 'A'  # 우수
        elif score >= 0.6:
            return 'B'  # 양호
        elif score >= 0.4:
            return 'C'  # 보통
        else:
            return 'D'  # 미흡
    
    @staticmethod
    def generate_summary_report(all_api_data):
        """전체 API 품질 요약 보고서"""
        summary = {
            'total_apis': 0,
            'api_reports': {},
            'overall_score': 0.0,
            'grade_distribution': {'A': 0, 'B': 0, 'C': 0, 'D': 0}
        }
        
        for api_type, data in all_api_data.items():
            if data:
                report = IntegratedQualityManager.generate_quality_report(api_type, data)
                summary['api_reports'][api_type] = report
                summary['total_apis'] += 1
                
                # 등급 분포
                grade = IntegratedQualityManager.get_quality_grade(report['average_score'])
                summary['grade_distribution'][grade] += 1
        
        # 전체 평균 점수
        if summary['api_reports']:
            total_score = sum(r['average_score'] for r in summary['api_reports'].values())
            summary['overall_score'] = total_score / len(summary['api_reports'])
        
        return summary
