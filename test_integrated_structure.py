"""
통합 API 모듈 테스트
- 개별 API는 수집만 담당
- 저장은 통합 모듈이 담당
"""

import sys
import os

# 경로 설정
sys.path.insert(0, 'D:/구매대행분석')

# deployment_settings 확인
from deployment_settings.settings import INSTALL_DIR, get_path_manager

print("=" * 50)
print("통합 API 모듈 구조 테스트")
print("=" * 50)

# PathManager 확인
pm = get_path_manager()
if pm:
    # integrated 경로 확인
    integrated_path = pm.get_path('source_paths', 'integrated', 'naver')
    print(f"통합 데이터 저장 경로: {integrated_path}")
    
    # 개별 API 경로들 (사용되지 않음)
    for api_type in ['blog', 'shopping', 'news', 'trend']:
        path = pm.get_path('source_paths', api_type, 'naver')
        print(f"{api_type} 경로 (미사용): {path}")

print("\n실제 저장 구조:")
print("- 개별 API 모듈: 데이터 수집만 수행")
print("- 통합 모듈: 8개 API 데이터를 모아서 integrated/에만 저장")
print("- 결과: integrated/ 폴더 1곳에 모든 데이터 통합 저장")
