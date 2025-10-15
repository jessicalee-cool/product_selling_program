# -*- coding: utf-8 -*-
"""
실제 데이터 구조 상세 분석
"""
import json
from pathlib import Path

# 데이터 로드
data_path = Path("D:/구매대행분석/data/test/validation/real_api_responses.json")
with open(data_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

print("=== 실제 데이터 구조 분석 ===\n")

for keyword, result in data.items():
    print(f"키워드: {keyword}")
    print(f"최상위 키: {list(result.keys())}\n")
    
    # results 내부 구조 확인
    if 'results' in result:
        results = result['results']
        print(f"  results 키: {list(results.keys())}")
        
        # 각 API별 구조 확인
        for api_type in ['blog', 'shopping', 'trend', 'datalab']:
            if api_type in results:
                api_data = results[api_type]
                if 'data' in api_data:
                    api_content = api_data['data']
                    print(f"\n  {api_type} 구조:")
                    print(f"    - 최상위 키: {list(api_content.keys())[:10]}")
                    
                    # metadata 확인
                    if 'metadata' in api_content:
                        print(f"    - metadata 있음: {list(api_content['metadata'].keys())[:5]}")
                    else:
                        print(f"    - metadata 없음")
                    
                    # expansion_info 확인
                    if 'expansion_info' in api_content:
                        print(f"    - expansion_info (data 내): 있음")
                    elif 'metadata' in api_content and 'expansion_info' in api_content['metadata']:
                        print(f"    - expansion_info (metadata 내): 있음")
                    else:
                        print(f"    - expansion_info: 없음")
    
    print("\n" + "="*50 + "\n")
