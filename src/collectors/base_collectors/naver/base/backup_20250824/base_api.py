"""
네이버 API 기본 클래스 (BaseAPI)
- 모든 API 모듈의 부모 클래스
- 표준 메타데이터 자동 적용
- APIs_utils 강제 사용
- Error Handler 통합
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import time
import logging

# 표준 메타데이터
from .standard_metadata import StandardMetadata, get_metadata_creator

# APIs_utils 강제 사용
from ..modules.apis.APIs_utils.api_utils_manager import get_api_utils_manager
from ..modules.apis.APIs_utils.mapping_provider import get_api_endpoint

# DateManager 활용
from utils.common.date_manager import DateManager

# Error Handler 활용
from ..utils.errors.handlers.base_collector_error_handler import (
    retry_with_backoff,
    BasicCollectorErrorContext
)

# Validation 활용
from ..utils.errors.validation.base_collector_validator import (
    validate_search_response,
    ValidationResult
)


class BaseNaverAPI(ABC):
    """
    네이버 API 기본 클래스
    - 공통 기능 제공
    - 메타데이터 표준화
    - 도구 강제 사용
    """
    
    # 하위 클래스에서 반드시 정의해야 할 속성
    api_type = None  # 'blog', 'shopping', 'trend', 'datalab', 'news', 'web'
    api_name = None  # 'blog_search', 'shopping_search', etc.
    
    def __init__(self, utils_manager=None, date_manager=None, **kwargs):
        """
        초기화
        
        Args:
            utils_manager: API 유틸리티 매니저 (의존성 주입)
            date_manager: 날짜 관리자 (의존성 주입)
            **kwargs: 추가 설정
        """
        # 로거 설정
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # 의존성 주입 또는 기본값 사용
        self.utils = utils_manager or get_api_utils_manager()
        self.date_manager = date_manager or DateManager()
        self.metadata_creator = get_metadata_creator()
        
        # API URL 설정
        self.api_url = get_api_endpoint("naver", self.api_type)
        
        # 설정
        self.debug_mode = kwargs.get('debug_mode', False)
        self.use_cache = kwargs.get('use_cache', True)
        self.retry_count = kwargs.get('retry_count', 3)
        
    @retry_with_backoff(max_retries=3)
    def execute(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        API 실행 - 표준화된 흐름
        
        Args:
            request: API 요청 파라미터
            
        Returns:
            Dict: 표준 메타데이터가 포함된 응답
        """
        start_time = time.time()
        
        try:
            # 1. 날짜 설정 (DateManager 활용)
            if 'start_date' not in request and self.api_type in ['trend', 'datalab']:
                request['start_date'] = self.date_manager.get_start_date()
                request['end_date'] = self.date_manager.get_end_date()
            
            # 2. 전처리 Hook
            request = self._pre_execute(request)
            
            # 3. 파라미터 최적화 (APIs_utils 활용)
            if hasattr(self.utils, 'optimize_request_params'):
                request = self.utils.optimize_request_params(request)
            
            # 4. API 호출 (하위 클래스 구현)
            with BasicCollectorErrorContext(request.get('keyword', '')):
                response = self._call_api(request)
            
            # 5. 응답 검증 (Validation 활용)
            validation = validate_search_response(response, request.get('keyword', ''))
            if not validation.valid:
                self.logger.warning(f"Validation warning: {validation.message}")
            
            # 6. 후처리 Hook
            response = self._post_execute(response)
            
            # 7. 표준 메타데이터 추가
            processing_time = time.time() - start_time
            response = self._add_standard_metadata(response, request, processing_time)
            
            return response
            
        except Exception as e:
            self.logger.error(f"API 실행 실패: {e}")
            # 에러 메타데이터 포함
            return self._create_error_response(e, request, time.time() - start_time)
    
    def _add_standard_metadata(self, response: Dict, request: Dict, processing_time: float) -> Dict:
        """
        표준 메타데이터 추가
        
        Args:
            response: API 응답
            request: 요청 파라미터
            processing_time: 처리 시간
            
        Returns:
            Dict: 메타데이터가 추가된 응답
        """
        # 확산 타입 감지
        expansion_type = self._detect_expansion_type(request, response)
        
        # 통계 정보 계산
        total_items = len(response.get('items', []))
        
        # API 특화 메타데이터
        api_specific = self._get_api_specific_metadata(response)
        
        # 표준 메타데이터 생성
        metadata = StandardMetadata.create(
            api_type=self.api_type,
            keyword=request.get('keyword', request.get('query', '')),
            expansion_type=expansion_type,
            
            # 확산 정보
            expanded_from=request.get('expanded_from'),
            expansion_method=request.get('expansion_method'),
            group_name=request.get('group_name'),
            group_count=request.get('group_count', 0),
            expanded_count=request.get('expanded_count', 0),
            
            # 통계 정보
            total_items=total_items,
            processing_time=processing_time,
            api_calls=request.get('api_calls', 1),
            
            # 요청 파라미터
            display=request.get('display', 10),
            start=request.get('start', 1),
            sort=request.get('sort', 'sim'),
            
            # API 특화 정보
            api_specific=api_specific
        )
        
        # 기존 메타데이터와 병합
        if 'metadata' in response:
            response = StandardMetadata.merge_metadata(response, metadata)
        else:
            response.update(metadata)
        
        return response
    
    def _detect_expansion_type(self, request: Dict, response: Dict) -> str:
        """
        확산 타입 감지
        
        Args:
            request: 요청 파라미터
            response: API 응답
            
        Returns:
            str: 확산 타입 (none, ingredient, keyword_expansion)
        """
        # 요청에서 확인
        if 'expansion_type' in request:
            return request['expansion_type']
        
        # 응답에서 확인
        if 'expansion_info' in response:
            return response['expansion_info'].get('type', 'none')
        
        # 키워드 패턴으로 감지
        keyword = request.get('keyword', '')
        if any(pattern in keyword for pattern in ['성분', '건강기능식품', '화장품성분']):
            return 'ingredient'
        elif keyword in ['AI', '경제', '정책', '산업']:
            return 'keyword_expansion'
        
        return 'none'
    
    def _create_error_response(self, error: Exception, request: Dict, processing_time: float) -> Dict:
        """
        에러 응답 생성
        
        Args:
            error: 발생한 에러
            request: 요청 파라미터
            processing_time: 처리 시간
            
        Returns:
            Dict: 에러 메타데이터가 포함된 응답
        """
        return StandardMetadata.create(
            api_type=self.api_type,
            keyword=request.get('keyword', ''),
            has_error=True,
            error_type=type(error).__name__,
            error_message=str(error),
            processing_time=processing_time,
            total_items=0
        )
    
    # === Hook 메서드 (하위 클래스에서 재정의 가능) ===
    
    def _pre_execute(self, request: Dict) -> Dict:
        """
        실행 전 처리 Hook
        하위 클래스에서 재정의하여 API별 전처리 수행
        """
        return request
    
    def _post_execute(self, response: Dict) -> Dict:
        """
        실행 후 처리 Hook
        하위 클래스에서 재정의하여 API별 후처리 수행
        """
        return response
    
    # === 추상 메서드 (하위 클래스에서 반드시 구현) ===
    
    @abstractmethod
    def _call_api(self, request: Dict) -> Dict:
        """
        실제 API 호출 (하위 클래스에서 구현)
        
        Args:
            request: API 요청 파라미터
            
        Returns:
            Dict: API 응답
        """
        pass
    
    @abstractmethod
    def _get_api_specific_metadata(self, response: Dict) -> Dict:
        """
        API별 특화 메타데이터 추출 (하위 클래스에서 구현)
        
        Args:
            response: API 응답
            
        Returns:
            Dict: API 특화 메타데이터
        """
        pass
