"""
검색 설정 제공 모듈

네이버 카테고리별 최적화된 검색 설정을 제공합니다.
naver_search_config.json 파일의 정보를 활용하여 API 요청 파라미터, 정렬 방식, 필터 등의 설정을 제공합니다.
"""

import os
import time
import copy
from typing import Dict, List, Optional, Any, Tuple, Union

# 공통 유틸리티 임포트
from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager
# from utils.common.config_loader import load_config  # archived - use PathManager instead

# 매핑 유틸리티 임포트
from .utils.mapping_cache import get_mapping_cache

class SearchConfigProvider:
    """카테고리별 최적화된 검색 설정을 제공하는 클래스
    
    naver_search_config.json 파일을 사용하여 카테고리별 최적화된 검색 설정을 제공합니다.
    
    Attributes:
        logger (logging.Logger): 로깅을 위한 로거
        path_manager: 경로 관리자
        config (Dict): 검색 설정 데이터
        cache: 검색 설정 캐시
        last_loaded_timestamp (float): 마지막 설정 로드 시간
        config_path (str): 설정 파일 경로
    """
    
    def __init__(self):
        """SearchConfigProvider 초기화"""
        self.logger = get_logger("naver_search_config_provider")
        self.path_manager = get_path_manager()
        
        # 설정 파일 경로
        self.config_path = self.path_manager.get_path('mapping_naver_search_config')
        
        # 설정 로드
        self.config = self._load_config()
        self.last_loaded_timestamp = time.time()
        
        # 캐시 초기화
        self.cache = get_mapping_cache("search_config_provider", max_size=500, ttl_seconds=3600)
        
        # 검색 유형 목록
        search_types = list(self.config.get('search_types', {}).keys())
        
        self.logger.info(f"네이버 검색 설정 제공자 초기화 완료: {len(search_types)}개 검색 유형 로드")
    
    def get_search_config(self, category_id: str) -> Dict[str, Any]:
        """카테고리 검색 설정 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Dict[str, Any]: 검색 설정
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 캐시 키 생성
        cache_key = f"search_config_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 검색 설정 사용: {category_id}")
            return cached_result
        
        # 카테고리 ID에서 대분류 추출
        main_category = self._extract_main_category(category_id)
        
        # 검색 유형 매핑
        search_type = self._map_category_to_search_type(main_category)
        
        # 검색 유형에 해당하는 설정 가져오기
        if search_type and search_type in self.config.get('search_types', {}):
            search_config = copy.deepcopy(self.config['search_types'][search_type])
        else:
            # 기본 설정 사용
            search_config = copy.deepcopy(self.config.get('global_settings', {}))
            self.logger.warning(f"카테고리 {category_id}에 대한 특화된 검색 설정 없음, 기본 설정 사용")
        
        # 카테고리 ID 추가
        search_config['category_id'] = category_id
        search_config['search_type'] = search_type
        
        # 결과 캐싱
        self.cache.set(cache_key, search_config)
        
        self.logger.info(f"카테고리 {category_id}의 검색 설정 제공 완료: {search_type}")
        return search_config
    
    def get_api_parameters(self, category_id: str, override_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """API 요청 파라미터 구성
        
        Args:
            category_id (str): 네이버 카테고리 ID
            override_params (Optional[Dict[str, Any]], optional): 재정의할 파라미터. 기본값은 None.
            
        Returns:
            Dict[str, Any]: API 요청 파라미터
        """
        # 검색 설정 가져오기
        search_config = self.get_search_config(category_id)
        
        # API 파라미터 기본값 (search_config에서 가져옴)
        if 'api_parameters' in search_config:
            api_params = copy.deepcopy(search_config['api_parameters'])
        else:
            # 기본 API 파라미터
            api_params = {
                'pageable': True,
                'display': 20,
                'start': 1,
                'sort': 'sim',
                'filter': ''
            }
        
        # 오버라이드 파라미터 적용
        if override_params:
            api_params.update(override_params)
        
        # 카테고리 ID 추가 (필요한 경우)
        if 'category_id' not in api_params and self._is_valid_category_id(category_id):
            api_params['category_id'] = category_id
        
        return api_params
    
    def get_sort_option(self, category_id: str) -> str:
        """최적 정렬 옵션 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            str: 정렬 옵션 (sim, date, asc, dsc 등)
        """
        search_config = self.get_search_config(category_id)
        return search_config.get('sort', 'sim')
    
    def get_item_count(self, category_id: str) -> int:
        """최적 표시 개수 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            int: 표시 개수
        """
        search_config = self.get_search_config(category_id)
        return search_config.get('item_count', 20)
    
    def get_demographics_filter(self, category_id: str) -> Dict[str, Any]:
        """인구통계 필터 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Dict[str, Any]: 인구통계 필터 설정
        """
        search_config = self.get_search_config(category_id)
        return search_config.get('demographics', {})
    
    def get_advanced_options(self, category_id: str) -> Dict[str, Any]:
        """고급 검색 옵션 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Dict[str, Any]: 고급 검색 옵션
        """
        search_config = self.get_search_config(category_id)
        return search_config.get('advanced_options', {})
    
    def get_filter_options(self) -> Dict[str, str]:
        """필터 옵션 목록 조회
        
        Returns:
            Dict[str, str]: 필터 옵션 목록 (코드, 설명)
        """
        naver_specific = self.config.get('naver_specific', {})
        return naver_specific.get('filters', {})
    
    def get_sort_options(self) -> Dict[str, str]:
        """정렬 옵션 목록 조회
        
        Returns:
            Dict[str, str]: 정렬 옵션 목록 (코드, 설명)
        """
        naver_specific = self.config.get('naver_specific', {})
        return naver_specific.get('sorts', {})
    
    def reload_config(self) -> bool:
        """설정 파일 다시 로드
        
        Returns:
            bool: 다시 로드 성공 여부
        """
        try:
            self.config = self._load_config()
            self.last_loaded_timestamp = time.time()
            
            # 캐시 초기화
            self.cache.clear()
            
            self.logger.info("검색 설정 다시 로드 완료")
            return True
        except Exception as e:
            self.logger.error(f"검색 설정 다시 로드 실패: {str(e)}")
            return False
    
    def _load_config(self) -> Dict[str, Any]:
        """설정 파일 로드
        
        Returns:
            Dict[str, Any]: 설정 데이터
        """
        try:
            # 공통 config_loader 사용
            return load_config(self.config_path)
        except Exception as e:
            self.logger.error(f"검색 설정 파일 로드 오류: {str(e)}")
            # 기본 설정 반환
            return {
                "version": "0.0.0",
                "search_types": {},
                "global_settings": {
                    "default_sort": "sim",
                    "default_filter": "",
                    "default_item_count": 20,
                    "max_item_count": 100
                },
                "naver_specific": {
                    "sorts": {
                        "sim": "정확도순",
                        "date": "날짜순",
                        "asc": "가격오름차순",
                        "dsc": "가격내림차순"
                    },
                    "filters": {
                        "naverpay": "네이버페이 가능 상품만 조회",
                        "discount": "할인상품만 조회",
                        "fee": "무료배송 상품만 조회"
                    }
                }
            }
    
    def _reload_if_changed(self) -> bool:
        """설정 파일 변경 시 다시 로드
        
        Returns:
            bool: 다시 로드 여부
        """
        try:
            current_timestamp = os.path.getmtime(self.config_path)
            if current_timestamp > self.last_loaded_timestamp:
                return self.reload_config()
            return False
        except Exception as e:
            self.logger.error(f"설정 파일 변경 감지 오류: {str(e)}")
            return False
    
    def _extract_main_category(self, category_id: str) -> str:
        """카테고리 ID에서 대분류 추출
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            str: 대분류 ID 또는 원본 카테고리 ID
        """
        # 카테고리 ID 형식: 'parent_child' 또는 'parent'
        parts = category_id.split('_', 1)
        return parts[0]
    
    def _map_category_to_search_type(self, category_id: str) -> Optional[str]:
        """카테고리 ID를 검색 유형으로 매핑
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Optional[str]: 검색 유형 또는 없는 경우 None
        """
        # 카테고리 ID가 직접 검색 유형과 일치하는 경우
        if category_id in self.config.get('search_types', {}):
            return category_id
        
        # ID 매핑 테이블
        category_map = {
            # 예시: 네이버 카테고리 ID -> 검색 유형
            '50000003': '디지털',  # 디지털/가전
            '50000002': '화장품(여성용)',  # 뷰티/화장품
            '50000000': '패션',  # 패션/의류
            '50000001': '패션',  # 패션/잡화
            '50000004': '가전제품',  # 가구/인테리어
            '50000005': '공구',  # 공구
            '50000007': '생활용품'  # 생활용품
        }
        
        # 카테고리 매핑에서 검색 유형 찾기
        if category_id in category_map:
            return category_map[category_id]
        
        # 대분류 ID 기반 휴리스틱 매핑
        if category_id.startswith('5000000'):
            numeric_id = int(category_id)
            if 50000000 <= numeric_id < 50000001:
                return '패션'
            elif 50000001 <= numeric_id < 50000002:
                return '패션'
            elif 50000002 <= numeric_id < 50000003:
                return '화장품(여성용)'
            elif 50000003 <= numeric_id < 50000004:
                return '디지털'
            elif 50000004 <= numeric_id < 50000005:
                return '가전제품'
            elif 50000005 <= numeric_id < 50000006:
                return '공구'
            elif 50000007 <= numeric_id < 50000008:
                return '생활용품'
        
        # 매핑 실패
        self.logger.warning(f"카테고리 ID {category_id}에 대한 검색 유형 매핑 실패")
        return None
    
    def _is_valid_category_id(self, category_id: str) -> bool:
        """유효한 카테고리 ID인지 확인
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            bool: 유효한 카테고리 ID 여부
        """
        # 기본 형식 확인 (숫자 또는 숫자_텍스트)
        if not category_id:
            return False
            
        parts = category_id.split('_', 1)
        
        # 첫 부분은 숫자여야 함
        if not parts[0].isdigit():
            return False
            
        # 네이버 카테고리 ID 형식 (5000XXXX)
        if not parts[0].startswith('5000'):
            return False
            
        return True
