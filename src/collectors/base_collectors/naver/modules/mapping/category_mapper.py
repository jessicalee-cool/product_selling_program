"""
카테고리 매핑 모듈

데이터와 네이버 카테고리 간 매핑을 처리합니다.
naver_categories.json 파일의 카테고리 정보를 활용하여 데이터를 적절한 카테고리에 할당합니다.
"""

import os
import time
import re
from typing import Dict, List, Set, Optional, Any, Tuple, Union

# 공통 유틸리티 임포트
from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager
# from utils.common.config_loader import load_config  # archived - use PathManager instead
from utils.common.path_manager import get_path_manager

# 매핑 유틸리티 임포트
from .utils.mapping_cache import get_mapping_cache
from .utils.confidence_calculator import get_confidence_calculator

class CategoryMapper:
    """데이터와 네이버 카테고리 간 매핑을 처리하는 클래스
    
    naver_categories.json 파일을 사용하여 데이터를 적절한 카테고리에 매핑합니다.
    
    Attributes:
        category_manager: 카테고리 매니저 (외부 의존성)
        config (Dict): 카테고리 설정 데이터
        logger (logging.Logger): 로깅을 위한 로거
        cache: 매핑 결과 캐시
        confidence_calculator: 신뢰도 계산기
        last_loaded_timestamp (float): 마지막 설정 로드 시간
        config_path (str): 설정 파일 경로
    """
    
    def __init__(self, category_manager=None):
        """CategoryMapper 초기화
        
        Args:
            category_manager: 카테고리 매니저 인스턴스 (의존성 주입, 선택적)
        """
        self.category_manager = category_manager  # 의존성 제거, 선택적으로 설정
        self.logger = get_logger("naver_category_mapper")
        self.path_manager = get_path_manager()
        
        # 설정 파일 경로
        self.config_path = self.path_manager.get_path('mapping_naver_categories')
        
        # 설정 로드
        self.config = self._load_config()
        self.last_loaded_timestamp = time.time()
        
        # 캐시 및 유틸리티 초기화
        self.cache = get_mapping_cache("category_mapper", max_size=1000, ttl_seconds=3600)
        self.confidence_calculator = get_confidence_calculator()
        
        # 키워드 인덱스 구축
        self._build_keyword_index()
        
        self.logger.info(f"네이버 카테고리 매퍼 초기화 완료: {len(self.config.get('categories', {}))}개 카테고리 로드")
    
    def assign_category(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """데이터 분석하여 카테고리 할당
        
        Args:
            data (Dict[str, Any]): 분석할 데이터
            
        Returns:
            Dict[str, Any]: 카테고리 할당 결과
                - category_id (str): 할당된 카테고리 ID
                - confidence (float): 매핑 신뢰도 (0.0 ~ 1.0)
                - category_info (Dict): 카테고리 정보
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 키워드 추출
        keywords = self._extract_keywords(data)
        
        # 캐시 키 생성
        cache_key = f"assign_category_{','.join(sorted(keywords))}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result:
            self.logger.debug(f"캐시된 카테고리 할당 결과 사용: {cached_result.get('category_id', 'unknown')}")
            return cached_result
        
        # 카테고리 후보 탐색
        candidates = self._find_category_candidates(keywords)
        
        # 컨텍스트 기반 추가 분석 및 순위화
        ranked_candidates = self._rank_by_context(candidates, data)
        
        # 최적 카테고리 선택
        if ranked_candidates:
            best_match, confidence = ranked_candidates[0]
            
            # 카테고리 정보 조회 (카테고리 매니저가 있는 경우만)
            category_info = None
            if self.category_manager:
                category_info = self.category_manager.get_category(best_match)
            else:
                # 카테고리 매니저가 없는 경우 기본 정보만 제공
                category_info = self.get_category_metadata(best_match)
            
            result = {
                'category_id': best_match,
                'confidence': confidence,
                'category_info': category_info
            }
        else:
            # 적합한 카테고리를 찾지 못한 경우
            result = {
                'category_id': None,
                'confidence': 0.0,
                'category_info': None,
                'message': "적합한 카테고리를 찾지 못했습니다."
            }
        
        # 결과 캐싱
        self.cache.set(cache_key, result)
        
        self.logger.info(f"데이터 카테고리 할당 완료: {result.get('category_id', 'unknown')} (신뢰도: {result.get('confidence', 0):.2f})")
        return result
    
    def search_by_keywords(self, keywords: List[str]) -> List[Tuple[str, float]]:
        """키워드로 카테고리 검색
        
        Args:
            keywords (List[str]): 검색 키워드 목록
            
        Returns:
            List[Tuple[str, float]]: (카테고리 ID, 신뢰도) 쌍의 목록, 신뢰도 순 정렬
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 캐시 키 생성
        cache_key = f"search_keywords_{','.join(sorted(keywords))}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result:
            self.logger.debug(f"캐시된 키워드 검색 결과 사용: {len(cached_result)}개 카테고리")
            return cached_result
        
        # 카테고리 후보 탐색
        candidates = self._find_category_candidates(keywords)
        
        # 결과 캐싱
        self.cache.set(cache_key, candidates)
        
        self.logger.info(f"키워드 기반 카테고리 검색 완료: {len(candidates)}개 카테고리 발견")
        return candidates
    
    def get_category_metadata(self, category_id: str) -> Optional[Dict[str, Any]]:
        """카테고리 메타데이터 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Optional[Dict[str, Any]]: 카테고리 메타데이터 또는 정보 없는 경우 None
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 캐시 키 생성
        cache_key = f"category_metadata_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 카테고리 메타데이터 사용: {category_id}")
            return cached_result
        
        # 카테고리 ID에서 대분류와 소분류 추출
        parts = category_id.split('_', 1)
        main_category_id = parts[0]
        
        # 카테고리 구조 탐색
        categories = self.config.get('categories', {})
        
        # 대분류 찾기
        for main_name, main_info in categories.items():
            if main_info.get('naver_id') == main_category_id:
                # 소분류가 있는 경우
                if len(parts) > 1 and 'subcategories' in main_info:
                    sub_id = parts[1]
                    # 소분류 찾기
                    for sub_name, sub_info in main_info['subcategories'].items():
                        if sub_info.get('naver_id') == category_id or sub_info.get('id') == sub_id:
                            # 결과 캐싱
                            metadata = {**sub_info, 'main_category': main_name}
                            self.cache.set(cache_key, metadata)
                            return metadata
                            
                # 대분류만 있는 경우
                else:
                    # 결과 캐싱
                    self.cache.set(cache_key, main_info)
                    return main_info
        
        # 카테고리를 찾지 못한 경우
        self.logger.warning(f"카테고리 메타데이터 찾지 못함: {category_id}")
        self.cache.set(cache_key, None)
        return None
    
    def reload_config(self) -> bool:
        """설정 파일 다시 로드
        
        Returns:
            bool: 다시 로드 성공 여부
        """
        try:
            self.config = self._load_config()
            self.last_loaded_timestamp = time.time()
            
            # 키워드 인덱스 재구축
            self._build_keyword_index()
            
            # 캐시 초기화
            self.cache.clear()
            
            self.logger.info("카테고리 매퍼 설정 다시 로드 완료")
            return True
        except Exception as e:
            self.logger.error(f"카테고리 매퍼 설정 다시 로드 실패: {str(e)}")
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
            self.logger.error(f"카테고리 설정 파일 로드 오류: {str(e)}")
            # 기본 설정 반환
            return {"categories": {}, "metadata": {"total_categories": 0}}
    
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
    
    def _extract_keywords(self, data: Dict[str, Any]) -> List[str]:
        """데이터에서 키워드 추출
        
        Args:
            data (Dict[str, Any]): 분석할 데이터
            
        Returns:
            List[str]: 추출된 키워드 목록
        """
        keywords = []
        
        # 🔥 핵심 수정: keyword 필드 직접 처리 (가장 우선)
        if 'keyword' in data:
            keyword_value = data['keyword']
            if isinstance(keyword_value, str):
                # 키워드 문자열을 공백으로 분절
                keyword_words = keyword_value.split()
                keywords.extend([word.lower() for word in keyword_words if len(word) > 1])
                # 전체 키워드도 추가
                keywords.append(keyword_value.lower())
            elif isinstance(keyword_value, list):
                keywords.extend([str(k).lower() for k in keyword_value if str(k)])
        
        # 제목에서 키워드 추출
        if 'title' in data:
            title = data['title']
            # 단어 추출 (한글, 영문, 숫자)
            title_words = re.findall(r'[가-힣a-zA-Z0-9]+', title)
            keywords.extend([word.lower() for word in title_words if len(word) > 1])
        
        # 설명에서 키워드 추출
        if 'description' in data:
            desc = data['description']
            # 단어 추출 (한글, 영문, 숫자)
            desc_words = re.findall(r'[가-힣a-zA-Z0-9]+', desc)
            # 중요도가 낮으므로 빈도가 높은 단어만 추가
            word_counts = {}
            for word in desc_words:
                word = word.lower()
                if len(word) > 1:
                    word_counts[word] = word_counts.get(word, 0) + 1
            
            # 2번 이상 등장한 단어만 키워드로 추가
            keywords.extend([word for word, count in word_counts.items() if count >= 2])
        
        # 태그 직접 사용
        if 'tags' in data and isinstance(data['tags'], list):
            keywords.extend([tag.lower() for tag in data['tags'] if tag])
        
        # 카테고리 직접 지정
        if 'category' in data:
            keywords.append(str(data['category']).lower())
        
        # 중복 제거 및 정렬
        unique_keywords = sorted(set(keywords))
        
        # 디버그 로그 추가
        self.logger.debug(f"키워드 추출 결과: {data} → {unique_keywords}")
        
        return unique_keywords
    
    def _build_keyword_index(self) -> None:
        """카테고리별 키워드 인덱스 구축"""
        self.keyword_index = {}
        
        categories = self.config.get('categories', {})
        
        # 모든 카테고리 및 하위 카테고리 탐색
        for main_name, main_info in categories.items():
            main_id = main_info.get('naver_id')
            
            # 대분류 키워드 처리
            main_keywords = [main_name.lower()]
            if 'keywords' in main_info:
                main_keywords.extend([k.lower() for k in main_info['keywords']])
            
            # 키워드 인덱스에 추가
            for keyword in main_keywords:
                if keyword not in self.keyword_index:
                    self.keyword_index[keyword] = []
                self.keyword_index[keyword].append((main_id, 0.7))  # 대분류는 신뢰도 낮게 설정
            
            # 하위 카테고리 처리
            if 'subcategories' in main_info:
                for sub_name, sub_info in main_info['subcategories'].items():
                    sub_id = sub_info.get('naver_id')
                    
                    # 소분류 키워드 처리
                    sub_keywords = [sub_name.lower()]
                    if 'keywords' in sub_info:
                        sub_keywords.extend([k.lower() for k in sub_info['keywords']])
                    
                    # 키워드 인덱스에 추가
                    for keyword in sub_keywords:
                        if keyword not in self.keyword_index:
                            self.keyword_index[keyword] = []
                        self.keyword_index[keyword].append((sub_id, 1.0))  # 소분류는 신뢰도 높게 설정
        
        self.logger.info(f"키워드 인덱스 구축 완료: {len(self.keyword_index)}개 키워드")
    
    def _find_category_candidates(self, keywords: List[str]) -> List[Tuple[str, float]]:
        """키워드 기반 카테고리 후보 탐색
        
        Args:
            keywords (List[str]): 검색 키워드 목록
            
        Returns:
            List[Tuple[str, float]]: (카테고리 ID, 신뢰도) 쌍의 목록, 신뢰도 순 정렬
        """
        candidates = {}
        
        # 각 키워드에 대한 카테고리 후보 탐색
        for keyword in keywords:
            keyword = keyword.lower()
            
            # 완전 일치 검색
            if keyword in self.keyword_index:
                for category_id, confidence in self.keyword_index[keyword]:
                    if category_id not in candidates:
                        candidates[category_id] = 0.0
                    candidates[category_id] = max(candidates[category_id], confidence)
            
            # 부분 일치 검색
            for indexed_keyword, category_list in self.keyword_index.items():
                if keyword in indexed_keyword or indexed_keyword in keyword:
                    # 부분 일치는 신뢰도 감소
                    similarity = len(keyword) / max(len(keyword), len(indexed_keyword))
                    for category_id, confidence in category_list:
                        adjusted_confidence = confidence * similarity * 0.8  # 부분 일치 페널티
                        if category_id not in candidates:
                            candidates[category_id] = 0.0
                        candidates[category_id] = max(candidates[category_id], adjusted_confidence)
        
        # 신뢰도 기준 정렬
        sorted_candidates = sorted(
            [(cat_id, conf) for cat_id, conf in candidates.items()],
            key=lambda x: x[1],
            reverse=True
        )
        
        return sorted_candidates
    
    def _rank_by_context(self, candidates: List[Tuple[str, float]], data: Dict[str, Any]) -> List[Tuple[str, float]]:
        """컨텍스트 기반 카테고리 후보 순위화
        
        Args:
            candidates (List[Tuple[str, float]]): 카테고리 후보 목록
            data (Dict[str, Any]): 원본 데이터
            
        Returns:
            List[Tuple[str, float]]: 순위화된 카테고리 후보 목록
        """
        if not candidates:
            return []
            
        # 컨텍스트 요소 추출
        context = self._extract_context(data)
        
        # 각 후보의 컨텍스트 기반 점수 계산
        scored_candidates = []
        for category_id, base_confidence in candidates:
            # 컨텍스트 기반 조정 요소
            adjustment_factors = {}
            
            # 가격 기반 조정
            if 'price_range' in context:
                price = context['price_range']
                category_metadata = self.get_category_metadata(category_id) or {}
                
                if 'price_ranges' in category_metadata:
                    category_price_range = category_metadata['price_ranges']
                    if price < category_price_range.get('min', 0):
                        adjustment_factors['price_too_low'] = -0.1
                    elif price > category_price_range.get('max', float('inf')):
                        adjustment_factors['price_too_high'] = -0.1
                    else:
                        adjustment_factors['price_in_range'] = 0.05
            
            # 연령 기반 조정
            if 'age_group' in context:
                age_group = context['age_group']
                category_metadata = self.get_category_metadata(category_id) or {}
                
                if 'demographics' in category_metadata:
                    target_age_groups = category_metadata['demographics'].get('target_age_groups', [])
                    if age_group in target_age_groups:
                        adjustment_factors['age_match'] = 0.1
            
            # 성별 기반 조정
            if 'gender' in context:
                gender = context['gender']
                category_metadata = self.get_category_metadata(category_id) or {}
                
                if 'demographics' in category_metadata:
                    target_gender = category_metadata['demographics'].get('target_gender', 'all')
                    if gender == target_gender or target_gender == 'all':
                        adjustment_factors['gender_match'] = 0.1
            
            # 신뢰도 조정
            adjusted_confidence = self.confidence_calculator.adjust_confidence(
                base_confidence, adjustment_factors)
            
            scored_candidates.append((category_id, adjusted_confidence))
        
        # 조정된 신뢰도 기준 정렬
        return sorted(scored_candidates, key=lambda x: x[1], reverse=True)
    
    def _extract_context(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """데이터에서 컨텍스트 정보 추출
        
        Args:
            data (Dict[str, Any]): 원본 데이터
            
        Returns:
            Dict[str, Any]: 추출된 컨텍스트 정보
        """
        context = {}
        
        # 가격 정보 추출
        if 'price' in data:
            context['price_range'] = float(data['price'])
        
        # 성별 정보 추출
        if 'gender' in data:
            gender = data['gender'].lower()
            if gender in ['m', 'male', '남성', '남자']:
                context['gender'] = 'm'
            elif gender in ['f', 'female', '여성', '여자']:
                context['gender'] = 'f'
            else:
                context['gender'] = 'all'
        
        # 연령대 정보 추출
        if 'age_group' in data:
            context['age_group'] = data['age_group']
        
        # 계절 정보 추출
        if 'season' in data:
            context['season'] = data['season']
        
        return context
