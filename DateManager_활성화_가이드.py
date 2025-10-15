"""
DateManager 활성화 예시
- 모든 날짜 처리를 DateManager로 통일
"""

# ========== 수정 전 ==========
from datetime import datetime

# 날짜 문자열 생성 (하드코딩)
date_str = datetime.now().strftime("%Y-%m-%d")
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")


# ========== 수정 후 ==========
from utils.common.date_manager import get_date_manager

# DateManager 사용
date_manager = get_date_manager()

# 날짜 문자열 생성 (중앙 관리)
date_str = date_manager.get_end_date()  # 오늘 날짜 (YYYY-MM-DD)
timestamp = f"{date_str.replace('-', '')}_{datetime.now().strftime('%H%M%S')}"

# 또는 편의 함수 사용
from utils.common.date_manager import get_default_end_date
date_str = get_default_end_date()  # 더 간단!


# ========== 적용 예시: save_mixin.py ==========
def save_api_data(self, data, keyword, api_type=None):
    """개별 API 데이터 저장"""
    
    # 기존 코드
    # date_str = datetime.now().strftime("%Y-%m-%d")
    
    # 개선된 코드
    from utils.common.date_manager import get_default_end_date
    date_str = get_default_end_date()
    
    # 나머지 코드는 동일...
    output_dir = base_path / 'basic' / date_str
