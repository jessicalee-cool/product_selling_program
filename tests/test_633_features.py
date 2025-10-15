#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
NaverBaseCollector 633 기능 테스트
=====================================
633에서 논의된 추가 기능들을 테스트합니다.
"""

import sys
import os
sys.path.insert(0, r'D:\구매대행분석')
os.chdir(r'D:\구매대행분석')

def test_633_features():
    """633 추가 기능 테스트"""
    
    print("\n" + "="*60)
    print("   633 추가 기능 테스트")
    print("="*60 + "\n")
    
    try:
        from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
        
        # 1. 수집기 초기화
        print("1. NaverBaseCollector 초기화...")
        collector = NaverBaseCollector()
        print("   ✅ 초기화 성공\n")
        
        # 2. collect_single_api 테스트
        print("2. collect_single_api() 테스트...")
        result = collector.collect_single_api('web', '테스트')
        if 'api_type' in result:
            print(f"   ✅ 개별 API 호출 성공")
            print(f"   - API: {result['api_type']}")
            print(f"   - 상태: {result.get('status', 'unknown')}")
            if 'elapsed_time' in result:
                print(f"   - 소요시간: {result['elapsed_time']:.2f}초\n")
        
        # 3. test_all_apis 메서드 확인
        print("3. test_all_apis() 메서드 존재 확인...")
        if hasattr(collector, 'test_all_apis'):
            print("   ✅ test_all_apis() 메서드 존재\n")
        else:
            print("   ❌ test_all_apis() 메서드 없음\n")
        
        # 4. run 메서드 확인
        print("4. run() 메서드 존재 확인...")
        if hasattr(collector, 'run'):
            print("   ✅ run() 메서드 존재\n")
        else:
            print("   ❌ run() 메서드 없음\n")
        
        # 5. 통계 조회
        print("5. get_stats() 테스트...")
        stats = collector.get_stats()
        if stats:
            print("   ✅ 통계 조회 성공")
            print(f"   - 키: {list(stats.keys())}\n")
        
        print("="*60)
        print("633 기능 테스트 완료!")
        print("="*60)
        
        # 6. CLI 사용법 출력
        print("\n📋 CLI 사용법:")
        print("  # 대화형 모드")
        print("  python naver_base_collector.py")
        print("")
        print("  # 키워드 수집")
        print("  python naver_base_collector.py --keyword '비타민'")
        print("")
        print("  # 개별 API 테스트")
        print("  python naver_base_collector.py --keyword '비타민' --api web")
        print("")
        print("  # 전체 API 테스트")
        print("  python naver_base_collector.py --keyword '비타민' --test-all")
        print("")
        print("  # 통계 조회")
        print("  python naver_base_collector.py --stats")
        
    except ImportError as e:
        print(f"❌ Import 오류: {e}")
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_633_features()
