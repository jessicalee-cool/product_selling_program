# -*- coding: utf-8 -*-
"""
통합 테스트 스크립트
- 새로운 품질 시스템 검증
- 시계열 분석 테스트
- 3가지 키워드 타입 테스트
"""
import os
import sys
import json
from datetime import datetime, timedelta
from pathlib import Path

# 프로젝트 경로 추가
project_root = Path("D:/구매대행분석")
sys.path.append(str(project_root))

# 필요한 모듈 임포트
from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
from src.collectors.base_collectors.naver.base.timeseries_quality_metrics import (
    TimeSeriesAnalysisManager,
    DateExtractor,
    ShoppingInsightQualityMetrics,
    CategoryQualityMetrics
)

def test_quality_system():
    """품질 시스템 통합 테스트"""
    
    print("="*60)
    print("통합 테스트 시작")
    print("="*60)
    
    # 1. 수집기 초기화
    print("\n1. NaverBaseCollector 초기화...")
    collector = NaverBaseCollector()
    
    # 2. 테스트 키워드
    test_keywords = {
        "general": "디지털",  # 일반 키워드
        "ingredient_health": "건강식품성분",  # 250개 확산
        "ingredient_hair": "탈모관리성분",  # 25개 확산
        "ingredient_purchase": "미국화장품구매대행",  # 구매대행
        "keyword_expansion": "AI"  # 키워드 확산
    }
    
    # 3. 시계열 분석 매니저 초기화
    print("\n2. TimeSeriesAnalysisManager 초기화...")
    ts_manager = TimeSeriesAnalysisManager()
    
    # 4. 각 키워드별 데이터 수집 및 분석
    for keyword_type, keyword in test_keywords.items():
        print(f"\n{'='*60}")
        print(f"테스트: {keyword_type} - '{keyword}'")
        print("="*60)
        
        try:
            # 데이터 수집
            print(f"\n수집 중...")
            result = collector.collect_by_keyword(keyword)
            
            # 결과 저장
            output_path = project_root / "data" / "test" / "validation" / f"test_{keyword_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"  저장: {output_path}")
            
            # 데이터 분석
            if 'results' in result:
                analyze_collected_data(result['results'], ts_manager, keyword)
            
        except Exception as e:
            print(f"  오류 발생: {e}")
            import traceback
            traceback.print_exc()
    
    # 5. 시계열 분석 실행
    print(f"\n{'='*60}")
    print("시계열 분석 실행")
    print("="*60)
    
    # 최근 30일 분석
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    timeline_analysis = ts_manager.analyze_timeline(start_date, end_date)
    
    # 분석 결과 출력
    print("\n[시계열 분석 결과]")
    print(f"  - 기간: {start_date.date()} ~ {end_date.date()}")
    print(f"  - 일별 데이터: {len(timeline_analysis.get('daily_distribution', {}))}")
    print(f"  - 트렌드: {timeline_analysis.get('trend_analysis', {}).get('overall', 'N/A')}")
    print(f"  - 피크 감지: {len(timeline_analysis.get('peak_detection', []))}개")
    
    # 6. 품질 보고서 생성
    report = ts_manager.generate_report()
    
    print("\n[품질 보고서]")
    print(f"  - 날짜 추출률: {report['quality_metrics']['date_extraction_rate']:.1%}")
    print(f"  - 데이터 완전성: {report['quality_metrics']['data_completeness']:.1%}")
    print(f"  - 데이터 소스: {report['data_sources']}")
    
    if report['recommendations']:
        print("\n[개선 권장사항]")
        for rec in report['recommendations']:
            print(f"  - {rec}")
    
    print(f"\n{'='*60}")
    print("통합 테스트 완료")
    print("="*60)

def analyze_collected_data(results, ts_manager, keyword):
    """수집된 데이터 분석"""
    
    print(f"\n[수집 결과 분석]")
    
    # 각 API별 데이터 처리
    for api_type in ['blog', 'shopping', 'trend', 'datalab', 'news', 'web', 'shopping_insight', 'category']:
        if api_type in results and results[api_type].get('status') == 'success':
            data = results[api_type].get('data', {})
            
            # 아이템 수 확인
            items = data.get('items', [])
            if items:
                print(f"  - {api_type}: {len(items)}개 항목")
                
                # 시계열 매니저에 추가
                ts_manager.add_data(api_type, items)
                
                # 날짜 추출 테스트
                date_extractor = DateExtractor()
                dates_extracted = 0
                for item in items[:5]:  # 상위 5개만 테스트
                    dates = date_extractor.extract_date(item, api_type)
                    if dates['published_date']:
                        dates_extracted += 1
                
                if dates_extracted > 0:
                    print(f"    날짜 추출: {dates_extracted}/5")
    
    # Shopping Insight 확인
    if 'shopping_insight' in results:
        print(f"\n  [Shopping Insight 데이터]")
        si_data = results['shopping_insight'].get('data', {})
        if si_data:
            # 품질 점수 계산
            quality_score = ShoppingInsightQualityMetrics.calculate_trend_quality(si_data)
            print(f"    품질 점수: {quality_score:.2f}")
    
    # Category 확인
    if 'category' in results:
        print(f"\n  [Category 데이터]")
        cat_data = results['category'].get('data', {})
        if cat_data and 'categories' in cat_data:
            categories = cat_data['categories']
            print(f"    카테고리 수: {len(categories)}")
            
            # 계층 구조 검증
            valid_count = 0
            if isinstance(categories, list):
                for cat in categories[:5]:  # 상위 5개 검증
                    is_valid, issues = CategoryQualityMetrics.validate_category_hierarchy(cat)
                    if is_valid:
                        valid_count += 1
                print(f"    계층 검증: {valid_count}/5 통과")
            elif isinstance(categories, dict):
                # categories가 딕셔너리인 경우
                cat_items = list(categories.values())[:5] if categories else []
                for cat in cat_items:
                    is_valid, issues = CategoryQualityMetrics.validate_category_hierarchy(cat)
                    if is_valid:
                        valid_count += 1
                if cat_items:
                    print(f"    계층 검증: {valid_count}/{len(cat_items)} 통과")

if __name__ == "__main__":
    test_quality_system()
