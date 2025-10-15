#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
외부 추적 스크립트: enable_ingredient_expansion 전달 과정 추적
목적: 625-626 수정 후에도 성분확산이 감지되지 않는 원인 파악
"""

import sys
import os
import json
from datetime import datetime

# 프로젝트 루트 경로 추가
sys.path.append(r'D:\구매대행분석\src')

def trace_ingredient_expansion():
    """화장품성분 키워드로 성분확산 전달 과정 추적"""
    
    print("="*60)
    print("🔍 enable_ingredient_expansion 전달 과정 추적 시작")
    print("="*60)
    
    try:
        # 1단계: Base Collector 임포트 및 초기화
        print("\n1️⃣ Base Collector 초기화...")
        from collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
        
        collector = NaverBaseCollector()
        print("✅ Base Collector 초기화 성공")
        
        # 2단계: 화장품성분 키워드로 테스트 (성분확산 키워드)
        keyword = "화장품성분"
        print(f"\n2️⃣ 키워드 '{keyword}' 처리 시작...")
        
        # Base Collector의 _optimize_search_options 메서드 직접 호출하여 확인
        print("\n3️⃣ search_options 생성 과정 추적...")
        
        # 키워드 타입 확인
        from collectors.base_collectors.naver.utils.naver_keyword_utils import NaverKeywordUtils
        keyword_utils = NaverKeywordUtils()
        
        keyword_type = keyword_utils.get_keyword_type(keyword)
        print(f"🔍 키워드 타입: {keyword_type}")
        
        # 성분확산 감지 확인
        is_ingredient = keyword_utils.is_ingredient_keyword(keyword)
        print(f"🔍 성분확산 감지: {is_ingredient}")
        
        if is_ingredient:
            print("✅ 성분확산 키워드로 확인됨")
            
            # search_options 생성 과정 확인
            print("\n4️⃣ search_options 생성...")
            
            # 실제 수집 호출하여 search_options 추적
            print("📞 실제 수집 호출 시작...")
            
            # collect_by_keyword 호출 시 내부 로직 추적을 위한 파일 생성
            trace_file = r'D:\구매대행분석\tests\trace_log.txt'
            
            with open(trace_file, 'w', encoding='utf-8') as f:
                f.write(f"추적 시작: {datetime.now().isoformat()}\n")
                f.write(f"키워드: {keyword}\n")
                f.write(f"키워드 타입: {keyword_type}\n")
                f.write(f"성분확산 감지: {is_ingredient}\n")
                f.write("="*50 + "\n")
            
            print(f"📝 추적 로그 파일 생성: {trace_file}")
            
            # 실제 수집 실행
            result = collector.collect_by_keyword(keyword)
            
            # 결과 분석
            print("\n5️⃣ 수집 결과 분석...")
            
            if result and 'trend' in result.get('results', {}):
                trend_data = result['results']['trend']
                keywordGroups = trend_data.get('keywordGroups', [])
                print(f"📊 keywordGroups 개수: {len(keywordGroups)}")
                
                if len(keywordGroups) == 0:
                    print("❌ keywordGroups가 비어있음 - 문제 확인됨")
                else:
                    print("✅ keywordGroups에 데이터 있음")
            else:
                print("❌ trend 결과가 없음")
                
        else:
            print("❌ 성분확산 키워드로 인식되지 않음")
            
    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()
        
    print("\n" + "="*60)
    print("🔍 추적 완료")
    print("="*60)

if __name__ == "__main__":
    trace_ingredient_expansion()
