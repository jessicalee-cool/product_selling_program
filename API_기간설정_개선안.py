"""
DataLabAPI와 ShoppingInsightAPI 기간 설정 개선안
- DateManager를 활용한 일관된 기간 관리
"""

# ========== 현재 코드 ==========
# DataLabAPI, ShoppingInsightAPI 모두 동일
end_date = datetime.now()
start_date = end_date - timedelta(days=30)

# ========== 개선안 (선택사항) ==========
from utils.common.date_manager import get_default_dates

# DateManager 사용 - 중앙에서 기간 관리
dates = get_default_dates()  # 기본 30일 범위
end_date = datetime.fromisoformat(dates['end_date'])
start_date = datetime.fromisoformat(dates['start_date'])

# 또는 더 간단하게
from utils.common.date_manager import get_default_start_date, get_default_end_date
start_date = get_default_start_date()  # 문자열로 받아서
end_date = get_default_end_date()

# API 요청에 사용
body = {
    'startDate': start_date,  # 이미 YYYY-MM-DD 형식
    'endDate': end_date,
    ...
}

# ========== 장점 ==========
# 1. 모든 API가 동일한 기간 사용
# 2. 환경 변수로 기간 변경 가능 (NAVER_API_RANGE_DAYS=60)
# 3. 과거 데이터 수집 모드 지원
# 4. 테스트 시 기간 고정 가능
