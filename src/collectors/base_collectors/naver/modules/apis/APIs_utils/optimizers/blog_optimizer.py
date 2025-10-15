"""
블로그 API 최적화 모듈

이 모듈은 네이버 블로그 API 요청을 최적화하기 위한 유틸리티를 제공합니다.
주요 기능:
- 키워드 기반 최적화
- 검색 품질 향상을 위한 파라미터 조정
"""

from typing import Dict, Any, List, Optional
from utils.common.logging_utils import get_logger

from ..config_loader import load_config

# 성분 확장 모듈 임포트
try:
    from config.paths.ingredient_loader import get_ingredient_loader
except ImportError:
    logger.warning("성분 확장 모듈 임포트 실패 - 일반 키워드 처리만 지원")
    get_ingredient_loader = None

# 로거 설정
logger = get_logger("apis_utils.optimizers.blog")


class IngredientBlogExpander:
    """블로그 API용 성분 확장 클래스"""
    
    def __init__(self, optimization_config: Dict = None):
        """블로그 성분 확장기 초기화
        
        Args:
            optimization_config: naver_search_optimization.json 설정 (선택사항)
        """
        self.logger = get_logger("ingredient_blog_expander")
        self.optimization_config = optimization_config or {}
        
        # ingredient_loader 의존성 제거 - 직접 파일 로드 방식으로 변경
        self.logger.info("블로그 성분 확장 시스템 초기화 완료 (직접 로드 방식)")
    
    def is_ingredient_keyword(self, keyword: str) -> bool:
        """성분 키워드인지 확인 - 설정 파일 기반 동적 인식 (트렌드 API와 동일)"""
        if not keyword:
            return False
        
        try:
            # 설정 파일에서 ingredient_modules의 search_types 로드
            import json
            import os
            config_path = os.path.join("D:", os.sep, "구매대행분석", "config", "mapping", "naver", "naver_search_optimization.json")
            
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            ingredient_modules = config.get("ingredient_modules", {})
            if not ingredient_modules.get("enabled", False):
                return False
            
            # 모든 search_types에서 키워드 확인 (트렌드 API와 동일)
            modules = ingredient_modules.get("modules", {})
            for module_name, module_info in modules.items():
                search_types = module_info.get("search_types", [])
                
                # 1순위: 정확 매칭
                if keyword in search_types:
                    self.logger.info(f"블로그 성분 키워드 정확 매칭: '{keyword}' → {module_name}")
                    return True
                
                # 2순위: 부분 매칭 (구매대행 키워드 지원)
                for search_type in search_types:
                    if "구매대행" in keyword and any(word in keyword for word in search_type.split()):
                        self.logger.info(f"블로그 성분 키워드 부분 매칭: '{keyword}' → '{search_type}' → {module_name}")
                        return True
            
            # 3순위: 레거시 키워드 (기존 하드코딩 키워드도 지원)
            legacy_keywords = [
                "성분", "ingredient", "화장품성분", "건강기능식품성분", "건강식품",
                "화장품재료", "건강식품재료", "영양성분", "기능성분"
            ]
            
            keyword_lower = keyword.lower()
            if any(ing_kw in keyword_lower for ing_kw in legacy_keywords):
                self.logger.info(f"블로그 성분 키워드 레거시 매칭: '{keyword}'")
                return True
            
            return False
            
        except Exception as e:
            self.logger.warning(f"블로그 성분 키워드 인식 실패, 레거시 방식 사용: {e}")
            # 폴백: 기존 하드코딩 방식
            legacy_keywords = [
                "성분", "ingredient", "화장품성분", "건강기능식품성분", "건강식품",
                "화장품재료", "건강식품재료", "영양성분", "기능성분"
            ]
            keyword_lower = keyword.lower()
            return any(ing_kw in keyword_lower for ing_kw in legacy_keywords)
    
    def expand_keywords_for_blog(self, keywords):
        """블로그 검색용 키워드 확장 - 직접 파일 로드 방식"""
        try:
            # 문자열을 리스트로 변환
            if isinstance(keywords, str):
                keyword_list = [keywords]
            else:
                keyword_list = keywords
            
            expanded_groups = []
            
            for keyword in keyword_list:
                if self.is_ingredient_keyword(keyword):
                    # 성분 확장 처리 (직접 파일 로드)
                    expanded = self._expand_single_ingredient_keyword_direct(keyword)
                    expanded_groups.extend(expanded)
                else:
                    # 일반 키워드는 그대로 유지
                    expanded_groups.append([keyword])
            
            self.logger.info(f"블로그 키워드 확장 완료: {len(keyword_list)} -> {len(expanded_groups)} 그룹")
            return expanded_groups
            
        except Exception as e:
            self.logger.error(f"블로그 키워드 확장 실패: {e}")
            return [keywords] if isinstance(keywords, str) else keywords
    
    def _expand_single_ingredient_keyword_direct(self, keyword: str):
        """단일 성분 키워드 확장 - 직접 파일 로드 방식"""
        try:
            # 직접 cosmetics.json 파일 로드
            import json
            import os
            
            # 키워드 타입에 따른 파일 결정
            if "화장품" in keyword:
                file_name = "cosmetics.json"
            elif "건강기능식품" in keyword or "건강식품" in keyword:
                file_name = "health_supplements.json"
            elif keyword == "건강식품":
                file_name = "herbs_foods.json"
            else:
                file_name = "cosmetics.json"  # 기본값
            
            # 파일 경로 구성
            file_path = os.path.join("D:", os.sep, "구매대행분석", "config", "paths", "ingredients", file_name)
            
            if not os.path.exists(file_path):
                self.logger.warning(f"성분 파일 없음: {file_path}")
                return [[keyword]]
            
            # JSON 파일 직접 로드
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 성분 리스트 수집
            all_ingredients = []
            for category, items in data.items():
                if isinstance(items, list) and category not in ['version', 'last_updated', 'description']:
                    for item in items:
                        if isinstance(item, dict) and 'name' in item:
                            all_ingredients.append(item['name'])
            
            if not all_ingredients:
                self.logger.warning("확장 가능한 성분이 없음")
                return [[keyword]]
            
            # 38개 그룹을 위한 190개 성분 사용 (Trend/Shopping API와 동일)
            target_ingredients_count = 38 * 5  # 190개
            top_ingredients = all_ingredients[:target_ingredients_count]
            
            # 블로그용 그룹 생성 (그룹당 5개씩, 38개 그룹)
            group_size = 5
            groups = []
            
            for i in range(0, len(top_ingredients), group_size):
                group_ingredients = top_ingredients[i:i+group_size]
                groups.append(group_ingredients)  # 성분만 사용
            
            self.logger.info(f"'{keyword}' 블로그 직접 확장 완료: {len(top_ingredients)}개 성분 -> {len(groups)}개 그룹 (38개 그룹 표준화)")
            return groups
            
        except Exception as e:
            self.logger.error(f"성분 키워드 '{keyword}' 직접 확장 실패: {e}")
            return [[keyword]]
    
    def _expand_single_ingredient_keyword(self, keyword: str):
        """단일 성분 키워드 확장 - 38개 그룹 표준화 (직접 파일 로드 방식)"""
        try:
            # 직접 cosmetics.json 파일 로드 (ingredient_loader 의존성 제거)
            import json
            import os
            
            # 키워드 타입에 따른 파일 결정
            if "화장품" in keyword:
                file_name = "cosmetics.json"
            elif "건강기능식품" in keyword or "건강식품" in keyword:
                file_name = "health_supplements.json"
            elif keyword == "건강식품":
                file_name = "herbs_foods.json"
            else:
                file_name = "cosmetics.json"  # 기본값
            
            # 파일 경로 구성
            file_path = os.path.join("D:", os.sep, "구매대행분석", "config", "paths", "ingredients", file_name)
            
            if not os.path.exists(file_path):
                self.logger.warning(f"성분 파일 없음: {file_path}")
                return [[keyword]]
            
            # JSON 파일 직접 로드
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 성분 리스트 수집
            all_ingredients = []
            for category, items in data.items():
                if isinstance(items, list) and category not in ['version', 'last_updated', 'description']:
                    for item in items:
                        if isinstance(item, dict) and 'name' in item:
                            all_ingredients.append(item['name'])
            
            if not all_ingredients:
                self.logger.warning("확장 가능한 성분이 없음")
                return [[keyword]]
            
            # 38개 그룹을 위한 190개 성분 사용 (Trend/Shopping API와 동일)
            target_ingredients_count = 38 * 5  # 190개
            top_ingredients = all_ingredients[:target_ingredients_count]
            
            # 블로그용 그룹 생성 (그룹당 5개씩, 38개 그룹)
            group_size = 5
            groups = []
            
            for i in range(0, len(top_ingredients), group_size):
                group_ingredients = top_ingredients[i:i+group_size]
                groups.append(group_ingredients)  # 원본 키워드 제거하고 성분만 사용
            
            self.logger.info(f"'{keyword}' 블로그 확장 완료: {len(top_ingredients)}개 성분 -> {len(groups)}개 그룹 (38개 그룹 표준화)")
            return groups
            
        except Exception as e:
            self.logger.error(f"성분 키워드 '{keyword}' 확장 실패: {e}")
            return [[keyword]]


# 로거 설정
logger = get_logger("apis_utils.optimizers.blog")

# @performance_log()
# @log_errors()
def optimize_blog_params(keyword: str, **kwargs) -> Dict[str, Any]:
    """
    블로그 API 파라미터 최적화 (성분 확장 지원)
    
    Args:
        keyword: 검색 키워드
        **kwargs: 추가 파라미터
            - display: 표시 개수
            - start: 시작 위치
            - sort: 정렬 방식 (sim: 정확도순, date: 최신순)
            - enable_ingredient_expansion: 성분 확장 활성화 (기본값: True)
            
    Returns:
        Dict: 최적화된 파라미터 (성분 확장 정보 포함)
    """
    # 성분 확장 처리
    enable_expansion = kwargs.get('enable_ingredient_expansion', True)
    
    if enable_expansion:
        try:
            expander = IngredientBlogExpander()
            if expander.is_ingredient_keyword(keyword):
                # 성분 키워드인 경우 확장 처리
                expanded_groups = expander.expand_keywords_for_blog(keyword)
                
                # 확장된 키워드 그룹을 반환 (기존 파라미터 최적화 + 확장 정보)
                result = {
                    "expanded_keywords": expanded_groups,
                    "original_keyword": keyword,
                    "expansion_type": "ingredient",
                    "is_expanded": True,
                    "group_count": len(expanded_groups)
                }
                
                # 각 그룹에 대한 기본 최적화 파라미터도 포함
                optimization_config = load_config("mapping", "naver", "search_optimization")
                blog_settings = optimization_config.get("api_settings", {}).get("blog", {})
                
                result["base_params"] = {
                    "display": kwargs.get("display", blog_settings.get("default_display", 10)),
                    "start": kwargs.get("start", 1),
                    "sort": kwargs.get("sort", blog_settings.get("default_sort", "sim"))
                }
                
                logger.info(f"블로그 성분 확장 완료: '{keyword}' -> {len(expanded_groups)}개 그룹")
                return result
                
        except Exception as e:
            logger.warning(f"블로그 성분 확장 실패, 일반 최적화로 폴백: {e}")
    
    # 일반 키워드 또는 성분 확장 실패 시 기존 최적화 로직
    optimization_config = load_config("mapping", "naver", "search_optimization")
    blog_settings = optimization_config.get("api_settings", {}).get("blog", {})
    
    # 기본 파라미터 설정
    base_params = {
        "query": keyword,
        "display": kwargs.get("display", blog_settings.get("default_display", 10)),
        "start": kwargs.get("start", 1),
        "sort": kwargs.get("sort", blog_settings.get("default_sort", "sim"))
    }
    
    # 키워드 특성에 따른 최적화
    keyword_lower = keyword.lower()
    
    # 1. 최신성 관련 키워드 처리
    if any(kw in keyword_lower for kw in ["최근", "새로운", "신규", "최신", "요즘", "2025", "올해"]):
        base_params["sort"] = "date"  # 최신순
    
    # 2. 상세 리뷰 관련 키워드 처리
    if any(kw in keyword_lower for kw in ["리뷰", "후기", "사용기", "체험", "솔직", "상세"]):
        # 더 많은 결과와 심층 컨텐츠 필요
        base_params["display"] = min(kwargs.get("display", 10), 20)
        
    # 3. 검색어 정확도 향상을 위한 처리
    if len(keyword.split()) > 3:
        # 복잡한 검색어의 경우 정확도 우선
        base_params["sort"] = "sim"
    
    # 4. 홍보성 컨텐츠 필터링 (네이버 API 지원 시)
    if blog_settings.get("support_filter", False):
        # 특정 키워드에 맞는 필터 적용
        if any(kw in keyword_lower for kw in ["정보", "방법", "팁", "노하우", "교육"]):
            base_params["filter"] = "educational"  # 교육적 컨텐츠 필터
    
    # 5. 추가 파라미터 병합
    for key, value in kwargs.items():
        if key not in base_params and not key.startswith("_"):
            base_params[key] = value
    
    # 일반 키워드 결과 반환
    result = {
        "query": keyword,
        "is_expanded": False,
        "expansion_type": "none",
        **base_params
    }
    
    logger.debug(f"블로그 검색 최적화 파라미터: {result}")
    return result