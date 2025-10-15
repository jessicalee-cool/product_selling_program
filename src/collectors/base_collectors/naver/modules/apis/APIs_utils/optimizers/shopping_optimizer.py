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
        # 최적화 설정 로드 - 절대 경로 사용
        import json
        import os
        config_path = os.path.join("D:", os.sep, "구매대행분석", "config", "mapping", "naver", "naver_search_optimization.json")
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.optimization_config = json.load(f)
        except Exception as e:
            self.logger.error(f"설정 파일 로드 실패: {e}")
            self.optimization_config = {"ingredient_modules": {"enabled": False}}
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
    try:
        # 설정 로드 - 절대 경로 사용
        import json
        import os
        config_path = os.path.join("D:", os.sep, "구매대행분석", "config", "mapping", "naver", "naver_search_optimization.json")
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                optimization_config = json.load(f)
        except Exception as e:
            _get_logger().error(f"설정 파일 로드 실패: {e}")
            optimization_config = {"ingredient_modules": {"enabled": False}}
        
        # 2025-06-04 추가: 성분 확장 처리
        if isinstance(keyword, str):
            expander = IngredientShoppingExpander(optimization_config)
            if expander.is_expandable_keyword(keyword):
                _get_logger().info(f"쇼핑 성분 확장 키워드 감지: {keyword}")
                return expander.expand_ingredients(keyword, **kwargs)
        
        # 기존 로직 실행
        optimizer = ShoppingOptimizer()
        return optimizer.optimize(keyword, **kwargs)
        
    except Exception as e:
        _get_logger().error(f"쇼핑 최적화 오류: {e}")
        # 폴백 로직
        optimizer = ShoppingOptimizer()
        return optimizer.optimize(keyword, **kwargs)


# 2025-06-04 추가: 성분별 쇼핑 확장 클래스
class IngredientShoppingExpander:
    """
    성분별 쇼핑 확장 클래스
    naver_search_optimization.json의 ingredient_modules 설정을 활용
    """
    def __init__(self, optimization_config: Dict):
        # 설정이 문자열로 오는 경우 처리
        if isinstance(optimization_config, str):
            try:
                import json
                self.optimization_config = json.loads(optimization_config)
            except:
                self.logger.error("설정이 잘못된 문자열 형태입니다")
                self.optimization_config = {}
        else:
            self.optimization_config = optimization_config or {}
            
        self.ingredient_modules = self.optimization_config.get("ingredient_modules", {})
        self.logger = _get_logger()
        
        # 성분별 확장 가능 키워드 동적 로드 (하드코딩 제거)
        self.expandable_keywords = self._load_expandable_keywords_from_config()
    
    def _load_expandable_keywords_from_config(self) -> Dict[str, str]:
        """설정 파일에서 확장 가능 키워드 동적 로드 (Trend API와 동일한 로직)
        
        Returns:
            Dict[str, str]: 키워드 → 모듈명 매핑
        """
        try:
            expandable_keywords = {}
            modules = self.ingredient_modules.get("modules", {})
            
            for module_name, module_info in modules.items():
                search_types = module_info.get("search_types", [])
                for search_type in search_types:
                    # 성분 관련 키워드 매핑 (Trend API와 동일)
                    if "성분" in search_type:
                        expandable_keywords[search_type] = module_name
                        self.logger.debug(f"쇼핑 확장 키워드 등록: {search_type} → {module_name}")
            
            self.logger.info(f"쇼핑 설정에서 {len(expandable_keywords)}개 확장 키워드 로드 완료")
            return expandable_keywords
            
        except Exception as e:
            self.logger.warning(f"쇼핑 설정 로드 실패, 기본값 사용: {e}")
            # 실패 시 기본값 반환
            return {
                "화장품성분": "cosmetics",
                "건강기능식품성분": "health_supplements", 
                "건강식품성분": "herbs_foods"
            }
    
    def is_expandable_keyword(self, keyword: str) -> bool:
        """키워드가 성분별 확장 가능한지 확인 - 설정 파일 기반 동적 인식 (트렌드 API와 동일)
        
        Args:
            keyword: 검색 키워드
            
        Returns:
            bool: 확장 가능 여부
        """
        if not self.ingredient_modules.get("enabled", False):
            return False
        
        try:
            # 설정 파일에서 모든 search_types 확인 (트렌드 API와 동일)
            modules = self.ingredient_modules.get("modules", {})
            for module_name, module_info in modules.items():
                search_types = module_info.get("search_types", [])
                
                # 1순위: 정확 매칭
                if keyword in search_types:
                    self.logger.info(f"쇼핑 성분 키워드 정확 매칭: '{keyword}' → {module_name}")
                    return True
                
                # 2순위: 부분 매칭 (구매대행 키워드 지원)
                for search_type in search_types:
                    if "구매대행" in keyword and any(word in keyword for word in search_type.split()):
                        self.logger.info(f"쇼핑 성분 키워드 부분 매칭: '{keyword}' → '{search_type}' → {module_name}")
                        return True
                    
                    # 성분 키워드 부분 매칭
                    if "성분" in keyword and any(word in keyword for word in search_type.split()):
                        self.logger.info(f"쇼핑 성분 키워드 성분 매칭: '{keyword}' → '{search_type}' → {module_name}")
                        return True
            
            # 3순위: 레거시 확장 키워드 (기존 하드코딩 지원)
            legacy_expandable = {
                "화장품성분": "cosmetics",
                "건강기능식품성분": "health_supplements", 
                "건강식품성분": "herbs_foods"
            }
            
            if keyword in legacy_expandable:
                self.logger.info(f"쇼핑 성분 키워드 레거시 매칭: '{keyword}'")
                return True
            
            return False
            
        except Exception as e:
            self.logger.warning(f"쇼핑 성분 키워드 인식 실패, 레거시 방식 사용: {e}")
            # 폴백: 기존 하드코딩 방식
            return keyword in ["화장품성분", "건강기능식품성분", "건강식품성분"]
    
    def _is_purchase_proxy_ingredient_keyword(self, keyword: str) -> bool:
        """구매대행 관련 성분 키워드인지 확인 (Trend API와 동일)
        
        Args:
            keyword: 검색 키워드
            
        Returns:
            bool: 구매대행 성분 키워드 여부
        """
        # 구매대행 키워드이면서 화장품/건강기능식품 포함
        if "구매대행" in keyword or "역구매대행" in keyword:
            if "화장품" in keyword:
                return True
            elif "건강기능식품" in keyword:
                return True
                
        return False
    
    def _find_matching_module(self, keyword: str) -> Optional[str]:
        """키워드에 매칭되는 성분 모듈 찾기 - 설정 파일 기반 동적 매칭 (트렌드 API와 동일)
        
        Args:
            keyword: 검색 키워드
            
        Returns:
            Optional[str]: 매칭된 모듈명
        """
        try:
            # 설정 파일에서 모든 search_types 확인
            modules = self.ingredient_modules.get("modules", {})
            for module_name, module_info in modules.items():
                search_types = module_info.get("search_types", [])
                
                # 1순위: 정확 매칭
                if keyword in search_types:
                    self.logger.debug(f"쇼핑 모듈 정확 매칭: '{keyword}' → {module_name}")
                    return module_name
                
                # 2순위: 부분 매칭
                for search_type in search_types:
                    # 구매대행 키워드 매칭
                    if "구매대행" in keyword:
                        if "화장품" in keyword and "화장품" in search_type:
                            self.logger.debug(f"쇼핑 모듈 구매대행 매칭: '{keyword}' → '{search_type}' → {module_name}")
                            return module_name
                        elif "건강기능식품" in keyword and "건강기능식품" in search_type:
                            self.logger.debug(f"쇼핑 모듈 구매대행 매칭: '{keyword}' → '{search_type}' → {module_name}")
                            return module_name
                    
                    # 성분 키워드 매칭
                    if "성분" in keyword and any(word in keyword for word in search_type.split()):
                        self.logger.debug(f"쇼핑 모듈 성분 매칭: '{keyword}' → '{search_type}' → {module_name}")
                        return module_name
            
            # 3순위: 레거시 매칭
            legacy_mapping = {
                "화장품성분": "cosmetics",
                "건강기능식품성분": "health_supplements", 
                "건강식품성분": "herbs_foods"
            }
            
            if keyword in legacy_mapping:
                return legacy_mapping[keyword]
            
            # 4순위: 구매대행 키워드 분석 (레거시)
            if "구매대행" in keyword or "역구매대행" in keyword:
                if "화장품" in keyword:
                    return "cosmetics"
                elif "건강기능식품" in keyword:
                    return "health_supplements"
            
            return None
            
        except Exception as e:
            self.logger.warning(f"쇼핑 모듈 매칭 실패, 레거시 방식 사용: {e}")
            # 폴백: 기존 하드코딩 방식
            if keyword in self.expandable_keywords:
                return self.expandable_keywords[keyword]
            return None
    
    def expand_ingredients(self, keyword: str, **kwargs) -> Dict[str, Any]:
        """성분별 확장 실행 - 쇼핑 전용
        
        Args:
            keyword: 확장할 키워드
            **kwargs: 추가 파라미터
            
        Returns:
            Dict: 확장된 쇼핑 파라미터
        """
        try:
            module_info = self._find_module_for_keyword(keyword)
            ingredient_data = self._load_ingredient_data(module_info["file"])
            keyword_groups = self._create_keyword_groups(ingredient_data, keyword)
            return self._build_shopping_params(keyword_groups, **kwargs)
        except Exception as e:
            self.logger.error(f"쇼핑 성분 확장 실패: {e}")
            return self._get_fallback_params(keyword, **kwargs)
    
    def _find_module_for_keyword(self, keyword: str) -> Dict:
        """키워드에 해당하는 모듈 정보 찾기"""
        module_name = self.expandable_keywords.get(keyword)
        if not module_name:
            raise ValueError(f"지원하지 않는 키워드: {keyword}")
        
        modules = self.ingredient_modules.get("modules", {})
        if module_name not in modules:
            raise ValueError(f"모듈을 찾을 수 없음: {module_name}")
        
        return modules[module_name]
    
    def _load_ingredient_data(self, file_name: str) -> List[str]:
        """성분 데이터 파일 로딩"""
        import json
        import os
        
        file_path = os.path.join("D:", os.sep, "구매대행분석", "config", "paths", "ingredients", file_name)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 모든 카테고리의 성분 수집
            ingredients = []
            for key, value in data.items():
                if isinstance(value, list) and key not in ['version', 'last_updated', 'description']:
                    for item in value:
                        if isinstance(item, dict) and 'name' in item:
                            ingredients.append(item['name'])
            
            # 쇼핑용 38개 그룹을 위해 190개 성분 사용 (38그룹 × 5개씩)
            target_ingredients_count = 38 * 5  # 190개
            return ingredients[:target_ingredients_count]
        except Exception as e:
            self.logger.error(f"성분 데이터 로드 실패: {e}")
            return []
    
    def _create_keyword_groups(self, ingredients: List[str], original_keyword: str) -> List[Dict]:
        """성분별 키워드 그룹 생성 - 38개 그룹 표준화"""
        keyword_groups = []
        
        # 성분별 그룹 생성 (5개씩 묶어서 38개 그룹 목표)
        group_size = 5
        for i in range(0, len(ingredients), group_size):
            group_ingredients = ingredients[i:i + group_size]
            group_name = f"{original_keyword}_그룹{i//group_size + 1}"
            
            keyword_groups.append({
                "keywords": group_ingredients,
                "group_name": group_name
            })
        
        self.logger.info(f"쇼핑 키워드 그룹 생성 완료: {len(keyword_groups)}개 그룹, 총 {len(ingredients)}개 성분")
        return keyword_groups
    
    def _build_shopping_params(self, keyword_groups: List[Dict], **kwargs) -> Dict[str, Any]:
        """쇼핑 파라미터 구성 (표준화된 메타데이터 포함)"""
        # 📊 표준화된 메타데이터 구조 (Trend API와 동일)
        params = {
            "expansion_type": "ingredient",  # 표준화: ingredient_based → ingredient
            "expansion_success": True,
            "keyword_groups": keyword_groups,  # 표준화: keywordGroups → keyword_groups
            "group_count": len(keyword_groups),  # 추가: 그룹 수 정보
            "expansion_info": {  # 추가: 다른 API들과 동일한 구조
                "type": "ingredient",
                "original_keyword": kwargs.get('original_keyword', '화장품성분'),
                "expanded_count": sum(len(group.get('keywords', [])) for group in keyword_groups),
                "group_count": len(keyword_groups),
                "expansion_method": "config.paths.ingredient_loader"
            },
            "display": kwargs.get('display', 10),
            "start": kwargs.get('start', 1),
            "sort": kwargs.get('sort', 'sim')
        }
        
        return params
    
    def _get_fallback_params(self, keyword: str, **kwargs) -> Dict[str, Any]:
        """폴백 파라미터 생성 (확장 실패 시) - 표준화된 구조"""
        return {
            "keyword_groups": [{"keywords": [keyword], "group_name": "기본 그룹"}],  # 표준화
            "expansion_type": "fallback",  # 표준화: none → fallback
            "expansion_success": False,
            "group_count": 1,  # 추가
            "expansion_info": {  # 추가
                "type": "fallback",
                "original_keyword": keyword,
                "expanded_count": 1,
                "group_count": 1,
                "error": "성분 확장 실패"
            },
            "display": kwargs.get('display', 10),
            "start": kwargs.get('start', 1),
            "sort": kwargs.get('sort', 'sim')
        }
