"""
데이터랩 API 최적화 모듈

이 모듈은 네이버 데이터랩 API 요청을 최적화하기 위한 유틸리티를 제공합니다.
주요 기능:
- 키워드 그룹 최적화 (최대 5개 그룹)
- 날짜 범위 최적화 (최적 6주)
- 성분 확장 연동 (기존 시스템 활용)
- Enhanced 기능 제외 (순수 기본 최적화만)

설계 원칙:
- 트렌드 API 패턴 기반 (90% 재사용)
- Enhanced 폴백 로직 완전 제외
- 데이터랩 특화 (검색량 비교 목적)
"""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
import json
import os
from utils.common.logging_utils import get_logger

from ..config_loader import load_config

# 로거 설정 - 오버플로우 방지를 위해 CRITICAL 레벨 강제 설정
logger = get_logger("apis_utils.optimizers.datalab")
logger.setLevel(50)  # CRITICAL 레벨로 강제 설정


class IngredientDatalabExpander:
    """데이터랩 전용 성분 확장 클래스
    
    다른 API들과 동일한 패턴으로 구현:
    - cosmetics.json, health_supplements.json, herbs_foods.json 직접 로드
    - 38개 그룹 생성 (트렌드와 동일)
    - 데이터랩 다중 호출 전략 지원
    """
    
    def __init__(self, optimization_config: Dict = None):
        """IngredientDatalabExpander 초기화
        
        Args:
            optimization_config: naver_search_optimization.json 설정 (선택사항)
        """
        self.logger = get_logger("ingredient_datalab_expander")
        self.optimization_config = optimization_config or {}
        
        self.logger.info("데이터랩 성분 확장 시스템 초기화 완료")
    
    def is_ingredient_keyword(self, keyword: str) -> bool:
        """성분 키워드인지 확인 - 공백 처리 로직 포함 (Blog/Shopping API와 동일)"""
        if not keyword:
            return False
        
        try:
            # 설정 파일에서 ingredient_modules의 search_types 로드
            config_path = os.path.join("D:", os.sep, "구매대행분석", "config", "mapping", "naver", "naver_search_optimization.json")
            
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            ingredient_modules = config.get("ingredient_modules", {})
            if not ingredient_modules.get("enabled", False):
                return False
            
            # 🔧 핵심 개선: 공백 처리 로직 추가 (Blog/Shopping API와 동일)
            modules = ingredient_modules.get("modules", {})
            for module_name, module_info in modules.items():
                search_types = module_info.get("search_types", [])
                
                # 1순위: 정확 매칭
                if keyword in search_types:
                    self.logger.info(f"데이터랩 성분 키워드 정확 매칭: '{keyword}' → {module_name}")
                    return True
                
                # 🔧 2순위: 공백 제거 후 매칭 (핵심 개선사항)
                normalized_keyword = keyword.replace(" ", "")
                for search_type in search_types:
                    normalized_search_type = search_type.replace(" ", "")
                    if normalized_keyword == normalized_search_type:
                        self.logger.info(f"데이터랩 성분 키워드 공백제거 매칭: '{keyword}' → '{search_type}' → {module_name}")
                        return True
                
                # 3순위: 부분 매칭 (구매대행 키워드 지원)
                for search_type in search_types:
                    if "구매대행" in keyword and any(word in keyword for word in search_type.split()):
                        self.logger.info(f"데이터랩 성분 키워드 부분 매칭: '{keyword}' → '{search_type}' → {module_name}")
                        return True
                
                # 4순위: 성분 키워드 직접 매칭 (공백 처리 포함)
                if "성분" in keyword:
                    # 화장품 성분 특별 처리
                    if "화장품" in keyword and module_name == "cosmetics":
                        self.logger.info(f"데이터랩 화장품 성분 매칭: '{keyword}' → {module_name}")
                        return True
                    # 건강기능식품 성분 특별 처리  
                    if "건강기능식품" in keyword and module_name == "health_supplements":
                        self.logger.info(f"데이터랩 건강기능식품 성분 매칭: '{keyword}' → {module_name}")
                        return True
                    # 건강식품 성분 특별 처리
                    if "건강식품" in keyword and module_name == "herbs_foods":
                        self.logger.info(f"데이터랩 건강식품 성분 매칭: '{keyword}' → {module_name}")
                        return True
            
            # 5순위: 레거시 키워드 지원 (기존 하드코딩 지원)
            legacy_keywords = [
                "성분", "ingredient", "화장품성분", "건강기능식품성분", "건강식품성분",
                "화장품재료", "건강식품재료", "영양성분", "기능성분"
            ]
            
            keyword_lower = keyword.lower()
            if any(ing_kw in keyword_lower for ing_kw in legacy_keywords):
                self.logger.info(f"데이터랩 성분 키워드 레거시 매칭: '{keyword}'")
                return True
            
            self.logger.debug(f"데이터랩 성분 키워드 매칭 실패: '{keyword}'")
            return False
            
        except Exception as e:
            self.logger.error(f"데이터랩 성분 키워드 인식 중 오류: {e}")
            raise Exception(f"성분 키워드 인식 실패: {e}")
    
    def expand_keywords_for_datalab(self, keywords):
        """데이터랩용 키워드 확장 - 38개 그룹 생성"""
        try:
            # 문자열을 리스트로 변환
            if isinstance(keywords, str):
                keyword_list = [keywords]
            else:
                keyword_list = keywords
            
            expanded_groups = []
            
            for keyword in keyword_list:
                if self.is_ingredient_keyword(keyword):
                    # 성분 확장 처리 (38개 그룹 생성)
                    expanded = self._expand_single_ingredient_keyword(keyword)
                    expanded_groups.extend(expanded)
                else:
                    # 일반 키워드는 그대로 유지
                    expanded_groups.append({
                        "groupName": keyword,
                        "keywords": [keyword]
                    })
            
            self.logger.info(f"데이터랩 키워드 확장 완료: {len(keyword_list)} → {len(expanded_groups)} 그룹")
            return expanded_groups
            
        except Exception as e:
            self.logger.error(f"데이터랩 키워드 확장 실패: {e}")
            # 실패 시 기본 그룹 반환
            return [{
                "groupName": keywords if isinstance(keywords, str) else keywords[0],
                "keywords": [keywords if isinstance(keywords, str) else keywords[0]]
            }]
    
    def _expand_single_ingredient_keyword(self, keyword: str):
        """단일 성분 키워드 확장 - 38개 그룹 생성 (트렌드와 동일)"""
        try:
            # 키워드 타입에 따른 파일 결정
            if "화장품" in keyword:
                file_name = "cosmetics.json"
            elif "건강기능식품" in keyword:
                file_name = "health_supplements.json"
            elif "건강식품" in keyword:
                file_name = "herbs_foods.json"
            else:
                file_name = "cosmetics.json"  # 기본값
            
            # 파일 경로 구성
            file_path = os.path.join("D:", os.sep, "구매대행분석", "config", "paths", "ingredients", file_name)
            
            if not os.path.exists(file_path):
                self.logger.warning(f"성분 파일 없음: {file_path}")
                return [{
                    "groupName": keyword,
                    "keywords": [keyword]
                }]
            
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
                return [{
                    "groupName": keyword,
                    "keywords": [keyword]
                }]
            
            # 트렌드와 동일한 방식: 190개 성분을 5개씩 나누어 38개 그룹 생성
            group_size = 5
            max_possible_groups = len(all_ingredients) // group_size
            target_ingredients_count = max_possible_groups * group_size
            top_ingredients = all_ingredients[:target_ingredients_count]
            
            # 키워드 그룹 생성
            keyword_groups = []
            for i in range(0, len(top_ingredients), group_size):
                group_ingredients = top_ingredients[i:i + group_size]
                group_name = f"{keyword}_그룹{i//group_size + 1}"
                
                keyword_groups.append({
                    "groupName": group_name,
                    "keywords": group_ingredients
                })
            
            self.logger.info(f"데이터랩 성분 확장 성공: {keyword} → {len(keyword_groups)}개 그룹, {len(top_ingredients)}개 성분")
            return keyword_groups
            
        except Exception as e:
            self.logger.error(f"성분 확장 실패: {e}")
            return [{
                "groupName": keyword,
                "keywords": [keyword]
            }]

def optimize_datalab_params(keywords: Union[str, List[str]], category_params: Dict = None, **kwargs) -> Dict[str, Any]:
    """
    데이터랩 API 파라미터 최적화
    
    Args:
        keywords: 검색 키워드 또는 키워드 리스트
        category_params: 카테고리별 최적화 설정 (선택사항)
        **kwargs: 추가 파라미터
            - start_date: 시작 날짜 (YYYY-MM-DD)
            - end_date: 종료 날짜 (YYYY-MM-DD)
            - enable_ingredient_expansion: 성분 확장 활성화
            
    Returns:
        Dict: 최적화된 파라미터
    """
    start_time = datetime.now()
    
    try:
        # 키워드 정규화
        if isinstance(keywords, str):
            keywords = [keywords]
        
        # 기본 파라미터 설정
        optimized_params = {
            "success": True,
            "keywords": keywords,
            "optimization_applied": True,
            "optimization_time": start_time.isoformat()
        }
        
        # 1. 날짜 범위 최적화
        date_params = _optimize_date_range(
            kwargs.get("start_date"),
            kwargs.get("end_date")
        )
        optimized_params.update(date_params)
        
        # 2. 성분 확장 처리 우선 (키워드 그룹 최적화보다 먼저)
        expansion_applied = False
        if kwargs.get("enable_ingredient_expansion", False) and len(keywords) == 1:
            expansion_result = _try_ingredient_expansion(keywords[0])
            if expansion_result["expanded"]:
                # 데이터랩 전용 확장 결과 사용
                if "keywordGroups" in expansion_result:
                    keyword_groups = expansion_result["keywordGroups"]
                    expansion_applied = True
                    logger.info(f"데이터랩 성분 확장 성공: {expansion_result['original_keyword']} -> {len(keyword_groups)}개 그룹")
                    
                    # 확장 결과 정보 추가
                    optimized_params.update({
                        "expansion_success": True,
                        "expansion_source": expansion_result.get("expansion_source", "datalab_expander"),
                        "supports_multi_call": expansion_result.get("supports_multi_call", True),
                        "max_groups_per_call": expansion_result.get("max_groups_per_call", 5)
                    })
                    # 백업: expanded_keywords가 있는 경우 변환
                    expanded_keywords = expansion_result.get("expanded_keywords", [])
                    if expanded_keywords:
                        # 키워드 그룹으로 변환
                        keyword_groups = []
                        for i, keyword_list in enumerate(expanded_keywords):
                            if isinstance(keyword_list, list):
                                keyword_groups.append({
                                    "groupName": f"{keywords[0]}_그룹{i+1}",
                                    "keywords": keyword_list
                                })
                            else:
                                keyword_groups.append({
                                    "groupName": f"{keywords[0]}_그룹{i+1}",
                                    "keywords": [keyword_list]
                                })
                        expansion_applied = True
                        logger.info(f"성분 확장 (변환): {keywords[0]} -> {len(keyword_groups)}개 그룹")
                
                optimized_params.update(expansion_result)
        
        # 3. 키워드 그룹 최적화 (성분 확장이 적용되지 않은 경우만)
        if not expansion_applied:
            keyword_groups = _optimize_keyword_groups(keywords)
        
        optimized_params["keywordGroups"] = keyword_groups
        optimized_params["group_count"] = len(keyword_groups)
        
        # 4. 데이터랩 특화 설정
        optimized_params["timeUnit"] = "week"  # 데이터랩 최적 단위
        optimized_params["device"] = ""        # 전체 기기
        optimized_params["ages"] = []          # 전체 연령
        optimized_params["gender"] = ""        # 전체 성별
        
        # 5. 카테고리 파라미터 적용 (있는 경우)
        if category_params:
            demographics = category_params.get("demographics", {})
            if demographics:
                optimized_params["gender"] = demographics.get("gender", "")
                optimized_params["ages"] = demographics.get("age", [])
        
        logger.info(f"데이터랩 파라미터 최적화 완료: {len(keywords)}개 키워드 -> {len(keyword_groups)}개 그룹")
        
        return optimized_params
        
    except Exception as e:
        logger.error(f"데이터랩 파라미터 최적화 실패: {e}")
        return {
            "success": False,
            "error": str(e),
            "keywords": keywords if isinstance(keywords, list) else [keywords],
            "keywordGroups": [{"groupName": kw, "keywords": [kw]} for kw in (keywords if isinstance(keywords, list) else [keywords])],
            "startDate": (datetime.now() - timedelta(weeks=6)).strftime("%Y-%m-%d"),
            "endDate": datetime.now().strftime("%Y-%m-%d"),
            "timeUnit": "week"
        }

def _optimize_date_range(start_date: Optional[str], end_date: Optional[str]) -> Dict[str, str]:
    """
    날짜 범위 최적화
    
    Args:
        start_date: 시작 날짜
        end_date: 종료 날짜
        
    Returns:
        Dict: 최적화된 날짜 범위
    """
    try:
        # 기본값: 최근 6주 (데이터랩 최적 기간)
        if not end_date:
            end_date = datetime.now()
        else:
            end_date = datetime.strptime(end_date, "%Y-%m-%d")
            
        if not start_date:
            start_date = end_date - timedelta(weeks=6)
        else:
            start_date = datetime.strptime(start_date, "%Y-%m-%d")
        
        # 최대 기간 제한 (3개월)
        # Historical Collection 환경변수가 있으면 제한 우회 (과거 데이터 수집용)
        is_historical = os.environ.get('HISTORICAL_FORCE_START_DATE') is not None
        
        if not is_historical:
            # 실시간 수집: 기존 90일 제한 유지 (정상 동작 보장)
            max_period = timedelta(days=90)
            if end_date - start_date > max_period:
                start_date = end_date - max_period
                logger.warning("날짜 범위가 90일로 제한됨")
        # Historical 수집: 제한 적용 안함 (전체 기간 허용)
        
        # 최소 기간 보장 (2주)
        min_period = timedelta(weeks=2)
        if end_date - start_date < min_period:
            start_date = end_date - min_period
            logger.info("최소 2주 기간으로 조정됨")
        
        return {
            "startDate": start_date.strftime("%Y-%m-%d"),
            "endDate": end_date.strftime("%Y-%m-%d"),
            "period_days": (end_date - start_date).days
        }
        
    except Exception as e:
        logger.error(f"날짜 범위 최적화 실패: {e}")
        raise Exception(f"날짜 범위 최적화 실패: {e}")

def _optimize_keyword_groups(keywords: List[str]) -> List[Dict[str, Any]]:
    """
    키워드 그룹 구성 최적화
    
    Args:
        keywords: 키워드 리스트
        
    Returns:
        List: 최적화된 키워드 그룹
    """
    try:
        # 데이터랩 API 제한: 최대 5개 그룹
        max_groups = 5
        
        if len(keywords) <= max_groups:
            # 각 키워드를 개별 그룹으로 구성
            return [
                {
                    "groupName": keyword.strip(),
                    "keywords": [keyword.strip()]
                }
                for keyword in keywords[:max_groups]
            ]
        else:
            # 5개 초과시 첫 5개만 선택
            logger.warning(f"키워드가 {len(keywords)}개 -> 5개로 제한")
            return [
                {
                    "groupName": keyword.strip(),
                    "keywords": [keyword.strip()]
                }
                for keyword in keywords[:max_groups]
            ]
            
    except Exception as e:
        logger.error(f"키워드 그룹 최적화 실패: {e}")
        raise Exception(f"키워드 그룹 최적화 실패: {e}")

def _try_ingredient_expansion(keyword: str) -> Dict[str, Any]:
    """
    성분 확장 시도 (완전 연동 시스템 적용)
    
    Args:
        keyword: 검색 키워드
        
    Returns:
        Dict: 성분 확장 결과
    """
    try:
        # 1단계: 설정 파일에서 성분 키워드 확인 (다른 옵티마이저와 동일한 방식)
        import json
        import os
        
        config_path = os.path.join("D:", os.sep, "구매대행분석", "config", "mapping", "naver", "naver_search_optimization.json")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        ingredient_modules = config.get("ingredient_modules", {})
        if not ingredient_modules.get("enabled", False):
            return {
                "expanded": False,
                "reason": "성분 확장 기능 비활성화",
                "original_keyword": keyword
            }
        
        # 2단계: 키워드가 성분 확장 대상인지 확인 (공백 처리 로직 포함)
        modules = ingredient_modules.get("modules", {})
        matched_module = None
        
        for module_name, module_info in modules.items():
            if not isinstance(module_info, dict):
                continue
                
            search_types = module_info.get("search_types", [])
            if not isinstance(search_types, list):
                continue
            
            # 1순위: 정확 매칭 (특화 섹션 지원)
            if keyword in search_types:
                matched_module = module_name
                # 🔧 특화 섹션 정보 저장
                if module_name == "cosmetics" and keyword in ["탈모관리성분"]:
                    matched_module = f"{module_name}:발모/두피케어성분"
                    logger.info(f"데이터랩 특화 섹션 매칭: {keyword} → {matched_module}")
                elif module_name == "cosmetics" and keyword in ["검버섯관리성분"]:
                    matched_module = f"{module_name}:색소침착케어성분"
                    logger.info(f"데이터랩 특화 섹션 매칭: {keyword} → {matched_module}")
                break
            
            # 🔧 2순위: 공백 제거 후 매칭 (핵심 개선사항)
            normalized_keyword = keyword.replace(" ", "")
            for search_type in search_types:
                normalized_search_type = search_type.replace(" ", "")
                if normalized_keyword == normalized_search_type:
                    logger.info(f"데이터랩 성분확산 공백제거 매칭: '{keyword}' → '{search_type}' → {module_name}")
                    matched_module = module_name
                    break
            
            if matched_module:
                break
                
            # 3순위: 부분 매칭 (구매대행 키워드)
            if "구매대행" in keyword or "역구매대행" in keyword:
                if "화장품" in keyword and module_name == "cosmetics":
                    matched_module = module_name
                    break
                elif "건강기능식품" in keyword and module_name == "health_supplements":
                    matched_module = module_name
                    break
        
        if not matched_module:
            return {
                "expanded": False,
                "reason": "매칭되는 성분 모듈 없음",
                "original_keyword": keyword
            }
        
        # 🔧 특화 섹션 정보 파싱
        target_section = None
        if ":" in matched_module:
            module_name, target_section = matched_module.split(":", 1)
            logger.info(f"데이터랩 특화 섹션 처리: {module_name} → {target_section}")
        else:
            module_name = matched_module
        
        # 3단계: 성분 데이터 로드 (config/paths/ingredients/ 연동)
        module_info = modules[module_name]
        file_name = module_info.get("file", f"{module_name}.json")
        file_path = os.path.join("D:", os.sep, "구매대행분석", "config", "paths", "ingredients", file_name)
        
        if not os.path.exists(file_path):
            return {
                "expanded": False,
                "reason": f"성분 파일 없음: {file_path}",
                "original_keyword": keyword
            }
        
        # 4단계: 성분 데이터 로드 및 그룹 생성 (특화 섹션 지원)
        with open(file_path, 'r', encoding='utf-8') as f:
            ingredient_data = json.load(f)
        
        # 🔧 특화 섹션 또는 전체 성분 수집
        all_ingredients = []
        
        if target_section and target_section in ingredient_data:
            # 특화 섹션만 사용
            items = ingredient_data[target_section]
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict) and 'name' in item:
                        all_ingredients.append(item['name'])
                logger.info(f"데이터랩 특화 섹션 사용: {target_section} → {len(all_ingredients)}개 성분")
        
        if not all_ingredients:
            # 전체 성분 사용 (기존 로직)
            for category, items in ingredient_data.items():
                if isinstance(items, list) and category not in ['version', 'last_updated', 'description']:
                    for item in items:
                        if isinstance(item, dict) and 'name' in item:
                            all_ingredients.append(item['name'])
            if target_section:
                logger.warning(f"데이터랩 특화 섹션({target_section}) 없음, 전체 성분 사용")
        
        if not all_ingredients:
            return {
                "expanded": False,
                "reason": "성분 데이터 없음",
                "original_keyword": keyword
            }
        
        # 5단계: 데이터랩용 키워드 그룹 생성 (38개 그룹, 그룹당 5개 성분)
        group_size = 5
        max_possible_groups = len(all_ingredients) // group_size
        target_ingredients_count = max_possible_groups * group_size
        selected_ingredients = all_ingredients[:target_ingredients_count]
        
        keyword_groups = []
        for i in range(0, len(selected_ingredients), group_size):
            group_ingredients = selected_ingredients[i:i + group_size]
            keyword_groups.append({
                "groupName": f"{keyword}_그룹{(i // group_size) + 1}",
                "keywords": group_ingredients
            })
        
        return {
            "expanded": True,
            "original_keyword": keyword,
            "keywordGroups": keyword_groups,
            "expansion_count": len(keyword_groups),
            "expansion_source": "config_paths_ingredients",
            "supports_multi_call": True,
            "max_groups_per_call": 5,
            "total_ingredients": len(all_ingredients),
            "used_ingredients": len(selected_ingredients),
            "module_name": matched_module
        }
        
    except Exception as e:
        logger.error(f"성분 확장 처리 오류: {e}")
        return {
            "expanded": False,
            "reason": f"처리 오류: {str(e)}",
            "original_keyword": keyword
        }


def get_datalab_optimization_info(keyword: str) -> Dict[str, Any]:
    """
    데이터랩 최적화 정보 조회
    
    Args:
        keyword: 키워드
        
    Returns:
        Dict: 최적화 정보
    """
    try:
        # 기본 최적화 정보 구성
        info = {
            "keyword": keyword,
            "recommended_timeUnit": "week",
            "recommended_period_weeks": 6,
            "max_keyword_groups": 5,
            "supports_ingredient_expansion": keyword in [
                "화장품성분", "건강기능식품성분", "건강식품성분"
            ]
        }
        
        # 키워드별 권장 설정
        if "성분" in keyword:
            info["optimization_type"] = "ingredient_focused"
            info["recommended_period_weeks"] = 8
        elif any(term in keyword for term in ["마케팅", "입점", "대행"]):
            info["optimization_type"] = "business_focused"
            info["recommended_period_weeks"] = 4
        else:
            info["optimization_type"] = "general"
        
        return info
        
    except Exception as e:
        logger.error(f"최적화 정보 조회 실패: {e}")
        return {
            "keyword": keyword,
            "error": str(e),
            "recommended_timeUnit": "week",
            "recommended_period_weeks": 6
        }
