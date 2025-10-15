#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
네이버 카테고리 통합 관리 모듈

이 모듈은 카테고리 수집, 계층 구조 관리, 네이버용 검색과 카테고리 관련 모든 기능을 통합적으로 관리합니다.

Version: 2.1.0 (2025-05-22)
- 플랫폼별 분리 마스터 플랜 적용
- 네이버 전용 캐시 시스템 적용
- 계층 구조 문제 개선
- 중복 초기화 및 로깅 방지 적용
"""

import os
import json
import threading
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime

# 순환 참조 방지를 위한 안전한 싱글톤 메타클래스
class SingletonMeta(type):
    """네이버 카테고리 매니저 전용 스레드 안전 싱글톤 메타클래스"""
    _instances: Dict[type, Any] = {}
    _lock = threading.Lock()
    
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            with cls._lock:
                if cls not in cls._instances:
                    instance = super().__call__(*args, **kwargs)
                    cls._instances[cls] = instance
        return cls._instances[cls]


class InitializationTracker:
    """네이버 카테고리 매니저 중복 초기화 방지 시스템"""
    def __init__(self):
        self._initialized_components = set()
        self._initialization_lock = threading.Lock()
        self._init_count = {}
        
    def prevent_duplicate_init(self, component_name: str) -> bool:
        """중복 초기화 방지"""
        with self._initialization_lock:
            if component_name in self._initialized_components:
                self._init_count[component_name] = self._init_count.get(component_name, 0) + 1
                return True
            
            self._initialized_components.add(component_name)
            self._init_count[component_name] = 1
            return False


# 전역 초기화 추적기
_naver_category_tracker = InitializationTracker()


class NaverCategoryManager(metaclass=SingletonMeta):
    """네이버 카테고리 통합 관리 클래스 - 안전한 싱글톤"""
    
    def __init__(self, api_client=None, data_saver=None, config_path: Optional[str] = None):
        """
        네이버 카테고리 관리자 초기화 - 안전한 중복 방지
        
        Args:
            api_client: 네이버 API 클라이언트 객체
            data_saver: 네이버 저장 객체
            config_path (Optional[str]): 설정 파일 경로
        """
        # 중복 초기화 방지
        if _naver_category_tracker.prevent_duplicate_init("NaverCategoryManager_init"):
            print("[SKIP] NaverCategoryManager 이미 초기화됨")
            return
        
        print("[INIT] NaverCategoryManager 첫 번째 초기화 시작")
        print("[SINGLETON] NaverCategoryManager 싱글톤 생성 중...")
        
        # 안전한 로거 초기화 (순환 참조 방지)
        try:
            import logging
            self.logger = logging.getLogger("NaverCategoryManager")
            print("[SUCCESS] NaverCategoryManager logger 초기화 성공")
        except Exception as e:
            self.logger = None
            print(f"[WARNING] Logger 초기화 실패: {e}")
        
        # 경로 관리자 초기화
        try:
            from utils.common.path_manager import get_path_manager
            self.path_manager = get_path_manager()
            print("[SUCCESS] PathManager 연결 성공")
        except Exception as e:
            self.path_manager = None
            print(f"[WARNING] PathManager 연결 실패: {e}")
        
        # 프로젝트 루트 경로 설정
        # __file__이 D:\구매대행분석\src\collectors\base_collectors\naver\modules\category\naver_category_manager.py일 때
        # deployment_settings 필수 사용
        import sys
        if 'D:/구매대행분석' not in sys.path:
            sys.path.insert(0, 'D:/구매대행분석')
        from deployment_settings.settings import INSTALL_DIR
        self.project_root = str(INSTALL_DIR)
        print(f"[INFO] Project root: {self.project_root}")
        
        # 기본 설정
        self.api_client = api_client
        self.data_saver = data_saver
        self.config_path = config_path
        
        # 네이버 전용 설정
        self.settings = {
            "enabled": True,
            "cache_enabled": True,
            "features": {
                "subcategory_collection": True,
                "category_mapping": True,
                "search_optimization": True
            }
        }
        
        # 3층 구조의 핵심: 매핑 매니저 활용 (지연 임포트로 순환 참조 방지)
        self.mapping_manager = None
        self._mapping_manager_initialized = False
        
        # 네이버 전용 캐시 매니저 활용
        self.cache_manager = None
        self._cache_manager_initialized = False
        
        # 기본 상태 변수
        self.last_collect_time = None
        self.last_update_time = None
        self.is_dirty = False
        self.cache_ttl = 86400  # 24시간
        
        print("[SINGLETON] NaverCategoryManager 싱글톤 생성 완료")
    
    def _get_mapping_manager(self):
        """매핑 매니저 지연 초기화 (순환 참조 방지)"""
        if not self._mapping_manager_initialized:
            try:
                from ..mapping.mapping_manager import get_mapping_manager
                self.mapping_manager = get_mapping_manager()
                self._mapping_manager_initialized = True
                print("[SUCCESS] MappingManager 연결 성공")
            except Exception as e:
                self.mapping_manager = None
                print(f"[WARNING] MappingManager 연결 실패: {e}")
        return self.mapping_manager
    
    def _get_cache_manager(self):
        """네이버 전용 캐시 매니저 지연 초기화"""
        if not self._cache_manager_initialized:
            try:
                from .cache.naver_cache_manager import get_naver_cache_manager
                self.cache_manager = get_naver_cache_manager()
                self._cache_manager_initialized = True
                print("[SUCCESS] NaverCacheManager 연결 성공")
            except Exception as e:
                self.cache_manager = None
                print(f"[WARNING] NaverCacheManager 연결 실패: {e}")
        return self.cache_manager
    
    def _check_enabled_with_rate_limit(self) -> bool:
        """중복 로깅 없이 활성화 상태를 효율적으로 확인"""
        if not self.settings.get("enabled", False):
            if self.logger:
                self.logger.info("네이버 카테고리 기능이 비활성화되어 있습니다.")
            else:
                print("[INFO] 네이버 카테고리 기능이 비활성화되어 있습니다.")
            return False
        return True
    
    def search_categories(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        키워드로 카테고리 검색 - 3층 구조 활용
        
        Args:
            query (str): 검색어
            max_results (int): 최대 결과 수
            
        Returns:
            List[Dict]: 검색된 카테고리 목록
        """
        if not self._check_enabled_with_rate_limit():
            return []
        
        if not query:
            return []
        
        # 캐시에서 먼저 확인
        cache_manager = self._get_cache_manager()
        if cache_manager:
            cache_key = f"category_search_{query}_{max_results}"
            cached_result = cache_manager.get(cache_key, data_type="category", keyword=query)
            if cached_result:
                if self.logger:
                    self.logger.info(f"캐시에서 카테고리 검색 결과 반환: {query}")
                return cached_result
        
        # 기본 검색 구현
        if self.logger:
            self.logger.info(f"네이버 카테고리 검색: query={query}")
        else:
            print(f"[INFO] 네이버 카테고리 검색: query={query}")
        
        # 기본 결과 생성 (실제로는 API 호출)
        basic_results = []
        
        # 매핑 매니저를 통한 향상된 검색 결과
        mapping_manager = self._get_mapping_manager()
        if mapping_manager:
            try:
                # 매핑 매니저의 키워드 관련 카테고리 검색 활용
                enhanced_results = mapping_manager.get_categories_by_keyword(query, limit=max_results)
                if enhanced_results:
                    basic_results = enhanced_results
            except Exception as e:
                if self.logger:
                    self.logger.warning(f"매핑 매니저를 통한 검색 실패, 기본 검색 사용: {e}")
        
        # 결과를 캐시에 저장
        if cache_manager and basic_results:
            cache_manager.set(cache_key, basic_results, 
                            data_type="category", keyword=query, keyword_type="search")
        
        return basic_results
    
    def collect_categories(self, level: str = "all", include_hierarchy: bool = True) -> Dict:
        """
        카테고리 데이터 수집
        
        Args:
            level (str): 수집할 카테고리 레벨
            include_hierarchy (bool): 계층 구조 포함 여부
            
        Returns:
            Dict: 수집된 카테고리 데이터
        """
        if not self._check_enabled_with_rate_limit():
            return {}
        
        if self.logger:
            self.logger.info(f"네이버 카테고리 수집: level={level}")
        else:
            print(f"[INFO] 네이버 카테고리 수집: level={level}")
        
        try:
            # naver_categories.json 파일 로드
            # 프로젝트 루트에서 config/mapping/naver/naver_categories.json 경로 구성
            categories_file = os.path.join(self.project_root, 'config', 'mapping', 'naver', 'naver_categories.json')
            
            if not os.path.exists(categories_file):
                if self.logger:
                    self.logger.warning(f"카테고리 파일을 찾을 수 없습니다: {categories_file}")
                return self._get_default_response(level, include_hierarchy)
            
            # JSON 파일 읽기
            with open(categories_file, 'r', encoding='utf-8') as f:
                categories_data = json.load(f)
            
            # 카테고리 데이터 추출
            all_categories = []
            hierarchy = {}
            
            for main_name, main_info in categories_data.get('categories', {}).items():
                # 메인 카테고리 추가
                main_category = {
                    'id': main_info.get('naver_id', main_info.get('id')),
                    'name': main_name,
                    'level': 1,
                    'description': main_info.get('description', ''),
                    'enabled': main_info.get('enabled', True),
                    'priority': main_info.get('priority', 999),
                    'keywords': main_info.get('keywords', [])
                }
                
                # 레벨 필터링
                if level == 'all' or level == '1' or level == 1:
                    all_categories.append(main_category)
                
                # 계층 구조 구성
                if include_hierarchy:
                    hierarchy[main_info.get('naver_id')] = {
                        'name': main_name,
                        'level': 1,
                        'children': {}
                    }
                
                # 서브카테고리 처리
                if 'subcategories' in main_info:
                    for sub_name, sub_info in main_info['subcategories'].items():
                        sub_category = {
                            'id': sub_info.get('naver_id', sub_info.get('id')),
                            'name': sub_name,
                            'level': 2,
                            'parent_id': main_info.get('naver_id'),
                            'parent_name': main_name,
                            'keywords': sub_info.get('keywords', []),
                            'enabled': sub_info.get('enabled', True)
                        }
                        
                        # 레벨 필터링
                        if level == 'all' or level == '2' or level == 2:
                            all_categories.append(sub_category)
                        
                        # 계층 구조에 추가
                        if include_hierarchy and main_info.get('naver_id') in hierarchy:
                            hierarchy[main_info.get('naver_id')]['children'][sub_info.get('naver_id')] = {
                                'name': sub_name,
                                'level': 2,
                                'parent': main_name
                            }
            
            # 결과 구성
            result = {
                "categories": all_categories,
                "total_count": len(all_categories),
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "level": level,
                    "include_hierarchy": include_hierarchy,
                    "platform": "naver",
                    "source": "naver_categories.json",
                    "version": categories_data.get('version', '1.0.0')
                }
            }
            
            # 계층 구조 추가
            if include_hierarchy:
                result["hierarchy"] = hierarchy
                result["metadata"]["main_categories"] = len([c for c in all_categories if c.get('level') == 1])
                result["metadata"]["sub_categories"] = len([c for c in all_categories if c.get('level') == 2])
            
            # 캐시에 저장
            cache_manager = self._get_cache_manager()
            if cache_manager:
                cache_key = f"categories_collection_{level}_{include_hierarchy}"
                cache_manager.set(cache_key, result, data_type="category", ttl=self.cache_ttl)
            
            if self.logger:
                self.logger.info(f"카테고리 수집 완료: {result['total_count']}개 카테고리")
            
            return result
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"카테고리 수집 중 오류 발생: {str(e)}")
            else:
                print(f"[ERROR] 카테고리 수집 중 오류 발생: {str(e)}")
            
            return self._get_default_response(level, include_hierarchy)
    
    def _get_default_response(self, level: str, include_hierarchy: bool) -> Dict:
        """기본 응답 생성"""
        return {
            "categories": [],
            "total_count": 0,
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                "level": level,
                "include_hierarchy": include_hierarchy,
                "platform": "naver",
                "error": "Failed to load categories"
            }
        }
    
    def get_category_by_id(self, category_id: str) -> Optional[Dict]:
        """
        ID로 카테고리 정보 조회 - 3층 구조 활용
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            Optional[Dict]: 카테고리 정보
        """
        if not self._check_enabled_with_rate_limit():
            return None

        # 캐시에서 먼저 확인
        cache_manager = self._get_cache_manager()
        if cache_manager:
            cached_result = cache_manager.get(f"category_{category_id}", 
                                            data_type="category", category_id=category_id)
            if cached_result:
                if self.logger:
                    self.logger.info(f"캐시에서 카테고리 정보 반환: {category_id}")
                return cached_result

        try:
            # 설정 파일에서 카테고리 정보 로드
            categories_path = os.path.join(self.project_root, 'config', 'mapping', 'naver', 'naver_categories.json')
            if os.path.exists(categories_path):
                with open(categories_path, 'r', encoding='utf-8') as f:
                    categories_data = json.load(f)
                    
                # 카테고리 ID로 검색
                category_info = None
                for main_name, main_info in categories_data.get('categories', {}).items():
                    if main_info.get('naver_id') == category_id:
                        category_info = {
                            'id': category_id,
                            'name': main_name,
                            'type': 'main',
                            'data': main_info
                        }
                        break
                    
                    # 하위 카테고리에서도 검색
                    if 'subcategories' in main_info:
                        for sub_name, sub_info in main_info['subcategories'].items():
                            if sub_info.get('naver_id') == category_id:
                                category_info = {
                                    'id': category_id,
                                    'name': sub_name,
                                    'type': 'sub',
                                    'parent': main_name,
                                    'data': sub_info
                                }
                                break
                        if category_info:
                            break
                
                # 매핑 매니저를 통한 메타데이터 추가
                if category_info:
                    mapping_manager = self._get_mapping_manager()
                    if mapping_manager:
                        try:
                            enhanced_info = mapping_manager.get_category_with_metadata(
                                category_id, category_info)
                            if enhanced_info:
                                category_info = enhanced_info
                        except Exception as e:
                            if self.logger:
                                self.logger.warning(f"매핑 매니저를 통한 메타데이터 추가 실패: {e}")
                    
                    # 결과를 캐시에 저장
                    if cache_manager:
                        cache_manager.set(f"category_{category_id}", category_info,
                                        data_type="category", category_id=category_id)
                
                return category_info
                                
        except Exception as e:
            if self.logger:
                self.logger.error(f"카테고리 조회 중 오류: {e}")
            else:
                print(f"[ERROR] 카테고리 조회 중 오류: {e}")
        
        return None
    
    def get_category(self, category_id: str) -> Optional[Dict]:
        """
        ID로 카테고리 정보 조회 (get_category_by_id의 별칭)
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            Optional[Dict]: 카테고리 정보
        """
        return self.get_category_by_id(category_id)
    
    def get_category(self, category_id: str) -> Optional[Dict]:
        """
        ID로 카테고리 정보 조회 (매핑 매니저에서 호출)
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            Optional[Dict]: 카테고리 정보
        """
        if not self._check_enabled_with_rate_limit():
            return None

        # 기본 카테고리 정보 반환 (실제로는 설정 파일에서 로드해야 함)
        return {
            "id": category_id,
            "name": f"카테고리_{category_id}",
            "level": 1,
            "platform": "naver",
            "confidence": 0.8
        }
        """
        카테고리 기반 검색 최적화 매개변수 생성
        
        Args:
            query (str): 검색어
            category_id (Optional[str]): 카테고리 ID
            
        Returns:
            Dict: 최적화된 검색 매개변수
        """
        if not self._check_enabled_with_rate_limit():
            return {"query": query}
        
        if self.logger:
            self.logger.info(f"네이버 검색 최적화: query={query}, category_id={category_id}")
        else:
            print(f"[INFO] 네이버 검색 최적화: query={query}, category_id={category_id}")
        
        # 기본 구현
        return {
            "query": query,
            "platform": "naver",
            "category_id": category_id
        }


# 전역 싱글톤 접근 함수
_naver_category_manager_instance = None
_naver_category_manager_lock = threading.Lock()

def get_naver_category_manager(api_client=None, data_saver=None, config_path: Optional[str] = None) -> NaverCategoryManager:
    """
    NaverCategoryManager 싱글톤 인스턴스를 반환합니다.
    
    Args:
        api_client: 네이버 API 클라이언트 객체
        data_saver: 네이버 저장 객체
        config_path: 설정 파일 경로
        
    Returns:
        NaverCategoryManager: 싱글톤 인스턴스
    """
    global _naver_category_manager_instance
    
    if _naver_category_manager_instance is None:
        with _naver_category_manager_lock:
            if _naver_category_manager_instance is None:
                print("[INIT] NaverCategoryManager 전역 싱글톤 생성")
                _naver_category_manager_instance = NaverCategoryManager(api_client, data_saver, config_path)
    
    return _naver_category_manager_instance
