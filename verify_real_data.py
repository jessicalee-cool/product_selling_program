# -*- coding: utf-8 -*-
"""
실제 네이버 API 데이터 수집 및 구조 검증
- 로직과 실제 데이터 불일치 해결
"""
import os
import sys
import json
import time
from pathlib import Path

# 경로 추가
project_root = Path("D:/구매대행분석")
sys.path.append(str(project_root))

# NaverBaseCollector 임포트
from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector

def collect_real_data():
    """실제 API 데이터 수집"""
    
    # 수집기 초기화
    collector = NaverBaseCollector()
    
    # 테스트 키워드들
    test_keywords = [
        "테스트",  # 일반 키워드
        "건강기능식품성분",  # 성분확산
        "AI"  # 키워드확산
    ]
    
    collected_data = {}
    
    for keyword in test_keywords:
        print(f"\n수집 중: {keyword}")
        try:
            # 실제 데이터 수집
            result = collector.collect_by_keyword(keyword)
            
            # 결과 저장
            collected_data[keyword] = result
            print(f"  - 성공: {len(result)} 항목")
            
            # API 호출 제한 준수
            time.sleep(1)
            
        except Exception as e:
            print(f"  - 실패: {e}")
            collected_data[keyword] = {"error": str(e)}
    
    # JSON 파일로 저장
    output_path = project_root / "data" / "test" / "validation" / "real_api_responses.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(collected_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n데이터 저장 완료: {output_path}")
    return collected_data

def analyze_metadata_structure(data):
    """메타데이터 구조 분석"""
    
    print("\n=== 메타데이터 구조 분석 ===")
    
    for keyword, result in data.items():
        print(f"\n키워드: {keyword}")
        
        if "error" in result:
            print(f"  오류: {result['error']}")
            continue
        
        # 각 API 타입별 메타데이터 구조 확인
        for api_type in ['blog', 'shopping', 'trend', 'datalab', 'news', 'web']:
            if api_type in result:
                api_data = result[api_type]
                print(f"\n  {api_type} API:")
                
                # 메타데이터 위치 확인
                if 'metadata' in api_data:
                    meta = api_data['metadata']
                    print(f"    - metadata 키 존재: O")
                    
                    # 주요 필드 확인
                    fields = ['timestamp', 'collection_time', 'expansion_info', 'multi_call_info']
                    for field in fields:
                        if field in meta:
                            print(f"    - {field}: 존재")
                        else:
                            print(f"    - {field}: 없음")
                else:
                    print(f"    - metadata 키 존재: X")
                
                # expansion_info 위치 확인 (메타데이터 외부)
                if 'expansion_info' in api_data:
                    print(f"    - expansion_info (외부): 존재")

if __name__ == "__main__":
    # 실제 데이터 수집
    data = collect_real_data()
    
    # 구조 분석
    analyze_metadata_structure(data)
