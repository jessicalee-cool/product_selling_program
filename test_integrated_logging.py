"""
통합 로깅 시스템 테스트
logging_utils.py 통합 버전 테스트
"""

import sys
import os
sys.path.insert(0, 'D:/구매대행분석')

from utils.common.logging_utils import (
    get_logger,
    get_api_logger,
    get_collector_logger,
    log_api_call,
    measure_performance,
    log_collector_action
)

print("=" * 60)
print("Integrated Logging System Test Start")
print("=" * 60)

# 1. 기존 방식 테스트 (하위 호환성)
print("\n1. Legacy compatibility test")
logger = get_logger("test_module")
logger.info("Legacy logger test - INFO")
logger.debug("Legacy logger test - DEBUG")
logger.warning("Legacy logger test - WARNING")
logger.error("Legacy logger test - ERROR")
print("[OK] Legacy compatibility test complete")

# 2. 카테고리별 로거 테스트
print("\n2. Category logger test")
api_logger = get_api_logger("test.api")
api_logger.info("API category logger test")

collector_logger = get_collector_logger("test.collector")
collector_logger.info("Collector category logger test")

print("[OK] Category logger test complete")

# 3. 데코레이터 테스트
print("\n3. Decorator test")

@log_api_call
def test_api_function(keyword):
    """API 호출 테스트"""
    print(f"  - API function executed: {keyword}")
    return {"status": "success", "keyword": keyword}

@measure_performance('api')
def test_performance_function():
    """성능 측정 테스트"""
    import time
    print("  - Performance function executed")
    time.sleep(0.1)
    return "completed"

@log_collector_action("Test collection")
def test_collector_function(data):
    """수집기 액션 테스트"""
    print(f"  - Collector function executed: {data}")
    return {"collected": data}

# 데코레이터 함수 실행
try:
    result1 = test_api_function("test_keyword")
    print(f"  API result: {result1}")
except Exception as e:
    print(f"  API test failed: {e}")

try:
    result2 = test_performance_function()
    print(f"  Performance result: {result2}")
except Exception as e:
    print(f"  Performance test failed: {e}")

try:
    result3 = test_collector_function("sample_data")
    print(f"  Collector result: {result3}")
except Exception as e:
    print(f"  Collector test failed: {e}")

print("[OK] Decorator test complete")

# 4. 로그 파일 확인
print("\n4. Log file check")
import os
from pathlib import Path

log_dir = Path("D:/구매대행분석/logs")
categories = ['api', 'collectors', 'utils', 'errors', 'performance', 'general']

for category in categories:
    category_path = log_dir / category
    if category_path.exists():
        files = list(category_path.glob('*'))
        if files:
            print(f"  [OK] {category}/: {len(files)} files")
            for file in files[:3]:
                print(f"     - {file.name}")
        else:
            print(f"  [WARN] {category}/: directory exists but no files")
    else:
        print(f"  [MISS] {category}/: directory not found")

print("\n" + "=" * 60)
print("[OK] Integrated Logging System Test Complete!")
print("=" * 60)

# 5. 환경 정보 출력
from utils.common.logging_utils import get_logging_utils
utils = get_logging_utils()
env_info = utils.get_environment_info()

print("\nCurrent Logging Environment Info:")
for key, value in env_info.items():
    print(f"  - {key}: {value}")
