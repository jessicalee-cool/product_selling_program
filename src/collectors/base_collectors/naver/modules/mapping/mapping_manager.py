"""
매핑 관리 중앙 컴포넌트 모듈

네이버 매핑 시스템의 중앙 관리 컴포넌트로, 모든 매핑 모듈을 통합하고 조율합니다.
외부 시스템(미디에이터 등)과의 단일 접점 역할을 합니다.
"""

import os
import time
import threading
from typing import Dict, List, Optional, Any, Tuple, Union

# 공통 유틸리티 임포트
from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager
# from utils.common.config_loader import load_config  # archived - use PathManager instead

# 매핑 모듈 임포트
from . import category_mapper
from .category_mapper import CategoryMapper
from .cross_platform_mapper import CrossPlatformMapper
from .search_config_provider import SearchConfigProvider
from .search_optimizer import SearchOptimizer
from .demographics_mapper import DemographicsMapper, get_demographics_mapper
from .price_range_mapper import PriceRangeMapper, get_price_range_mapper
from .utils.mapping_cache import get_mapping_cache

# 4단계 모듈 임포트
from .hierarchy_manager import HierarchyManager, get_hierarchy_manager
from .category_enhancer import CategoryEnhancer, get_category_enhancer
from .settings_provider import SettingsProvider, get_settings_provider

class MappingManager:
    """매핑 시스템 중앙 관리 컴포넌트
    
    모든 매핑 모듈을 통합하고 조율하는 중앙 컴포넌트입니다.
    외부 시스템과의 단일 접점 역할을 합니다.
    
    Attributes:
        logger (logging.Logger): 로깅을 위한 로거
        path_manager: 경로 관리자
        category_manager: 카테고리 매니저 (외부 의존성)
        category_mapper (CategoryMapper): 카테고리 매핑 모듈
        cross_platform_mapper (CrossPlatformMapper): 플랫폼 간 매핑 모듈
        search_config_provider (SearchConfigProvider): 검색 설정 제공 모듈
        search_optimizer (SearchOptimizer): 검색 최적화 모듈
        demographics_mapper (DemographicsMapper): 인구통계 매핑 모듈
        price_range_mapper (PriceRangeMapper): 가격대 매핑 모듈
        hierarchy_manager (HierarchyManager): 계층 구조 관리 모듈
        category_enhancer (CategoryEnhancer): 카테고리 향상 기능 모듈
        settings_provider (SettingsProvider): 설정 제공 모듈
        cache: 매핑 결과 캐시
    """
    
    _instance = None
    _lock = threading.RLock()
    
    def __init__(self):
        """MappingManager 초기화
        
        참고: 이 생성자를 직접 호출하지 말고 get_mapping_manager() 함수를 사용하세요.
        """
        self.logger = get_logger("naver_mapping_manager")
        self.path_manager = get_path_manager()
        
        # ❌ 잘못된 의존성 제거: 카테고리 매니저가 매핑 매니저를 활용해야 함
        # 매핑 매니저는 카테고리 데이터를 직접 의존하지 않고 매개변수로 받아 처리
        self.category_manager = None  # 의존성 제거
        
        # 설정 제공자 초기화 (다른 모듈보다 먼저 초기화)
        self.settings_provider = get_settings_provider()
        
        # 매핑 모듈 초기화 (카테고리 매니저 의존성 없이)
        self.category_mapper = CategoryMapper(category_manager=None)  # 의존성 제거
        self.cross_platform_mapper = CrossPlatformMapper()
        self.search_config_provider = SearchConfigProvider()
        self.search_optimizer = SearchOptimizer()
        self.demographics_mapper = get_demographics_mapper()
        self.price_range_mapper = get_price_range_mapper()
        
        # 4단계 모듈 초기화
        self.hierarchy_manager = get_hierarchy_manager()
        self.category_enhancer = get_category_enhancer()
        
        # 매핑 결과 캐시 (매핑 전용)
        cache_size = self.settings_provider.get("cache.max_size", 2000)
        cache_ttl = self.settings_provider.get("cache.ttl", 3600)
        self.cache = get_mapping_cache("mapping_manager", max_size=cache_size, ttl_seconds=cache_ttl)
        
        self.logger.info("네이버 매핑 매니저 초기화 완료 (의존성 구조 수정됨)")
    
    def categorize_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """데이터를 분석하여 적절한 카테고리 할당
        
        Args:
            data (Dict[str, Any]): 분석할 데이터
            
        Returns:
            Dict[str, Any]: 카테고리 할당 결과 (카테고리 ID, 신뢰도 등)
        """
        # 캐시 키 생성 (데이터 해시 기반)
        cache_key = f"categorize_{hash(str(data))}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result:
            self.logger.debug(f"캐시된 카테고리 할당 결과 사용: {cached_result.get('category_id', 'unknown')}")
            return cached_result
        
        # 카테고리 매퍼를 통한 카테고리 할당
        result = self.category_mapper.assign_category(data)
        
        # 결과 캐싱
        self.cache.set(cache_key, result)
        
        self.logger.info(f"데이터 카테고리 할당 완료: {result.get('category_id', 'unknown')} (신뢰도: {result.get('confidence', 0):.2f})")
        return result
    
    def get_platform_equivalent(self, naver_category_id: str, target_platform: str) -> Optional[str]:
        """네이버 카테고리 ID에 해당하는 타 플랫폼 카테고리 ID 반환
        
        Args:
            naver_category_id (str): 네이버 카테고리 ID
            target_platform (str): 타겟 플랫폼 ('kakao' 또는 'google')
            
        Returns:
            Optional[str]: 타 플랫폼 카테고리 ID 또는 매핑 없는 경우 None
        """
        # 캐시 키 생성
        cache_key = f"platform_eq_{naver_category_id}_{target_platform}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 플랫폼 매핑 결과 사용: {naver_category_id} → {target_platform}")
            return cached_result
        
        # 크로스 플랫폼 매퍼를 통한 매핑
        result = self.cross_platform_mapper.map_to_platform(naver_category_id, target_platform)
        
        # 결과 캐싱
        self.cache.set(cache_key, result)
        
        if result:
            self.logger.info(f"플랫폼 간 매핑 완료: {naver_category_id} → {result} ({target_platform})")
        else:
            self.logger.warning(f"플랫폼 간 매핑 실패: {naver_category_id} → {target_platform}")
            
        return result
    
    def get_category_with_metadata(self, category_id: str, category_data: Dict = None) -> Optional[Dict[str, Any]]:
        """카테고리 정보와 매핑 메타데이터 통합 반환
        
        Args:
            category_id (str): 네이버 카테고리 ID
            category_data (Dict, optional): 카테고리 기본 정보 (카테고리 매니저에서 제공)
            
        Returns:
            Optional[Dict[str, Any]]: 카테고리 정보 및 메타데이터 또는 정보 없는 경우 None
        """
        # 캐시 키 생성
        cache_key = f"category_metadata_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 카테고리 메타데이터 사용: {category_id}")
            return cached_result
        
        # 기본 카테고리 정보 (카테고리 매니저에서 제공받음)
        if not category_data:
            self.logger.warning(f"카테고리 기본 정보가 제공되지 않음: {category_id}")
            return None
            
        # 결과 객체 준비 (깊은 복사)
        result = {k: v for k, v in category_data.items()}
        
        # 플랫폼 매핑 추가 (구글 비활성화)
        result['platform_mappings'] = {
            'kakao': self.get_platform_equivalent(category_id, 'kakao'),
            # 'google': self.get_platform_equivalent(category_id, 'google')  # 구글 비활성화
        }
        
        # 검색 설정 추가
        result['search_config'] = self.get_search_config(category_id)
        
        # 인구통계 정보 추가
        result['demographics'] = self.demographics_mapper.get_demographics(category_id)
        
        # 가격대 정보 추가
        result['price_ranges'] = self.price_range_mapper.get_price_range(category_id)
        
        # 계층 정보 추가
        result['hierarchy'] = self.get_category_hierarchy_info(category_id)
        
        # 확장 메타데이터 추가
        result['enhanced'] = self.category_enhancer.get_enhanced_metadata(category_id)
        
        # 결과 캐싱
        self.cache.set(cache_key, result)
        
        self.logger.info(f"카테고리 메타데이터 통합 완료: {category_id}")
        return result
    
    def get_search_config(self, category_id: str) -> Dict[str, Any]:
        """카테고리에 최적화된 검색 설정 반환
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Dict[str, Any]: 검색 설정
        """
        # 캐시 키 생성
        cache_key = f"search_config_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result:
            self.logger.debug(f"캐시된 검색 설정 사용: {category_id}")
            return cached_result
        
        # 검색 설정 제공자에서 설정 가져오기
        result = self.search_config_provider.get_search_config(category_id)
        
        # 결과 캐싱
        self.cache.set(cache_key, result)
        
        self.logger.info(f"카테고리 {category_id}의 검색 설정 제공 완료")
        return result
    
    def get_api_parameters(self, category_id: str, override_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """API 요청 파라미터 구성
        
        Args:
            category_id (str): 네이버 카테고리 ID
            override_params (Optional[Dict[str, Any]], optional): 재정의할 파라미터. 기본값은 None.
            
        Returns:
            Dict[str, Any]: API 요청 파라미터
        """
        return self.search_config_provider.get_api_parameters(category_id, override_params)
    
    def optimize_query(self, query: str, category_id: Optional[str] = None) -> str:
        """카테고리별 검색어 최적화
        
        Args:
            query (str): 원본 검색어
            category_id (Optional[str], optional): 네이버 카테고리 ID. 기본값은 None.
            
        Returns:
            str: 최적화된 검색어
        """
        # 캐시 키 생성
        cache_key = f"optimize_query_{query}_{category_id or 'none'}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 최적화 검색어 사용: {query} → {cached_result}")
            return cached_result
        
        # 검색 최적화 모듈을 통한 쿼리 최적화
        optimized_query = self.search_optimizer.optimize_query(query, category_id)
        
        # 결과 캐싱
        self.cache.set(cache_key, optimized_query)
        
        self.logger.info(f"검색어 최적화 완료: {query} → {optimized_query}")
        return optimized_query
    
    def generate_search_syntax(self, terms: List[str], options: Dict[str, Any] = None) -> str:
        """검색 구문 생성
        
        Args:
            terms (List[str]): 검색어 목록
            options (Dict[str, Any], optional): 검색 옵션. 기본값은 None.
            
        Returns:
            str: 생성된 검색 구문
        """
        return self.search_optimizer.generate_search_syntax(terms, options)
    
    def apply_search_filters(self, results: List[Dict[str, Any]], category_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """검색 결과 필터링
        
        Args:
            results (List[Dict[str, Any]]): 원본 검색 결과
            category_id (Optional[str], optional): 네이버 카테고리 ID. 기본값은 None.
            
        Returns:
            List[Dict[str, Any]]: 필터링된 검색 결과
        """
        return self.search_optimizer.apply_filters(results, category_id)
    
    def get_demographics_info(self, category_id: str) -> Dict[str, Any]:
        """카테고리 인구통계 정보 조회
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            Dict[str, Any]: 인구통계 정보
        """
        # 캐시 키 생성
        cache_key = f"demographics_info_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 인구통계 정보 사용: {category_id}")
            return cached_result
        
        # 인구통계 매퍼를 통한 정보 조회
        result = self.demographics_mapper.get_demographics(category_id)
        
        # 결과 캐싱
        self.cache.set(cache_key, result)
        
        self.logger.info(f"카테고리 {category_id}의 인구통계 정보 제공 완료")
        return result
        
    def get_target_demographics(self, category_id: str) -> Dict[str, Any]:
        """카테고리 타겟 인구통계 정보 조회
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            Dict[str, Any]: 타겟 인구통계 정보
        """
        return self.demographics_mapper.get_target_demographics(category_id)
    
    def get_price_range_info(self, category_id: str) -> Dict[str, Any]:
        """카테고리 가격 범위 정보 조회
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            Dict[str, Any]: 가격 범위 정보
        """
        # 캐시 키 생성
        cache_key = f"price_range_info_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 가격 범위 정보 사용: {category_id}")
            return cached_result
        
        # 가격대 매퍼를 통한 정보 조회
        result = self.price_range_mapper.get_price_range(category_id)
        
        # 결과 캐싱
        self.cache.set(cache_key, result)
        
        self.logger.info(f"카테고리 {category_id}의 가격 범위 정보 제공 완료")
        return result
    
    def classify_price_tier(self, category_id: str, price: Union[int, float, str]) -> str:
        """가격을 등급으로 분류
        
        Args:
            category_id (str): 카테고리 ID
            price (Union[int, float, str]): 가격 (숫자 또는 문자열)
            
        Returns:
            str: 가격 등급 (보급형, 중급형, 프리미엄)
        """
        return self.price_range_mapper.classify_price_tier(category_id, price)
    
    # 4단계 모듈 관련 메서드 추가
    
    def get_category_hierarchy_info(self, category_id: str) -> Dict[str, Any]:
        """카테고리 계층 구조 정보 조회
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            Dict[str, Any]: 계층 구조 정보
        """
        # 카테고리 존재 확인
        if not self.hierarchy_manager.is_category_valid(category_id):
            self.logger.warning(f"유효하지 않은 카테고리 ID: {category_id}")
            return {}
            
        # 계층 정보 구성
        parent_id = self.hierarchy_manager.get_parent(category_id)
        children = self.hierarchy_manager.get_children(category_id)
        siblings = self.hierarchy_manager.get_siblings(category_id)
        level = self.hierarchy_manager.get_level(category_id)
        path = self.hierarchy_manager.get_path_to_category(category_id)
        
        return {
            'parent_id': parent_id,
            'children': children,
            'siblings': siblings,
            'level': level,
            'path': path,
            'is_root': parent_id is None,
            'is_leaf': len(children) == 0
        }
    
    def get_category_ancestors(self, category_id: str) -> List[str]:
        """카테고리의 모든 조상 카테고리 ID 목록 조회
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            List[str]: 조상 카테고리 ID 목록 (가까운 순)
        """
        return self.hierarchy_manager.get_ancestors(category_id)
    
    def get_category_descendants(self, category_id: str, max_depth: int = -1) -> List[str]:
        """카테고리의 모든 자손 카테고리 ID 목록 조회
        
        Args:
            category_id (str): 카테고리 ID
            max_depth (int, optional): 최대 깊이 (-1: 무제한). 기본값은 -1.
            
        Returns:
            List[str]: 자손 카테고리 ID 목록
        """
        return self.hierarchy_manager.get_descendants(category_id, max_depth)
    
    def get_common_ancestor(self, category_id1: str, category_id2: str) -> Optional[str]:
        """두 카테고리의 공통 조상 찾기
        
        Args:
            category_id1 (str): 첫 번째 카테고리 ID
            category_id2 (str): 두 번째 카테고리 ID
            
        Returns:
            Optional[str]: 공통 조상 카테고리 ID 또는 없으면 None
        """
        return self.hierarchy_manager.get_common_ancestor(category_id1, category_id2)
    
    def get_category_relationship(self, category_id1: str, category_id2: str) -> str:
        """두 카테고리 간의 관계 확인
        
        Args:
            category_id1 (str): 첫 번째 카테고리 ID
            category_id2 (str): 두 번째 카테고리 ID
            
        Returns:
            str: 관계 유형 ('same', 'parent', 'child', 'sibling', 'ancestor', 'descendant', 'related', 'unrelated')
        """
        # 동일 카테고리
        if category_id1 == category_id2:
            return 'same'
            
        # 부모-자식 관계
        if self.hierarchy_manager.get_parent(category_id1) == category_id2:
            return 'parent'
        if self.hierarchy_manager.get_parent(category_id2) == category_id1:
            return 'child'
            
        # 형제 관계
        if category_id1 in self.hierarchy_manager.get_siblings(category_id2):
            return 'sibling'
            
        # 조상-자손 관계
        if self.hierarchy_manager.is_ancestor(category_id1, category_id2):
            return 'ancestor'
        if self.hierarchy_manager.is_ancestor(category_id2, category_id1):
            return 'descendant'
            
        # 관련 카테고리 확인
        related_categories = self.category_enhancer.get_related_categories(category_id1)
        if any(r['category_id'] == category_id2 for r in related_categories):
            return 'related'
            
        # 관계 없음
        return 'unrelated'
    
    def get_enhanced_category_info(self, category_id: str) -> Dict[str, Any]:
        """향상된 카테고리 정보 조회
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            Dict[str, Any]: 향상된 카테고리 정보
        """
        # 캐시 키 생성
        cache_key = f"enhanced_category_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 향상 카테고리 정보 사용: {category_id}")
            return cached_result
        
        # 향상 정보 조회
        result = self.category_enhancer.get_enhanced_metadata(category_id)
        
        # 결과 캐싱
        self.cache.set(cache_key, result)
        
        return result
    
    def get_related_categories(self, category_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """관련 카테고리 목록 조회
        
        Args:
            category_id (str): 카테고리 ID
            limit (int, optional): 최대 반환 수. 기본값은 5.
            
        Returns:
            List[Dict[str, Any]]: 관련 카테고리 정보 목록
        """
        return self.category_enhancer.get_related_categories(category_id, limit)
    
    def get_trending_categories(self, limit: int = 10) -> List[Dict[str, Any]]:
        """현재 인기 있는 트렌딩 카테고리 목록 조회
        
        Args:
            limit (int, optional): 최대 반환 수. 기본값은 10.
            
        Returns:
            List[Dict[str, Any]]: 트렌딩 카테고리 정보 목록
        """
        return self.category_enhancer.get_trending_categories(limit)
    
    def get_seasonal_categories(self, season: Optional[str] = None) -> List[Dict[str, Any]]:
        """시즌별 인기 카테고리 목록 조회
        
        Args:
            season (Optional[str], optional): 시즌 (spring, summer, fall, winter 중 하나).
                                             None이면 현재 시즌. 기본값은 None.
            
        Returns:
            List[Dict[str, Any]]: 시즌 카테고리 정보 목록
        """
        return self.category_enhancer.get_seasonal_categories(season)
    
    def get_categories_by_keyword(self, keyword: str, limit: int = 5) -> List[Dict[str, Any]]:
        """키워드 관련 카테고리 목록 조회
        
        Args:
            keyword (str): 검색 키워드
            limit (int, optional): 최대 반환 수. 기본값은 5.
            
        Returns:
            List[Dict[str, Any]]: 관련 카테고리 정보 목록
        """
        return self.category_enhancer.get_categories_by_keyword(keyword, limit)
    
    def get_setting(self, path: str, default: Any = None) -> Any:
        """매핑 관련 설정 값 조회
        
        Args:
            path (str): 설정 경로 (예: 'api.timeout')
            default (Any, optional): 설정이 없을 경우 반환할 기본값. 기본값은 None.
            
        Returns:
            Any: 설정 값 또는 기본값
        """
        return self.settings_provider.get(path, default)
    
    def set_setting(self, path: str, value: Any, persist: bool = False) -> bool:
        """매핑 관련 설정 값 설정
        
        Args:
            path (str): 설정 경로 (예: 'api.timeout')
            value (Any): 설정 값
            persist (bool, optional): 디스크에 영구 저장 여부. 기본값은 False.
            
        Returns:
            bool: 설정 성공 여부
        """
        return self.settings_provider.set(path, value, persist)
    
    def get_settings_section(self, section: str) -> Dict[str, Any]:
        """특정 섹션의 모든 설정 값 조회
        
        Args:
            section (str): 섹션 이름 (예: 'api')
            
        Returns:
            Dict[str, Any]: 섹션 설정 값
        """
        return self.settings_provider.get_section(section)
    
    def reload_configurations(self) -> bool:
        """모든 매핑 모듈의 설정 다시 로드
        
        설정 파일 변경 시 호출하여 모든 매핑 모듈의 설정을 갱신합니다.
        
        Returns:
            bool: 다시 로드 성공 여부
        """
        success = True
        
        try:
            # 설정 제공자 먼저 다시 로드
            self.settings_provider.reload()
            
            # 각 매핑 모듈의 reload 메서드 호출
            self.category_mapper.reload_config()
            self.cross_platform_mapper.reload_config()
            self.search_config_provider.reload_config()
            self.search_optimizer.reload_config()
            self.demographics_mapper.reload_config()
            self.price_range_mapper.reload_config()
            
            # 4단계 모듈 다시 로드
            self.hierarchy_manager.reload()
            self.category_enhancer.reload()
            
            # 캐시 초기화
            self.cache.clear()
            
            # 캐시 설정 업데이트
            cache_size = self.settings_provider.get("cache.max_size", 2000)
            cache_ttl = self.settings_provider.get("cache.ttl", 3600)
            self.cache.set_max_size(cache_size)
            self.cache.set_ttl(cache_ttl)
            
            self.logger.info("모든 매핑 모듈 설정 다시 로드 완료")
        except Exception as e:
            self.logger.error(f"매핑 모듈 설정 다시 로드 실패: {str(e)}")
            success = False
            
        return success
    
    def get_keyword_mapping(self, keyword: str) -> Dict[str, Any]:
        """키워드에 대한 매핑 정보 조회
        
        Args:
            keyword (str): 검색 키워드
            
        Returns:
            Dict[str, Any]: 매핑 정보 (카테고리, 인구통계, 가격대 등)
        """
        # 캐시 키 생성
        cache_key = f"keyword_mapping_{keyword}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 키워드 매핑 정보 사용: {keyword}")
            return cached_result
        
        # 키워드로 카테고리 추론
        category_data = self.category_mapper.assign_category({"keyword": keyword})
        category_id = category_data.get("category_id")
        
        # 매핑 정보 구성
        result = {
            "category_id": category_id,
            "confidence": category_data.get("confidence", 0.0),
            "demographics": self.demographics_mapper.get_demographics(category_id) if category_id else {},
            "price_range": self.price_range_mapper.get_price_range(category_id) if category_id else {},
            "search_config": self.get_search_config(category_id) if category_id else {}
        }
        
        # 결과 캐싱
        self.cache.set(cache_key, result)
        
        self.logger.info(f"키워드 '{keyword}' 매핑 정보 조회 완료")
        return result
    
    def map_keyword_to_category(self, keyword: str) -> Dict[str, Any]:
        """키워드를 카테고리로 매핑 (mapping_provider.py 호환용 메서드)
        
        Args:
            keyword (str): 검색 키워드
            
        Returns:
            Dict[str, Any]: 매핑 결과
        """
        # get_keyword_mapping과 동일한 로직이지만 간단한 형태로 반환
        mapping_result = self.get_keyword_mapping(keyword)
        
        return {
            "keyword": keyword,
            "category_id": mapping_result.get("category_id"),
            "confidence": mapping_result.get("confidence", 0.0),
            "status": "success" if mapping_result.get("category_id") else "no_match"
        }
    
    def get_keyword_category_mapping(self, keyword: str, category_id: str) -> Dict[str, Any]:
        """키워드와 카테고리 조합 매핑 (mapping_provider.py 호환용 메서드)
        
        Args:
            keyword (str): 검색 키워드
            category_id (str): 카테고리 ID
            
        Returns:
            Dict[str, Any]: 매핑 결과
        """
        # 키워드 매핑 결과와 지정된 카테고리 정보 결합
        keyword_mapping = self.get_keyword_mapping(keyword)
        category_mapping = self.get_category_mapping(category_id)
        
        return {
            "keyword": keyword,
            "category_id": category_id,
            "keyword_confidence": keyword_mapping.get("confidence", 0.0),
            "category_info": category_mapping,
            "status": "success"
        }
    
    def get_category_mapping(self, category_id: str) -> Dict[str, Any]:
        """카테고리에 대한 매핑 정보 조회
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            Dict[str, Any]: 매핑 정보
        """
        # 캐시 키 생성
        cache_key = f"category_mapping_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 카테고리 매핑 정보 사용: {category_id}")
            return cached_result
        
        # 매핑 정보 구성
        result = {
            "category_id": category_id,
            "demographics": self.demographics_mapper.get_demographics(category_id),
            "price_range": self.price_range_mapper.get_price_range(category_id),
            "search_config": self.get_search_config(category_id),
            "related_categories": self.get_related_categories(category_id),
            "hierarchy": self.get_category_hierarchy_info(category_id)
        }
        
        # 결과 캐싱
        self.cache.set(cache_key, result)
        
        self.logger.info(f"카테고리 '{category_id}' 매핑 정보 조회 완료")
        return result
    
    def invalidate_mapping_cache(self, cache_type: str) -> None:
        """특정 유형의 매핑 캐시 무효화
        
        Args:
            cache_type (str): 캐시 유형 ('category', 'keyword', 'all')
        """
        if cache_type == "category":
            # 카테고리 관련 캐시 삭제
            keys_to_delete = []
            for key in self.cache._cache.keys():
                if key.startswith("category_"):
                    keys_to_delete.append(key)
            for key in keys_to_delete:
                self.cache.delete(key)
            self.logger.info(f"카테고리 관련 캐시 {len(keys_to_delete)}개 삭제")
        elif cache_type == "keyword":
            # 키워드 관련 캐시 삭제
            keys_to_delete = []
            for key in self.cache._cache.keys():
                if key.startswith("keyword_"):
                    keys_to_delete.append(key)
            for key in keys_to_delete:
                self.cache.delete(key)
            self.logger.info(f"키워드 관련 캐시 {len(keys_to_delete)}개 삭제")
        elif cache_type == "all":
            # 모든 캐시 삭제
            self.cache.clear()
            self.logger.info("모든 매핑 캐시 삭제")
        else:
            self.logger.warning(f"알 수 없는 캐시 유형: {cache_type}")
    
    def get_mapping_status(self) -> Dict[str, Any]:
        """매핑 시스템 상태 정보 조회
        
        Returns:
            Dict[str, Any]: 매핑 시스템 상태 정보
        """
        return {
            'initialized_modules': {
                'category_mapper': self.category_mapper is not None,
                'cross_platform_mapper': self.cross_platform_mapper is not None,
                'search_config_provider': self.search_config_provider is not None,
                'search_optimizer': self.search_optimizer is not None,
                'demographics_mapper': self.demographics_mapper is not None,
                'price_range_mapper': self.price_range_mapper is not None,
                'hierarchy_manager': self.hierarchy_manager is not None,
                'category_enhancer': self.category_enhancer is not None,
                'settings_provider': self.settings_provider is not None,
            },
            'cache_stats': self.cache.get_stats(),
            'category_manager_status': 'active' if self.category_manager else 'inactive',
            'environment': self.settings_provider.get_environment(),
            'last_settings_loaded': str(self.settings_provider.get_last_loaded_time()),
        }
    
    def get_default_categories(self) -> Dict[str, str]:
        """기본 카테고리 매핑 반환
        
        매핑 파일 로드 실패 시 사용할 기본 카테고리 목록을 반환합니다.
        
        Returns:
            Dict[str, str]: 기본 카테고리 매핑 (카테고리 이름 -> ID)
        """
        return {
            "패션의류": "50000000",
            "패션잡화": "50000001", 
            "화장품/미용": "50000002",
            "디지털/가전": "50000003",
            "가구/인테리어": "50000004",
            "출산/육아": "50000005",
            "식품": "50000006",
            "스포츠/레저": "50000007",
            "생활/건강": "50000008",
            "자동차용품": "50000009",
            "도서/음반/DVD": "50000010",
            "문구/오피스": "50000011",
            "반려동물용품": "50000012",
            "여가/생활편의": "50000013",
            "면세점": "50000014",
            "여행/숙박": "50000015",
            "티켓/공연/예약": "50000016",
            "e쿠폰/모바일상품권": "50000017",
            "건강기능식품": "50000018"
        }
    
    def is_complex_mapping_required(self, params: Dict[str, Any]) -> bool:
        """복잡한 매핑이 필요한지 판단
        
        Args:
            params (Dict[str, Any]): 요청 파라미터
            
        Returns:
            bool: 복잡한 매핑 필요 여부
        """
        # 복잡한 매핑이 필요한 조건들
        complex_indicators = [
            "complex_hierarchy",
            "cross_mapping", 
            "include_all_relations",
            "mapping_target",
            "requires_learning",
            "use_advanced_mapping",
            "categories_with_relations",
            "deep_category_analysis",
            "multi_level_mapping"
        ]
        
        return any(indicator in params for indicator in complex_indicators)



def get_mapping_manager() -> MappingManager:
    """MappingManager 싱글톤 인스턴스 반환
    
    Returns:
        MappingManager: 매핑 매니저 인스턴스
    """
    with MappingManager._lock:
        if MappingManager._instance is None:
            MappingManager._instance = MappingManager()
        return MappingManager._instance
