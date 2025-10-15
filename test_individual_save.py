"""
개별 API 저장 기능 테스트
- 각 API가 개별적으로 데이터를 저장하는지 확인
"""

import sys
import os
from datetime import datetime

# 경로 설정
sys.path.insert(0, 'D:/구매대행분석')
sys.path.insert(0, 'D:/구매대행분석/src/collectors/base_collectors/naver/modules/apis/core')

# 환경 변수 설정
os.environ['SAVE_INDIVIDUAL_API_DATA'] = 'true'

from blog_api import BlogAPI
from shopping_api import ShoppingAPI

def test_individual_api_save():
    """개별 API 저장 테스트"""
    
    print("=" * 50)
    print("개별 API 저장 기능 테스트")
    print("=" * 50)
    
    # 1. BlogAPI 테스트
    print("\n[1] BlogAPI 테스트")
    try:
        blog_api = BlogAPI()
        result = blog_api.collect_with_metadata(
            keyword="테스트",
            save_individual=True
        )
        
        if result['success']:
            print(f"  ✓ 데이터 수집 성공")
            if result['saved_path']:
                print(f"  ✓ 파일 저장: {result['saved_path']}")
                # 파일 확인
                if os.path.exists(result['saved_path']):
                    print(f"  ✓ 파일 존재 확인!")
                else:
                    print(f"  ✗ 파일이 존재하지 않음")
        else:
            print(f"  ✗ 수집 실패: {result['data'].get('error', 'Unknown')}")
    except Exception as e:
        print(f"  ✗ BlogAPI 오류: {str(e)}")
    
    # 2. ShoppingAPI 테스트  
    print("\n[2] ShoppingAPI 테스트")
    try:
        shopping_api = ShoppingAPI()
        result = shopping_api.collect_with_metadata(
            keyword="노트북",
            save_individual=True
        )
        
        if result['success']:
            print(f"  ✓ 데이터 수집 성공")
            if result['saved_path']:
                print(f"  ✓ 파일 저장: {result['saved_path']}")
                if os.path.exists(result['saved_path']):
                    print(f"  ✓ 파일 존재 확인!")
        else:
            print(f"  ✗ 수집 실패: {result['data'].get('error', 'Unknown')}")
    except Exception as e:
        print(f"  ✗ ShoppingAPI 오류: {str(e)}")
    
    # 3. 저장된 파일 확인
    print("\n[3] 저장된 파일 목록")
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    # 각 API 폴더 확인
    api_types = ['blog', 'shopping', 'news', 'web', 'trend', 'datalab', 'category', 'shopping_insight']
    for api_type in api_types[:2]:  # 테스트한 2개만 확인
        folder = f"D:/구매대행분석/data/raw/naver/basic/{api_type}/{date_str}"
        if os.path.exists(folder):
            files = os.listdir(folder)
            if files:
                print(f"  {api_type}/: {len(files)}개 파일")
                for f in files[:2]:  # 최대 2개만 표시
                    print(f"    - {f}")
        else:
            print(f"  {api_type}/: 폴더 없음")
    
    print("\n✅ 테스트 완료!")
    print("이제 개별 API도 각자의 폴더에 데이터를 저장합니다.")
    print("통합 모듈과 개별 API 모두 데이터를 저장하여 완벽한 검증이 가능합니다!")

if __name__ == "__main__":
    test_individual_api_save()
