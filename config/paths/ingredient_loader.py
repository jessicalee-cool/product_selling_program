"""
성분/재료 데이터베이스 로더 모듈

search_trend_config.json의 ingredient_modules 설정을 읽어서
자동으로 모든 성분/재료 데이터를 로드하고 관리하는 모듈입니다.

이 모듈은 search_trend_config.json과 같은 디렉토리에 위치하여
설정 파일과 긴밀하게 연동됩니다.
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any, Union
from functools import lru_cache
from datetime import datetime, timedelta
from pathlib import Path

# 로거 설정
logger = logging.getLogger("ingredient_loader")


class IngredientLoader:
    """성분/재료 데이터베이스 로더 클래스"""
    
    def __init__(self, config_path: str = None):
        """
        초기화
        
        Args:
            config_path: search_trend_config.json 경로 (없으면 현재 모듈 위치에서 찾음)
        """
        # 설정 파일 경로 설정
        if config_path:
            self.config_path = config_path
        else:
            # 현재 모듈과 같은 디렉토리에서 search_trend_config.json 찾기
            current_dir = Path(__file__).parent
            self.config_path = current_dir / "search_trend_config.json"
        
        self.base_config = None
        self.ingredient_data = {}
        self.cache = {}
        self.cache_timestamps = {}
        
        # 설정 로드
        self._load_base_config()
        
        # 자동 로드 설정이 켜져있으면 모든 모듈 로드
        if self.is_auto_load_enabled():
            self.load_all_modules()
    
    def _load_base_config(self):
        """기본 설정 파일 로드"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.base_config = json.load(f)
                logger.info(f"기본 설정 로드 완료: {self.config_path}")
        except Exception as e:
            logger.error(f"기본 설정 로드 실패: {str(e)}")
            self.base_config = {}
    
    def is_auto_load_enabled(self) -> bool:
        """자동 로드 설정 확인"""
        return self.base_config.get("ingredient_modules", {}).get("auto_load", False)
    
    def get_module_config(self, module_name: str) -> Dict:
        """특정 모듈의 설정 정보 반환"""
        modules = self.base_config.get("ingredient_modules", {}).get("modules", {})
        return modules.get(module_name, {})
    
    def get_module_path(self, module_name: str) -> Path:
        """모듈 파일 경로 반환"""
        module_config = self.get_module_config(module_name)
        if not module_config:
            raise ValueError(f"모듈 '{module_name}'을 찾을 수 없습니다.")
        
        # 기본 경로 가져오기
        ingredient_config = self.base_config.get("ingredient_modules", {})
        base_path = ingredient_config.get("base_path", "../ingredients/")
        
        # 상대 경로를 절대 경로로 변환
        config_dir = Path(self.config_path).parent
        ingredient_dir = (config_dir / base_path).resolve()
        
        # 모듈 파일 경로
        module_file = module_config.get("file")
        if not module_file:
            raise ValueError(f"모듈 '{module_name}'의 파일명이 지정되지 않았습니다.")
        
        return ingredient_dir / module_file
    
    def load_module(self, module_name: str) -> Dict:
        """특정 모듈 로드"""
        try:
            # 캐시 확인
            if self._is_cached(module_name):
                logger.info(f"캐시에서 모듈 '{module_name}' 로드")
                return self.cache[module_name]
            
            # 파일 경로 가져오기
            module_path = self.get_module_path(module_name)
            
            # 파일 존재 확인
            if not module_path.exists():
                logger.warning(f"모듈 파일이 존재하지 않음: {module_path}")
                return {}
            
            # JSON 파일 로드
            with open(module_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 캐시에 저장
            if self._is_cache_enabled():
                self.cache[module_name] = data
                self.cache_timestamps[module_name] = datetime.now()
            
            # 전체 데이터에 저장
            self.ingredient_data[module_name] = data
            
            logger.info(f"모듈 '{module_name}' 로드 완료: {module_path}")
            return data
            
        except Exception as e:
            logger.error(f"모듈 '{module_name}' 로드 실패: {str(e)}")
            return {}
    
    def load_all_modules(self) -> Dict[str, Dict]:
        """모든 모듈 로드"""
        modules = self.base_config.get("ingredient_modules", {}).get("modules", {})
        
        for module_name in modules:
            self.load_module(module_name)
        
        logger.info(f"총 {len(self.ingredient_data)}개 모듈 로드 완료")
        return self.ingredient_data
    
    def get_ingredients_by_category(self, category: str) -> List[Dict]:
        """특정 카테고리의 성분/재료 반환"""
        results = []
        
        for module_name, module_data in self.ingredient_data.items():
            # 모듈 데이터 내에서 카테고리 검색
            for main_category, sub_categories in module_data.items():
                if isinstance(sub_categories, dict):
                    if category in sub_categories:
                        results.extend(sub_categories[category])
        
        return results
    
    def get_ingredients_by_search_type(self, search_type: str) -> Dict[str, List]:
        """특정 검색 타입(화장품, 건강기능식품 등)의 모든 성분/재료 반환"""
        results = {}
        
        modules = self.base_config.get("ingredient_modules", {}).get("modules", {})
        
        for module_name, module_config in modules.items():
            # 해당 검색 타입을 지원하는 모듈인지 확인
            if search_type in module_config.get("search_types", []):
                # 모듈이 로드되지 않았다면 로드
                if module_name not in self.ingredient_data:
                    self.load_module(module_name)
                
                # 데이터 추가
                if module_name in self.ingredient_data:
                    results[module_name] = self.ingredient_data[module_name]
        
        return results
    
    def search_ingredient(self, keyword: str) -> List[Dict]:
        """키워드로 성분/재료 검색"""
        results = []
        keyword_lower = keyword.lower()
        
        for module_name, module_data in self.ingredient_data.items():
            for main_category, sub_categories in module_data.items():
                if isinstance(sub_categories, dict):
                    for category_name, ingredients in sub_categories.items():
                        if isinstance(ingredients, list):
                            for ingredient in ingredients:
                                # 이름이나 영문명에 키워드가 포함되어 있는지 확인
                                if isinstance(ingredient, dict):
                                    name = ingredient.get("name", "").lower()
                                    en_name = ingredient.get("en", "").lower()
                                    
                                    if keyword_lower in name or keyword_lower in en_name:
                                        # 결과에 카테고리 정보 추가
                                        result = ingredient.copy()
                                        result["module"] = module_name
                                        result["main_category"] = main_category
                                        result["sub_category"] = category_name
                                        results.append(result)
        
        return results
    
    def get_trending_ingredients(self, year: int = 2025) -> List[str]:
        """트렌드 성분/재료 키워드 반환"""
        # trends 모듈 로드
        if "trends" not in self.ingredient_data:
            self.load_module("trends")
        
        trends_data = self.ingredient_data.get("trends", {})
        
        # 특정 연도의 트렌드 키워드 반환
        year_key = f"{year}_hot_keywords"
        if "trend_keywords" in trends_data and year_key in trends_data["trend_keywords"]:
            return trends_data["trend_keywords"][year_key]
        
        return []
    
    def _is_cache_enabled(self) -> bool:
        """캐시 사용 여부 확인"""
        return self.base_config.get("ingredient_modules", {}).get("cache_enabled", True)
    
    def _is_cached(self, module_name: str) -> bool:
        """특정 모듈이 캐시되어 있고 유효한지 확인"""
        if not self._is_cache_enabled():
            return False
        
        if module_name not in self.cache:
            return False
        
        # TTL 확인
        ttl = self.base_config.get("ingredient_modules", {}).get("cache_ttl", 86400)
        timestamp = self.cache_timestamps.get(module_name)
        
        if timestamp:
            elapsed = (datetime.now() - timestamp).total_seconds()
            return elapsed < ttl
        
        return False
    
    def clear_cache(self):
        """캐시 초기화"""
        self.cache.clear()
        self.cache_timestamps.clear()
        logger.info("캐시 초기화 완료")
    
    def reload_module(self, module_name: str) -> Dict:
        """특정 모듈 재로드 (캐시 무시)"""
        # 캐시에서 제거
        if module_name in self.cache:
            del self.cache[module_name]
        if module_name in self.cache_timestamps:
            del self.cache_timestamps[module_name]
        
        # 재로드
        return self.load_module(module_name)
    
    def get_module_info(self) -> Dict[str, Dict]:
        """모든 모듈의 정보 반환"""
        modules = self.base_config.get("ingredient_modules", {}).get("modules", {})
        info = {}
        
        for module_name, module_config in modules.items():
            info[module_name] = {
                "description": module_config.get("description", ""),
                "categories": module_config.get("categories", []),
                "search_types": module_config.get("search_types", []),
                "loaded": module_name in self.ingredient_data,
                "cached": self._is_cached(module_name)
            }
        
        return info


# 싱글톤 인스턴스 생성 함수
_loader_instance = None

def get_ingredient_loader() -> IngredientLoader:
    """싱글톤 IngredientLoader 인스턴스 반환"""
    global _loader_instance
    if _loader_instance is None:
        _loader_instance = IngredientLoader()
    return _loader_instance


# 편의 함수들
def load_ingredients_for_search_type(search_type: str) -> Dict[str, List]:
    """특정 검색 타입의 성분/재료 로드"""
    loader = get_ingredient_loader()
    return loader.get_ingredients_by_search_type(search_type)


def search_ingredient(keyword: str) -> List[Dict]:
    """성분/재료 검색"""
    loader = get_ingredient_loader()
    return loader.search_ingredient(keyword)


def get_trending_ingredients(year: int = 2025) -> List[str]:
    """트렌드 성분/재료 반환"""
    loader = get_ingredient_loader()
    return loader.get_trending_ingredients(year)


# 테스트 코드
if __name__ == "__main__":
    # 로깅 설정
    logging.basicConfig(level=logging.INFO)
    
    # 로더 생성
    loader = IngredientLoader()
    
    # 모듈 정보 출력
    print("\n=== 모듈 정보 ===")
    module_info = loader.get_module_info()
    for name, info in module_info.items():
        print(f"\n{name}:")
        print(f"  설명: {info['description']}")
        print(f"  카테고리: {', '.join(info['categories'])}")
        print(f"  검색타입: {', '.join(info['search_types'])}")
        print(f"  로드됨: {info['loaded']}")
    
    # 화장품 관련 성분 로드
    print("\n=== 화장품 성분 로드 ===")
    cosmetics = load_ingredients_for_search_type("화장품")
    print(f"화장품 관련 모듈 수: {len(cosmetics)}")
    
    # 성분 검색
    print("\n=== 성분 검색: '비타민' ===")
    results = search_ingredient("비타민")
    print(f"검색 결과: {len(results)}개")
    if results:
        print(f"첫 번째 결과: {results[0]}")
    
    # 트렌드 키워드
    print("\n=== 2025년 트렌드 키워드 ===")
    trends = get_trending_ingredients(2025)
    print(f"트렌드 키워드 수: {len(trends)}")
    if trends:
        print(f"상위 5개: {trends[:5]}")
