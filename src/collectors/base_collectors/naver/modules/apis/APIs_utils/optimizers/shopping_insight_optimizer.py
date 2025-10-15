"""
Shopping Insight API 최적화 모듈

이 모듈은 네이버 Shopping Insight API 요청을 최적화하기 위한 유틸리티를 제공합니다.
주요 기능:
- 선택적 성분 확장 (성분 키워드인 경우에만)
- 카테고리별 최적화
- 기본 파라미터 설정
"""

from typing import Dict, Any, List, Optional, Union
from utils.common.logging_utils import get_logger

from ..config_loader import load_config

# 로거 설정
logger = get_logger("apis_utils.optimizers.shopping_insight")

class IngredientShoppingInsightExpander:
    """
    Shopping Insight API용 성분 확장 클래스 (선택적 확장)
    성분 키워드인 경우에만 확장, 일반 키워드는 기존 카테고리 방식 유지
    """
    
    def __init__(self, optimization_config: Dict = None):
        """Shopping Insight 성분 확장기 초기화
        
        Args:
            optimization_config: naver_search_optimization.json 설정 (선택사항)
        """
        self.logger = get_logger("ingredient_shopping_insight_expander")
        self.optimization_config = optimization_config or {}
        self.ingredient_loader = None
        
        # 성분 확장 기능 초기화
        try:
            from config.paths.ingredient_loader import get_ingredient_loader
            self.ingredient_loader = get_ingredient_loader()
            self.logger.info("Shopping Insight 성분 확장 시스템 초기화 완료")
        except ImportError:
            self.logger.warning("성분 확장 모듈 임포트 실패 - 일반 키워드 처리만 지원")
        except Exception as e:
            self.logger.warning(f"성분 확장 초기화 실패: {e}")
        
        # 성분별 확장 가능 키워드 정의 (선택적 확장용)
        self.expandable_keywords = {
            "화장품성분": "cosmetics",
            "건강기능식품성분": "health_supplements", 
            "건강식품": "herbs_foods"
        }
    
    def is_ingredient_keyword(self, keyword: str) -> bool:
        """성분 키워드인지 확인 - 설정 파일 기반 동적 인식 (트렌드 API와 동일)"""
        if not keyword:
            return False
        
        try:
            # 설정 파일에서 ingredient_modules의 search_types 로드
            modules = self.optimization_config.get("ingredient_modules", {}).get("modules", {})
            
            for module_name, module_info in modules.items():
                search_types = module_info.get("search_types", [])
                
                # 1순위: 정확 매칭
                if keyword in search_types:
                    self.logger.info(f"쇼핑인사이트 성분 키워드 정확 매칭: '{keyword}' → {module_name}")
                    return True
                
                # 2순위: 부분 매칭 (구매대행 키워드 지원)
                for search_type in search_types:
                    if "구매대행" in keyword and any(word in keyword for word in search_type.split()):
                        self.logger.info(f"쇼핑인사이트 성분 키워드 부분 매칭: '{keyword}' → '{search_type}' → {module_name}")
                        return True
                    
                    # 성분 키워드 부분 매칭
                    if "성분" in keyword and any(word in keyword for word in search_type.split()):
                        self.logger.info(f"쇼핑인사이트 성분 키워드 성분 매칭: '{keyword}' → '{search_type}' → {module_name}")
                        return True
            
            # 3순위: 레거시 확장 키워드 (기존 하드코딩 지원)
            legacy_expandable = {
                "화장품성분": "cosmetics",
                "건강기능식품성분": "health_supplements", 
                "건강식품": "herbs_foods"
            }
            
            if keyword.strip() in legacy_expandable:
                self.logger.info(f"쇼핑인사이트 성분 키워드 레거시 매칭: '{keyword}'")
                return True
            
            return False
            
        except Exception as e:
            self.logger.warning(f"쇼핑인사이트 성분 키워드 인식 실패, 레거시 방식 사용: {e}")
            # 폴백: 기존 하드코딩 방식
            return keyword.strip() in ["화장품성분", "건강기능식품성분", "건강식품"]
    
    def should_expand_ingredients(self, keyword: str) -> bool:
        """성분 확장 여부 결정 (Shopping Insight 특화 로직)
        
        Shopping Insight의 경우:
        - "화장품성분", "건강기능식품성분", "건강식품" → 성분별 확장
        - "화장품", "건강기능식품" → 카테고리 통계 (기존 방식)
        
        Args:
            keyword: 검색 키워드
            
        Returns:
            bool: 성분 확장 여부
        """
        if not self.ingredient_loader:
            return False
            
        return self.is_ingredient_keyword(keyword)
    
    def expand_for_shopping_insight(self, keyword: str, **kwargs) -> Dict[str, Any]:
        """Shopping Insight용 성분 확장 (표준화된 메타데이터)
        
        Args:
            keyword: 확장할 키워드
            **kwargs: 추가 파라미터
            
        Returns:
            Dict: 확장된 Shopping Insight 파라미터
        """
        try:
            if not self.should_expand_ingredients(keyword):
                # 성분 키워드가 아닌 경우 일반 처리
                return self._get_standard_params(keyword, **kwargs)
            
            # 성분 확장 처리
            module_info = self._find_module_for_keyword(keyword)
            ingredient_data = self._load_ingredient_data(module_info["file"])
            
            if not ingredient_data:
                self.logger.warning(f"성분 데이터 로드 실패: {keyword}")
                return self._get_standard_params(keyword, **kwargs)
            
            # 성분별 그룹 생성 (Shopping Insight는 통계 분석용이므로 5-10개 그룹)
            ingredient_groups = self._create_ingredient_groups(ingredient_data, keyword)
            
            # Shopping Insight 전용 파라미터 구성
            return self._build_shopping_insight_params(ingredient_groups, keyword, **kwargs)
            
        except Exception as e:
            self.logger.error(f"Shopping Insight 성분 확장 실패: {e}")
            return self._get_standard_params(keyword, **kwargs)
    
    def _find_module_for_keyword(self, keyword: str) -> Dict:
        """키워드에 해당하는 모듈 정보 찾기 - 설정 파일 기반 동적 매칭"""
        try:
            # 설정 파일에서 모든 search_types 확인
            ingredient_modules = self.optimization_config.get("ingredient_modules", {})
            modules = ingredient_modules.get("modules", {})
            
            for module_name, module_info in modules.items():
                search_types = module_info.get("search_types", [])
                
                # 1순위: 정확 매칭
                if keyword in search_types:
                    self.logger.debug(f"쇼핑인사이트 모듈 정확 매칭: '{keyword}' → {module_name}")
                    return module_info
                
                # 2순위: 부분 매칭
                for search_type in search_types:
                    # 구매대행 키워드 매칭
                    if "구매대행" in keyword:
                        if "화장품" in keyword and "화장품" in search_type:
                            self.logger.debug(f"쇼핑인사이트 모듈 구매대행 매칭: '{keyword}' → '{search_type}' → {module_name}")
                            return module_info
                        elif "건강기능식품" in keyword and "건강기능식품" in search_type:
                            self.logger.debug(f"쇼핑인사이트 모듈 구매대행 매칭: '{keyword}' → '{search_type}' → {module_name}")
                            return module_info
                    
                    # 성분 키워드 매칭
                    if "성분" in keyword and any(word in keyword for word in search_type.split()):
                        self.logger.debug(f"쇼핑인사이트 모듈 성분 매칭: '{keyword}' → '{search_type}' → {module_name}")
                        return module_info
            
            # 3순위: 레거시 매칭
            legacy_mapping = {
                "화장품성분": "cosmetics",
                "건강기능식품성분": "health_supplements", 
                "건강식품": "herbs_foods"
            }
            
            if keyword in legacy_mapping:
                module_name = legacy_mapping[keyword]
                if module_name in modules:
                    return modules[module_name]
            
            raise ValueError(f"지원하지 않는 키워드: {keyword}")
            
        except Exception as e:
            self.logger.warning(f"쇼핑인사이트 모듈 매칭 실패: {e}")
            # 폴백: 레거시 방식
            legacy_mapping = {
                "화장품성분": "cosmetics",
                "건강기능식품성분": "health_supplements", 
                "건강식품": "herbs_foods"
            }
            
            module_name = legacy_mapping.get(keyword)
            if not module_name:
                raise ValueError(f"지원하지 않는 키워드: {keyword}")
            
            ingredient_modules = self.optimization_config.get("ingredient_modules", {})
            modules = ingredient_modules.get("modules", {})
            
            if module_name not in modules:
                raise ValueError(f"모듈을 찾을 수 없음: {module_name}")
            
            return modules[module_name]
    
    def _load_ingredient_data(self, file_name: str) -> List[str]:
        """성분 데이터 파일 로딩 (Shopping Insight 최적화)"""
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
            
            # Shopping Insight는 통계 분석용이므로 상위 30개만 사용 (적절한 분석 단위)
            return ingredients[:30]
            
        except Exception as e:
            self.logger.error(f"성분 데이터 로드 실패: {e}")
            return []
    
    def _create_ingredient_groups(self, ingredients: List[str], original_keyword: str) -> List[Dict]:
        """Shopping Insight용 성분 그룹 생성 (통계 분석 최적화)"""
        groups = []
        
        # Shopping Insight는 카테고리 기반 통계이므로 6개 그룹으로 제한 (분석 가능한 범위)
        group_size = 5  # 그룹당 5개 성분
        max_groups = 6  # 최대 6개 그룹
        
        for i in range(0, min(len(ingredients), max_groups * group_size), group_size):
            group_ingredients = ingredients[i:i + group_size]
            group_name = f"{original_keyword}_그룹{i//group_size + 1}"
            
            groups.append({
                "keywords": group_ingredients,
                "group_name": group_name,
                "description": f"{original_keyword} 성분 그룹 {i//group_size + 1}"
            })
        
        self.logger.info(f"Shopping Insight 성분 그룹 생성: {len(ingredients)}개 성분 -> {len(groups)}개 그룹")
        return groups
    
    def _build_shopping_insight_params(self, ingredient_groups: List[Dict], original_keyword: str, **kwargs) -> Dict[str, Any]:
        """Shopping Insight 파라미터 구성 (표준화된 메타데이터)"""
        
        # 📊 표준화된 메타데이터 구조 (다른 API들과 동일)
        params = {
            "expansion_type": "ingredient",
            "expansion_success": True,
            "keywordGroups": ingredient_groups,  # 표준화된 이름
            "group_count": len(ingredient_groups),
            "expansion_info": {
                "type": "ingredient",
                "original_keyword": original_keyword,
                "expanded_count": sum(len(group.get('keywords', [])) for group in ingredient_groups),
                "group_count": len(ingredient_groups),
                "expansion_method": "shopping_insight_selective_expansion",
                "note": "Shopping Insight 선택적 성분 확장 - 통계 분석 최적화"
            },
            
            # Shopping Insight 전용 파라미터
            "start_date": kwargs.get('start_date'),
            "end_date": kwargs.get('end_date'),
            "gender": kwargs.get('gender', ''),
            "ages": kwargs.get('ages', ["10", "20", "30", "40", "50", "60"]),
            "device": kwargs.get('device', ''),
            
            # 원본 키워드 정보 유지
            "original_keyword": original_keyword
        }
        
        return params
    
    def _get_standard_params(self, keyword: str, **kwargs) -> Dict[str, Any]:
        """일반 키워드용 표준 파라미터 (카테고리 통계 분석)"""
        return {
            "expansion_type": "none",
            "expansion_success": False,
            "keywordGroups": [{"keywords": [keyword], "group_name": f"{keyword}_카테고리통계"}],
            "group_count": 1,
            "expansion_info": {
                "type": "category_statistics",
                "original_keyword": keyword,
                "expanded_count": 0,
                "group_count": 1,
                "expansion_method": "category_based_statistics",
                "note": "일반 키워드 - 카테고리 통계 분석"
            },
            
            # Shopping Insight 기본 파라미터
            "start_date": kwargs.get('start_date'),
            "end_date": kwargs.get('end_date'),
            "gender": kwargs.get('gender', ''),
            "ages": kwargs.get('ages', ["10", "20", "30", "40", "50", "60"]),
            "device": kwargs.get('device', ''),
            
            "original_keyword": keyword
        }


# 간편 함수 인터페이스
def optimize_shopping_insight_params(keyword: str, **kwargs) -> Dict[str, Any]:
    """
    Shopping Insight API 파라미터 최적화 (선택적 성분 확장 지원)
    
    Args:
        keyword: 검색 키워드
        **kwargs: 추가 파라미터
            - start_date: 시작 날짜
            - end_date: 종료 날짜
            - gender: 성별 필터
            - ages: 연령대 필터
            - device: 기기 필터
            - enable_ingredient_expansion: 성분 확장 활성화 (기본값: True)
            
    Returns:
        Dict: 최적화된 파라미터 (성분 확장 정보 포함)
    """
    try:
        # 성분 확장 활성화 여부 확인
        enable_expansion = kwargs.get('enable_ingredient_expansion', True)
        
        if enable_expansion:
            # 설정 로드
            optimization_config = load_config("mapping", "naver", "naver_search_optimization")
            
            if isinstance(optimization_config, dict):
                # 성분 확장기 초기화
                expander = IngredientShoppingInsightExpander(optimization_config)
                
                # 선택적 성분 확장 실행
                result = expander.expand_for_shopping_insight(keyword, **kwargs)
                
                logger.info(f"Shopping Insight 최적화 완료: {keyword} -> {result.get('expansion_type', 'none')}")
                return result
            else:
                logger.warning("설정 로드 실패 - 기본 처리로 폴백")
        
        # 성분 확장 비활성화 또는 실패 시 기본 처리
        return _get_basic_shopping_insight_params(keyword, **kwargs)
        
    except Exception as e:
        logger.error(f"Shopping Insight 최적화 오류: {e}")
        return _get_basic_shopping_insight_params(keyword, **kwargs)


def _get_basic_shopping_insight_params(keyword: str, **kwargs) -> Dict[str, Any]:
    """기본 Shopping Insight 파라미터 (폴백용)"""
    return {
        "expansion_type": "none",
        "expansion_success": False,
        "keywordGroups": [{"keywords": [keyword], "group_name": f"{keyword}_기본"}],
        "group_count": 1,
        "expansion_info": {
            "type": "basic",
            "original_keyword": keyword,
            "expanded_count": 0,
            "group_count": 1,
            "expansion_method": "basic_fallback"
        },
        
        # Shopping Insight 기본 파라미터
        "start_date": kwargs.get('start_date'),
        "end_date": kwargs.get('end_date'),
        "gender": kwargs.get('gender', ''),
        "ages": kwargs.get('ages', ["10", "20", "30", "40", "50", "60"]),
        "device": kwargs.get('device', ''),
        
        "original_keyword": keyword
    }


# 테스트 및 검증 함수
def test_shopping_insight_expansion():
    """Shopping Insight 성분 확장 테스트"""
    print("=== Shopping Insight 성분 확장 테스트 ===")
    
    test_keywords = [
        "화장품성분",      # 성분 확장 대상
        "건강식품",        # 성분 확장 대상
        "화장품",          # 일반 카테고리 (확장 안됨)
        "건강기능식품",    # 일반 카테고리 (확장 안됨)
    ]
    
    for keyword in test_keywords:
        print(f"\n--- {keyword} 테스트 ---")
        result = optimize_shopping_insight_params(keyword)
        
        print(f"expansion_type: {result.get('expansion_type')}")
        print(f"group_count: {result.get('group_count')}")
        print(f"expansion_success: {result.get('expansion_success')}")
        
        expansion_info = result.get('expansion_info', {})
        print(f"expansion_method: {expansion_info.get('expansion_method')}")
        print(f"note: {expansion_info.get('note', 'N/A')}")


if __name__ == "__main__":
    test_shopping_insight_expansion()
