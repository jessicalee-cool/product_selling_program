"""
현재 모듈 활용도 분석 스크립트
"""

import os
import re

def analyze_usage():
    """모듈 사용 현황 분석"""
    
    modules_to_check = {
        'DateManager': 'date_manager',
        'APIs_utils': 'api_utils_manager',
        'logging_utils': 'get_logger',
        'PathManager': 'get_path_manager',
        'DataPathManager': 'DataPathManager',
        'cache_manager': 'cache_manager'
    }
    
    base_path = r'D:\구매대행분석\src\collectors\base_collectors\naver'
    
    print("=" * 50)
    print("모듈 활용도 분석")
    print("=" * 50)
    
    for module_name, search_term in modules_to_check.items():
        count = 0
        files_using = []
        
        for root, dirs, files in os.walk(base_path):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            if search_term in content:
                                count += content.count(search_term)
                                files_using.append(file)
                    except:
                        pass
        
        usage_percent = min(100, count * 10) if module_name == 'APIs_utils' else min(100, count * 5)
        print(f"\n{module_name}:")
        print(f"  사용 횟수: {count}회")
        print(f"  사용 파일: {len(files_using)}개")
        print(f"  활용도: {'#' * (usage_percent // 10)}{'-' * (10 - usage_percent // 10)} {usage_percent}%")
        if files_using[:3]:
            print(f"  주요 사용처: {', '.join(files_using[:3])}")

if __name__ == "__main__":
    analyze_usage()
