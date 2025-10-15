# -*- coding: utf-8 -*-
"""
Direct API Test - 의존성 문제 완전 우회
모든 복잡한 모듈 없이 직접 API 호출
"""
import sys
import os
import json
import requests
from datetime import datetime

# 프로젝트 루트
os.chdir(r'D:\구매대행분석')

print("=" * 70)
print("Direct Naver API Test - No Dependencies")
print("=" * 70)
print()

# 1. API 키 로드
print("[1/4] Loading API keys...")
try:
    with open(r'config\apis\naver\naver_keys.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # 활성화된 키 찾기
    api_key = None
    for key in config.get('keys', []):
        if key.get('is_active', False) or api_key is None:
            api_key = key
            if key.get('is_active'):
                break
    
    if not api_key:
        print("ERROR: No API key found")
        sys.exit(1)
    
    client_id = api_key['client_id']
    client_secret = api_key['client_secret']
    print(f"OK: Using key {api_key['id']}")
    
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)

# 2. API 호출 함수
def call_naver_api(endpoint, params, client_id, client_secret):
    """네이버 API 직접 호출"""
    headers = {
        'X-Naver-Client-Id': client_id,
        'X-Naver-Client-Secret': client_secret
    }
    
    try:
        response = requests.get(endpoint, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            return {'success': True, 'data': response.json()}
        else:
            return {'success': False, 'error': f'Status {response.status_code}'}
    
    except Exception as e:
        return {'success': False, 'error': str(e)}

# 3. 데이터 수집
print()
print("[2/4] Collecting data...")
keyword = "비타민"

results = {}

# Shopping API
print(f"  - Shopping API for '{keyword}'...")
result = call_naver_api(
    "https://openapi.naver.com/v1/search/shop.json",
    {'query': keyword, 'display': 10},
    client_id, client_secret
)
results['shopping'] = result
print(f"    {'OK' if result['success'] else 'FAILED'}")

# Blog API  
print(f"  - Blog API for '{keyword}'...")
result = call_naver_api(
    "https://openapi.naver.com/v1/search/blog.json",
    {'query': keyword, 'display': 10},
    client_id, client_secret
)
results['blog'] = result
print(f"    {'OK' if result['success'] else 'FAILED'}")

# News API
print(f"  - News API for '{keyword}'...")
result = call_naver_api(
    "https://openapi.naver.com/v1/search/news.json",
    {'query': keyword, 'display': 10},
    client_id, client_secret
)
results['news'] = result
print(f"    {'OK' if result['success'] else 'FAILED'}")

# 4. 데이터 저장
print()
print("[3/4] Saving data...")

# 저장 디렉토리 생성
save_dir = r'data\raw\naver\basic\direct_test'
os.makedirs(save_dir, exist_ok=True)

# 파일명 생성
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
filename = f'{keyword}_{timestamp}_direct.json'
filepath = os.path.join(save_dir, filename)

# 저장할 데이터 구성
save_data = {
    'keyword': keyword,
    'timestamp': datetime.now().isoformat(),
    'results': results,
    'summary': {
        'total_apis': len(results),
        'successful': sum(1 for r in results.values() if r['success']),
        'failed': sum(1 for r in results.values() if not r['success'])
    }
}

# JSON 저장
with open(filepath, 'w', encoding='utf-8') as f:
    json.dump(save_data, f, ensure_ascii=False, indent=2)

print(f"OK: Saved to {filepath}")

# 5. 결과 요약
print()
print("[4/4] Summary")
print("=" * 70)
print(f"Keyword: {keyword}")
print(f"APIs called: {save_data['summary']['total_apis']}")
print(f"Successful: {save_data['summary']['successful']}")
print(f"Failed: {save_data['summary']['failed']}")
print()

for api_name, result in results.items():
    if result['success']:
        items_count = len(result['data'].get('items', []))
        print(f"  {api_name}: {items_count} items")
    else:
        print(f"  {api_name}: FAILED - {result['error']}")

print()
print("=" * 70)
print("SUCCESS: Data collection completed!")
print(f"File: {filepath}")
print("=" * 70)
