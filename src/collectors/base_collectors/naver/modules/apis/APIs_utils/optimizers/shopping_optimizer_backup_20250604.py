"""
쇼핑 API 최적화 모듈

이 모듈은 네이버 쇼핑 API 요청을 최적화하기 위한 유틸리티를 제공합니다.
주요 기능:
- 키워드 기반 최적화
- 카테고리별 최적화
- 기본 파라미터 설정
"""

from typing import Dict, Any, List, Optional, Union
# 지연 임포트로 변경
# from utils.common.logging_utils import get_logger

from ..config_loader import load_config

# 로거 설정 - 지연 임포트
logger = None

def _get_logger():
    """지연 로거 초기화"""
    global logger
    if logger is None:
        try:
            from utils.common.logging_utils import get_logger
            logger = get_logger("apis_utils.optimizers.shopping")
        except ImportError:
            import logging
            logger = logging.getLogger("apis_utils.optimizers.shopping")
    return logger

class ShoppingOptimizer:
    """네이버 쇼핑 API 최적화 클래스"""
    
    def __init__(self):
        """쇼핑 최적화 유틸리티 초기화"""
        # 최적화 설정 로드
        self.optimization_config = load_config("mapping", "naver", "search_optimization")
        self.shopping_settings = self.optimization_config.get("api_settings", {}).get("shopping", {})
        
        # 카테고리 키워드 매핑
        self.category_keywords = {
            "패션": ["옷", "의류", "패션", "의상", "착용"],
            "전자제품": ["전자", "디지털", "가전", "컴퓨터", "스마트폰"],
            "화장품": ["화장품", "메이크업", "스킨케어", "뷰티"],
            "식품": ["음식", "식품", "건강식품", "먹거리"],
            "가구": ["가구", "인테리어", "소파", "침대", "테이블"],
            "도서": ["책", "도서", "만화", "소설", "교재"]
        }
        
        # 가격 관련 키워드
        self.price_keywords = {
            "low": ["최저가", "싼", "저렴한", "할인", "특가", "세일", "가성비"],
            "high": ["고급", "프리미엄", "명품", "최고급", "하이엔드"]
        }
        
        # 시간 관련 키워드
        self.time_keywords = {
            "new": ["신상", "신제품", "최신", "신형", "신규", "2025", "새로운"],
            "popular": ["인기", "베스트", "추천", "많이", "화제", "트렌드", "핫"]
        }
        
    # @performance_log()
    # @log_errors()
    def optimize(self, keyword: str, **kwargs) -> Dict[str, Any]:
        """
        쇼핑 API 파라미터 최적화
        
        Args:
            keyword: 검색 키워드
            **kwargs: 추가 파라미터
            
        Returns:
            Dict: 최적화된 파라미터
        """
        # 기본 파라미터 설정
        base_params = {
            "query": keyword,
            "display": kwargs.get("display", self.shopping_settings.get("default_display", 10)),
            "start": kwargs.get("start", 1),
            "sort": kwargs.get("sort", self.shopping_settings.get("default_sort", "sim"))
        }
        
        # 키워드 기반 최적화 적용
        self._apply_keyword_optimizations(keyword, base_params)
        
        # 카테고리 기반 최적화 적용
        if "category" in kwargs or "category_id" in kwargs:
            category = kwargs.get("category") or ""
            category_id = kwargs.get("category_id") or ""
            self._apply_category_optimizations(category, category_id, base_params)
        
        # 추가 파라미터 병합
        for key, value in kwargs.items():
            if key not in base_params and not key.startswith("_"):
                base_params[key] = value
        
        _get_logger().debug(f"쇼핑 검색 최적화 파라미터: {base_params}")
        return base_params
    
    # @log_errors()
    def _apply_keyword_optimizations(self, keyword: str, params: Dict[str, Any]) -> None:
        """
        키워드 기반 최적화 적용
        
        Args:
            keyword: 검색 키워드
            params: 파라미터 사전 (in-place 수정)
        """
        # 키워드가 문자열인지 확인
        if not isinstance(keyword, str):
            if isinstance(keyword, list) and keyword:
                # 리스트인 경우 첫 번째 요소 사용
                keyword = str(keyword[0])
            else:
                # 그 외의 경우 문자열로 변환 시도
                keyword = str(keyword)
        
        keyword_lower = keyword.lower()
        
        # 1. 가격 관련 키워드 처리
        for price_type, keywords in self.price_keywords.items():
            if any(kw in keyword_lower for kw in keywords):
                if price_type == "low":
                    params["sort"] = "asc"  # 가격 낮은 순
                else:
                    params["sort"] = "dsc"  # 가격 높은 순
                break
        
        # 2. 시간 관련 키워드 처리
        for time_type, keywords in self.time_keywords.items():
            if any(kw in keyword_lower for kw in keywords):
                if time_type == "new":
                    params["sort"] = "date"  # 최신순
                # popular은 기본 정확도순(sim)이 적합하므로 변경 없음
                break
        
        # 3. 리뷰 관련 키워드 처리
        if any(kw in keyword_lower for kw in ["리뷰", "후기", "사용기", "평가", "추천"]):
            # 정확도 우선이지만 더 많은 결과 필요
            params["sort"] = "sim"
            params["display"] = min(params.get("display", 10), 20)
        
        # 4. 배송 관련 키워드 처리
        if any(kw in keyword_lower for kw in ["무료배송", "당일배송", "특급배송", "빠른배송"]):
            params["filter"] = "free"  # 무료배송 필터
    
    # @log_errors()
    def _apply_category_optimizations(self, category: str, category_id: str, params: Dict[str, Any]) -> None:
        """
        카테고리 기반 최적화 적용
        
        Args:
            category: 카테고리 이름
            category_id: 카테고리 ID
            params: 파라미터 사전 (in-place 수정)
        """
        # 카테고리 ID가 있으면 추가
        if category_id:
            params["cat_id"] = category_id
        
        # 카테고리별 특화 설정
        if category:
            category_lower = category.lower()
            
            # 패션 카테고리
            if any(kw in category_lower for kw in ["패션", "의류", "옷"]):
                params["exclude"] = "used"  # 중고 제외 (새 상품만)
                
            # 전자제품 카테고리
            elif any(kw in category_lower for kw in ["전자", "디지털", "가전"]):
                params["exclude"] = "used,overseas"  # 중고, 해외 제품 제외
                
            # 화장품 카테고리
            elif any(kw in category_lower for kw in ["화장품", "뷰티", "미용"]):
                params["sort"] = "sim"  # 정확도 우선
                
            # 식품 카테고리
            elif any(kw in category_lower for kw in ["식품", "음식", "먹거리"]):
                # 무료배송 우선 및 정확도순
                params["filter"] = "free"
                params["sort"] = "sim"

# 간편 함수 인터페이스
# @performance_log()
# @log_errors()
def optimize_shopping_params(keyword: str, **kwargs) -> Dict[str, Any]:
    """
    쇼핑 API 파라미터 최적화 (간편 함수)
    
    Args:
        keyword: 검색 키워드
        **kwargs: 추가 파라미터
        
    Returns:
        Dict: 최적화된 파라미터
    """
    optimizer = ShoppingOptimizer()
    return optimizer.optimize(keyword, **kwargs)
