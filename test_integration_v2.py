# -*- coding: utf-8 -*-
"""
통합 테스트 스크립트 - 개선된 버전
- 새로운 품질 시스템 검증
- 시계열 분석 테스트
- 5가지 키워드 타입 테스트
"""
import os
import sys
import json
from datetime import datetime, timedelta
from pathlib import Path
import time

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
    
    print("="*80)
    print(" " * 25 + "통합 테스트 시작")
    print("="*80)
    
    # 1. 수집기 초기화
    print("\n[Step 1] NaverBaseCollector 초기화...")
    collector = NaverBaseCollector()
    
    # 2. 테스트 키워드
    test_keywords = {
        "general": "디지털",  # 일반 키워드
        "ingredient_health": "건강식품성분",  # 250개 확산
        "ingredient_hair": "탈모관리성분",  # 25개 확산
        "ingredient_purchase": "미국화장품구매대행",  # 구매대행
        "keyword_expansion": "AI"  # 키워드 확산
    }
    
    print(f"\n[테스트 키워드]")
    for key, value in test_keywords.items():
        print(f"  - {key:20s}: {value}")
    
    # 3. 시계열 분석 매니저 초기화
    print("\n[Step 2] TimeSeriesAnalysisManager 초기화...")
    ts_manager = TimeSeriesAnalysisManager()
    
    # 수집 결과 저장
    all_results = {}
    
    # 4. 각 키워드별 데이터 수집 및 분석
    for idx, (keyword_type, keyword) in enumerate(test_keywords.items(), 1):
        print(f"\n{'='*80}")
        print(f" [{idx}/{len(test_keywords)}] 테스트: {keyword_type}")
        print(f" 키워드: '{keyword}'")
        print("="*80)
        
        try:
            # 데이터 수집
            print(f"\n  수집 시작...", end='')
            start_time = time.time()
            result = collector.collect_by_keyword(keyword)
            elapsed = time.time() - start_time
            print(f" 완료 ({elapsed:.1f}초)")
            
            # 결과 저장
            output_path = project_root / "data" / "test" / "validation" / f"test_{keyword_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"  저장: {output_path.name}")
            
            # 결과 저장
            all_results[keyword_type] = result
            
            # 데이터 분석
            if 'results' in result:
                analyze_collected_data(result['results'], ts_manager, keyword, keyword_type)
            
            # API 제한 준수
            if idx < len(test_keywords):
                print("\n  [대기] API 제한 준수 (1초)...")
                time.sleep(1)
            
        except Exception as e:
            print(f"\n  [오류] {e}")
            import traceback
            traceback.print_exc()
    
    # 5. 시계열 분석 실행
    print(f"\n{'='*80}")
    print(" " * 30 + "시계열 분석")
    print("="*80)
    
    # 최근 30일 분석
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    timeline_analysis = ts_manager.analyze_timeline(start_date, end_date)
    
    # 분석 결과 출력
    print("\n[시계열 분석 결과]")
    print(f"  기간: {start_date.date()} ~ {end_date.date()}")
    print(f"  일별 데이터 포인트: {len(timeline_analysis.get('daily_distribution', {}))}")
    print(f"  전체 트렌드: {timeline_analysis.get('trend_analysis', {}).get('overall', 'N/A')}")
    print(f"  피크 감지: {len(timeline_analysis.get('peak_detection', []))}개")
    
    # 소스별 트렌드
    if 'trend_analysis' in timeline_analysis and 'by_source' in timeline_analysis['trend_analysis']:
        print("\n  [소스별 트렌드]")
        for source, trend in timeline_analysis['trend_analysis']['by_source'].items():
            print(f"    - {source:15s}: {trend}")
    
    # 6. 품질 보고서 생성
    report = ts_manager.generate_report()
    
    print("\n[품질 보고서]")
    quality = report['quality_metrics']
    print(f"  날짜 추출률: {quality['date_extraction_rate']:.1%}")
    print(f"  데이터 완전성: {quality['data_completeness']:.1%}")
    print(f"  소스 밸런스: {quality.get('source_balance', 0):.1%}")
    
    print("\n  [데이터 소스별 수집량]")
    for source, count in report['data_sources'].items():
        if count > 0:
            print(f"    - {source:15s}: {count:4d}개")
    
    if report['recommendations']:
        print("\n[개선 권장사항]")
        for rec in report['recommendations']:
            print(f"  • {rec}")
    
    # 7. 확산 타입별 분석
    print(f"\n{'='*80}")
    print(" " * 25 + "확산 타입별 품질 분석")
    print("="*80)
    
    for keyword_type, result in all_results.items():
        if 'results' in result:
            print(f"\n[{keyword_type}]")
            analyze_expansion_quality(result, keyword_type)
    
    print(f"\n{'='*80}")
    print(" " * 25 + "통합 테스트 완료")
    print("="*80)

def analyze_collected_data(results, ts_manager, keyword, keyword_type):
    """수집된 데이터 분석"""
    
    print(f"\n  [수집 결과]")
    
    total_items = 0
    date_extracted_total = 0
    
    # 각 API별 데이터 처리
    for api_type in ['blog', 'shopping', 'trend', 'datalab', 'news', 'web', 'shopping_insight', 'category']:
        if api_type in results and results[api_type].get('status') == 'success':
            data = results[api_type].get('data', {})
            
            # 아이템 수 확인
            items = data.get('items', [])
            if items:
                total_items += len(items)
                print(f"    {api_type:15s}: {len(items):4d}개", end='')
                
                # 시계열 매니저에 추가
                ts_manager.add_data(api_type, items)
                
                # 날짜 추출 테스트
                date_extractor = DateExtractor()
                dates_extracted = 0
                test_count = min(5, len(items))
                for item in items[:test_count]:
                    dates = date_extractor.extract_date(item, api_type)
                    if dates['published_date']:
                        dates_extracted += 1
                        date_extracted_total += 1
                
                if dates_extracted > 0:
                    print(f" (날짜: {dates_extracted}/{test_count})")
                else:
                    print()
    
    print(f"\n  [요약] 총 {total_items}개 항목 수집")
    
    # Shopping Insight 확인
    if 'shopping_insight' in results and results['shopping_insight'].get('status') == 'success':
        si_data = results['shopping_insight'].get('data', {})
        if si_data:
            quality_score = ShoppingInsightQualityMetrics.calculate_trend_quality(si_data)
            print(f"  [Shopping Insight] 품질 점수: {quality_score:.2f}")
    
    # Category 확인
    if 'category' in results and results['category'].get('status') == 'success':
        cat_data = results['category'].get('data', {})
        if cat_data:
            if 'categories' in cat_data:
                categories = cat_data['categories']
                if isinstance(categories, dict):
                    print(f"  [Category] 카테고리 수: {len(categories)}")
                elif isinstance(categories, list):
                    print(f"  [Category] 카테고리 수: {len(categories)}")

def analyze_expansion_quality(result, keyword_type):
    """확산 타입별 품질 분석"""
    
    if 'results' not in result:
        return
    
    results = result['results']
    
    # 확산 정보 확인
    expansion_detected = False
    expansion_info = {}
    
    # Trend API에서 확산 정보 확인
    if 'trend' in results and results['trend'].get('status') == 'success':
        trend_data = results['trend'].get('data', {})
        if 'expansion_info' in trend_data:
            expansion_detected = True
            expansion_info = trend_data['expansion_info']
            
            print(f"  확산 타입: {expansion_info.get('type', 'unknown')}")
            print(f"  그룹 수: {expansion_info.get('group_count', 0)}")
            print(f"  확장 키워드 수: {expansion_info.get('expanded_count', 0)}")
            
            if 'group_results' in trend_data:
                group_results = trend_data['group_results']
                if isinstance(group_results, dict):
                    print(f"  실제 처리 그룹: {len(group_results)}")
                    
                    # 상위 3개 그룹 표시
                    for i, (group_name, group_data) in enumerate(list(group_results.items())[:3], 1):
                        if isinstance(group_data, dict):
                            count = group_data.get('count', 0)
                            print(f"    {i}. {group_name}: {count}개 데이터")
    
    if not expansion_detected:
        if 'ingredient' in keyword_type:
            print("  [주의] 성분확산 미감지")
        elif keyword_type == 'keyword_expansion':
            print("  [주의] 키워드확산 미감지")
        else:
            print("  일반 키워드 (확산 없음)")

if __name__ == "__main__":
    test_quality_system()
