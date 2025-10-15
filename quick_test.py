"""
Quick Test Script for Naver Collector
간단한 네이버 수집기 테스트
"""
import sys
import os

# 프로젝트 루트 경로
project_root = r'D:\구매대행분석'
apis_path = r'D:\구매대행분석\src\collectors\base_collectors\naver\modules\apis'

# 경로 추가
sys.path.insert(0, project_root)
sys.path.insert(0, apis_path)

# 작업 디렉토리 변경
os.chdir(project_root)

print("="*60)
print("네이버 데이터 수집기 - 빠른 테스트")
print("="*60)
print()

try:
    # 수집기 import
    print("수집기 로딩 중...")
    from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
    print("✅ 수집기 로드 성공!")
    print()
    
    # 수집기 인스턴스 생성
    print("수집기 초기화 중...")
    collector = NaverBaseCollector()
    print("✅ 수집기 초기화 완료!")
    print()
    
    # 간단한 테스트
    print("="*60)
    print("테스트 키워드: '비타민'")
    print("="*60)
    print()
    
    result = collector.collect_by_keyword("비타민")
    
    print()
    print("="*60)
    print("✅ 수집 완료!")
    print("="*60)
    print(f"키워드: {result['keyword']}")
    print(f"확산 타입: {result['expansion_type']}")
    print(f"소요 시간: {result['elapsed_time']:.2f}초")
    print(f"저장 위치: {result['save_path']}")
    print("="*60)
    
except Exception as e:
    print()
    print("="*60)
    print("❌ 오류 발생")
    print("="*60)
    print(f"오류 타입: {type(e).__name__}")
    print(f"오류 내용: {e}")
    print("="*60)
    import traceback
    traceback.print_exc()
