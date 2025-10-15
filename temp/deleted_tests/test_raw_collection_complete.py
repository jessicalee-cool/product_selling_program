#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Raw 데이터 수집 완전 테스트 스크립트
607 수정사항 검증용 - API 매니저, Trend API, 통합 모듈 수정 효과 확인
"""

import sys
import os
import json
from datetime import datetime

# 프로젝트 루트 경로 추가
project_root = r"D:\구매대행분석"
if project_root not in sys.path:
    sys.path.insert(0, project_root)

def test_raw_collection():
    """Raw 데이터 수집 완전 테스트"""
    print("🧪 Raw 데이터 수집 완전 테스트 시작")
    print("=" * 60)
    
    # 테스트 키워드 목록
    test_keywords = [
        "패션",                           # 일반 키워드 (확산 없음)
        "건강기능식품성분",                  # 성분확산
        "검버섯관리성분",                   # 성분확산  
        "미국건강기능식품구매대행",          # 성분확산
        "복지"                            # 키워드확산
    ]
    
    try:
        # Naver Base Collector 임포트
        from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
        
        # 수집기 초기화
        collector = NaverBaseCollector()
        print(f"✅ NaverBaseCollector 초기화 성공")
        
        results = {}
        
        # 각 키워드별 테스트
        for i, keyword in enumerate(test_keywords, 1):
            print(f"\n🔍 [{i}/5] 키워드 테스트: '{keyword}'")
            print("-" * 40)
            
            try:
                # collect_by_keyword 메서드 실행
                print(f"📡 데이터 수집 시작...")
                result = collector.collect_by_keyword(keyword)
                
                if result and result.get('success'):
                    print(f"✅ 수집 성공!")
                    
                    # 결과 분석
                    collected_data = result.get('collected_data', {})
                    total_items = 0
                    
                    print(f"📊 수집 결과 분석:")
                    for source, data in collected_data.items():
                        if isinstance(data, dict) and 'items' in data:
                            count = len(data['items'])
                            total_items += count
                            print(f"  - {source}: {count}개")
                            
                            # 확산 필드 확인 (첫 번째 아이템)
                            if count > 0:
                                first_item = data['items'][0]
                                has_expansion = any(key in first_item for key in ['expanded_from', 'expansion_type'])
                                if has_expansion:
                                    print(f"    ✅ 확산 필드 있음: expanded_from='{first_item.get('expanded_from', '')}', expansion_type='{first_item.get('expansion_type', '')}'")
                                else:
                                    print(f"    ⚪ 확산 필드 없음 (정상)")
                    
                    print(f"📈 총 수집량: {total_items}개")
                    
                    # 확산 정보 확인
                    expansion_info = result.get('expansion_info', {})
                    if expansion_info:
                        print(f"🔄 확산 정보: {expansion_info}")
                    
                    results[keyword] = {
                        'success': True,
                        'total_items': total_items,
                        'sources': list(collected_data.keys()),
                        'expansion_info': expansion_info
                    }
                    
                else:
                    print(f"❌ 수집 실패: {result}")
                    results[keyword] = {'success': False, 'error': str(result)}
                    
            except Exception as e:
                print(f"❌ 키워드 '{keyword}' 테스트 중 오류 발생: {e}")
                results[keyword] = {'success': False, 'error': str(e)}
        
        # 전체 결과 요약
        print(f"\n🎯 전체 테스트 결과 요약")
        print("=" * 60)
        
        success_count = sum(1 for r in results.values() if r.get('success'))
        total_keywords = len(test_keywords)
        
        print(f"✅ 성공률: {success_count}/{total_keywords} ({success_count/total_keywords*100:.1f}%)")
        
        for keyword, result in results.items():
            if result.get('success'):
                print(f"✅ {keyword}: {result.get('total_items', 0)}개 수집")
                if result.get('expansion_info'):
                    exp_type = result['expansion_info'].get('expansion_type', 'none')
                    print(f"   🔄 확산타입: {exp_type}")
            else:
                print(f"❌ {keyword}: 실패 - {result.get('error', 'Unknown error')}")
        
        # 결과 저장
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = f"D:\\구매대행분석\\tests\\raw_collection_test_{timestamp}.json"
        
        os.makedirs(os.path.dirname(result_file), exist_ok=True)
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 테스트 결과 저장: {result_file}")
        
        return results
        
    except Exception as e:
        print(f"❌ 전체 테스트 실행 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("🚀 Raw 데이터 수집 완전 테스트 시작")
    print("📌 607 수정사항 검증: API 매니저 + Trend API + 통합 모듈")
    print("")
    
    results = test_raw_collection()
    
    if results:
        print("\n🎉 테스트 완료!")
    else:
        print("\n💥 테스트 실패!")
