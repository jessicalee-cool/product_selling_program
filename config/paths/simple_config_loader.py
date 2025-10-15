"""
단순한 설정 로더 모듈

search_trend_config.json을 로드하고 필요시 성분 DB를 로드하는 
간단한 로더입니다. 복잡한 기능 없이 필수 기능만 구현했습니다.
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Optional

class SimpleConfigLoader:
    """단순한 설정 로더 클래스"""
    
    def __init__(self, config_path: str = None):
        """
        초기화
        
        Args:
            config_path: search_trend_config.json 경로
        """
        if config_path:
            self.config_path = Path(config_path)
        else:
            self.config_path = Path(__file__).parent / "search_trend_config.json"
        
        self.config = {}
        self.ingredient_cache = {}
        
        # 기본 설정 로드
        self._load_config()
    
    def _load_config(self):
        """기본 설정 로드"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
                print(f"설정 로드 완료: {self.config_path}")
        except Exception as e:
            print(f"설정 로드 실패: {str(e)}")
    
    def get_search_types(self) -> Dict:
        """검색 타입(카테고리) 반환"""
        return self.config.get("search_types", {})
    
    def get_category_list(self) -> List[str]:
        """카테고리 목록 반환"""
        return list(self.config.get("search_types", {}).keys())
    
    def get_category_config(self, category: str) -> Dict:
        """
        특정 카테고리의 전체 설정 반환
        
        Args:
            category: 카테고리명 (예: "화장품", "디지털")
            
        Returns:
            카테고리 설정 딕셔너리
        """
        result = {
            "search_settings": self.config.get("search_types", {}).get(category, {}),
            "attributes": self.config.get("category_attributes", {}).get(category, {})
        }
        
        # 수집 주기 찾기
        collection_intervals = self.config.get("collection_intervals", {})
        for volatility, info in collection_intervals.items():
            if category in info.get("categories", []):
                result["collection_interval"] = {
                    "type": volatility,
                    "frequency": info["frequency"],
                    "retention_days": info["retention_days"]
                }
                break
        
        return result
    
    def get_ingredient_data(self, category: str) -> Dict:
        """
        카테고리에 해당하는 성분 데이터 로드
        
        Args:
            category: 카테고리명
            
        Returns:
            성분 데이터 딕셔너리
        """
        # 캐시 확인
        if category in self.ingredient_cache:
            return self.ingredient_cache[category]
        
        # 성분 모듈 설정 확인
        ingredient_modules = self.config.get("ingredient_modules", {})
        if not ingredient_modules.get("enabled", False):
            return {}
        
        # 해당 카테고리의 성분 파일 찾기
        base_path = Path(self.config_path).parent / ingredient_modules.get("base_path", "./ingredients/")
        
        for module_name, module_info in ingredient_modules.get("modules", {}).items():
            if category in module_info.get("search_types", []):
                file_path = base_path / module_info.get("file", "")
                
                if file_path.exists():
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            self.ingredient_cache[category] = data
                            print(f"{category} 성분 데이터 로드 완료")
                            return data
                    except Exception as e:
                        print(f"{category} 성분 데이터 로드 실패: {str(e)}")
        
        return {}
    
    def get_trend_analysis_settings(self) -> Dict:
        """트렌드 분석 설정 반환"""
        return self.config.get("trend_analysis_settings", {})
    
    def get_collection_interval(self, category: str) -> str:
        """카테고리별 수집 주기 반환"""
        collection_intervals = self.config.get("collection_intervals", {})
        
        for volatility, info in collection_intervals.items():
            if category in info.get("categories", []):
                return info.get("frequency", "daily")
        
        return "daily"  # 기본값
    
    def get_alert_thresholds(self) -> Dict:
        """알림 임계값 설정 반환"""
        return self.config.get("alert_thresholds", {})


# 편의 함수들
def load_config(config_path: str = None) -> SimpleConfigLoader:
    """설정 로더 생성"""
    return SimpleConfigLoader(config_path)


def get_categories() -> List[str]:
    """카테고리 목록 반환"""
    loader = SimpleConfigLoader()
    return loader.get_category_list()


def get_category_info(category: str) -> Dict:
    """카테고리 정보 반환"""
    loader = SimpleConfigLoader()
    return loader.get_category_config(category)


def get_ingredients(category: str) -> Dict:
    """성분 데이터 반환"""
    loader = SimpleConfigLoader()
    return loader.get_ingredient_data(category)


# 테스트 코드
if __name__ == "__main__":
    print("=== Simple Config Loader 테스트 ===\n")
    
    # 로더 생성
    loader = SimpleConfigLoader()
    
    # 카테고리 목록
    categories = loader.get_category_list()
    print(f"카테고리 수: {len(categories)}")
    print(f"카테고리 목록: {', '.join(categories[:5])}...\n")
    
    # 특정 카테고리 설정
    category = "화장품"
    config = loader.get_category_config(category)
    print(f"{category} 카테고리 설정:")
    print(f"- 검색 설정: {config.get('search_settings', {}).get('naver', {})}")
    print(f"- 수집 주기: {config.get('collection_interval', {}).get('frequency', 'N/A')}")
    
    # 성분 데이터 테스트
    ingredients = loader.get_ingredient_data(category)
    if ingredients:
        print(f"\n{category} 성분 데이터 로드 성공")
        categories_in_db = list(ingredients.keys())
        print(f"- 카테고리 수: {len(categories_in_db)}")
        if categories_in_db:
            first_category = categories_in_db[0]
            items = ingredients[first_category]
            print(f"- '{first_category}' 항목 수: {len(items)}")
