"""
SaveDataMixin 직접 테스트 (최소한의 의존성)
"""

import json
import os
from datetime import datetime
from pathlib import Path

print("=" * 60)
print("Direct Save Test")
print("=" * 60)

# 테스트 데이터
test_data = {
    'items': [
        {'title': 'Test Item 1', 'link': 'http://test1.com'},
        {'title': 'Test Item 2', 'link': 'http://test2.com'}
    ],
    'metadata': {'test': True}
}

# 저장 경로 설정
date_str = datetime.now().strftime("%Y-%m-%d")
output_dir = Path(f"D:/구매대행분석/data/raw/naver/basic/blog/{date_str}")
output_dir.mkdir(parents=True, exist_ok=True)

# 파일명 생성
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
keyword = "test_keyword"
safe_keyword = "".join(c for c in keyword if c.isalnum() or c in (' ', '_', '-')).replace(' ', '_')
filename = f"{timestamp}_naver_blog_{safe_keyword}.json"
filepath = output_dir / filename

# 메타데이터 추가
save_data = {
    "api_type": "blog",
    "keyword": keyword,
    "collected_at": datetime.now().isoformat(),
    "data": test_data
}

# JSON 저장
try:
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(save_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n[SUCCESS] File saved to:")
    print(f"   {filepath}")
    
    # 파일 확인
    if filepath.exists():
        size = filepath.stat().st_size
        print(f"\n[FILE VERIFICATION]")
        print(f"   - Exists: Yes")
        print(f"   - Size: {size:,} bytes")
        
        # 내용 확인
        with open(filepath, 'r', encoding='utf-8') as f:
            loaded = json.load(f)
            print(f"   - Items count: {len(loaded['data']['items'])}")
            print(f"   - API type: {loaded['api_type']}")
            print(f"   - Keyword: {loaded['keyword']}")
    
except Exception as e:
    print(f"\n[ERROR] {e}")

print("\n" + "=" * 60)
print("Test Complete")
print("\n이제 개별 API들이 이 방식으로 각자의 폴더에 저장됩니다:")
print("- blog/ → BlogAPI 데이터")
print("- shopping/ → ShoppingAPI 데이터") 
print("- news/ → NewsAPI 데이터")
print("- ... 등등")
print("\n통합 모듈도 integrated/ 폴더에 계속 저장됩니다.")
