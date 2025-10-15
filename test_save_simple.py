# -*- coding: utf-8 -*-
"""
개별 API 저장 기능 간단 테스트
"""

import sys
import os

# 경로 설정
base_path = 'D:/구매대행분석'
sys.path.insert(0, base_path)
os.chdir(base_path)

# 환경 변수 설정
os.environ['SAVE_INDIVIDUAL_API_DATA'] = 'true'

print("=" * 60)
print("Individual API Save Test")
print("=" * 60)

# 저장 기능 테스트
try:
    from src.collectors.base_collectors.naver.base.save_mixin import SaveDataMixin
    
    class TestAPI(SaveDataMixin):
        def __init__(self):
            self.api_type = 'test'
            
        def logger_info(self, msg):
            print(f"[INFO] {msg}")
            
        def logger_error(self, msg):
            print(f"[ERROR] {msg}")
    
    # 테스트 인스턴스 생성
    test_api = TestAPI()
    test_api.logger = type('obj', (object,), {
        'info': test_api.logger_info,
        'error': test_api.logger_error
    })()
    
    # 테스트 데이터
    test_data = {
        'items': [
            {'title': 'Test Item 1', 'link': 'http://test1.com'},
            {'title': 'Test Item 2', 'link': 'http://test2.com'}
        ],
        'metadata': {'test': True}
    }
    
    # 저장 테스트
    print("\nTesting save_api_data...")
    saved_path = test_api.save_api_data(test_data, 'test_keyword')
    
    if saved_path:
        print(f"\nSuccess! File saved to: {saved_path}")
        
        # 파일 확인
        if os.path.exists(saved_path):
            size = os.path.getsize(saved_path)
            print(f"File exists (size: {size} bytes)")
        else:
            print("WARNING: File path returned but file not found")
    else:
        print("\nFailed to save file")
        
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("Test Complete")
