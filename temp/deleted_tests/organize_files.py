# 현재 세션 생성 파일 정리 스크립트
import os
import shutil
from datetime import datetime

# 정리할 파일들
files_to_organize = {
    "keep": [  # 유지할 파일
        r"D:\구매대행분석\tests\final_report_fixed.py",
        r"D:\구매대행분석\tests\generate_keywords.py",
        r"D:\구매대행분석\src\collectors\mass_collector.py",
        r"D:\구매대행분석\config\expanded_keywords.json"
    ],
    "archive": [  # 보관할 파일 (tests/archive로 이동)
        r"D:\구매대행분석\tests\verify_structure.py",
        r"D:\구매대행분석\tests\verify_structure2.py",
        r"D:\구매대행분석\tests\verify_structure3.py",
        r"D:\구매대행분석\tests\final_structure_report.py",
        r"D:\구매대행분석\tests\analyze_collection_system.py"
    ]
}

# Archive 폴더 생성
archive_dir = r"D:\구매대행분석\tests\archive_20250816"
os.makedirs(archive_dir, exist_ok=True)

print("="*60)
print("파일 정리 시작")
print("="*60)

# 파일 이동
moved_count = 0
for file in files_to_organize["archive"]:
    if os.path.exists(file):
        filename = os.path.basename(file)
        dest = os.path.join(archive_dir, filename)
        try:
            shutil.move(file, dest)
            print(f"✓ 보관: {filename}")
            moved_count += 1
        except Exception as e:
            print(f"✗ 실패: {filename} - {e}")

print(f"\n보관 완료: {moved_count}개 파일")

# 유지 파일 확인
print("\n유지할 핵심 파일:")
for file in files_to_organize["keep"]:
    if os.path.exists(file):
        filename = os.path.basename(file)
        print(f"✓ {filename}")

print("\n정리 완료!")
