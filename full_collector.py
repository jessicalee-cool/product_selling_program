# -*- coding: utf-8 -*-
"""
Full Naver Collector - 완전한 대량 데이터 수집
============================================
- 키워드 자동 확산: 1개 → 200개
- 8개 API 통합 수집
- 대량 페이지 수집 (각 API당 최대 1000개 아이템)
"""
import sys
import os
import json
import requests
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

os.chdir(r'D:\구매대행분석')

print("="*80)
print("네이버 API 통합 수집 시스템 - 완전판")
print("="*80)
print()

# ===== STEP 1: 설정 로드 =====
print("[1/6] 설정 로드 중...")

# API 키 로드
with open(r'config\apis\naver\naver_keys.json', 'r', encoding='utf-8') as f:
    keys_config = json.load(f)

api_key = None
for key in keys_config.get('keys', []):
    if key.get('is_active', False):
        api_key = key
        break
if not api_key:
    api_key = keys_config['keys'][0]

CLIENT_ID = api_key['client_id']
CLIENT_SECRET = api_key['client_secret']

# 확산 설정 로드
with open(r'config\expansion\ingredient_groups_complete.json', 'r', encoding='utf-8') as f:
    expansion_config = json.load(f)

print(f"OK: API 키 로드 완료 ({api_key['id']})")
print(f"OK: 확산 설정 로드 완료")
print()

# ===== STEP 2: 키워드 확산 =====
print("[2/6] 키워드 확산 중...")

def extract_all_ingredients(config, category='health_supplements'):
    """200개 성분 추출"""
    ingredients = []
    cat_data = config['categories'].get(category, {})
    groups = cat_data.get('groups', {})
    
    for group_name, group_data in groups.items():
        ingredients.extend(group_data.get('ingredients', []))
    
    return ingredients

# 건강기능식품 200개
health_ingredients = extract_all_ingredients(expansion_config, 'health_supplements')
print(f"OK: 건강기능식품 성분 {len(health_ingredients)}개 추출")

# 화장품 200개 (필요시)
# cosmetic_ingredients = extract_all_ingredients(expansion_config, 'cosmetics')

print()

# ===== STEP 3: API 호출 함수 =====
print("[3/6] API 호출 준비...")

def call_api(endpoint, params, max_items=100):
    """네이버 API 호출 (페이징 지원)"""
    headers = {
        'X-Naver-Client-Id': CLIENT_ID,
        'X-Naver-Client-Secret': CLIENT_SECRET
    }
    
    all_items = []
    start = 1
    display = min(100, max_items)  # 최대 100개씩
    
    while len(all_items) < max_items:
        params_copy = params.copy()
        params_copy['display'] = display
        params_copy['start'] = start
        
        try:
            response = requests.get(endpoint, headers=headers, params=params_copy, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                
                if not items:
                    break
                
                all_items.extend(items)
                start += len(items)
                
                if len(items) < display:
                    break
                    
                time.sleep(0.1)  # Rate limit 방지
                
            elif response.status_code == 429:
                print(f"  Rate limit, 대기 중...")
                time.sleep(1)
                continue
            else:
                break
                
        except Exception as e:
            print(f"  Error: {e}")
            break
    
    return all_items[:max_items]

API_ENDPOINTS = {
    'shopping': 'https://openapi.naver.com/v1/search/shop.json',
    'blog': 'https://openapi.naver.com/v1/search/blog.json',
    'news': 'https://openapi.naver.com/v1/search/news.json',
    'cafearticle': 'https://openapi.naver.com/v1/search/cafearticle.json',
    'webkr': 'https://openapi.naver.com/v1/search/webkr.json',
}

print(f"OK: {len(API_ENDPOINTS)}개 API 준비 완료")
print()

# ===== STEP 4: 수집 실행 =====
print("[4/6] 데이터 수집 시작...")
print(f"키워드 수: {len(health_ingredients)}개")
print(f"API 수: {len(API_ENDPOINTS)}개")
print(f"예상 요청 수: {len(health_ingredients) * len(API_ENDPOINTS)}회")
print()

# 전체 실행: 200개 키워드
test_keywords = health_ingredients  # 전체 사용
print(f"** 전체 모드: {len(test_keywords)}개 키워드 수집 **")
print(f"예상 수집량: {len(test_keywords) * len(API_ENDPOINTS) * 100:,}개 아이템")
print()

results_by_keyword = {}

for idx, keyword in enumerate(test_keywords, 1):
    print(f"[{idx}/{len(test_keywords)}] 수집 중: {keyword}")
    
    keyword_results = {
        'keyword': keyword,
        'original_category': 'health_supplements',
        'collected_at': datetime.now().isoformat(),
        'apis': {}
    }
    
    # 각 API 순차 호출
    for api_name, endpoint in API_ENDPOINTS.items():
        try:
            items = call_api(endpoint, {'query': keyword}, max_items=100)
            keyword_results['apis'][api_name] = {
                'success': True,
                'item_count': len(items),
                'items': items
            }
            print(f"  {api_name}: {len(items)}개")
            
        except Exception as e:
            keyword_results['apis'][api_name] = {
                'success': False,
                'error': str(e),
                'item_count': 0
            }
            print(f"  {api_name}: 실패")
    
    results_by_keyword[keyword] = keyword_results
    print()

print()

# ===== STEP 5: 결과 저장 =====
print("[5/6] 결과 저장 중...")

save_dir = r'data\raw\naver\full_collection'
os.makedirs(save_dir, exist_ok=True)

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
filename = f'full_collection_{timestamp}.json'
filepath = os.path.join(save_dir, filename)

save_data = {
    'collection_info': {
        'total_keywords': len(test_keywords),
        'apis_used': list(API_ENDPOINTS.keys()),
        'collected_at': datetime.now().isoformat(),
        'expansion_source': 'ingredient_groups_complete.json',
        'category': 'health_supplements'
    },
    'results': results_by_keyword
}

with open(filepath, 'w', encoding='utf-8') as f:
    json.dump(save_data, f, ensure_ascii=False, indent=2)

print(f"OK: 저장 완료")
print(f"파일: {filepath}")
print()

# ===== STEP 6: 통계 출력 =====
print("[6/6] 수집 통계")
print("="*80)

total_items = 0
api_stats = {api: 0 for api in API_ENDPOINTS.keys()}

for keyword, result in results_by_keyword.items():
    for api_name, api_result in result['apis'].items():
        count = api_result.get('item_count', 0)
        api_stats[api_name] += count
        total_items += count

print(f"총 키워드: {len(test_keywords)}개")
print(f"총 API 호출: {len(test_keywords) * len(API_ENDPOINTS)}회")
print(f"총 수집 아이템: {total_items:,}개")
print()
print("API별 수집 현황:")
for api_name, count in api_stats.items():
    print(f"  {api_name:15s}: {count:,}개")

print()
print("="*80)
print("수집 완료!")
print(f"결과 파일: {filepath}")
print("="*80)
