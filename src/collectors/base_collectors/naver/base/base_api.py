"""
네이버 API 기본 클래스 (통합 버전)
- 모든 API 모듈의 부모 클래스
- 표준 메타데이터 자동 적용
- APIs_utils 강제 사용
- Error Handler 통합
- 고품질 데이터 수집 기능 (선택적)
- 개별 API 데이터 저장 기능 추가
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Tuple, Set
import time
import logging
import hashlib

# 표준 메타데이터
from .standard_metadata import StandardMetadata, get_metadata_creator

# 데이터 저장 기능 추가
from .save_mixin import SaveDataMixin

# 품질 지표 (선택적 사용)
try:
    from .quality_metrics import IntegratedQualityManager
    QUALITY_METRICS_AVAILABLE = True
except ImportError:
    QUALITY_METRICS_AVAILABLE = False

# APIs_utils 강제 사용
from ..modules.apis.APIs_utils.api_utils_manager import get_api_utils_manager
from ..modules.apis.APIs_utils.mapping_provider import get_api_endpoint

# DateManager 활용
from utils.common.date_manager import DateManager

# Error Handler - optional로 변경
try:
    from ..utils.errors.handlers.base_collector_error_handler import (
        BasicCollectorErrorContext
    )
except ImportError:
    BasicCollectorErrorContext = None

# retry_with_backoff - 간단한 구현
def retry_with_backoff(max_retries=3, backoff_factor=2):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise
                    import time
                    time.sleep(backoff_factor ** attempt)
            return None
        return wrapper
    return decorator

# Validation - optional로 변경
try:
    from ..utils.errors.validation.base_collector_validator import (
        validate_search_response,
        ValidationResult
    )
except ImportError:
    def validate_search_response(data):
        return {'valid': True, 'errors': []}
    
    class ValidationResult:
        def __init__(self, valid=True, errors=None):
            self.valid = valid
            self.errors = errors or []


class BaseNaverAPI(ABC, SaveDataMixin):
    """
    네이버 API 기본 클래스 (통합 버전)
    - 공통 기능 제공
    - 메타데이터 표준화
    - 도구 강제 사용
    - 고품질 데이터 수집 (선택적)
    """
    
    # 하위 클래스에서 반드시 정의해야 할 속성
    api_type = None  # 'blog', 'shopping', 'trend', 'datalab', 'news', 'web'
    api_name = None  # 'blog_search', 'shopping_search', etc.
    
    # 기본 설정 값
    default_display = 10  # 기본 검색 결과 수 (Issue #1 해결)
    
    # 품질 관리 옵션 (선택적)
    enable_quality_check = False  # 품질 검증 활성화
    enable_deduplication = False  # 중복 제거 활성화
    enable_enrichment = False     # 데이터 보강 활성화
    quality_threshold = 0.6       # 기본 품질 임계값
    
    def __init__(self, utils_manager=None, date_manager=None, 
                 enable_quality=False, **kwargs):
        """
        초기화
        
        Args:
            utils_manager: API Utils Manager 인스턴스
            date_manager: Date Manager 인스턴스
            enable_quality: 품질 관리 기능 활성화 여부
            **kwargs: 추가 설정
        """
        # 필수 속성 검증
        if self.api_type is None or self.api_name is None:
            raise NotImplementedError(
                "하위 클래스에서 api_type과 api_name을 정의해야 합니다"
            )
        
        # Logger 설정
        self.logger = logging.getLogger(f"naver.{self.api_type}")
        
        # Utils Manager (강제 사용)
        self.utils_manager = utils_manager or get_api_utils_manager()
        
        # Date Manager (강제 사용)
        self.date_manager = date_manager or DateManager()
        
        # Metadata Creator
        self.metadata_creator = get_metadata_creator(self.api_type)
        
        # 품질 관리 설정
        if enable_quality:
            self.enable_quality_check = True
            self.enable_deduplication = kwargs.get('enable_deduplication', True)
            self.enable_enrichment = kwargs.get('enable_enrichment', True)
            self.quality_threshold = kwargs.get('quality_threshold', 0.6)
            
            # 품질 관리자 초기화
            if QUALITY_METRICS_AVAILABLE:
                self.quality_manager = IntegratedQualityManager()
            
            # 중복 검출용 해시 세트
            self.seen_hashes: Set[str] = set()
        
        # 디버그 모드
        self.debug_mode = kwargs.get('debug', False)
        
        # 통계 수집
        self.stats = {
            'api_calls': 0,
            'success_calls': 0,
            'failed_calls': 0,
            'total_items': 0,
            'filtered_items': 0,
            'cache_hits': 0
        }
    
    def execute(self, request: Dict) -> Dict:
        """
        API 실행 (Template Method Pattern)
        
        Args:
            request: API 요청 데이터
            
        Returns:
            API 응답 데이터 (표준 메타데이터 포함)
        """
        start_time = time.time()
        
        try:
            # 1. 전처리
            request = self._pre_execute(request)
            
            # 2. 파라미터 검증
            is_valid, validation_result = self._validate_request(request)
            if not is_valid:
                return self._create_error_response(
                    ValueError(f"Invalid request: {validation_result}"),
                    request, 
                    time.time() - start_time
                )
            
            # 3. 파라미터 최적화 (APIs_utils 활용)
            request = self._optimize_request(request)
            
            # 4. API 호출 (재시도 포함)
            response = self._call_api_with_retry(request)
            
            # 5. 응답 검증
            is_valid, validation_result = self._validate_response(response)
            if not is_valid:
                return self._create_error_response(
                    ValueError(f"Invalid response: {validation_result}"),
                    request,
                    time.time() - start_time
                )
            
            # 6. 고품질 처리 파이프라인 (선택적)
            if self.enable_quality_check:
                response = self._quality_pipeline(response, request)
            
            # 7. 후처리
            response = self._post_execute(response)
            
            # 8. 메타데이터 추가
            processing_time = time.time() - start_time
            response = self._add_metadata(response, request, processing_time)
            
            # 통계 업데이트
            self.stats['api_calls'] += 1
            self.stats['success_calls'] += 1
            self.stats['total_items'] += len(response.get('items', []))
            
            return response
            
        except Exception as e:
            self.logger.error(f"API execution failed: {e}")
            self.stats['api_calls'] += 1
            self.stats['failed_calls'] += 1
            return self._create_error_response(e, request, time.time() - start_time)
    
    # ==================== 필수 구현 메서드 ====================
    
    @abstractmethod
    def _call_api(self, request: Dict) -> Dict:
        """
        실제 API 호출 (하위 클래스에서 구현)
        
        Args:
            request: API 요청 데이터
            
        Returns:
            API 응답 데이터
        """
        pass
    
    @abstractmethod
    def _check_required_fields(self, item: Dict) -> Tuple[bool, List[str]]:
        """
        필수 필드 체크 (하위 클래스에서 구현)
        
        Args:
            item: 검증할 아이템
            
        Returns:
            (완전성 여부, 누락된 필드 리스트)
        """
        pass
    
    # ==================== Hook 메서드 (선택적 오버라이드) ====================
    
    def _pre_execute(self, request: Dict) -> Dict:
        """전처리 Hook"""
        return request
    
    def _post_execute(self, response: Dict) -> Dict:
        """후처리 Hook"""
        return response
    
    # ==================== 내부 메서드 ====================
    
    def _validate_request(self, request: Dict) -> Tuple[bool, Any]:
        """요청 검증"""
        # 기본 검증 (키워드 필수)
        if not request.get('keyword'):
            return False, "keyword is required"
        return True, None
    
    def _validate_response(self, response: Dict) -> Tuple[bool, Any]:
        """응답 검증"""
        # Error Handler의 Validator 활용
        validation_result = validate_search_response(response, self.api_type)
        return validation_result.is_valid, validation_result.errors
    
    def _optimize_request(self, request: Dict) -> Dict:
        """요청 최적화 (APIs_utils 활용)"""
        return self.utils_manager.optimize_request_params(
            self.api_type,
            request
        )
    
    def _call_api_with_retry(self, request: Dict) -> Dict:
        """재시도 로직이 포함된 API 호출"""
        
        @retry_with_backoff(max_retries=3, backoff_factor=2)
        def _make_call():
            return self._call_api(request)
        
        return _make_call()
    
    def _add_metadata(self, response: Dict, request: Dict, processing_time: float) -> Dict:
        """표준 메타데이터 추가"""
        metadata = self.metadata_creator.create_metadata(
            keyword=request.get('keyword'),
            search_options=request.get('search_options', {}),
            processing_time=processing_time,
            total_count=len(response.get('items', [])),
            api_type=self.api_type
        )
        
        # 기존 메타데이터와 병합
        if 'metadata' in response:
            response['metadata'].update(metadata)
        else:
            response['metadata'] = metadata
        
        return response
    
    def _create_error_response(self, error: Exception, request: Dict, 
                              processing_time: float) -> Dict:
        """에러 응답 생성"""
        return {
            'status': 'error',
            'error': str(error),
            'error_type': type(error).__name__,
            'request': request,
            'metadata': self.metadata_creator.create_metadata(
                keyword=request.get('keyword'),
                search_options=request.get('search_options', {}),
                processing_time=processing_time,
                api_type=self.api_type,
                error=str(error)
            ),
            'items': []
        }
    
    # ==================== 품질 관리 메서드 ====================
    
    def _quality_pipeline(self, response: Dict, request: Dict) -> Dict:
        """
        고품질 데이터 처리 파이프라인
        """
        if not self.enable_quality_check:
            return response
        
        # 1. 데이터 완전성 검증
        response = self._validate_completeness(response)
        
        # 2. 중복 제거
        if self.enable_deduplication:
            response = self._remove_duplicates(response)
        
        # 3. 데이터 보강
        if self.enable_enrichment:
            response = self._enrich_data(response, request)
        
        # 4. 품질 점수 계산
        if QUALITY_METRICS_AVAILABLE:
            response = self._calculate_quality_scores(response)
        
        # 5. 저품질 데이터 필터링
        response = self._filter_low_quality(response)
        
        # 6. 정렬 및 순위 지정
        response = self._rank_by_quality(response)
        
        return response
    
    def _validate_completeness(self, response: Dict) -> Dict:
        """데이터 완전성 검증"""
        if 'items' not in response:
            return response
        
        valid_items = []
        incomplete_count = 0
        
        for item in response.get('items', []):
            is_complete, missing_fields = self._check_required_fields(item)
            
            if is_complete:
                valid_items.append(item)
            else:
                incomplete_count += 1
                if self.debug_mode:
                    self.logger.debug(f"Incomplete item missing: {missing_fields}")
        
        response['items'] = valid_items
        response.setdefault('quality_stats', {})['incomplete_removed'] = incomplete_count
        
        return response
    
    def _remove_duplicates(self, response: Dict) -> Dict:
        """중복 데이터 제거"""
        if 'items' not in response:
            return response
        
        unique_items = []
        duplicate_count = 0
        
        for item in response.get('items', []):
            item_hash = self._calculate_item_hash(item)
            
            if item_hash not in self.seen_hashes:
                self.seen_hashes.add(item_hash)
                unique_items.append(item)
            else:
                duplicate_count += 1
        
        response['items'] = unique_items
        response.setdefault('quality_stats', {})['duplicates_removed'] = duplicate_count
        
        return response
    
    def _calculate_item_hash(self, item: Dict) -> str:
        """아이템 해시 계산 (중복 검출용)"""
        # 기본 구현: title + link 조합
        key_parts = []
        
        if 'title' in item:
            key_parts.append(item['title'])
        if 'link' in item:
            key_parts.append(item['link'])
        if not key_parts and 'id' in item:
            key_parts.append(str(item['id']))
        
        key_string = '|'.join(key_parts)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _enrich_data(self, response: Dict, request: Dict) -> Dict:
        """데이터 보강 (하위 클래스에서 오버라이드)"""
        return response
    
    def _calculate_quality_scores(self, response: Dict) -> Dict:
        """품질 점수 계산"""
        if not QUALITY_METRICS_AVAILABLE or 'items' not in response:
            return response
        
        for item in response.get('items', []):
            # API별 품질 메트릭 사용
            quality_score = self.quality_manager.calculate_quality_score(
                item, 
                self.api_type
            )
            item['quality_score'] = quality_score
        
        return response
    
    def _filter_low_quality(self, response: Dict) -> Dict:
        """저품질 데이터 필터링"""
        if 'items' not in response:
            return response
        
        filtered_items = []
        filtered_count = 0
        
        for item in response.get('items', []):
            quality_score = item.get('quality_score', 1.0)
            
            if quality_score >= self.quality_threshold:
                filtered_items.append(item)
            else:
                filtered_count += 1
        
        response['items'] = filtered_items
        response.setdefault('quality_stats', {})['low_quality_filtered'] = filtered_count
        self.stats['filtered_items'] += filtered_count
        
        return response
    
    def _rank_by_quality(self, response: Dict) -> Dict:
        """품질 점수로 정렬"""
        if 'items' not in response or not response['items']:
            return response
        
        # quality_score가 있는 경우만 정렬
        if 'quality_score' in response['items'][0]:
            response['items'] = sorted(
                response['items'],
                key=lambda x: x.get('quality_score', 0),
                reverse=True
            )
        
        return response
    
    def get_date_range(self, period: str = '30d') -> Dict[str, str]:
        """DateManager를 통한 날짜 범위 제공
        
        Args:
            period: 기간 문자열 (예: '30d', '7d', 'realtime' 등)
            
        Returns:
            {'start': 'YYYY-MM-DD', 'end': 'YYYY-MM-DD'}
        """
        # 기간 형식 파싱 (예: '30d' -> 30일)
        if period.endswith('d'):
            # 일 단위 지정
            days = int(period[:-1])
            # DateManager의 동적 날짜 계산 활용
            from datetime import datetime, timedelta
            end_date = self.date_manager.get_end_date()
            # end_date를 기준으로 start_date 계산
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            start_dt = end_dt - timedelta(days=days)
            return {
                'start': start_dt.strftime('%Y-%m-%d'),
                'end': end_date
            }
        else:
            # 모드 지정 (예: 'realtime', 'historical_2023' 등)
            dates = self.date_manager.get_default_dates(period)
            return {
                'start': dates['start_date'],
                'end': dates['end_date']
            }
    
    def get_stats(self) -> Dict:
        """통계 반환"""
        return self.stats.copy()
    
    def collect_with_metadata(
        self,
        keyword: str,
        expansion_info: Optional[Dict] = None,
        save_individual: bool = True
    ) -> Dict[str, Any]:
        """
        메타데이터가 포함된 데이터 수집 + 개별 저장
        
        Args:
            keyword: 검색 키워드
            expansion_info: 확산 정보
            save_individual: 개별 저장 여부 (기본값: True)
            
        Returns:
            수집된 데이터와 메타데이터
        """
        try:
            self.logger.info(f"[{self.api_type}] 수집 시작: {keyword}")
            
            # 1. 데이터 수집
            request = {
                'keyword': keyword,
                'display': self.default_display,  # 이제 정의됨 (Issue #1 해결)
                'start': 1
            }
            
            # API 실행
            response = self.execute(request)
            
            # 2. 메타데이터 추가
            if self.metadata_creator:
                response = self.metadata_creator.create_response_with_metadata(
                    api_type=self.api_type,
                    keyword=keyword,
                    data=response,
                    expansion_type=expansion_info.get('type', 'none') if expansion_info else 'none'
                )
            
            # 3. 개별 API 데이터 저장 (새로 추가!)
            saved_path = None
            if save_individual:
                saved_path = self.save_api_data(response, keyword)
                if saved_path:
                    self.logger.info(f"[{self.api_type}] 개별 데이터 저장 완료: {saved_path}")
                else:
                    self.logger.warning(f"[{self.api_type}] 개별 데이터 저장 실패")
            
            # 4. 통계 업데이트
            if response.get('items'):
                self.stats['total_items'] += len(response['items'])
            
            return {
                'success': True,
                'data': response,
                'saved_path': saved_path
            }
            
        except Exception as e:
            self.logger.error(f"[{self.api_type}] 수집 실패: {str(e)}")
            return {
                'success': False,
                'data': {'items': [], 'error': str(e)},
                'saved_path': None
            }


# 하위 호환성을 위한 별칭
EnhancedBaseNaverAPI = BaseNaverAPI
