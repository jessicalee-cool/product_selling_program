"""
트렌드 API 최적화 모듈

이 모듈은 네이버 검색어 트렌드 API 요청을 최적화하기 위한 유틸리티를 제공합니다.
주요 기능:
- 날짜 범위 최적화
- 데이터 단위(time_unit) 최적화
- 키워드 그룹 구성
- 성분별 키워드 확장 (2025-06-04 추가)

성분 확장 시스템:
- "화장품성분" → 200개 개별 화장품 성분으로 확장
- "건강기능식품성분" → 개별 건강기능식품 성분으로 확장
- cosmetics.json, health_supplements.json 활용
"""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
import json
import os
from utils.common.logging_utils import get_logger

from ..config_loader import load_config

# 로거 설정 - 오버플로우 방지를 위해 CRITICAL 레벨 강제 설정
logger = get_logger("apis_utils.optimizers.trend")
logger.setLevel(50)  # CRITICAL 레벨로 복원

# 로그 오버플로우 방지 설정 제거
# setup_optimized_logging("apis_utils.optimizers.trend")

def optimize_trend_params(keywords: Union[str, List[str]], category_params: Dict = None, **kwargs) -> Dict[str, Any]:
    """
    트렌드 API 파라미터 최적화
    
    Args:
        keywords: 검색 키워드 또는 키워드 리스트
        category_params: 카테고리별 최적화 설정 (선택사항)
            - search_params: 검색 파라미터
            - demographics: 인구통계 정보
        **kwargs: 추가 파라미터
            - start_date: 시작 날짜 (YYYY-MM-DD)
            - end_date: 종료 날짜 (YYYY-MM-DD)
            - time_unit: 시간 단위 (date, week, month)
            - gender: 성별 필터
            - ages: 연령대 필터
            
    Returns:
        Dict: 최적화된 파라미터
    """
    start_time = datetime.now()
    try:
        # 최적화 설정 로드 - 절대 경로 사용
        import json
        import os
        config_path = os.path.join("D:", os.sep, "구매대행분석", "config", "mapping", "naver", "naver_search_optimization.json")
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                optimization_config = json.load(f)
        except Exception as e:
            logger.error(f"설정 파일 로드 실패: {e}")
            optimization_config = {"ingredient_modules": {"enabled": False}}
        
        # 설정이 올바르게 로드되었는지 확인 (디버깅)
        if not isinstance(optimization_config, dict):
            logger.warning(f"설정 파일이 올바르게 로드되지 않았습니다: {type(optimization_config)} -> {optimization_config}")
            # 기본 설정으로 투명 처리
            optimization_config = {"ingredient_modules": {"enabled": False}}
        
        trend_settings = optimization_config.get("api_settings", {}).get("trend", {})
        
        # 2025-06-04 추가: 성분 확장 처리
        if isinstance(keywords, str):
            expander = IngredientTrendExpander(optimization_config)
            if expander.is_expandable_keyword(keywords):
                logger.info(f"성분 확장 키워드 감지: {keywords}")
                return expander.expand_ingredients(keywords, **kwargs)
        
        # 카테고리별 인구통계 정보 적용
        demographics = {}
        if category_params and "demographics" in category_params:
            demographics = category_params.get("demographics", {})
        
        # 키워드 처리
        if isinstance(keywords, str):
            keyword_list = [keywords]
            group_name = kwargs.get('group_name', keywords)
        else:
            keyword_list = keywords
            group_name = kwargs.get('group_name', '키워드 그룹')
        
        # 날짜 처리
        today = datetime.now()
        
        if not kwargs.get('end_date'):
            end_date = today.strftime("%Y-%m-%d")
        else:
            end_date = kwargs.get('end_date')
        
        if not kwargs.get('start_date'):
            # 기본 기간 설정 (트렌드 특성에 맞게)
            default_period = int(trend_settings.get("default_period_days", 30))
            start_date_obj = today - timedelta(days=default_period)
            start_date = start_date_obj.strftime("%Y-%m-%d")
        else:
            start_date = kwargs.get('start_date')
        
        # 시간 단위 최적화
        time_unit = kwargs.get('time_unit', 'week')  # 기본값: 주간
        
        # 날짜 차이 계산
        try:
            start_obj = datetime.strptime(start_date, "%Y-%m-%d")
            end_obj = datetime.strptime(end_date, "%Y-%m-%d")
            date_diff = (end_obj - start_obj).days
            
            # 기간에 따른 시간 단위 최적화
            if kwargs.get('time_unit') is None:  # 사용자가 명시적으로 지정하지 않은 경우만
                if date_diff <= 10:
                    time_unit = 'date'  # 10일 이하: 일간
                elif date_diff <= 90:
                    time_unit = 'week'  # 90일 이하: 주간
                else:
                    time_unit = 'month'  # 91일 이상: 월간
        except Exception as e:
            logger.warning(f"날짜 파싱 오류 (기본 시간 단위 사용): {e}")
        
        # 요청 데이터 구성
        request_data = {
            "start_date": start_date,
            "end_date": end_date,
            "time_unit": time_unit,
            "keywordGroups": [
                {
                    "groupName": group_name,  # camelCase 사용 (네이버 API 규칙)
                    "keywords": keyword_list
                }
            ]
        }
        
        # 카테고리별 최적화된 인구통계 적용
        if demographics:
            # 성별 필터
            if "gender" in demographics and not kwargs.get('gender'):
                request_data["gender"] = demographics["gender"]
                
            # 연령대 필터
            if "age" in demographics and demographics["age"] and not kwargs.get('ages'):
                request_data["ages"] = demographics["age"]
        
        # 성별 필터 적용 (있는 경우 - 직접 지정이 우선)
        if 'gender' in kwargs:
            request_data["gender"] = kwargs.get('gender')
        
        # 연령대 필터 적용 (있는 경우 - 직접 지정이 우선)
        if 'ages' in kwargs:
            request_data["ages"] = kwargs.get('ages')
        elif trend_settings.get("use_default_ages", True) and "ages" not in request_data:
            # 기본 연령대 적용 (모든 연령대)
            request_data["ages"] = ["1", "2", "3", "4", "5", "6"]
        
        # 기기 필터 적용 (있는 경우)
        if 'device' in kwargs:
            request_data["device"] = kwargs.get('device')
        
        # 카테고리별 최적화된 검색 파라미터 적용
        if category_params and "search_params" in category_params:
            search_params = category_params.get("search_params", {})
            # 직접 지정되지 않은 항목만 적용
            for key, value in search_params.items():
                if key not in request_data and key not in ["keywordGroups", "keywords"]:
                    request_data[key] = value
        
        # 모든 추가 파라미터 병합 (네이버 API 호환 파라미터만)
        allowed_params = ["timeframe", "gender", "ages", "device", "division"]
        for key, value in kwargs.items():
            if key in allowed_params and key not in request_data:
                request_data[key] = value
        
        logger.debug(f"트렌드 검색 최적화 파라미터: {request_data}")
        
        # 최적화 파라미터에 인구통계 정보 포함
        if demographics:
            request_data["demographics"] = demographics
            
        return request_data
        
    except Exception as e:
        logger.error(f"트렌드 파라미터 최적화 실패: {str(e)}")
        # 기본 파라미터 반환
        return {
            "start_date": (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"),
            "end_date": datetime.now().strftime("%Y-%m-%d"),
            "time_unit": "week",
            "keywordGroups": [
                {
                    "groupName": "기본 그룹",
                    "keywords": keywords if isinstance(keywords, list) else [keywords]
                }
            ]
        }
    finally:
        # 성능 로깅
        elapsed = (datetime.now() - start_time).total_seconds() * 1000
        if elapsed > 50:  # 50ms 이상 걸리면 로깅
            logger.info(f"트렌드 파라미터 최적화 소요시간: {elapsed:.2f}ms")


# ============================================================================
# 2025-06-04 추가: 성분별 트렌드 확장 시스템
# ============================================================================

class IngredientTrendExpander:
    """성분별 트렌드 확장 클래스
    
    ingredient_modules 설정을 활용하여 성분 키워드를 개별 성분으로 확장합니다.
    예: "화장품성분" → 200개 개별 화장품 성분으로 확장
    """
    
    def __init__(self, optimization_config: Dict):
        """IngredientTrendExpander 초기화
        
        Args:
            optimization_config: naver_search_optimization.json 설정
        """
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
        self.logger = get_logger("ingredient_trend_expander")
        
        # 성분별 확장 가능 키워드 동적 로드 (하드코딩 제거)
        self.expandable_keywords = self._load_expandable_keywords_from_config()
    
    def _load_expandable_keywords_from_config(self) -> Dict[str, str]:
        """설정 파일에서 확장 가능 키워드 동적 로드
        
        Returns:
            Dict[str, str]: 키워드 → 모듈명 매핑
        """
        try:
            expandable_keywords = {}
            modules = self.ingredient_modules.get("modules", {})
            
            for module_name, module_info in modules.items():
                search_types = module_info.get("search_types", [])
                for search_type in search_types:
                    # 성분 관련 키워드 매핑
                    if "성분" in search_type:
                        expandable_keywords[search_type] = module_name
                        self.logger.debug(f"확장 키워드 등록: {search_type} → {module_name}")
                    
                    # 🔧 특화 관리 키워드 처리 (섹션 정보 포함)
                    elif module_name == "cosmetics" and any(keyword in search_type for keyword in ["탈모관리", "검버섯관리"]):
                        # 성분 키워드로 변환하여 등록 (섹션 정보 포함)
                        ingredient_keyword = f"{search_type}성분"
                        # 특화 키워드는 섹션 정보와 함께 매핑
                        expandable_keywords[search_type] = f"{module_name}:{search_type}"  # 원본 키워드
                        expandable_keywords[ingredient_keyword] = f"{module_name}:{search_type}"  # 성분 키워드
                        self.logger.debug(f"특화 관리 키워드 등록: {search_type} → {module_name}:{search_type}")
                        self.logger.debug(f"특화 성분 키워드 등록: {ingredient_keyword} → {module_name}:{search_type}")
            
            self.logger.info(f"설정에서 {len(expandable_keywords)}개 확장 키워드 로드 완료")
            return expandable_keywords
            
        except Exception as e:
            self.logger.warning(f"설정 로드 실패, 기본값 사용: {e}")
            # 실패 시 기본값 반환
            return {
                "화장품성분": "cosmetics",
                "건강기능식품성분": "health_supplements", 
                "건강식품성분": "herbs_foods"
            }
    
    def is_expandable_keyword(self, keyword: str) -> bool:
        """키워드가 성분별 확장 가능한지 확인 (공백 처리 로직 포함)
        
        Args:
            keyword: 검색 키워드
            
        Returns:
            bool: 확장 가능 여부
        """
        # 1순위: 정확 매칭
        if keyword in self.expandable_keywords:
            return True
        
        # 🔧 2순위: 공백 제거 후 매칭 (핵심 개선사항)
        normalized_keyword = keyword.replace(" ", "")
        for config_keyword in self.expandable_keywords.keys():
            normalized_config_keyword = config_keyword.replace(" ", "")
            if normalized_keyword == normalized_config_keyword:
                self.logger.info(f"트렌드 성분 키워드 공백제거 매칭: '{keyword}' → '{config_keyword}'")
                return True
            
        # 3순위: 부분 매칭 (기존 로직 유지)
        for config_keyword in self.expandable_keywords.keys():
            # "성분" 포함 키워드 중에서 부분 매칭
            if "성분" in keyword and any(word in keyword for word in config_keyword.split()):
                self.logger.debug(f"트렌드 부분 매칭 성공: '{keyword}' → '{config_keyword}'")
                return True
        
        # 4순위: 성분 키워드 직접 매칭 (공백 처리 포함)
        if "성분" in keyword:
            # 화장품 성분 특별 처리
            if "화장품" in keyword:
                self.logger.info(f"트렌드 화장품 성분 매칭: '{keyword}' → cosmetics")
                return True
            # 건강기능식품 성분 특별 처리  
            if "건강기능식품" in keyword:
                self.logger.info(f"트렌드 건강기능식품 성분 매칭: '{keyword}' → health_supplements")
                return True
            # 건강식품 성분 특별 처리
            if "건강식품" in keyword:
                self.logger.info(f"트렌드 건강식품 성분 매칭: '{keyword}' → herbs_foods")
                return True
                
        # 5순위: 패턴 매칭 - 구매대행 키워드 처리
        if self._is_purchase_proxy_ingredient_keyword(keyword):
            return True
            
        return False
    
    def _is_purchase_proxy_ingredient_keyword(self, keyword: str) -> bool:
        """구매대행 관련 성분 키워드인지 확인
        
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
    
    def expand_ingredients(self, keyword: str, **kwargs) -> Dict[str, Any]:
        """성분별 확장 실행 (스마트 매칭 지원)
        
        Args:
            keyword: 확장할 키워드 
            **kwargs: 추가 파라미터
            
        Returns:
            Dict: 확장된 트렌드 파라미터
        """
        try:
            if not self.ingredient_modules.get("enabled", False):
                self.logger.error("ingredient_modules가 비활성화됨")
                raise Exception("성분 모듈이 비활성화되어 있습니다")
            
            # 키워드에 해당하는 모듈 찾기 (스마트 매칭)
            module_name = self._find_matching_module(keyword)
            if not module_name:
                self.logger.error(f"매칭되는 성분 모듈 없음: {keyword}")
                raise Exception(f"'{keyword}'에 매칭되는 성분 모듈을 찾을 수 없습니다")
            
            # 성분 데이터 로드
            ingredients = self._load_ingredient_data(module_name)
            if not ingredients:
                self.logger.error(f"성분 데이터 로드 실패: {module_name}")
                raise Exception(f"성분 데이터 로드 실패: {module_name}")
            
            # 성분별 키워드 그룹 생성 (동적 그룹 최적화)
            group_size = 5
            max_possible_groups = len(ingredients) // group_size
            target_ingredients_count = max_possible_groups * group_size
            top_ingredients = ingredients[:target_ingredients_count]
            keyword_groups = self._create_keyword_groups(top_ingredients, keyword)
            
            # 트렌드 파라미터 구성
            trend_params = self._build_trend_params(keyword_groups, **kwargs)
            
            self.logger.info(f"성분 확장 성공: {keyword} → {len(keyword_groups)}개 그룹, {len(top_ingredients)}개 성분 (동적 최적화)")
            return trend_params
            
        except Exception as e:
            self.logger.error(f"성분 확장 실패: {str(e)}")
            raise Exception(f"성분 확장 실패: {str(e)}")
    
    def _find_matching_module(self, keyword: str) -> Optional[str]:
        """키워드에 매칭되는 성분 모듈 찾기 (특화 섹션 처리 포함)
        
        Args:
            keyword: 검색 키워드
            
        Returns:
            Optional[str]: 매칭된 모듈명 (섹션 정보 포함 가능: "module:section")
        """
        # 1순위: 정확 매칭 (특화 섹션 우선)
        if keyword in self.expandable_keywords:
            matched_value = self.expandable_keywords[keyword]
            self.logger.info(f"트렌드 정확 매칭: '{keyword}' → {matched_value}")
            
            # ========================================
            # 🛡️ 특화 성분 매핑 시스템 핵심 영역 - 수정 금지 🛡️
            # ========================================
            # ⚠️ 경고: 이 섹션은 특화 성분 매핑의 핵심 로직입니다
            # ⚠️ 수정 시 탈모관리성분, 검버섯관리성분의 확산이 손상됩니다
            # ⚠️ 변경 전 반드시 백업 및 사용자 승인 필요
            # 
            # 📊 검증된 특화 성분 매핑 결과:
            # - 탈모관리성분 → cosmetics:발모/두피케어성분 ✅
            # - 검버섯관리성분 → cosmetics:색소침착케어성분 ✅
            # 
            # 🔧 이 영역의 기능:
            # - 특화 성분 키워드를 올바른 전문 성분으로 재매핑
            # - expandable_keywords 우선순위 재정의
            # - 특화 성분별 맞춤형 성분 확산 보장
            # ========================================
            
            # 🔧 특화 성분 키워드 재매핑
            if keyword == "탈모관리성분":
                self.logger.info(f"트렌드 특화 성분 재매핑: '{keyword}' → cosmetics:발모/두피케어성분")
                return "cosmetics:발모/두피케어성분"
            elif keyword == "검버섯관리성분":
                self.logger.info(f"트렌드 특화 성분 재매핑: '{keyword}' → cosmetics:색소침착케어성분")
                return "cosmetics:색소침착케어성분"
            
            return matched_value
        
        # 🔧 2순위: 공백 제거 후 매칭 (특화 섹션 우선)
        normalized_keyword = keyword.replace(" ", "")
        for config_keyword, module_info in self.expandable_keywords.items():
            normalized_config_keyword = config_keyword.replace(" ", "")
            if normalized_keyword == normalized_config_keyword:
                self.logger.info(f"트렌드 모듈 공백제거 매칭: '{keyword}' → '{config_keyword}' → {module_info}")
                return module_info
            
        # 3순위: 부분 매칭 (특화 섹션 우선)
        for config_keyword, module_info in self.expandable_keywords.items():
            if "성분" in keyword and any(word in keyword for word in config_keyword.split()):
                self.logger.debug(f"트렌드 부분 매칭: '{keyword}' → '{config_keyword}' → {module_info}")
                return module_info
        
        # 4순위: 성분 키워드 직접 매칭 (기본 모듈만)
        if "성분" in keyword:
            # 🔧 특화 성분 키워드 우선 처리
            if "탈모관리성분" == keyword:
                self.logger.info(f"트렌드 특화 성분 매칭: '{keyword}' → cosmetics:발모/두피케어성분")
                return "cosmetics:발모/두피케어성분"
            elif "검버섯관리성분" == keyword:
                self.logger.info(f"트렌드 특화 성분 매칭: '{keyword}' → cosmetics:색소침착케어성분")
                return "cosmetics:색소침착케어성분"
            # 화장품 성분 특별 처리 (특화 키워드가 아닌 경우만)
            elif "화장품" in keyword:
                self.logger.info(f"트렌드 화장품 성분 모듈 매칭: '{keyword}' → cosmetics")
                return "cosmetics"
            # 건강기능식품 성분 특별 처리  
            elif "건강기능식품" in keyword:
                self.logger.info(f"트렌드 건강기능식품 성분 모듈 매칭: '{keyword}' → health_supplements")
                return "health_supplements"
            # 건강식품 성분 특별 처리
            elif "건강식품" in keyword:
                self.logger.info(f"트렌드 건강식품 성분 모듈 매칭: '{keyword}' → herbs_foods")
                return "herbs_foods"
                
        # 5순위: 구매대행 키워드 분석
        if "구매대행" in keyword or "역구매대행" in keyword:
            if "화장품" in keyword:
                return "cosmetics"
            elif "건강기능식품" in keyword:
                return "health_supplements"
                
        return None
    
    def _load_ingredient_data(self, module_info: str) -> List[str]:
        """성분 데이터 파일 로드 (특화 섹션 지원)
        
        Args:
            module_info: 모듈 정보 ("module_name" 또는 "module_name:section_type")
            
        Returns:
            List[str]: 성분 이름 리스트
        """
        try:
            # 🔧 특화 섹션 정보 파싱
            if ":" in module_info:
                module_name, section_type = module_info.split(":", 1)
                self.logger.info(f"특화 섹션 요청: {module_name} → {section_type}")
            else:
                module_name = module_info
                section_type = None
            
            # 모듈 정보 확인
            modules = self.ingredient_modules.get("modules", {})
            module_config = modules.get(module_name)
            if not module_config:
                self.logger.error(f"모듈 설정 없음: {module_name}")
                return []
            
            # 파일 경로 구성
            base_path = self.ingredient_modules.get("base_path", "./ingredients/")
            filename = module_config.get("file", f"{module_name}.json")
            
            # 절대 경로 생성
            if base_path.startswith("./"):
                file_path = os.path.join("D:", os.sep, "구매대행분석", "config", "paths", "ingredients", filename)
            else:
                file_path = os.path.join(base_path, filename)
            
            # 파일 읽기
            if not os.path.exists(file_path):
                self.logger.warning(f"성분 파일 없음: {file_path}")
                return []
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 🔧 특화 섹션 처리
            if section_type:
                ingredients = self._extract_section_ingredients(data, section_type, module_name)
                if ingredients:
                    self.logger.info(f"특화 섹션 성분 로드 성공: {section_type} → {len(ingredients)}개 성분")
                    return ingredients
                else:
                    self.logger.warning(f"특화 섹션 성분 없음: {section_type}, 전체 성분 사용")
            
            # 🔧 전체 모듈 성분 추출 (기존 로직 유지)
            ingredients = []
            for category, items in data.items():
                if isinstance(items, list) and category not in ["version", "last_updated", "description"]:
                    for item in items:
                        if isinstance(item, dict) and "name" in item:
                            ingredients.append(item["name"])
                        elif isinstance(item, str):
                            ingredients.append(item)
            
            self.logger.info(f"성분 데이터 로드 완료: {module_name} → {len(ingredients)}개 성분")
            return ingredients
            
        except Exception as e:
            self.logger.error(f"성분 데이터 로드 오류: {str(e)}")
            return []
    
    def _extract_section_ingredients(self, data: Dict, section_type: str, module_name: str) -> List[str]:
        """특화 섹션에서 성분 추출
        
        Args:
            data: JSON 데이터
            section_type: 섹션 타입 (예: "탈모관리")
            module_name: 모듈명
            
        Returns:
            List[str]: 해당 섹션의 성분 리스트
        """
        try:
            # 🔧 섹션 매핑 테이블
            section_mapping = {
                "탈모관리": ["발모/두피케어성분", "탈모관리성분", "두피케어성분"],
                "검버섯관리": ["미백성분", "검버섯관리성분", "색소침착케어성분"],
                "화장품": ["보습성분", "진정성분", "미백성분", "노화방지성분"]
            }
            
            # 매핑된 섹션명 찾기
            possible_sections = section_mapping.get(section_type, [section_type])
            
            ingredients = []
            for section_name in possible_sections:
                if section_name in data and isinstance(data[section_name], list):
                    for item in data[section_name]:
                        if isinstance(item, dict) and "name" in item:
                            ingredients.append(item["name"])
                        elif isinstance(item, str):
                            ingredients.append(item)
                    
                    if ingredients:
                        self.logger.info(f"섹션 매칭 성공: {section_type} → {section_name} ({len(ingredients)}개 성분)")
                        break
            
            return ingredients
            
        except Exception as e:
            self.logger.error(f"섹션 성분 추출 오류: {str(e)}")
            return []
    
    def _create_keyword_groups(self, ingredients: List[str], original_keyword: str) -> List[Dict]:
        """성분별 키워드 그룹 생성 (38개 그룹 목표)
        
        Args:
            ingredients: 성분 리스트 (동적 계산)
            original_keyword: 원본 키워드
            
        Returns:
            List[Dict]: 키워드 그룹 리스트 (동적 그룹 수)
        """
        keyword_groups = []
        
        # 성분별 그룹 생성 (5개씩 묶어서 동적 그룹 생성)
        group_size = 5
        for i in range(0, len(ingredients), group_size):
            group_ingredients = ingredients[i:i + group_size]
            group_name = f"{original_keyword}_그룹{i//group_size + 1}"
            
            keyword_groups.append({
                "groupName": group_name,
                "keywords": group_ingredients
            })
        
        self.logger.info(f"키워드 그룹 생성 완료: {len(keyword_groups)}개 그룹, 총 {len(ingredients)}개 성분")
        return keyword_groups
    
    def _build_trend_params(self, keyword_groups: List[Dict], **kwargs) -> Dict[str, Any]:
        """트렌드 파라미터 구성 (표준화된 메타데이터 포함)
        
        Args:
            keyword_groups: 키워드 그룹
            **kwargs: 추가 파라미터
            
        Returns:
            Dict: 트렌드 파라미터 (표준화된 구조)
        """
        # 날짜 설정
        today = datetime.now()
        end_date = kwargs.get('end_date', today.strftime("%Y-%m-%d"))
        start_date = kwargs.get('start_date', (today - timedelta(days=30)).strftime("%Y-%m-%d"))
        time_unit = kwargs.get('time_unit', 'week')
        
        # 📊 표준화된 메타데이터 구조 (블로그/쇼핑 API와 동일)
        return {
            "start_date": start_date,
            "end_date": end_date,
            "time_unit": time_unit,
            "keywordGroups": keyword_groups,
            "expansion_type": "ingredient",  # 표준화: ingredient_based → ingredient
            "expansion_info": {              # 추가: 다른 API들과 동일한 구조
                "type": "ingredient",
                "original_keyword": kwargs.get('original_keyword', '건강기능식품성분'),
                "expanded_count": len(keyword_groups) * 5 if keyword_groups else 0,
                "group_count": len(keyword_groups),
                "group_size": 5,
                "expansion_method": "config.paths.ingredient_loader"
            },
            "group_count": len(keyword_groups),  # 추가: 그룹 수 정보
            "expansion_success": True
        }
    
