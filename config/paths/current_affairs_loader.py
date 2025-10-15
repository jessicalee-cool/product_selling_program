"""
시사/이슈 데이터베이스 로더 모듈

search_trend_config.json의 current_affairs_modules 설정을 읽어서
자동으로 모든 시사/이슈 데이터를 로드하고 관리하는 모듈입니다.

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
logger = logging.getLogger("current_affairs_loader")


class CurrentAffairsLoader:
    """시사/이슈 데이터베이스 로더 클래스"""
    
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
        self.current_affairs_data = {}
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
        return self.base_config.get("current_affairs_modules", {}).get("auto_load", False)
    
    def get_module_config(self, module_name: str) -> Dict:
        """특정 모듈의 설정 정보 반환"""
        modules = self.base_config.get("current_affairs_modules", {}).get("modules", {})
        return modules.get(module_name, {})
    
    def get_module_path(self, module_name: str) -> Path:
        """모듈 파일 경로 반환"""
        module_config = self.get_module_config(module_name)
        if not module_config:
            raise ValueError(f"모듈 '{module_name}'을 찾을 수 없습니다.")
        
        # 기본 경로 가져오기
        affairs_config = self.base_config.get("current_affairs_modules", {})
        base_path = affairs_config.get("base_path", "../current_affairs/")
        
        # 상대 경로를 절대 경로로 변환
        config_dir = Path(self.config_path).parent
        affairs_dir = (config_dir / base_path).resolve()
        
        # 모듈 파일 경로
        module_file = module_config.get("file")
        if not module_file:
            raise ValueError(f"모듈 '{module_name}'의 파일명이 지정되지 않았습니다.")
        
        return affairs_dir / module_file
    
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
            self.current_affairs_data[module_name] = data
            
            logger.info(f"모듈 '{module_name}' 로드 완료: {module_path}")
            return data
            
        except Exception as e:
            logger.error(f"모듈 '{module_name}' 로드 실패: {str(e)}")
            return {}
    
    def load_all_modules(self) -> Dict[str, Dict]:
        """모든 모듈 로드"""
        modules = self.base_config.get("current_affairs_modules", {}).get("modules", {})
        
        for module_name in modules:
            self.load_module(module_name)
        
        logger.info(f"총 {len(self.current_affairs_data)}개 모듈 로드 완료")
        return self.current_affairs_data
    
    def get_keywords_by_category(self, category: str) -> List[Dict]:
        """특정 카테고리의 키워드 반환"""
        results = []
        
        for module_name, module_data in self.current_affairs_data.items():
            # 모듈 데이터 내에서 카테고리 검색
            for main_category, keywords in module_data.items():
                if main_category == category and isinstance(keywords, list):
                    results.extend(keywords)
        
        return results
    
    def get_keywords_by_search_type(self, search_type: str) -> Dict[str, List]:
        """특정 검색 타입(경제, 정치 등)의 모든 키워드 반환"""
        results = {}
        
        modules = self.base_config.get("current_affairs_modules", {}).get("modules", {})
        
        for module_name, module_config in modules.items():
            # 해당 검색 타입을 지원하는 모듈인지 확인
            if search_type in module_config.get("search_types", []):
                # 모듈이 로드되지 않았다면 로드
                if module_name not in self.current_affairs_data:
                    self.load_module(module_name)
                
                # 데이터 추가
                if module_name in self.current_affairs_data:
                    results[module_name] = self.current_affairs_data[module_name]
        
        return results
    
    def search_keyword(self, keyword: str) -> List[Dict]:
        """키워드로 시사 키워드 검색"""
        results = []
        keyword_lower = keyword.lower()
        
        for module_name, module_data in self.current_affairs_data.items():
            for main_category, keywords in module_data.items():
                if isinstance(keywords, list):
                    for kw_item in keywords:
                        # 키워드나 우선순위 정보에 검색어가 포함되어 있는지 확인
                        if isinstance(kw_item, dict):
                            kw_text = kw_item.get("keyword", "").lower()
                            
                            if keyword_lower in kw_text:
                                # 결과에 카테고리 정보 추가
                                result = kw_item.copy()
                                result["module"] = module_name
                                result["category"] = main_category
                                results.append(result)
                        elif isinstance(kw_item, str):
                            if keyword_lower in kw_item.lower():
                                result = {
                                    "keyword": kw_item,
                                    "module": module_name,
                                    "category": main_category
                                }
                                results.append(result)
        
        return results
    
    def get_high_priority_keywords(self, min_priority: float = 8.0) -> List[Dict]:
        """높은 우선순위 키워드 반환"""
        results = []
        
        for module_name, module_data in self.current_affairs_data.items():
            for main_category, keywords in module_data.items():
                if isinstance(keywords, list):
                    for kw_item in keywords:
                        if isinstance(kw_item, dict):
                            priority = kw_item.get("priority", 0)
                            if priority >= min_priority:
                                result = kw_item.copy()
                                result["module"] = module_name
                                result["category"] = main_category
                                results.append(result)
        
        # 우선순위로 정렬
        results.sort(key=lambda x: x.get("priority", 0), reverse=True)
        return results
    
    def _is_cache_enabled(self) -> bool:
        """캐시 사용 여부 확인"""
        return self.base_config.get("current_affairs_modules", {}).get("cache_enabled", True)
    
    def _is_cached(self, module_name: str) -> bool:
        """특정 모듈이 캐시되어 있고 유효한지 확인"""
        if not self._is_cache_enabled():
            return False
        
        if module_name not in self.cache:
            return False
        
        # TTL 확인
        ttl = self.base_config.get("current_affairs_modules", {}).get("cache_ttl", 86400)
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
    
    def get_keyword_groups_for_expansion(self, search_type: str = "시사", group_size: int = 5) -> List[Dict]:
        """키워드 확산용 그룹화된 키워드 반환 (성분확장 방식과 동일)
        
        Args:
            search_type: 검색 타입 (기본값: "시사")
            group_size: 그룹당 키워드 수 (기본값: 5)
            
        Returns:
            List[Dict]: 그룹화된 키워드 리스트
        """
        # 시사 키워드 수집
        all_keywords = []
        
        # search_type에 해당하는 모든 키워드 수집
        keywords_data = self.get_keywords_by_search_type(search_type)
        
        for module_name, module_data in keywords_data.items():
            for category_name, keywords in module_data.items():
                if isinstance(keywords, list):
                    for keyword_item in keywords:
                        if isinstance(keyword_item, dict):
                            keyword_text = keyword_item.get("keyword", "")
                            if keyword_text:
                                all_keywords.append(keyword_text)
                        elif isinstance(keyword_item, str):
                            all_keywords.append(keyword_item)
        
        # 중복 제거 및 정렬
        unique_keywords = list(set(all_keywords))
        unique_keywords.sort()
        
        # 키워드 부족 시 기본 키워드로 보완
        if len(unique_keywords) < 20:
            default_keywords = [
                "트렌드", "이슈", "화제", "뉴스", "정보",
                "분석", "현황", "동향", "전망", "리뷰",
                "토픽", "핫이슈", "주목", "관심", "인기",
                "최신", "실시간", "업데이트", "속보", "정리"
            ]
            for keyword in default_keywords:
                if keyword not in unique_keywords:
                    unique_keywords.append(keyword)
                if len(unique_keywords) >= 20:
                    break
        
        # 20개로 제한
        selected_keywords = unique_keywords[:20]
        
        # 그룹화 (4그룹 × 5키워드)
        keyword_groups = []
        for i in range(0, len(selected_keywords), group_size):
            group_keywords = selected_keywords[i:i + group_size]
            if len(group_keywords) == group_size:  # 정확히 5개인 그룹만
                group_name = f"{search_type}_그룹{len(keyword_groups) + 1}"
                keyword_groups.append({
                    "group_name": group_name,
                    "keywords": group_keywords
                })
        
        # 정확히 4그룹이 되도록 조정
        if len(keyword_groups) > 4:
            keyword_groups = keyword_groups[:4]
        elif len(keyword_groups) < 4:
            # 부족한 그룹은 기본 키워드로 채우기
            while len(keyword_groups) < 4:
                group_idx = len(keyword_groups) + 1
                default_group = [
                    f"시사{group_idx}",
                    f"이슈{group_idx}", 
                    f"뉴스{group_idx}",
                    f"정보{group_idx}",
                    f"분석{group_idx}"
                ]
                keyword_groups.append({
                    "group_name": f"{search_type}_그룹{group_idx}",
                    "keywords": default_group
                })
        
        return keyword_groups

    def get_module_info(self) -> Dict[str, Dict]:
        """모든 모듈의 정보 반환"""
        modules = self.base_config.get("current_affairs_modules", {}).get("modules", {})
        info = {}
        
        for module_name, module_config in modules.items():
            info[module_name] = {
                "description": module_config.get("description", ""),
                "categories": module_config.get("categories", []),
                "search_types": module_config.get("search_types", []),
                "loaded": module_name in self.current_affairs_data,
                "cached": self._is_cached(module_name)
            }
        
        return info


# 싱글톤 인스턴스 생성 함수
_loader_instance = None

def get_current_affairs_loader() -> CurrentAffairsLoader:
    """싱글톤 CurrentAffairsLoader 인스턴스 반환"""
    global _loader_instance
    if _loader_instance is None:
        _loader_instance = CurrentAffairsLoader()
    return _loader_instance


# 편의 함수들
def load_keywords_for_search_type(search_type: str) -> Dict[str, List]:
    """특정 검색 타입의 시사 키워드 로드"""
    loader = get_current_affairs_loader()
    return loader.get_keywords_by_search_type(search_type)


def search_current_affairs_keyword(keyword: str) -> List[Dict]:
    """시사 키워드 검색"""
    loader = get_current_affairs_loader()
    return loader.search_keyword(keyword)


def get_trending_keywords(min_priority: float = 8.0) -> List[Dict]:
    """트렌드 시사 키워드 반환"""
    loader = get_current_affairs_loader()
    return loader.get_high_priority_keywords(min_priority)


def get_current_affairs_keyword_groups(search_type: str = "시사") -> List[Dict]:
    """키워드 확산용 시사 키워드 그룹 반환 (성분확장 방식과 동일)"""
    loader = get_current_affairs_loader()
    return loader.get_keyword_groups_for_expansion(search_type)
    loader = get_current_affairs_loader()
    return loader.get_high_priority_keywords(min_priority)


# 테스트 코드
if __name__ == "__main__":
    # 로깅 설정
    logging.basicConfig(level=logging.INFO)
    
    # 로더 생성
    loader = CurrentAffairsLoader()
    
    # 모듈 정보 출력
    print("\n=== 시사 모듈 정보 ===")
    module_info = loader.get_module_info()
    for name, info in module_info.items():
        print(f"\n{name}:")
        print(f"  설명: {info['description']}")
        print(f"  카테고리: {', '.join(info['categories'])}")
        print(f"  검색타입: {', '.join(info['search_types'])}")
        print(f"  로드됨: {info['loaded']}")
    
    # 경제 관련 키워드 로드
    print("\n=== 경제 키워드 로드 ===")
    economy = load_keywords_for_search_type("경제")
    print(f"경제 관련 모듈 수: {len(economy)}")
    
    # 키워드 검색
    print("\n=== 키워드 검색: 'AI' ===")
    results = search_current_affairs_keyword("AI")
    print(f"검색 결과: {len(results)}개")
    if results:
        print(f"첫 번째 결과: {results[0]}")
    
    # 트렌드 키워드
    print("\n=== 높은 우선순위 키워드 ===")
    trends = get_trending_keywords(9.0)
    print(f"높은 우선순위 키워드 수: {len(trends)}")
    if trends:
        print(f"상위 5개: {[kw.get('keyword', '') for kw in trends[:5]]}")

    def get_keyword_groups_for_ingredient_style_expansion(self, search_type: str = "시사", group_size: int = 5) -> List[List[str]]:
        """ingredient_loader 방식의 키워드 그룹 반환 (성분확장과 완전 동일한 구조)
        
        Args:
            search_type: 검색 타입 (기본값: "시사")
            group_size: 그룹당 키워드 수 (기본값: 5)
            
        Returns:
            List[List[str]]: 성분확장과 동일한 구조의 키워드 그룹 리스트
        """
        # 기존 get_keyword_groups_for_expansion 로직 재사용
        keyword_groups_dict = self.get_keyword_groups_for_expansion(search_type, group_size)
        
        # ingredient_loader와 동일한 구조로 변환: List[List[str]]
        ingredient_style_groups = []
        
        for group_dict in keyword_groups_dict:
            keywords = group_dict.get("keywords", [])
            if keywords:
                ingredient_style_groups.append(keywords)
        
        # 정확히 4그룹이 되도록 보장 (성분확장 표준)
        while len(ingredient_style_groups) < 4:
            group_idx = len(ingredient_style_groups) + 1
            default_keywords = [
                f"시사{group_idx}",
                f"이슈{group_idx}", 
                f"뉴스{group_idx}",
                f"정보{group_idx}",
                f"분석{group_idx}"
            ]
            ingredient_style_groups.append(default_keywords)
        
        # 최대 4그룹으로 제한
        if len(ingredient_style_groups) > 4:
            ingredient_style_groups = ingredient_style_groups[:4]
        
        return ingredient_style_groups
