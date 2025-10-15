# -*- coding: utf-8 -*-
"""
Simple Naver API Test
네이버 API 간단 테스트
"""
import sys
import os
import json

# Add paths
project_root = r'D:\구매대행분석'
sys.path.insert(0, project_root)
os.chdir(project_root)

print("="*60)
print("Naver API Simple Test")
print("="*60)
print()

# Test if we can import basic modules
print("[1/3] Testing basic imports...")
try:
    import requests
    import pandas as pd
    print("OK: requests, pandas imported")
except ImportError as e:
    print(f"ERROR: {e}")
    sys.exit(1)

# Test config files
print()
print("[2/3] Testing config files...")
try:
    config_path = r'D:\구매대행분석\config\apis\naver\naver_keys.json'
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    print(f"OK: Found {len(config.get('keys', []))} API keys")
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)

# Test a simple API call
print()
print("[3/3] Testing simple Naver Search API call...")
try:
    # Get first active key
    api_key = None
    for key in config.get('keys', []):
        if key.get('is_active', False):
            api_key = key
            break
    
    if not api_key:
        print("WARNING: No active API key found, using first key")
        api_key = config['keys'][0]
    
    client_id = api_key['client_id']
    client_secret = api_key['client_secret']
    
    # Simple shopping search
    url = "https://openapi.naver.com/v1/search/shop.json"
    params = {'query': 'vitamin', 'display': 5}
    headers = {
        'X-Naver-Client-Id': client_id,
        'X-Naver-Client-Secret': client_secret
    }
    
    response = requests.get(url, params=params, headers=headers, timeout=10)
    
    if response.status_code == 200:
        data = response.json()
        items = data.get('items', [])
        print(f"OK: API call successful!")
        print(f"    Results: {len(items)} items")
        if items:
            print(f"    First item: {items[0].get('title', 'N/A')}")
    else:
        print(f"ERROR: API returned status {response.status_code}")
        print(f"    Response: {response.text[:200]}")
        
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()

print()
print("="*60)
print("Test completed!")
print("="*60)
