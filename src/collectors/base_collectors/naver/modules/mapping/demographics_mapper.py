"""
인구통계 매핑 모듈

네이버 카테고리별 인구통계 정보 매핑을 제공합니다.
naver_demographics.json 파일의 정보를 활용하여 카테고리별 연령, 성별, 인구통계 타겟팅 정보를 제공합니다.
"""

import os
import time
import copy
from typing import Dict, List, Optional, Any, Tuple, Union, Set

# 공통 유틸리티 임포트
from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager
# from utils.common.config_loader import load_config  # archived - use PathManager instead

# 매핑 유틸리티 임포트
from .utils.mapping_cache import get_mapping_cache

class DemographicsMapper:
    """카테고리별 인구통계 정보 매핑을 제공하는 클래스
    
    naver_demographics.json 파일을 사용하여 카테고리별 인구통계 타겟팅 정보를 제공합니다.
    
    Attributes:
        logger (logging.Logger): 로깅을 위한 로거
        path_manager: 경로 관리자
        config (Dict): 인구통계 설정 데이터
        cache: 인구통계 정보 캐시
        last_loaded_timestamp (float): 마지막 설정 로드 시간
        config_path (str): 설정 파일 경로
    """
    
    def __init__(self):
        """DemographicsMapper 초기화"""
        self.logger = get_logger("naver_demographics_mapper")
        self.path_manager = get_path_manager()
        
        # 설정 파일 경로
        self.config_path = self.path_manager.get_path('mapping_naver_demographics')
        
        # 설정 로드
        self.config = self._load_config()
        self.last_loaded_timestamp = time.time()
        
        # 캐시 초기화
        self.cache = get_mapping_cache("demographics_mapper", max_size=500, ttl_seconds=3600)
        
        # 카테고리 목록
        categories = list(self.config.get('category_demographics', {}).keys())
        
        self.logger.info(f"네이버 인구통계 매퍼 초기화 완료: {len(categories)}개 카테고리 로드")
    
    def get_demographics(self, category_id: str) -> Dict[str, Any]:
        """카테고리 인구통계 정보 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Dict[str, Any]: 인구통계 정보
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 캐시 키 생성
        cache_key = f"demographics_{category_id}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 인구통계 정보 사용: {category_id}")
            return cached_result
        
        # 카테고리 매핑
        category_name = self._map_category_id_to_name(category_id)
        
        # 인구통계 정보 가져오기
        demographics_info = None
        
        if category_name and category_name in self.config.get('category_demographics', {}):
            demographics_info = copy.deepcopy(self.config['category_demographics'][category_name])
        else:
            # 유사 카테고리 검색
            similar_category = self._find_similar_category(category_id)
            if similar_category:
                demographics_info = copy.deepcopy(self.config['category_demographics'][similar_category])
                self.logger.info(f"유사 카테고리({similar_category})의 인구통계 정보 사용: {category_id}")
        
        # 인구통계 정보가 없는 경우 기본 정보 사용
        if not demographics_info:
            self.logger.warning(f"카테고리 {category_id}의 인구통계 정보 없음, 기본 정보 사용")
            demographics_info = {
                "주요연령대": ["20대", "30대", "40대"],
                "주요성별": "공통",
                "보조연령대": [],
                "보조성별": "",
                "age_codes": {
                    "20대": ["3", "4"],
                    "30대": ["5", "6"],
                    "40대": ["7", "8"]
                },
                "advanced_metrics": {
                    "소득수준": "중",
                    "교육수준": "대졸이상",
                    "관심사": ["일반"],
                    "구매빈도": "분기당 1회",
                    "평균지출": 100000
                }
            }
        
        # 카테고리 ID 정보 추가
        demographics_info['category_id'] = category_id
        
        # 결과 캐싱
        self.cache.set(cache_key, demographics_info)
        
        self.logger.info(f"카테고리 {category_id}의 인구통계 정보 제공 완료")
        return demographics_info
    
    def convert_age_to_code(self, age_group: str) -> List[str]:
        """연령대를 API 코드로 변환
        
        Args:
            age_group (str): 연령대 (예: '20대', '30대')
            
        Returns:
            List[str]: API 코드 리스트
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 캐시 키 생성
        cache_key = f"age_code_{age_group}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            return cached_result
        
        # 연령대 매핑 가져오기
        age_group_mapping = self.config.get('age_group_mapping', {})
        
        # 코드 매핑
        codes = []
        
        # 10대, 20대, 30대 등과 같은 형식
        if age_group.endswith('대'):
            for code, name in age_group_mapping.items():
                if name.startswith(age_group[:2]):
                    codes.append(code)
        # 정확한 연령대 코드
        elif age_group in age_group_mapping.values():
            for code, name in age_group_mapping.items():
                if name == age_group:
                    codes.append(code)
                    break
        # 코드 직접 사용
        elif age_group in age_group_mapping:
            codes.append(age_group)
        
        # 결과 캐싱
        self.cache.set(cache_key, codes)
        
        return codes
    
    def convert_gender_to_code(self, gender: str) -> str:
        """성별을 API 코드로 변환
        
        Args:
            gender (str): 성별 (예: '남성', '여성', '공통')
            
        Returns:
            str: API 성별 코드
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 캐시 키 생성
        cache_key = f"gender_code_{gender}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            return cached_result
        
        # 성별 코드 매핑
        gender_codes = self.config.get('gender_codes', {})
        code = 'a'  # 기본값: 모든 성별
        
        # 한글 성별 -> 코드
        for code_key, code_value in gender_codes.items():
            if code_value == gender:
                code = code_key
                break
        
        # 약어 처리
        if gender.lower() in ['m', 'male', '남성', '남자']:
            code = 'm'
        elif gender.lower() in ['f', 'female', '여성', '여자']:
            code = 'f'
        elif gender.lower() in ['a', 'all', '공통', '모두', '전체']:
            code = 'a'
        
        # 결과 캐싱
        self.cache.set(cache_key, code)
        
        return code
    
    def get_target_demographics(self, category_id: str) -> Dict[str, Any]:
        """카테고리 타겟 인구통계 정보 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Dict[str, Any]: 타겟 인구통계 정보
        """
        # 인구통계 정보 가져오기
        demographics = self.get_demographics(category_id)
        
        # 타겟 정보 구성
        target_info = {
            'age_groups': demographics.get('주요연령대', []),
            'gender': demographics.get('주요성별', 'a'),
            'secondary_age_groups': demographics.get('보조연령대', []),
            'secondary_gender': demographics.get('보조성별', ''),
            'age_codes': [],
            'gender_code': '',
        }
        
        # 연령 코드 변환
        age_codes = []
        for age_group in target_info['age_groups']:
            codes = self.convert_age_to_code(age_group)
            age_codes.extend(codes)
        target_info['age_codes'] = list(set(age_codes))  # 중복 제거
        
        # 성별 코드 변환
        target_info['gender_code'] = self.convert_gender_to_code(target_info['gender'])
        
        # 고급 지표 추가
        if 'advanced_metrics' in demographics:
            target_info['advanced_metrics'] = demographics['advanced_metrics']
        
        # API 파라미터 구성
        target_info['api_parameters'] = {
            'gender': target_info['gender_code'],
            'age': ','.join(target_info['age_codes']),
        }
        
        return target_info
    
    def get_demographic_segments(self) -> Dict[str, Any]:
        """인구통계 세그먼트 정보 조회
        
        Returns:
            Dict[str, Any]: 인구통계 세그먼트 정보
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 연령대 매핑
        age_mapping = self.config.get('age_group_mapping', {})
        
        # 성별 매핑
        gender_mapping = self.config.get('gender_codes', {})
        
        # 네이버 특화 정보
        naver_specific = self.config.get('naver_specific', {})
        
        return {
            'age_groups': age_mapping,
            'genders': gender_mapping,
            'mobile_age_segment': naver_specific.get('mobile_age_segment', []),
            'pc_age_segment': naver_specific.get('pc_age_segment', []),
            'gender_segment': naver_specific.get('gender_segment', {}),
        }
    
    def get_advanced_metrics(self, category_id: str) -> Dict[str, Any]:
        """카테고리 고급 인구통계 지표 조회
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Dict[str, Any]: 고급 인구통계 지표
        """
        # 인구통계 정보 가져오기
        demographics = self.get_demographics(category_id)
        
        # 고급 지표 반환
        return demographics.get('advanced_metrics', {})
    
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
            
            self.logger.info("인구통계 매퍼 설정 다시 로드 완료")
            return True
        except Exception as e:
            self.logger.error(f"인구통계 매퍼 설정 다시 로드 실패: {str(e)}")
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
            self.logger.error(f"인구통계 설정 파일 로드 오류: {str(e)}")
            # 기본 설정 반환
            return {
                "version": "0.0.0",
                "category_demographics": {},
                "gender_codes": {
                    "m": "남성",
                    "f": "여성",
                    "a": "공통"
                },
                "age_group_mapping": {
                    "1": "10대초반",
                    "2": "10대후반",
                    "3": "20대초반",
                    "4": "20대후반",
                    "5": "30대초반",
                    "6": "30대후반",
                    "7": "40대초반",
                    "8": "40대후반",
                    "9": "50대초반",
                    "10": "50대후반",
                    "11": "60대이상"
                },
                "naver_specific": {
                    "mobile_age_segment": ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"],
                    "pc_age_segment": ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"],
                    "gender_segment": {
                        "m": "남성",
                        "f": "여성",
                        "a": "모든성별"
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
            # 예시: 네이버 카테고리 ID -> 인구통계 카테고리 이름
            '50000003': '디지털',  # 디지털/가전
            '50000003_smartphones': '스마트폰',  # 스마트폰
            '50000003_audio': '이어폰',  # 오디오
            '50000003_laptops': '노트북',  # 노트북
            '50000002': '화장품',  # 뷰티/화장품
            '50000002_makeup': '화장품(여성용)',  # 화장품(여성용)
            '50000000': '패션',  # 패션/의류
            '50000000_tops': '의류',  # 의류
            '50000001': '패션',  # 패션/잡화
            '50000004': '가전제품',  # 가구/인테리어
            '50000005': '공구',  # 공구
            '50000007': '생활용품'  # 생활용품
        }
        
        # 직접 매핑
        if category_id in id_to_name_map:
            name = id_to_name_map[category_id]
            self.cache.set(cache_key, name)
            return name
        
        # 부모 카테고리 매핑 시도
        parts = category_id.split('_', 1)
        parent_id = parts[0]
        
        if parent_id in id_to_name_map:
            name = id_to_name_map[parent_id]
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
        for cat_name in self.config.get('category_demographics', {}):
            cat_keywords = set(cat_name.lower().split())
            category_keywords[cat_name] = cat_keywords
        
        # 유사도 계산
        max_similarity = 0
        most_similar_category = None
        
        for cat_name, cat_keywords in category_keywords.items():
            # Jaccard 유사도 계산
            intersection = len(keywords.intersection(cat_keywords))
            union = len(keywords.union(cat_keywords))
            
            if union > 0:
                similarity = intersection / union
                if similarity > max_similarity:
                    max_similarity = similarity
                    most_similar_category = cat_name
        
        # 유사도가 너무 낮으면 None 반환
        if max_similarity < 0.1:
            most_similar_category = None
        
        # 결과 캐싱
        self.cache.set(cache_key, most_similar_category)
        
        return most_similar_category
    
    def _extract_keywords_from_id(self, category_id: str) -> Set[str]:
        """카테고리 ID에서 키워드 추출
        
        Args:
            category_id (str): 네이버 카테고리 ID
            
        Returns:
            Set[str]: 추출된 키워드 집합
        """
        # 숫자 제거 및 언더스코어 분리
        parts = category_id.replace('_', ' ').lower()
        parts = ''.join([c if not c.isdigit() else ' ' for c in parts])
        
        # 단어 분리 및 중복 제거
        return set(parts.split())

# 싱글톤 인스턴스
_mapper_instance = None

def get_demographics_mapper() -> DemographicsMapper:
    """DemographicsMapper 싱글톤 인스턴스 반환
    
    Returns:
        DemographicsMapper: 인구통계 매퍼 인스턴스
    """
    global _mapper_instance
    if _mapper_instance is None:
        _mapper_instance = DemographicsMapper()
    return _mapper_instance
