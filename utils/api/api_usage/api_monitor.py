"""
API 사용량 모니터링 모듈

이 모듈은 여러 API 플랫폼(네이버, 카카오, 구글 등)의 사용량을 모니터링하고 
할당량 관리, 사용 패턴 분석, 사용량 경고 등 기능을 제공합니다.

특징:
- 최적화된 로깅으로 오버플로우 방지 및 자동 로그 관리
- 서비스별 API 할당량 관리 및 경고
- 사용량 통계 및 분석 기능
- 시간 기반 사용량 추적
"""

import os
import json
import time
import logging
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Callable

# utils/common 모듈 직접 임포트
from utils.common.logging_utils import get_logger, setup_optimized_logging
from utils.common.config_loader import load_config
from utils.common.path_manager import get_path_manager

# ===== 브릿지에서 통합된 유틸리티 함수 =====

def get_monitor_logger(name: str, include_source: bool = True) -> Any:
    """
    API 모니터링용 최적화된 로거 제공
    
    Args:
        name: 로거 이름 (일반적으로 API 소스 이름)
        include_source: 소스(플랫폼) 이름을 로거 이름에 포함할지 여부
        
    Returns:
        최적화된 로거 인스턴스
    """
    logger_name = f"api_monitor.{name}" if include_source else "api_monitor"
    return setup_optimized_logging(logger_name)

def get_usage_logger(source: str) -> Any:
    """
    API 사용량 로깅을 위한 전용 로거 제공
    
    Args:
        source: API 소스/플랫폼 이름 (naver, kakao, google 등)
        
    Returns:
        사용량 전용 로거 인스턴스
    """
    # 수정: log_file 매개변수 제거 (사용하지 않음)
    return get_logger(f"api_usage.{source}")

def log_api_call(logger: Any, service: str, endpoint: str, 
                response_time: float, status_code: Optional[int] = None,
                error: Optional[str] = None, **extra_data) -> None:
    """
    API 호출 정보를 구조화된 형식으로 로깅
    
    Args:
        logger: 사용량 로거 인스턴스
        service: 서비스 유형 (예: search, trend)
        endpoint: 엔드포인트 (예: web, blog)
        response_time: 응답 시간(초)
        status_code: 응답 상태 코드
        error: 오류 메시지
        extra_data: 추가 로깅 데이터
    """
    # 구조화된 로그 메시지 생성
    log_data = {
        'timestamp': datetime.now().isoformat(),
        'service': service,
        'endpoint': endpoint,
        'response_time': f"{response_time:.4f}",
        'status_code': status_code or 0,
        'error': error or '-'
    }
    
    # 추가 데이터 병합
    log_data.update(extra_data)
    
    # 탭으로 구분된 로그 형식 유지 (기존 형식과 호환)
    log_message = "\t".join([
        log_data['timestamp'],
        log_data['service'],
        log_data['endpoint'],
        log_data['response_time'],
        str(log_data['status_code']),
        log_data['error']
    ])
    
    # 로깅
    logger.info(log_message)

def load_api_config(source: str, config_name: str = "api.json") -> Dict[str, Any]:
    """
    API 설정 파일 로드
    
    Args:
        source: API 소스/플랫폼 이름 (naver, kakao, google 등)
        config_name: 설정 파일 이름
        
    Returns:
        로드된 API 설정
    """
    path_manager = get_path_manager()
    config_path = os.path.join(
        path_manager.project_root, 'config', 'apis', source, config_name
    )
    return load_config(config_path)

def load_quotas_config(source: str) -> Dict[str, Any]:
    """
    API 할당량 설정 파일 로드
    
    Args:
        source: API 소스/플랫폼 이름 (naver, kakao, google 등)
        
    Returns:
        로드된 할당량 설정 (파일이 없으면 기본값 반환)
    """
    path_manager = get_path_manager()
    quotas_path = os.path.join(
        path_manager.project_root, 'config', 'apis', source, 'quotas.json'
    )
    
    # 기본 할당량 설정 정의
    default_quotas = {
        "warning_thresholds": {"daily": 0.8, "per_second": 0.9},
        "daily_limits": {},
        "per_second_limits": {},
        "usage_tracking": {"enabled": True, "reset_time": "00:00:00"}
    }
    
    return load_config(quotas_path, default=default_quotas)

def get_api_log_path(source: str) -> str:
    """
    API 로그 파일 경로 생성
    
    Args:
        source: API 소스/플랫폼 이름 (naver, kakao, google 등)
        
    Returns:
        로그 파일 경로
    """
    path_manager = get_path_manager()
    today = datetime.now().strftime("%Y%m%d")
    
    # 로그 디렉토리 확인 및 생성
    log_dir = os.path.join(path_manager.project_root, "logs", "api_usage")
    os.makedirs(log_dir, exist_ok=True)
    
    return os.path.join(log_dir, f"{source}_usage_{today}.log")

def get_api_config_path(source: str) -> str:
    """
    API 설정 디렉토리 경로 생성
    
    Args:
        source: API 소스/플랫폼 이름 (naver, kakao, google 등)
        
    Returns:
        API 설정 디렉토리 경로
    """
    path_manager = get_path_manager()
    return os.path.join(path_manager.project_root, "config", "apis", source)

def timeit_with_logging(source: str, service: str, endpoint: str, usage_logger: Any):
    """
    API 호출 시간 측정 및 로깅용 데코레이터
    
    Args:
        source: API 소스/플랫폼 이름 (naver, kakao, google 등)
        service: 서비스 유형
        endpoint: 엔드포인트
        usage_logger: 사용량 로거 인스턴스
        
    Returns:
        데코레이터 함수
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            start_time = time.time()
            status_code = None
            error = None
            
            try:
                result = func(*args, **kwargs)
                
                # 응답에서 상태 코드 추출 시도
                if hasattr(result, 'status_code'):
                    status_code = result.status_code
                
                return result
            except Exception as e:
                error = str(e)
                raise
            finally:
                # 응답 시간 계산 및 로깅
                response_time = time.time() - start_time
                log_api_call(
                    usage_logger, service, endpoint, 
                    response_time, status_code, error
                )
        
        return wrapper
    
    return decorator

# ===== API 모니터 클래스 =====

class APIMonitor:
    """API 사용량 모니터링 클래스"""
    
    def __init__(self, source: str, config_path: Optional[str] = None):
        """
        ApiMonitor 초기화
        
        Args:
            source: API 소스 이름 (예: "naver", "kakao")
            config_path: 설정 파일의 기본 경로 (없으면 기본값 사용)
        """
        self.source = source
        
        # 최적화된 로거 설정 (오버플로우 방지)
        self.logger = get_monitor_logger(source)
        
        # 경로 관리
        if config_path is None:
            config_path = get_api_config_path(source)
        self.config_path = config_path
        
        # 통계 데이터
        self.call_count = 0
        self.error_count = 0
        self.total_response_time = 0
        
        # 서비스별 통계
        self.service_stats = {}
        
        # 모니터링 시작 시간
        self.start_time = datetime.now()
        
        # 설정 로드
        self._load_config()
        
        # 로그 파일 설정
        self._setup_logging()
        
        self.logger.info(f"{self.source} API 모니터 초기화 완료")
    
    def _load_config(self) -> None:
        """설정 파일 로드"""
        try:
            # API 설정 로드
            self.api_config = load_api_config(self.source)
            
            # 할당량 설정 로드
            self.quotas_config = load_quotas_config(self.source)
            
            # 경고 임계값
            self.warning_thresholds = self.quotas_config.get('warning_thresholds', {})
            self.daily_warning_threshold = self.warning_thresholds.get('daily', 0.8)
            self.per_second_warning_threshold = self.warning_thresholds.get('per_second', 0.9)
            
            # 일일 한도
            self.daily_limits = self.quotas_config.get('daily_limits', {})
            
            # 초당 한도
            self.per_second_limits = self.quotas_config.get('per_second_limits', {})
            
        except Exception as e:
            self.logger.error(f"API 설정 로드 실패: {str(e)}")
            # 기본값 설정
            self.api_config = {}
            self.quotas_config = {}
            self.warning_thresholds = {}
            self.daily_warning_threshold = 0.8
            self.per_second_warning_threshold = 0.9
            self.daily_limits = {}
            self.per_second_limits = {}
    
    def _setup_logging(self) -> None:
        """사용량 로깅 설정"""
        # 사용량 로깅을 위한 전용 로거
        self.log_file = get_api_log_path(self.source)
        self.usage_logger = get_usage_logger(self.source)
    
    def record_api_call(self, service: str = None, endpoint: str = None, 
                       start_time: float = None, status_code: Optional[int] = None, 
                       error: Optional[str] = None) -> None:
        """
        API 호출 기록
        
        Args:
            service: 서비스 유형 (예: "search", "trend")
            endpoint: 엔드포인트 (예: "web", "blog")
            start_time: 호출 시작 시간 (time.time())
            status_code: 응답 상태 코드
            error: 오류 메시지
        """
        # 기본값 설정 (이전 버전과의 호환성)
        if service is None:
            service = "unknown"
        
        if endpoint is None and hasattr(self, 'source'):
            # endpoint만 제공된 경우 (이전 버전 호환)
            endpoint = service
            service = self.source.lower()
        elif endpoint is None:
            endpoint = "unknown"
            
        if start_time is None:
            # 시작 시간이 제공되지 않은 경우, 현재 시간으로 가정
            # 응답 시간은 0으로 설정
            start_time = time.time()
        
        # 응답 시간 계산
        response_time = time.time() - start_time
        
        # 통계 업데이트
        self.call_count += 1
        self.total_response_time += response_time
        
        # 오류 여부
        is_error = error is not None or (status_code is not None and status_code >= 400)
        if is_error:
            self.error_count += 1
        
        # 서비스별 통계 업데이트
        service_key = f"{service}.{endpoint}"
        if service_key not in self.service_stats:
            self.service_stats[service_key] = {
                'calls': 0,
                'errors': 0,
                'total_time': 0,
                'last_call_time': None,
                'calls_last_second': 0,
                'last_second_timestamp': time.time()
            }
        
        stats = self.service_stats[service_key]
        stats['calls'] += 1
        if is_error:
            stats['errors'] += 1
        stats['total_time'] += response_time
        
        # 초당 호출 수 업데이트
        current_second = int(time.time())
        last_second = int(stats.get('last_second_timestamp', 0))
        
        if current_second == last_second:
            stats['calls_last_second'] += 1
        else:
            stats['calls_last_second'] = 1
            stats['last_second_timestamp'] = current_second
        
        stats['last_call_time'] = time.time()
        
        # 사용량 로깅
        log_api_call(
            self.usage_logger, service, endpoint, 
            response_time, status_code, error
        )
        
        # 경고 확인
        self._check_warnings(service, endpoint)
    
    def _check_warnings(self, service: str, endpoint: str) -> None:
        """
        경고 임계값 확인
        
        Args:
            service: 서비스 유형
            endpoint: 엔드포인트
        """
        # 일일 한도 확인
        if service in self.daily_limits and endpoint in self.daily_limits[service]:
            daily_limit = self.daily_limits[service][endpoint]
            service_key = f"{service}.{endpoint}"
            
            if service_key in self.service_stats:
                current_usage = self.service_stats[service_key]['calls']
                usage_ratio = current_usage / daily_limit
                
                if usage_ratio >= self.daily_warning_threshold:
                    self.logger.warning(
                        f"{self.source} API {service}.{endpoint} 일일 사용량 경고: "
                        f"{current_usage}/{daily_limit} ({usage_ratio:.1%})"
                    )
        
        # 초당 한도 확인
        if service in self.per_second_limits and endpoint in self.per_second_limits[service]:
            per_second_limit = self.per_second_limits[service][endpoint]
            service_key = f"{service}.{endpoint}"
            
            if service_key in self.service_stats:
                current_rate = self.service_stats[service_key]['calls_last_second']
                rate_ratio = current_rate / per_second_limit
                
                if rate_ratio >= self.per_second_warning_threshold:
                    self.logger.warning(
                        f"{self.source} API {service}.{endpoint} 초당 호출 경고: "
                        f"{current_rate}/{per_second_limit} ({rate_ratio:.1%})"
                    )
    
    def get_stats(self) -> Dict[str, Any]:
        """
        통계 정보 가져오기
        
        Returns:
            통계 정보 딕셔너리
        """
        # 실행 시간 계산
        uptime = datetime.now() - self.start_time
        uptime_seconds = uptime.total_seconds()
        
        # 평균 응답 시간 계산
        avg_response_time = self.total_response_time / self.call_count if self.call_count > 0 else 0
        
        # 오류율 계산
        error_rate = self.error_count / self.call_count if self.call_count > 0 else 0
        
        # 평균 초당 호출 수 계산
        calls_per_second = self.call_count / uptime_seconds if uptime_seconds > 0 else 0
        
        # 서비스별 통계 처리
        service_details = {}
        for service_key, stats in self.service_stats.items():
            service, endpoint = service_key.split('.')
            
            # 평균 응답 시간
            avg_time = stats['total_time'] / stats['calls'] if stats['calls'] > 0 else 0
            
            # 오류율
            service_error_rate = stats['errors'] / stats['calls'] if stats['calls'] > 0 else 0
            
            # 마지막 호출 이후 경과 시간
            last_call_elapsed = time.time() - stats['last_call_time'] if stats['last_call_time'] else None
            
            # 현재 비율 계산
            current_ratio = None
            if service in self.daily_limits and endpoint in self.daily_limits[service]:
                daily_limit = self.daily_limits[service][endpoint]
                current_ratio = stats['calls'] / daily_limit
            
            service_details[service_key] = {
                'calls': stats['calls'],
                'errors': stats['errors'],
                'avg_response_time': avg_time,
                'error_rate': service_error_rate,
                'calls_last_second': stats['calls_last_second'],
                'last_call_elapsed_seconds': last_call_elapsed,
                'current_usage_ratio': current_ratio
            }
        
        return {
            'source': self.source,
            'uptime': str(uptime),
            'uptime_seconds': uptime_seconds,
            'call_count': self.call_count,
            'error_count': self.error_count,
            'avg_response_time': avg_response_time,
            'error_rate': error_rate,
            'calls_per_second': calls_per_second,
            'services': service_details
        }
    
    def get_daily_usage(self) -> Dict[str, int]:
        """
        서비스별 일일 사용량 가져오기
        
        Returns:
            서비스별 호출 수 딕셔너리
        """
        result = {}
        for service_key, stats in self.service_stats.items():
            result[service_key] = stats['calls']
        return result
        
    def get_remaining_quota(self, service: str) -> int:
        """
        지정된 서비스의 남은 API 호출 할당량 가져오기
        
        Args:
            service: 서비스 유형 (예: "shopping", "blog", "trend")
            
        Returns:
            남은 호출 할당량 (없으면 기본값 10000 반환)
        """
        # 서비스별 할당량 확인
        default_quota = 10000  # 기본 할당량 (높은 값)
        
        # 일일 할당량 설정이 있는지 확인
        daily_limit = 0
        for endpoint_limits in self.daily_limits.get(service, {}).values():
            daily_limit += endpoint_limits
        
        # 할당량이 설정되어 있지 않으면 기본값 반환
        if daily_limit <= 0:
            return default_quota
            
        # 서비스 사용량 계산
        service_usage = 0
        for service_key, stats in self.service_stats.items():
            if service_key.startswith(f"{service}."):
                service_usage += stats['calls']
        
        # 남은 할당량 계산 (최소 0)
        remaining = max(0, daily_limit - service_usage)
        return remaining
        
    def is_quota_exceeded(self, service: str = None, endpoint: str = None) -> bool:
        """
        API 할당량 초과 여부 확인
        
        Args:
            service: 서비스 유형 (예: "shopping", "blog", "trend")
            endpoint: 특정 엔드포인트 (선택적)
            
        Returns:
            할당량 초과 여부
        """
        # 특정 서비스 + 엔드포인트 조합 확인
        if service and endpoint:
            service_key = f"{service}.{endpoint}"
            
            # 특정 서비스+엔드포인트에 대한 할당량 설정 확인
            if service in self.daily_limits and endpoint in self.daily_limits[service]:
                daily_limit = self.daily_limits[service][endpoint]
                current_usage = self.service_stats.get(service_key, {}).get('calls', 0)
                
                # 할당량 초과 여부 확인
                return current_usage >= daily_limit
        
        # 특정 서비스만 확인
        elif service:
            # 서비스에 속한 모든 엔드포인트 사용량 합산
            return self.get_remaining_quota(service) <= 0
        
        # 전체 사용량 확인 (참고: 실제로는 거의 사용되지 않음)
        else:
            # 모든 서비스의 남은 할당량이 0 이하인지 확인
            for service_name in self.daily_limits.keys():
                if self.get_remaining_quota(service_name) > 0:
                    return False
            return True
    
    def log_usage(self, service: str, endpoint: str, key: str, 
                  response_time: float, status_code: Optional[int] = None,
                  error: Optional[str] = None) -> None:
        """
        API 사용량 로깅 (API Manager와의 호환성을 위한 메서드)
        
        Args:
            service: 서비스 유형 (예: "search", "trend")
            endpoint: 엔드포인트 (예: "web", "blog")
            key: 사용된 API 키
            response_time: 응답 시간 (초)
            status_code: HTTP 응답 상태 코드
            error: 오류 메시지 (있는 경우)
        """
        # record_api_call 메서드로 위임
        start_time = time.time() - response_time
        self.record_api_call(
            service=service,
            endpoint=endpoint,
            start_time=start_time,
            status_code=status_code,
            error=error
        )

# ===== 공개 API 함수 =====

def timeit(source: str, service: str, endpoint: str):
    """
    API 호출 시간 측정 데코레이터
    
    Args:
        source: API 소스 이름
        service: 서비스 유형
        endpoint: 엔드포인트
        
    Returns:
        데코레이터 함수
    
    Examples:
        @timeit("naver", "search", "web")
        def search_naver(keyword):
            return naver_client.search(keyword)
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            monitor = get_api_monitor(source)
            start_time = time.time()
            status_code = None
            error = None
            
            try:
                result = func(*args, **kwargs)
                
                # 응답에서 상태 코드 추출 시도
                if hasattr(result, 'status_code'):
                    status_code = result.status_code
                
                return result
            except Exception as e:
                error = str(e)
                raise
            finally:
                monitor.record_api_call(service, endpoint, start_time, status_code, error)
        
        return wrapper
    
    return decorator

# 싱글톤 인스턴스 관리
_monitors = {}

def get_api_monitor(source: str, config_path: Optional[str] = None) -> APIMonitor:
    """
    ApiMonitor 싱글톤 인스턴스를 가져옴
    
    Args:
        source: API 소스 이름 (예: "naver", "kakao")
        config_path: 설정 파일의 기본 경로 (없으면 기본값 사용)
        
    Returns:
        ApiMonitor 인스턴스
    """
    global _monitors
    
    key = source.lower()
    if key not in _monitors:
        _monitors[key] = APIMonitor(source, config_path)
        
    return _monitors[key]

def clear_monitors():
    """모든 모니터 인스턴스 제거 (주로 테스트용)"""
    global _monitors
    _monitors = {}

# 모듈 테스트 코드
if __name__ == "__main__":
    # 네이버 API 모니터 인스턴스 생성
    monitor = get_api_monitor("naver")
    
    # 샘플 API 호출 기록
    monitor.record_api_call("search", "web", time.time() - 0.5, 200)
    monitor.record_api_call("search", "blog", time.time() - 0.8, 200)
    monitor.record_api_call("search", "news", time.time() - 0.3, 400, "Bad Request")
    
    # 통계 출력
    stats = monitor.get_stats()
    print(f"API 통계: 총 {stats['call_count']}회 호출, 오류율 {stats['error_rate']*100:.1f}%")
    print(f"평균 응답 시간: {stats['avg_response_time']*1000:.1f}ms")
    
    # 서비스별 통계
    for service_key, service_stats in stats['services'].items():
        print(f"- {service_key}: {service_stats['calls']}회 호출, "
              f"오류 {service_stats['errors']}회")
