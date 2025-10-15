# -*- coding: utf-8 -*-
import os
import json
from pathlib import Path

# API 파일들의 메타데이터 패턴 검색
api_dir = Path("D:/구매대행분석/src/collectors/base_collectors/naver/modules/apis")
api_files = ["naver_blog_api.py", "naver_shopping_api.py", "naver_trend_api.py", 
             "naver_datalab_api.py", "naver_news_api.py", "naver_web_api.py"]

print("=== Metadata Pattern Analysis ===\n")

for api_file in api_files:
    file_path = api_dir / api_file
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 메타데이터 관련 패턴 찾기
        patterns = {
            'timestamp': content.count('timestamp'),
            'collection_time': content.count('collection_time'),
            'collected_at': content.count('collected_at'),
            'expansion_info': content.count('expansion_info'),
            'multi_call_info': content.count('multi_call_info'),
            '"metadata"': content.count('"metadata"'),
            "'metadata'": content.count("'metadata'"),
            'expanded_from': content.count('expanded_from'),
            'expansion_type': content.count('expansion_type'),
            'group_name': content.count('group_name')
        }
        
        print(f"{api_file}:")
        for pattern, count in patterns.items():
            if count > 0:
                print(f"  {pattern}: {count}")
        print()
