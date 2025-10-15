"""
API 유틸리티 통합 관리자

이 모듈은 APIs_utils 패키지의 다양한 기능을 통합 관리하는 중앙 인터페이스를 제공합니다.
API 매니저가 다양한 APIs_utils 기능을 쉽게 활용할 수 있도록 돕습니다.

주요 기능:
- 설정 로드 및 관리
- API 엔드포인트 URL 매핑
- 요청 최적화
- 스키마 검증
- API 매니저 - APIs_utils 인터페이스

Version: 1.0
Last Updated: 2025-05-21
"""

from typing import Dict, Any, List, Optional, Union
from utils.common.logging_utils import get_logger

# API 키 로테이션 추가
from utils.api.core.rotator import ApiKeyRotator

# APIs_utils 컴포넌트 임포트
from .config_loader import load_config, config_loader
from .mapping_provider import (
    get_api_endpoint, 
    get_category_mapping, 
    get_complex_mapping,
    is_complex_mapping_required
)
from .optimizers import get_optimizer
from .schemas import get_schema, validate_schema

# 로거 설정
logger = get_logger("apis_utils.api_utils_manager")

class APIUtilsManager:
    """APIs_utils 패키지의 다양한 기능을 통합 관리하는 클래스"""
    
    def __init__(self, provider: str = "naver", debug_mode: bool = False):
        """
        API 유틸리티 매니저 초기화
        
        Args:
            provider: API 제공자 (naver, kakao) - 구글 비활성화
            debug_mode: 디버그 모드 활성화 여부
        """
        self.provider = provider
        self.debug_mode = debug_mode
        self.logger = logger
        
        # API 키 로테이터 초기화
        try:
            self.key_rotator = ApiKeyRotator(provider)
            self.logger.info(f"API 키 로테이터 초기화 성공 - 제공자: {provider}")
        except Exception as e:
            self.logger.warning(f"API 키 로테이터 초기화 실패: {str(e)} - 기본 모드로 동작")
            self.key_rotator = None
        
        if debug_mode:
            self.logger.info(f"API 유틸리티 매니저 초기화 - 제공자: {provider}")
    
    # @performance_log()
    def get_api_config(self, config_name: str = "base") -> Dict[str, Any]:
        """
        API 설정 가져오기
        
        Args:
            config_name: 설정 파일 이름
            
        Returns:
            Dict: API 설정
        """
        return load_config("api_config", self.provider, config_name)
    
    # @performance_log()
    def get_api_keys(self) -> Dict[str, Any]:
        """
        API 키 가져오기 (전체 키 정보 - 호환성 유지용)
        
        Returns:
            Dict: API 키 정보
        """
        return load_config("api_keys", self.provider, "keys")
    
    # @performance_log()
    def get_next_api_key(self, api_type: Optional[str] = None) -> Dict[str, Any]:
        """
        다음 사용할 API 키 가져오기 (로테이션 적용)
        
        Args:
            api_type: API 유형 (datalab, search 등) - 사용량 추적용
            
        Returns:
            Dict: 다음 사용할 API 키 정보
                - client_id: 클라이언트 ID
                - client_secret: 클라이언트 시크릿
                - is_active: 활성화 상태
                - daily_usage: 일일 사용량
        """
        if self.key_rotator:
            try:
                # 로테이터에서 다음 키 가져오기
                next_key = self.key_rotator.get_next_key(api_type)
                if next_key:
                    return next_key
                else:
                    self.logger.warning("사용 가능한 API 키가 없음 - 기본 키 사용")
            except Exception as e:
                self.logger.error(f"API 키 로테이션 실패: {str(e)} - 기본 키 사용")
        
        # 로테이터가 없거나 실패한 경우 기본 키 반환
        keys_config = load_config("api_keys", self.provider, "keys")
        if keys_config and 'keys' in keys_config and len(keys_config['keys']) > 0:
            return keys_config['keys'][0]
        
        raise ValueError(f"{self.provider} API 키를 찾을 수 없음")
    
    # @performance_log()
    def report_api_usage(self, api_type: str, success: bool = True, error_code: Optional[str] = None) -> None:
        """
        API 사용 결과 보고 (사용량 추적 및 오류 처리)
        
        Args:
            api_type: API 유형
            success: 성공 여부
            error_code: 오류 코드 (실패 시)
        """
        if self.key_rotator:
            try:
                if success:
                    self.key_rotator.increment_usage(api_type)
                else:
                    self.key_rotator.report_error(api_type, error_code)
            except Exception as e:
                self.logger.warning(f"API 사용 보고 실패: {str(e)}")
    
    # @performance_log()
    def get_endpoint_url(self, api_type: str) -> str:
        """
        API 엔드포인트 URL 가져오기
        
        Args:
            api_type: API 유형 (search, blog, shopping 등)
            
        Returns:
            str: API 엔드포인트 URL
        """
        return get_api_endpoint(self.provider, api_type)
    
    # @performance_log()
    def optimize_request_params(self, api_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        API 요청 파라미터 최적화
        
        Args:
            api_type: API 유형
            params: 원본 파라미터
            
        Returns:
            Dict: 최적화된 파라미터
        """
        # 최적화 유틸리티 가져오기
        optimizer = get_optimizer(api_type)
        
        if not optimizer:
            # 최적화 유틸리티가 없으면 원본 파라미터 반환
            return params
        
        # 함수인지 객체인지 확인
        if callable(optimizer) and not isinstance(optimizer, type):
            # 함수인 경우 직접 호출
            return optimizer(**params)
        elif hasattr(optimizer, 'optimize'):
            # 메서드가 있는 객체인 경우
            return optimizer.optimize(params)
        
        # 지원되지 않는 형식
        return params
    
    # @performance_log()
    def validate_data(self, api_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        API 요청/응답 데이터 검증
        
        Args:
            api_type: API 유형
            data: 검증할 데이터
            
        Returns:
            Dict: 검증된 데이터
        """
        return validate_schema(api_type, data)
    
    # @performance_log()
    def get_full_api_url(self, api_type: str, path_params: Optional[Dict[str, str]] = None) -> str:
        """
        완전한 API URL 구성
        
        Args:
            api_type: API 유형
            path_params: 경로 파라미터 (선택적)
            
        Returns:
            str: 완전한 API URL
        """
        url = self.get_endpoint_url(api_type)
        
        # 경로 파라미터 적용
        if path_params:
            for param_name, param_value in path_params.items():
                placeholder = f"{{{param_name}}}"
                url = url.replace(placeholder, param_value)
        
        return url
    
    # @performance_log()
    def is_complex_mapping_needed(self, params: Dict[str, Any]) -> bool:
        """
        복잡한 매핑이 필요한지 확인
        
        Args:
            params: API 파라미터
            
        Returns:
            bool: 복잡한 매핑 필요 여부
        """
        # provider 파라미터 추가
        params_with_provider = {**params, "provider": self.provider}
        return is_complex_mapping_required(params_with_provider)
    
    # @performance_log()
    def get_mapping(self, keyword: str, category_id: Optional[str] = None) -> Dict[str, Any]:
        """
        키워드-카테고리 매핑 가져오기
        
        Args:
            keyword: 키워드
            category_id: 카테고리 ID (선택적)
            
        Returns:
            Dict: 매핑 결과
        """
        return get_complex_mapping(keyword, category_id, self.provider)
    
    # @log_errors()
    def clear_caches(self) -> None:
        """캐시 초기화"""
        # 설정 로더 캐시 초기화
        config_loader.clear_cache()

# 싱글톤 인스턴스
_api_utils_manager = None

def get_api_utils_manager(provider: str = "naver", refresh: bool = False, **kwargs) -> APIUtilsManager:
    """
    API 유틸리티 매니저 싱글톤 인스턴스 가져오기
    
    Args:
        provider: API 제공자
        refresh: 인스턴스 새로 생성 여부
        **kwargs: 추가 초기화 매개변수
        
    Returns:
        APIUtilsManager: API 유틸리티 매니저 인스턴스
    """
    global _api_utils_manager
    
    if _api_utils_manager is None or refresh:
        _api_utils_manager = APIUtilsManager(provider, **kwargs)
    
    return _api_utils_manager
