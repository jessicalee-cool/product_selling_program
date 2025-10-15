"""
검색 최적화 모듈

네이버 검색 최적화 설정 관리 및 검색 쿼리 최적화 기능을 제공합니다.
naver_search_optimization.json 파일의 정보를 활용하여 카테고리별 최적화된 검색 쿼리와 필터를 생성합니다.
"""

import os
import time
import re
from typing import Dict, List, Set, Optional, Any, Tuple, Union

# 공통 유틸리티 임포트
from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager
# from utils.common.config_loader import load_config  # archived - use PathManager instead

# 매핑 유틸리티 임포트
from .utils.mapping_cache import get_mapping_cache

class SearchOptimizer:
    """검색 최적화 설정 관리 클래스
    
    naver_search_optimization.json 파일을 사용하여 검색 쿼리 최적화 및 검색 구문 생성을 수행합니다.
    
    Attributes:
        logger (logging.Logger): 로깅을 위한 로거
        path_manager: 경로 관리자
        config (Dict): 검색 최적화 설정 데이터
        cache: 검색 최적화 결과 캐시
        last_loaded_timestamp (float): 마지막 설정 로드 시간
        config_path (str): 설정 파일 경로
    """
    
    def __init__(self):
        """SearchOptimizer 초기화"""
        self.logger = get_logger("naver_search_optimizer")
        self.path_manager = get_path_manager()
        
        # 설정 파일 경로
        self.config_path = self.path_manager.get_path('mapping_naver_search_optimization')
        
        # 설정 로드
        self.config = self._load_config()
        self.last_loaded_timestamp = time.time()
        
        # 캐시 초기화
        self.cache = get_mapping_cache("search_optimizer", max_size=500, ttl_seconds=3600)
        
        self.logger.info("네이버 검색 최적화 모듈 초기화 완료")
    
    def optimize_query(self, query: str, category_id: Optional[str] = None) -> str:
        """카테고리별 검색어 최적화
        
        Args:
            query (str): 원본 검색어
            category_id (Optional[str], optional): 네이버 카테고리 ID. 기본값은 None.
            
        Returns:
            str: 최적화된 검색어
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 쿼리 유효성 검증
        if not query or not query.strip():
            self.logger.warning("빈 검색어가 입력되었습니다.")
            return ""
        
        # 캐시 키 생성
        cache_key = f"optimize_query_{query}_{category_id or 'none'}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 최적화 검색어 사용: {query} → {cached_result}")
            return cached_result
        
        # 기본 전처리
        optimized_query = self._preprocess_query(query)
        
        # 카테고리별 최적화
        if category_id:
            optimized_query = self._apply_category_specific_optimization(optimized_query, category_id)
        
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
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        if not terms:
            self.logger.warning("검색어가 제공되지 않았습니다.")
            return ""
        
        # 기본 옵션 설정
        if options is None:
            options = {}
        
        # 캐시 키 생성
        cache_key = f"search_syntax_{','.join(terms)}_{str(options)}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 검색 구문 사용: {cached_result}")
            return cached_result
        
        # 공통 연산자 가져오기
        common_operators = self.config.get('common_operators', {})
        
        # 검색 구문 생성
        syntax_parts = []
        
        for term in terms:
            term = term.strip()
            if not term:
                continue
                
            # 연산자 적용
            if options.get('exact_match'):
                term = common_operators.get('exact_match', '"{}"').format(term)
            elif options.get('exclude'):
                term = common_operators.get('exclude', '-{}').format(term)
            elif options.get('must_include'):
                term = common_operators.get('must_include', '+{}').format(term)
                
            syntax_parts.append(term)
        
        # 추가 연산자 적용
        if options.get('title_search') and syntax_parts:
            title_operator = common_operators.get('title_search', 'intitle:{}')
            syntax_parts[0] = title_operator.format(syntax_parts[0])
        
        # 결합
        search_syntax = ' '.join(syntax_parts)
        
        # 결과 캐싱
        self.cache.set(cache_key, search_syntax)
        
        self.logger.info(f"검색 구문 생성 완료: {search_syntax}")
        return search_syntax
    
    def apply_filters(self, results: List[Dict[str, Any]], category_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """검색 결과 필터링
        
        Args:
            results (List[Dict[str, Any]]): 원본 검색 결과
            category_id (Optional[str], optional): 네이버 카테고리 ID. 기본값은 None.
            
        Returns:
            List[Dict[str, Any]]: 필터링된 검색 결과
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        if not results:
            return []
        
        # 제외 규칙 가져오기
        exclusion_rules = self.get_exclusion_rules(category_id)
        
        # 필터링된 결과
        filtered_results = []
        
        for item in results:
            # 제외 여부 확인
            if self._should_exclude(item, exclusion_rules):
                self.logger.debug(f"검색 결과 항목 제외: {item.get('title', '제목 없음')}")
                continue
                
            # 결과 추가
            filtered_results.append(item)
        
        self.logger.info(f"검색 결과 필터링 완료: {len(results)}개 → {len(filtered_results)}개")
        return filtered_results
    
    def get_exclusion_rules(self, category_id: Optional[str] = None) -> Dict[str, Any]:
        """제외 규칙 조회
        
        Args:
            category_id (Optional[str], optional): 네이버 카테고리 ID. 기본값은 None.
            
        Returns:
            Dict[str, Any]: 제외 규칙
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 캐시 키 생성
        cache_key = f"exclusion_rules_{category_id or 'global'}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            return cached_result
        
        # 전역 제외 규칙
        exclusion_rules = self.config.get('global_exclusion_rules', {})
        
        # 카테고리별 제외 규칙
        if category_id:
            category_exclusions = self._get_category_exclusion_rules(category_id)
            if category_exclusions:
                # 카테고리별 규칙으로 전역 규칙 확장
                for key, value in category_exclusions.items():
                    if key in exclusion_rules and isinstance(exclusion_rules[key], list):
                        # 리스트인 경우 확장
                        exclusion_rules[key] = list(set(exclusion_rules[key] + value))
                    else:
                        # 기타 경우 대체
                        exclusion_rules[key] = value
        
        # 결과 캐싱
        self.cache.set(cache_key, exclusion_rules)
        
        return exclusion_rules
    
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
            
            self.logger.info("검색 최적화 설정 다시 로드 완료")
            return True
        except Exception as e:
            self.logger.error(f"검색 최적화 설정 다시 로드 실패: {str(e)}")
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
            self.logger.error(f"검색 최적화 설정 파일 로드 오류: {str(e)}")
            # 기본 설정 반환
            return {
                "version": "0.0.0",
                "common_operators": {
                    "exact_match": "\"{}\"",
                    "exclude": "-{}",
                    "must_include": "+{}",
                    "title_search": "intitle:{}"
                },
                "global_exclusion_rules": {
                    "title_exclusions": ["중고", "리퍼", "가품", "모조품"],
                    "price_range": {
                        "min": 1000,
                        "max": 10000000
                    }
                },
                "category_exclusion_rules": {}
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
    
    def _preprocess_query(self, query: str) -> str:
        """검색어 전처리
        
        Args:
            query (str): 원본 검색어
            
        Returns:
            str: 전처리된 검색어
        """
        # 기본 정규화
        normalized = query.strip()
        
        # 특수문자 처리 (특수 연산자 제외)
        # - 검색 연산자로 사용되는 문자: ", +, -, ( ) 등은 유지
        # - 기타 특수문자는 공백으로 대체
        normalized = re.sub(r'[^\w\s\"\+\-\(\)\:\.]', ' ', normalized)
        
        # 연속된 공백 제거
        normalized = re.sub(r'\s+', ' ', normalized)
        
        # 검색 금지어 처리
        stopwords = self.config.get('stopwords', [])
        if stopwords:
            pattern = r'\b(' + '|'.join(re.escape(word) for word in stopwords) + r')\b'
            normalized = re.sub(pattern, '', normalized, flags=re.IGNORECASE)
            normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized
    
    def _apply_category_specific_optimization(self, query: str, category_id: str) -> str:
        """카테고리별 최적화 적용
        
        Args:
            query (str): 전처리된 검색어
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            str: 카테고리별 최적화된 검색어
        """
        # 카테고리별 최적화 설정 가져오기
        category_settings = self._get_category_optimization_settings(category_id)
        if not category_settings:
            return query
        
        optimized_query = query
        
        # 키워드 가중치 적용
        if 'keyword_weights' in category_settings:
            # 가중치가 높은 키워드는 강조 또는 중복 (예: +키워드 또는 키워드 키워드)
            for keyword, weight in category_settings['keyword_weights'].items():
                if weight > 0.8:
                    # 키워드가 이미 쿼리에 있는 경우에만 처리
                    pattern = r'\b' + re.escape(keyword) + r'\b'
                    if re.search(pattern, optimized_query, re.IGNORECASE):
                        # 높은 가중치: 강조 추가 (+)
                        replacement = f"+{keyword}"
                        optimized_query = re.sub(pattern, replacement, optimized_query, flags=re.IGNORECASE)
        
        # 자동 확장 용어 추가
        if 'auto_expand_terms' in category_settings:
            expand_terms = category_settings['auto_expand_terms']
            if expand_terms:
                # 검색어에 자동 확장 용어 추가
                optimized_query = f"{optimized_query} {' '.join(expand_terms)}"
        
        # 제외 용어 추가
        if 'auto_exclude_terms' in category_settings:
            exclude_terms = category_settings['auto_exclude_terms']
            if exclude_terms:
                # 검색어에 제외 용어 추가
                exclude_part = ' '.join([f"-{term}" for term in exclude_terms])
                optimized_query = f"{optimized_query} {exclude_part}"
        
        return optimized_query
    
    def _get_category_optimization_settings(self, category_id: str) -> Dict[str, Any]:
        """카테고리별 최적화 설정 가져오기
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Dict[str, Any]: 카테고리별 최적화 설정
        """
        category_settings = self.config.get('category_optimization', {})
        
        # 카테고리 ID에서 대분류 추출
        main_category = self._extract_main_category(category_id)
        
        # 정확한 카테고리 ID 매치
        if category_id in category_settings:
            return category_settings[category_id]
        
        # 대분류 매치
        if main_category in category_settings:
            return category_settings[main_category]
        
        # 매핑 테이블 사용
        category_map = {
            # 예시: 네이버 카테고리 ID -> 설정 키
            '50000003': '디지털',  # 디지털/가전
            '50000002': '화장품',  # 뷰티/화장품
            '50000000': '패션',  # 패션/의류
            '50000001': '패션',  # 패션/잡화
            '50000004': '가구',  # 가구/인테리어
            '50000005': '공구',  # 공구
            '50000007': '생활용품'  # 생활용품
        }
        
        mapped_category = category_map.get(main_category)
        if mapped_category and mapped_category in category_settings:
            return category_settings[mapped_category]
        
        # 기본 설정
        return category_settings.get('default', {})
    
    def _get_category_exclusion_rules(self, category_id: str) -> Dict[str, Any]:
        """카테고리별 제외 규칙 가져오기
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Dict[str, Any]: 카테고리별 제외 규칙
        """
        category_rules = self.config.get('category_exclusion_rules', {})
        
        # 카테고리 ID에서 대분류 추출
        main_category = self._extract_main_category(category_id)
        
        # 정확한 카테고리 ID 매치
        if category_id in category_rules:
            return category_rules[category_id]
        
        # 대분류 매치
        if main_category in category_rules:
            return category_rules[main_category]
        
        # 매핑 테이블 사용
        category_map = {
            # 예시: 네이버 카테고리 ID -> 설정 키
            '50000003': '디지털',  # 디지털/가전
            '50000002': '화장품',  # 뷰티/화장품
            '50000000': '패션',  # 패션/의류
            '50000001': '패션',  # 패션/잡화
            '50000004': '가구',  # 가구/인테리어
            '50000005': '공구',  # 공구
            '50000007': '생활용품'  # 생활용품
        }
        
        mapped_category = category_map.get(main_category)
        if mapped_category and mapped_category in category_rules:
            return category_rules[mapped_category]
        
        # 기본 규칙
        return category_rules.get('default', {})
    
    def _extract_main_category(self, category_id: str) -> str:
        """카테고리 ID에서 대분류 추출
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            str: 대분류 ID
        """
        # 카테고리 ID 형식: 'parent_child' 또는 'parent'
        parts = category_id.split('_', 1)
        return parts[0]
    
    def _should_exclude(self, item: Dict[str, Any], exclusion_rules: Dict[str, Any]) -> bool:
        """검색 결과 항목 제외 여부 확인
        
        Args:
            item (Dict[str, Any]): 검색 결과 항목
            exclusion_rules (Dict[str, Any]): 제외 규칙
            
        Returns:
            bool: 제외 여부
        """
        # 제목 기반 제외
        if 'title_exclusions' in exclusion_rules and 'title' in item:
            title = item['title'].lower()
            for exclusion in exclusion_rules['title_exclusions']:
                if exclusion.lower() in title:
                    return True
        
        # 가격 범위 기반 제외
        if 'price_range' in exclusion_rules and 'price' in item:
            price = item['price']
            if isinstance(price, str):
                try:
                    price = int(price.replace(',', ''))
                except ValueError:
                    price = 0
                    
            min_price = exclusion_rules['price_range'].get('min', 0)
            max_price = exclusion_rules['price_range'].get('max', float('inf'))
            
            if price < min_price or price > max_price:
                return True
        
        # 판매자 제외
        if 'seller_exclusions' in exclusion_rules and 'seller' in item:
            seller = item['seller'].lower()
            for exclusion in exclusion_rules['seller_exclusions']:
                if exclusion.lower() in seller:
                    return True
        
        return False
