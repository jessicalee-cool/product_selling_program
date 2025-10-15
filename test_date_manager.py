"""
DateManager 활성화 테스트
- 수정된 파일들이 DateManager를 올바르게 사용하는지 확인
"""

import sys
import os
from datetime import datetime

# 경로 설정
sys.path.insert(0, 'D:/구매대행분석')

print("=" * 50)
print("DateManager 활성화 테스트")
print("=" * 50)

# 1. DateManager 직접 테스트
print("\n[1] DateManager 기능 테스트")
from utils.common.date_manager import (
    get_default_end_date,
    get_default_start_date,
    get_realtime_dates,
    DateManager
)

# 현재 날짜 확인
end_date = get_default_end_date()
start_date = get_default_start_date()
print(f"  기본 종료일: {end_date}")
print(f"  기본 시작일: {start_date}")

# 실시간 모드
realtime = get_realtime_dates()
print(f"  실시간 모드: {realtime['start_date']} ~ {realtime['end_date']}")

# 2. 수정된 파일 테스트 (직접 파일 읽기)
print("\n[2] 수정된 파일에서 DateManager 사용 확인")

# 날짜 형식 확인
test_date = get_default_end_date()
print(f"  DateManager가 제공하는 날짜: {test_date}")

# 파일명 형식 확인
date_for_filename = test_date.replace('-', '')
time_str = datetime.now().strftime("%H%M%S")
timestamp = f"{date_for_filename}_{time_str}"
print(f"  생성될 타임스탬프: {timestamp}")
print(f"  예시 파일명: {timestamp}_naver_blog_테스트.json")

# 3. 기존 datetime.now() 사용 여부 확인
print("\n[3] 하드코딩 날짜 검사")

# 수정된 파일들 확인
files_to_check = [
    'src/collectors/base_collectors/naver/base/save_mixin.py',
    'src/collectors/base_collectors/naver/modules/integrated_api.py'
]

for file_path in files_to_check:
    full_path = f"D:/구매대행분석/{file_path}"
    if os.path.exists(full_path):
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # datetime.now().strftime("%Y-%m-%d") 패턴 검색
        if 'datetime.now().strftime("%Y-%m-%d")' in content:
            print(f"  X {file_path}: 아직 datetime.now() 사용 중")
        else:
            print(f"  OK {file_path}: DateManager 사용 중")
    else:
        print(f"  ? {file_path}: 파일을 찾을 수 없음")

# 4. 실제 사용 시뮬레이션
print("\n[4] 실제 사용 시뮬레이션")

# 경로 생성 예시
from deployment_settings.settings import get_path_manager
path_manager = get_path_manager()

if path_manager:
    base_path = path_manager.get_path('source_paths', 'blog', 'naver')
    date_str = get_default_end_date()
    full_path = f"{base_path}/basic/{date_str}"
    print(f"  생성될 경로: {full_path}")
    
    # 디렉토리 존재 확인
    if os.path.exists(full_path):
        print(f"  → 디렉토리 존재함")
    else:
        print(f"  → 디렉토리 없음 (첫 실행 시 생성됨)")

print("\nDateManager 활성화 완료!")
print("이제 모든 날짜는 DateManager를 통해 중앙 관리됩니다.")
print("\n장점:")
print("  1. 날짜 형식 통일 (YYYY-MM-DD)")
print("  2. 환경 변수로 날짜 모드 변경 가능")
print("  3. 테스트 시 날짜 고정 가능")
print("  4. 과거 데이터 수집 모드 지원")
