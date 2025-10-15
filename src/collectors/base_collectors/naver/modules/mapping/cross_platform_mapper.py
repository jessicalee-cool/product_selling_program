"""
플랫폼 간 매핑 모듈

네이버와 타 플랫폼(카카오, 구글) 간 카테고리 매핑을 처리합니다.
naver_category_mapping.json 파일의 정보를 활용하여 플랫폼 간 카테고리 ID 변환을 수행합니다.
"""

import os
import time
from typing import Dict, List, Optional, Any, Tuple, Union

# 공통 유틸리티 임포트
from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager
# from utils.common.config_loader import load_config  # archived - use PathManager instead

# 매핑 유틸리티 임포트
from .utils.mapping_cache import get_mapping_cache
from .utils.confidence_calculator import get_confidence_calculator

class CrossPlatformMapper:
    """플랫폼 간 카테고리 매핑을 처리하는 클래스
    
    naver_category_mapping.json 파일을 사용하여 네이버와 타 플랫폼 간 카테고리 매핑을 수행합니다.
    
    Attributes:
        logger (logging.Logger): 로깅을 위한 로거
        path_manager: 경로 관리자
        config (Dict): 카테고리 매핑 설정 데이터
        cache: 매핑 결과 캐시
        confidence_calculator: 신뢰도 계산기
        last_loaded_timestamp (float): 마지막 설정 로드 시간
        config_path (str): 설정 파일 경로
    """
    
    def __init__(self):
        """CrossPlatformMapper 초기화"""
        self.logger = get_logger("naver_cross_platform_mapper")
        self.path_manager = get_path_manager()
        
        # 설정 파일 경로
        self.config_path = self.path_manager.get_path('mapping_naver_category_mapping')
        
        # 설정 로드
        self.config = self._load_config()
        self.last_loaded_timestamp = time.time()
        
        # 캐시 및 유틸리티 초기화
        self.cache = get_mapping_cache("cross_platform_mapper", max_size=1000, ttl_seconds=3600)
        self.confidence_calculator = get_confidence_calculator()
        
        # 설정 구성 확인
        platforms = []
        if 'naver_to_kakao' in self.config:
            platforms.append('kakao')
        # 구글 비활성화
        # if 'naver_to_google' in self.config:
        #     platforms.append('google')
            
        self.logger.info(f"네이버 크로스 플랫폼 매퍼 초기화 완료: {len(platforms)}개 플랫폼 매핑 로드")
    
    def map_to_platform(self, naver_category_id: str, target_platform: str, 
                       include_metadata: bool = False) -> Union[Optional[str], Tuple[Optional[str], float]]:
        """네이버 카테고리 ID를 타겟 플랫폼 카테고리 ID로 매핑
        
        Args:
            naver_category_id (str): 네이버 카테고리 ID
            target_platform (str): 타겟 플랫폼 ('kakao' 또는 'google')
            include_metadata (bool, optional): 메타데이터(신뢰도) 포함 여부. 기본값은 False.
            
        Returns:
            Union[Optional[str], Tuple[Optional[str], float]]: 
                include_metadata가 False인 경우 타겟 플랫폼 카테고리 ID 또는 None,
                include_metadata가 True인 경우 (타겟 플랫폼 카테고리 ID, 신뢰도) 튜플
            
        Raises:
            ValueError: 지원되지 않는 플랫폼인 경우
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 유효한 플랫폼 확인 (구글 비활성화)
        if target_platform not in ['kakao']:  # 'google' 제거
            error_msg = f"지원되지 않는 플랫폼: {target_platform}"
            self.logger.error(error_msg)
            raise ValueError(error_msg)
            
        # 캐시 키 생성
        cache_key = f"map_to_{naver_category_id}_{target_platform}_{include_metadata}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 플랫폼 매핑 결과 사용: {naver_category_id} → {target_platform}")
            return cached_result
        
        # 매핑 설정에서 검색
        mapping_key = f"naver_to_{target_platform}"
        
        # 결과 및 신뢰도
        target_id = None
        confidence = 0.0
        
        if mapping_key in self.config:
            # 대분류와 소분류 분리
            parts = naver_category_id.split('_', 1)
            main_category_id = parts[0]
            subcategory = parts[1] if len(parts) > 1 else None
            
            # 매핑 데이터 가져오기
            mapping_data = self.config[mapping_key]
            
            # 정확한 카테고리 ID 매핑 검색
            # 1. 하위 카테고리 매핑 검색
            if subcategory:
                for category in mapping_data.values():
                    if 'id' in category and 'subcategories' in category:
                        for sub_name, sub_data in category['subcategories'].items():
                            if 'id' in sub_data and sub_data['id'] == subcategory:
                                target_id = f"{sub_data.get(f'{target_platform}_id')}"
                                confidence = sub_data.get('confidence', 0.9)
                                break
                        if target_id:
                            break
            
            # 2. 대분류 매핑 검색
            if not target_id:
                for category in mapping_data.values():
                    if 'id' in category and category.get('naver_id') == main_category_id:
                        target_id = f"{category.get(f'{target_platform}_id')}"
                        confidence = category.get('confidence', 0.7)
                        break
        
        # 결과 캐싱
        result = (target_id, confidence) if include_metadata else target_id
        self.cache.set(cache_key, result)
        
        if target_id:
            self.logger.info(f"플랫폼 매핑 성공: {naver_category_id} → {target_id} ({target_platform}, 신뢰도: {confidence:.2f})")
        else:
            self.logger.warning(f"플랫폼 매핑 실패: {naver_category_id} → {target_platform}")
            
        return result
    
    def map_from_platform(self, platform_category_id: str, source_platform: str,
                         include_metadata: bool = False) -> Union[Optional[str], Tuple[Optional[str], float]]:
        """타 플랫폼 카테고리 ID를 네이버 카테고리 ID로 매핑
        
        Args:
            platform_category_id (str): 타 플랫폼 카테고리 ID
            source_platform (str): 소스 플랫폼 ('kakao' 또는 'google')
            include_metadata (bool, optional): 메타데이터(신뢰도) 포함 여부. 기본값은 False.
            
        Returns:
            Union[Optional[str], Tuple[Optional[str], float]]: 
                include_metadata가 False인 경우 네이버 카테고리 ID 또는 None,
                include_metadata가 True인 경우 (네이버 카테고리 ID, 신뢰도) 튜플
            
        Raises:
            ValueError: 지원되지 않는 플랫폼인 경우
        """
        # 설정 파일 변경 여부 확인 및 필요시 다시 로드
        self._reload_if_changed()
        
        # 유효한 플랫폼 확인 (구글 비활성화)
        if source_platform not in ['kakao']:  # 'google' 제거
            error_msg = f"지원되지 않는 플랫폼: {source_platform}"
            self.logger.error(error_msg)
            raise ValueError(error_msg)
            
        # 캐시 키 생성
        cache_key = f"map_from_{platform_category_id}_{source_platform}_{include_metadata}"
        
        # 캐시 확인
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            self.logger.debug(f"캐시된 플랫폼 역매핑 결과 사용: {platform_category_id} → 네이버")
            return cached_result
        
        # 매핑 설정에서 검색
        mapping_key = f"{source_platform}_to_naver"
        
        # 결과 및 신뢰도
        naver_id = None
        confidence = 0.0
        
        if mapping_key in self.config:
            # 매핑 데이터 가져오기
            mapping_data = self.config[mapping_key]
            
            # 1. 대분류 매핑 검색
            for category_id, category in mapping_data.items():
                if category.get('id') == platform_category_id:
                    naver_id = category.get('naver_id')
                    confidence = category.get('confidence', 0.7)
                    break
                    
                # 2. 하위 카테고리 매핑 검색
                if not naver_id and 'subcategories' in category:
                    for sub_id, sub_data in category['subcategories'].items():
                        if sub_data.get('id') == platform_category_id:
                            naver_id = sub_data.get('naver_id')
                            confidence = sub_data.get('confidence', 0.9)
                            break
                    if naver_id:
                        break
        
        # 결과 캐싱
        result = (naver_id, confidence) if include_metadata else naver_id
        self.cache.set(cache_key, result)
        
        if naver_id:
            self.logger.info(f"플랫폼 역매핑 성공: {platform_category_id} → {naver_id} (신뢰도: {confidence:.2f})")
        else:
            self.logger.warning(f"플랫폼 역매핑 실패: {platform_category_id} → 네이버")
            
        return result
    
    def get_mapping_confidence(self, naver_category_id: str, target_platform: str) -> float:
        """매핑 신뢰도 조회
        
        Args:
            naver_category_id (str): 네이버 카테고리 ID
            target_platform (str): 타겟 플랫폼 ('kakao' 또는 'google')
            
        Returns:
            float: 매핑 신뢰도 (0.0 ~ 1.0)
        """
        # map_to_platform 함수에 include_metadata=True로 호출하여 신뢰도 획득
        _, confidence = self.map_to_platform(naver_category_id, target_platform, include_metadata=True)
        return confidence
    
    def find_best_mapping(self, naver_category_id: str, platform_list: List[str]) -> Tuple[str, str, float]:
        """여러 플랫폼 중 최적 매핑 찾기
        
        Args:
            naver_category_id (str): 네이버 카테고리 ID
            platform_list (List[str]): 타겟 플랫폼 목록
            
        Returns:
            Tuple[str, str, float]: (최적 플랫폼, 타겟 카테고리 ID, 신뢰도)
        """
        best_platform = None
        best_target_id = None
        best_confidence = 0.0
        
        for platform in platform_list:
            try:
                target_id, confidence = self.map_to_platform(
                    naver_category_id, platform, include_metadata=True)
                
                if target_id and confidence > best_confidence:
                    best_platform = platform
                    best_target_id = target_id
                    best_confidence = confidence
            except ValueError:
                # 지원되지 않는 플랫폼은 건너뜀
                continue
        
        if best_platform:
            self.logger.info(f"최적 플랫폼 매핑: {naver_category_id} → {best_target_id} ({best_platform}, 신뢰도: {best_confidence:.2f})")
        else:
            self.logger.warning(f"매핑 가능한 플랫폼 없음: {naver_category_id}")
            
        return (best_platform or "", best_target_id or "", best_confidence)
    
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
            
            self.logger.info("크로스 플랫폼 매퍼 설정 다시 로드 완료")
            return True
        except Exception as e:
            self.logger.error(f"크로스 플랫폼 매퍼 설정 다시 로드 실패: {str(e)}")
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
            self.logger.error(f"카테고리 매핑 설정 파일 로드 오류: {str(e)}")
            # 기본 설정 반환 (구글 비활성화)
            return {
                "version": "0.0.0",
                "naver_to_kakao": {},
                # "naver_to_google": {},  # 구글 비활성화
                "kakao_to_naver": {},
                # "google_to_naver": {},  # 구글 비활성화
                "metadata": {"mapped_platforms": ["kakao"]}  # 구글 제거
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
    
    def get_mapping_stats(self) -> Dict[str, Any]:
        """매핑 통계 정보 조회
        
        Returns:
            Dict[str, Any]: 매핑 통계 정보
        """
        stats = {
            "supported_platforms": [],
            "mapping_counts": {},
            "average_confidence": {}
        }
        
        # 지원되는 플랫폼 확인
        if 'naver_to_kakao' in self.config:
            stats["supported_platforms"].append("kakao")
            stats["mapping_counts"]["naver_to_kakao"] = len(self.config["naver_to_kakao"])
            
            # 평균 신뢰도 계산
            confidences = []
            for cat_data in self.config["naver_to_kakao"].values():
                if 'confidence' in cat_data:
                    confidences.append(cat_data["confidence"])
            stats["average_confidence"]["naver_to_kakao"] = sum(confidences) / len(confidences) if confidences else 0
            
        # 구글 비활성화
        # if 'naver_to_google' in self.config:
        #     stats["supported_platforms"].append("google")
        #     stats["mapping_counts"]["naver_to_google"] = len(self.config["naver_to_google"])
        #     
        #     # 평균 신뢰도 계산
        #     confidences = []
        #     for cat_data in self.config["naver_to_google"].values():
        #         if 'confidence' in cat_data:
        #             confidences.append(cat_data["confidence"])
        #     stats["average_confidence"]["naver_to_google"] = sum(confidences) / len(confidences) if confidences else 0
        
        return stats
