"""
가격대 매핑 모듈

네이버 카테고리별 가격대 정보 매핑을 제공합니다.
naver_price_ranges.json 파일의 정보를 활용하여 카테고리별 가격 범위, 가격 등급, 가격 추세 등의 정보를 제공합니다.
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

class PriceRangeMapper:
    """카테고리별 가격대 정보 매핑을 제공하는 클래스
    
    naver_price_ranges.json 파일을 사용하여 카테고리별 가격 범위, 가격 등급 등의 정보를 제공합니다.
    
    Attributes:
        logger (logging.Logger): 로깅을 위한 로거
        path_manager: 경로 관리자
        config (Dict): 가격대 설정 데이터
        cache: 가격대 정보 캐시
        last_loaded_timestamp (float): 마지막 설정 로드 시간
        config_path (str): 설정 파일 경로
    """
    
    def __init__(self):
        """PriceRangeMapper 초기화"""
        self.logger = get_logger("naver_price_range_mapper")
        self.path_manager = get_path_manager()
        
        # 설정 파일 경로
        self.config_path = self.path_manager.get_path('mapping_naver_price_ranges')
        
        # 설정 로드
        self.config = self._load_config()
        self.last_loaded_timestamp = time.time()
        
        # 캐시 초기화
        self.cache = get_mapping_cache("price_range_mapper", max_size=500, ttl_seconds=3600)
        
        # 카테고리 목록
        categories = list(self.config.get('category_price_mappings', {}).keys())
        
        self.logger.info(f"네이버 가격대 매퍼 초기화 완료: {len(categories)}개 카테고리 로드")
    
    def get_price_range(self, category_id: str) -> Dict[str, Any]:
        """카테고리 가격 범위 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Dict[str, Any]: 가격 범위 정보
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 캐시 키 생성
        cache_key = f"price_range_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 가격 범위 정보 사용: {category_id}")
            return cached_result
        
        # 카테고리 매핑
        category_name = self._map_category_id_to_name(category_id)
        
        # 가격 범위 정보 가져오기
        price_range_info = None
        
        if category_name and category_name in self.config.get('category_price_mappings', {}):
            price_info = copy.deepcopy(self.config['category_price_mappings'][category_name])
            
            # 가격 카테고리 확장
            price_category = price_info.get('price_category')
            if price_category and price_category in self.config.get('price_ranges', {}):
                price_info['price_category_info'] = copy.deepcopy(self.config['price_ranges'][price_category])
                
            price_range_info = price_info
        else:
            # 유사 카테고리 검색
            similar_category = self._find_similar_category(category_id)
            if similar_category and similar_category in self.config.get('category_price_mappings', {}):
                price_info = copy.deepcopy(self.config['category_price_mappings'][similar_category])
                
                # 가격 카테고리 확장
                price_category = price_info.get('price_category')
                if price_category and price_category in self.config.get('price_ranges', {}):
                    price_info['price_category_info'] = copy.deepcopy(self.config['price_ranges'][price_category])
                    
                price_range_info = price_info
                self.logger.info(f"유사 카테고리({similar_category})의 가격 범위 정보 사용: {category_id}")
        
        # 가격 범위 정보가 없는 경우 기본 정보 사용
        if not price_range_info:
            self.logger.warning(f"카테고리 {category_id}의 가격 범위 정보 없음, 기본 정보 사용")
            
            # 기본 중가 카테고리 정보
            price_category_info = copy.deepcopy(self.config['price_ranges'].get('중가', {
                "range": "₩50,001~₩200,000",
                "min": 50001,
                "max": 200000,
                "display_name": "5만원~20만원",
                "api_parameter": "50001:200000"
            }))
            
            price_range_info = {
                "price_category": "중가",
                "price_category_info": price_category_info,
                "typical_range": {
                    "min": 50001,
                    "max": 200000,
                    "median": 100000
                },
                "sub_ranges": {
                    "보급형": {
                        "range": "₩50,001~₩80,000",
                        "min": 50001,
                        "max": 80000
                    },
                    "중급형": {
                        "range": "₩80,001~₩150,000",
                        "min": 80001,
                        "max": 150000
                    },
                    "프리미엄": {
                        "range": "₩150,001~₩200,000",
                        "min": 150001,
                        "max": 200000
                    }
                },
                "trending": "안정"
            }
        
        # 카테고리 ID 정보 추가
        price_range_info['category_id'] = category_id
        
        # API 파라미터 정보 추가
        if 'price_category_info' in price_range_info and 'api_parameter' in price_range_info['price_category_info']:
            price_range_info['api_parameter'] = price_range_info['price_category_info']['api_parameter']
        else:
            # 일반적인 범위에서 API 파라미터 생성
            typical_range = price_range_info.get('typical_range', {})
            min_price = typical_range.get('min', 0)
            max_price = typical_range.get('max', '')
            price_range_info['api_parameter'] = f"{min_price}:{max_price}"
        
        # 결과 캐싱
        self.cache.set(cache_key, price_range_info)
        
        self.logger.info(f"카테고리 {category_id}의 가격 범위 정보 제공 완료")
        return price_range_info
    
    def classify_price_tier(self, category_id: str, price: Union[int, float, str]) -> str:
        """가격을 등급으로 분류
        
        Args:
            category_id (str): 네이버 카테고리 ID
            price (Union[int, float, str]): 가격 (숫자 또는 문자열)
            
        Returns:
            str: 가격 등급 (보급형, 중급형, 프리미엄)
        """
        # 가격을 숫자로 변환
        if isinstance(price, str):
            try:
                price = float(price.replace(',', '').replace('₩', ''))
            except ValueError:
                self.logger.warning(f"잘못된 가격 형식: {price}")
                return "알 수 없음"
        
        # 가격 범위 정보 가져오기
        price_range_info = self.get_price_range(category_id)
        
        # 서브 범위 확인
        sub_ranges = price_range_info.get('sub_ranges', {})
        
        for tier, range_info in sub_ranges.items():
            min_price = range_info.get('min', 0)
            max_price = range_info.get('max')
            
            if max_price is None:  # 상한 없음
                if price >= min_price:
                    return tier
            else:
                if min_price <= price <= max_price:
                    return tier
        
        # 범위를 벗어난 경우
        if price < price_range_info.get('typical_range', {}).get('min', 0):
            return "매우 저가"
        else:
            return "매우 고가"
    
    def get_price_trend(self, category_id: str) -> str:
        """가격 추세 정보 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            str: 가격 추세 (상승, 하락, 안정)
        """
        # 가격 범위 정보 가져오기
        price_range_info = self.get_price_range(category_id)
        
        # 추세 정보 반환
        return price_range_info.get('trending', '안정')
    
    def get_min_max_price(self, category_id: str) -> Tuple[Optional[int], Optional[int]]:
        """최소/최대 가격 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Tuple[Optional[int], Optional[int]]: (최소 가격, 최대 가격) 튜플
        """
        # 가격 범위 정보 가져오기
        price_range_info = self.get_price_range(category_id)
        
        # 일반적인 범위에서 최소/최대 가격 추출
        typical_range = price_range_info.get('typical_range', {})
        min_price = typical_range.get('min')
        max_price = typical_range.get('max')
        
        return (min_price, max_price)
    
    def get_api_price_filter(self, category_id: str) -> str:
        """API 가격 필터 파라미터 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            str: API 가격 필터 파라미터
        """
        # 가격 범위 정보 가져오기
        price_range_info = self.get_price_range(category_id)
        
        # API 파라미터 반환
        return price_range_info.get('api_parameter', '')
    
    def get_price_filter_format(self) -> str:
        """가격 필터 형식 조회
        
        Returns:
            str: 가격 필터 형식
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 네이버 특화 정보에서 가격 필터 형식 가져오기
        naver_specific = self.config.get('naver_specific', {})
        return naver_specific.get('price_filter_format', 'minPrice:maxPrice')
    
    def get_price_ranges(self) -> Dict[str, Dict[str, Any]]:
        """가격 범위 목록 조회
        
        Returns:
            Dict[str, Dict[str, Any]]: 가격 범위 목록
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 가격 범위 목록 반환
        return copy.deepcopy(self.config.get('price_ranges', {}))
    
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
            
            self.logger.info("가격대 매퍼 설정 다시 로드 완료")
            return True
        except Exception as e:
            self.logger.error(f"가격대 매퍼 설정 다시 로드 실패: {str(e)}")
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
            self.logger.error(f"가격대 설정 파일 로드 오류: {str(e)}")
            # 기본 설정 반환
            return {
                "version": "0.0.0",
                "price_ranges": {
                    "저가": {
                        "range": "₩0~₩50,000",
                        "min": 0,
                        "max": 50000,
                        "display_name": "5만원 이하",
                        "api_parameter": "0:50000"
                    },
                    "중가": {
                        "range": "₩50,001~₩200,000",
                        "min": 50001,
                        "max": 200000,
                        "display_name": "5만원~20만원",
                        "api_parameter": "50001:200000"
                    },
                    "고가": {
                        "range": "₩200,001~",
                        "min": 200001,
                        "max": None,
                        "display_name": "20만원 이상",
                        "api_parameter": "200001:"
                    }
                },
                "category_price_mappings": {},
                "naver_specific": {
                    "price_filter_format": "minPrice:maxPrice",
                    "unlimited_max": "",
                    "api_price_parameters": {
                        "lprice": "최저가",
                        "hprice": "최고가"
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
    
    def _map_category_id_to_name(self, category_id: str) -> Optional[str]:
        """카테고리 ID를 이름으로 매핑
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Optional[str]: 카테고리 이름 또는 없는 경우 None
        """
        # 캐시 키 생성
        cache_key = f"category_name_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            return cached_result
        
        # ID 매핑 테이블
        id_to_name_map = {
            # 예시: 네이버 카테고리 ID -> 가격 범위 카테고리 이름
            '50000003_smartphones': '스마트폰',  # 스마트폰
            '50000003_audio': '이어폰',  # 오디오
            '50000003_laptops': '노트북',  # 노트북
            '50000000_tops': '의류',  # 의류
            '50000002_makeup': '화장품',  # 화장품
            '50000004': '가전제품',  # 가구/인테리어
            '50000004_refrigerators': '가전제품',  # 냉장고
            '50000004_tvs': '가전제품',  # TV
        }
        
        # 직접 매핑
        if category_id in id_to_name_map:
            name = id_to_name_map[category_id]
            self.cache.set(cache_key, name)
            return name
        
        # 매핑 실패
        self.cache.set(cache_key, None)
        return None
    
    def _find_similar_category(self, category_id: str) -> Optional[str]:
        """유사 카테고리 검색
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Optional[str]: 유사 카테고리 이름 또는 없는 경우 None
        """
        # 캐시 키 생성
        cache_key = f"similar_category_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            return cached_result
        
        # 카테고리 ID에서 키워드 추출
        keywords = self._extract_keywords_from_id(category_id)
        
        if not keywords:
            self.cache.set(cache_key, None)
            return None
        
        # 카테고리별 키워드 인덱스 구축
        category_keywords = {}
        for cat_name in self.config.get('category_price_mappings', {}):
            cat_keywords = set(cat_name.lower().split())
            category_keywords[cat_name] = cat_keywords
        
        # 대분류 추론
        main_category = None
        if category_id.startswith('50000003'):
            # 디지털/가전
            main_category = '가전제품'
            if 'phone' in keywords or 'smart' in keywords:
                main_category = '스마트폰'
            elif 'ear' in keywords or 'audio' in keywords:
                main_category = '이어폰'
            elif 'laptop' in keywords or 'notebook' in keywords:
                main_category = '노트북'
        elif category_id.startswith('50000000') or category_id.startswith('50000001'):
            # 패션
            main_category = '의류'
        elif category_id.startswith('50000002'):
            # 뷰티
            main_category = '화장품'
        
        # 유효한 대분류이면 반환
        if main_category and main_category in self.config.get('category_price_mappings', {}):
            self.cache.set(cache_key, main_category)
            return main_category
        
        # 키워드 기반 가장 유사한 카테고리 찾기
        max_similarity = 0
        most_similar_category = None
        
        for cat_name, cat_keywords in category_keywords.items():
            # 교집합 크기 계산
            intersection = len(keywords.intersection(cat_keywords))
            if intersection > 0 and intersection > max_similarity:
                max_similarity = intersection
                most_similar_category = cat_name
        
        # 결과 캐싱
        self.cache.set(cache_key, most_similar_category)
        
        return most_similar_category
    
    def _extract_keywords_from_id(self, category_id: str) -> set:
        """카테고리 ID에서 키워드 추출
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            set: 추출된 키워드 집합
        """
        # 숫자 제거 및 언더스코어 분리
        parts = category_id.replace('_', ' ').lower()
        parts = ''.join([c if not c.isdigit() else ' ' for c in parts])
        
        # 단어 분리 및 중복 제거
        return set(parts.split())

# 싱글톤 인스턴스
_mapper_instance = None

def get_price_range_mapper() -> PriceRangeMapper:
    """PriceRangeMapper 싱글톤 인스턴스 반환
    
    Returns:
        PriceRangeMapper: 가격대 매퍼 인스턴스
    """
    global _mapper_instance
    if _mapper_instance is None:
        _mapper_instance = PriceRangeMapper()
    return _mapper_instance
