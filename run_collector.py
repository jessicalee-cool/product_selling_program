import sys
import os

# 경로 설정
project_root = os.path.dirname(os.path.abspath(__file__))
apis_utils_path = os.path.join(project_root, 'src', 'collectors', 'base_collectors', 'naver', 'modules', 'apis')

sys.path.insert(0, project_root)
sys.path.insert(0, apis_utils_path)

# 수집기 실행
from src.collectors.base_collectors.naver.naver_base_collector import get_naver_base_collector

if __name__ == "__main__":
    collector = get_naver_base_collector()
    collector.run('interactive')