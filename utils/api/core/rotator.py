"""
API 키 로테이션 관리 모듈

이 모듈은 여러 API 키의 로테이션, 상태 관리, 사용량 추적을 담당합니다.
여러 API 키를 효율적으로 사용하기 위한 다양한 전략(라운드 로빈, 사용량 기반, 오류율 기반)을 제공합니다.
"""

import os
import json
import time
import logging
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Callable

from utils.common.config_loader import load_config, get_config_loader

# utils.core.errors 대신 간단한 에러 클래스 정의
class ConfigError(Exception): pass
class ApiError(Exception): pass

# 로거 설정
logger = logging.getLogger(__name__)

class ApiKeyRotator:
    """API 키 로테이션 관리 클래스"""
    
    def __init__(self, source: str, config_path: Optional[str] = None):
        """
        ApiKeyRotator 초기화
        
        Args:
            source: API 소스 이름 (예: "naver", "kakao")
            config_path: 설정 파일의 기본 경로 (없으면 기본값 사용)
        """
        self.source = source
        self.config_path = config_path
        self.reset_counter = 0
        
        # 설정 로드
        self._load_config()
        
        # 현재 키 인덱스 초기화
        self.current_key_index = 0
        self.last_rotation_time = time.time()
    
    def _load_config(self) -> None:
        """설정 파일 로드"""
        try:
            # 기본 경로 설정
            if self.config_path is None:
                self.config_path = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
                    "config", "apis", self.source
                )
            
            # 키 설정 로드
            # 네이버 API인 경우 naver_keys.json 사용
            if self.source.lower() == "naver":
                keys_path = os.path.join(self.config_path, "naver_keys.json")
            elif self.source.lower() == "kakao":
                keys_path = os.path.join(self.config_path, "kakao_keys.json")
            else:
                keys_path = os.path.join(self.config_path, "keys.json")
            self.keys_config = load_config(keys_path)
            
            if not self.keys_config or 'keys' not in self.keys_config:
                logger.error(f"{self.source} API 키 설정을 찾을 수 없음")
                raise ConfigError(f"{self.source} API 키 설정을 찾을 수 없음")
            
            # 로테이션 설정 확인
            self.rotation_settings = self.keys_config.get('rotation_settings', {})
            self.rotation_method = self.rotation_settings.get('method', 'round_robin')
            self.reset_interval = self.rotation_settings.get('reset_interval', 'daily')
            self.reset_time = self.rotation_settings.get('reset_time', '00:00:00')
            self.error_threshold = self.rotation_settings.get('error_threshold', 5)
            
            # 할당량 설정 로드
            quotas_path = os.path.join(self.config_path, "quotas.json")
            try:
                self.quotas_config = load_config(quotas_path)
            except:
                logger.warning(f"{self.source} API 할당량 설정을 찾을 수 없음, 기본값 사용")
                self.quotas_config = {}
            
            logger.info(f"{self.source} API 키 로테이터 초기화 완료 (키 {len(self.keys_config['keys'])}개)")
            
        except Exception as e:
            logger.error(f"API 키 설정 로드 실패: {str(e)}")
            raise ConfigError(f"API 키 설정 로드 실패: {str(e)}")
    
    def _save_config(self) -> None:
        """설정 파일 저장"""
        try:
            # 네이버인 경우 naver_keys.json에 저장, 카카오인 경우 kakao_keys.json에 저장, 다른 소스는 keys.json에 저장
            if self.source.lower() == "naver":
                keys_path = os.path.join(self.config_path, "naver_keys.json")
            elif self.source.lower() == "kakao":
                keys_path = os.path.join(self.config_path, "kakao_keys.json")
            else:
                keys_path = os.path.join(self.config_path, "keys.json")
                
            with open(keys_path, 'w', encoding='utf-8') as f:
                json.dump(self.keys_config, f, indent=2, ensure_ascii=False)
            logger.debug(f"{self.source} API 키 설정 저장 완료")
        except Exception as e:
            logger.error(f"API 키 설정 저장 실패: {str(e)}")
            raise ConfigError(f"API 키 설정 저장 실패: {str(e)}")
    
    def get_next_key(self, service_type: Optional[str] = None) -> Dict[str, Any]:
        """
        다음 사용 가능한 키 가져오기
        
        Args:
            service_type: 서비스 유형 (API 엔드포인트 또는 기능 유형)
            
        Returns:
            API 키 정보 딕셔너리
            
        Raises:
            ApiError: 사용 가능한 키가 없는 경우
        """
        # 일일 사용량 재설정 확인
        self._check_daily_reset()
        
        # 키 목록
        keys = self.keys_config.get('keys', [])
        if not keys:
            logger.error(f"{self.source} API 키가 없음")
            raise ApiError(f"{self.source} API 키가 없음")
        
        # 로테이션 메서드에 따라 다음 키 선택
        if self.rotation_method == 'round_robin':
            key = self._get_key_round_robin(keys)
        elif self.rotation_method == 'least_used':
            key = self._get_key_least_used(keys, service_type)
        elif self.rotation_method == 'error_based':
            key = self._get_key_error_based(keys)
        elif self.rotation_method == 'priority':
            key = self._get_key_priority(keys)
        elif self.rotation_method == 'random':
            key = self._get_key_random(keys)
        else:
            # 기본값: 라운드 로빈
            key = self._get_key_round_robin(keys)
        
        # 선택된 키가 없으면 오류
        if not key:
            logger.error(f"{self.source} 사용 가능한 API 키 없음")
            raise ApiError(f"{self.source} 사용 가능한 API 키 없음")
            
        return key
    
    def _get_key_round_robin(self, keys: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """라운드 로빈 방식으로 다음 키 선택 (근본적 수정 버전)"""
        # 활성 키만 필터링
        active_keys = [k for k in keys if k.get('is_active', True)]
        if not active_keys:
            return None
        
        # 현재 인덱스가 활성 키 범위를 벗어나면 초기화
        if self.current_key_index >= len(active_keys):
            self.current_key_index = 0
        
        # 현재 키 선택
        selected_key = active_keys[self.current_key_index]
        
        # 다음 호출을 위해 인덱스 증가
        self.current_key_index = (self.current_key_index + 1) % len(active_keys)
        
        return selected_key
    
    def _get_key_least_used(self, keys: List[Dict[str, Any]], service_type: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """사용량이 가장 적은 키 선택"""
        # 활성 키만 필터링
        active_keys = [k for k in keys if k.get('is_active', True)]
        if not active_keys:
            return None
        
        # 서비스 유형별 사용량 필드
        usage_field = 'daily_usage'
        if service_type:
            usage_field = f'daily_usage_{service_type}'
        
        # 사용량 기준 정렬
        sorted_keys = sorted(active_keys, key=lambda k: k.get(usage_field, 0))
        return sorted_keys[0] if sorted_keys else None
    
    def _get_key_error_based(self, keys: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """오류가 적은 키 선택"""
        # 활성 키만 필터링
        active_keys = [k for k in keys if k.get('is_active', True)]
        if not active_keys:
            return None
        
        # 오류 수 기준 정렬
        sorted_keys = sorted(active_keys, key=lambda k: k.get('error_count', 0))
        return sorted_keys[0] if sorted_keys else None
    
    def _get_key_priority(self, keys: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """우선순위가 높은 키 선택"""
        # 활성 키만 필터링
        active_keys = [k for k in keys if k.get('is_active', True)]
        if not active_keys:
            return None
        
        # 우선순위 기준 정렬 (낮은 값이 높은 우선순위)
        sorted_keys = sorted(active_keys, key=lambda k: k.get('priority', 999))
        return sorted_keys[0] if sorted_keys else None
    
    def _get_key_random(self, keys: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """무작위 키 선택"""
        # 활성 키만 필터링
        active_keys = [k for k in keys if k.get('is_active', True)]
        if not active_keys:
            return None
        
        return random.choice(active_keys)
    
    def _check_daily_reset(self) -> None:
        """일일 사용량 재설정 확인"""
        try:
            # 마지막 재설정 이후 24시간이 지났는지 확인
            if self.reset_interval == 'daily' and self.reset_counter % 100 == 0:
                now = datetime.now()
                reset_time_parts = self.reset_time.split(':')
                reset_hour = int(reset_time_parts[0])
                reset_minute = int(reset_time_parts[1]) if len(reset_time_parts) > 1 else 0
                
                # 오늘 재설정 시간
                today_reset = datetime(now.year, now.month, now.day, reset_hour, reset_minute)
                
                # 현재 시간이 오늘의 재설정 시간 이후이고, 마지막 재설정이 오늘 재설정 시간 이전인 경우
                if now >= today_reset:
                    # keys 배열 내의 각 키에 대해 daily_usage 재설정
                    reactivated_count = 0
                    for key in self.keys_config.get('keys', []):
                        # daily_usage로 시작하는 모든 필드 재설정
                        for field in list(key.keys()):
                            if field.startswith('daily_usage'):
                                key[field] = 0
                        
                        # 오류 횟수도 재설정 (옵션)
                        if 'error_count' in key:
                            key['error_count'] = 0
                        
                        # 비활성화된 키 재활성화
                        if not key.get('is_active', True):
                            key['is_active'] = True
                            reactivated_count += 1
                            logger.info(f"{self.source} API 키 {key.get('id')} 재활성화")
                    
                    # 설정 저장
                    self._save_config()
                    logger.info(f"{self.source} API 키 일일 사용량 재설정 완료 (재활성화된 키: {reactivated_count}개)")
            
            # 카운터 증가
            self.reset_counter += 1
            
        except Exception as e:
            logger.error(f"일일 사용량 재설정 실패: {str(e)}")
    
    def mark_key_used(self, key_id: str, usage_count: int = 1, service_type: Optional[str] = None) -> None:
        """
        키 사용 표시
        
        Args:
            key_id: 키 ID
            usage_count: 사용 횟수
            service_type: 서비스 유형 (API 엔드포인트 또는 기능 유형)
        """
        try:
            # keys 배열에서 해당 ID의 키 찾기
            for key in self.keys_config.get('keys', []):
                if key.get('id') == key_id:
                    # 기본 일일 사용량 필드 업데이트
                    key['daily_usage'] = key.get('daily_usage', 0) + usage_count
                    key['last_used'] = datetime.now().isoformat()
                    
                    # 서비스 유형별 사용량 필드 업데이트
                    if service_type:
                        field_name = f'daily_usage_{service_type}'
                        key[field_name] = key.get(field_name, 0) + usage_count
                    
                    # 일정 주기로 설정 저장
                    if key['daily_usage'] % 10 == 0:
                        self._save_config()
                    
                    # 일일 한도 확인
                    self._check_daily_limit(key)
                    
                    logger.debug(f"{self.source} API 키 {key_id} 사용 표시: {usage_count}회")
                    return
            
            logger.warning(f"{self.source} API 키 {key_id}를 찾을 수 없음")
            
        except Exception as e:
            logger.error(f"키 사용 표시 실패: {str(e)}")
    
    def mark_key_error(self, key_id: str, error_type: str, error_code: Optional[int] = None) -> None:
        """
        키 오류 표시
        
        Args:
            key_id: 키 ID
            error_type: 오류 유형
            error_code: 오류 코드
        """
        try:
            # keys 배열에서 해당 ID의 키 찾기
            for key in self.keys_config.get('keys', []):
                if key.get('id') == key_id:
                    # 오류 횟수 증가
                    key['error_count'] = key.get('error_count', 0) + 1
                    
                    # 마지막 오류 정보 업데이트
                    key['last_error'] = {
                        'type': error_type,
                        'code': error_code,
                        'time': datetime.now().isoformat()
                    }
                    
                    # 오류 임계값 초과 시 키 비활성화
                    if key['error_count'] >= self.error_threshold:
                        key['is_active'] = False
                        logger.warning(f"{self.source} API 키 {key_id} 비활성화: 오류 임계값 초과 ({key['error_count']}회)")
                    
                    # 설정 저장
                    self._save_config()
                    
                    logger.debug(f"{self.source} API 키 {key_id} 오류 표시: {error_type}")
                    return
            
            logger.warning(f"{self.source} API 키 {key_id}를 찾을 수 없음")
            
        except Exception as e:
            logger.error(f"키 오류 표시 실패: {str(e)}")
    
    def _check_daily_limit(self, key: Dict[str, Any]) -> None:
        """일일 한도 확인"""
        # 할당량 설정 확인
        daily_limit = self.rotation_settings.get('daily_limit_per_key')
        if not daily_limit:
            # quotas.json에서 한도 가져오기
            try:
                if self.quotas_config:
                    # 일반적인 일일 한도
                    daily_limits = self.quotas_config.get('daily_limits', {})
                    if daily_limits:
                        # 첫 번째 서비스의 첫 번째 엔드포인트 한도를 기본값으로 사용
                        for service, endpoints in daily_limits.items():
                            if isinstance(endpoints, dict):
                                for endpoint, limit in endpoints.items():
                                    # 타입 체크 추가 - 숫자만 허용
                                    if isinstance(limit, (int, float)):
                                        daily_limit = limit
                                        break
                            if daily_limit:
                                break
            except:
                pass
        
        # 기본 일일 한도
        if not daily_limit:
            daily_limit = 10000
        
        # 한도 확인 - 타입 체크 추가
        if isinstance(daily_limit, (int, float)) and key.get('daily_usage', 0) >= daily_limit:
            key['is_active'] = False
            logger.warning(f"{self.source} API 키 {key.get('id')} 비활성화: 일일 한도 도달 ({key.get('daily_usage')}/{daily_limit})")
    
    def reactivate_keys(self) -> int:
        """
        비활성화된 키를 재활성화
        
        Returns:
            재활성화된 키 수
        """
        count = 0
        for key in self.keys_config.get('keys', []):
            if not key.get('is_active', True):
                # 일일 사용량이 한도 미만인 경우에만 재활성화
                daily_limit = self.rotation_settings.get('daily_limit_per_key', 10000)
                if key.get('daily_usage', 0) < daily_limit:
                    key['is_active'] = True
                    key['error_count'] = 0
                    count += 1
                    logger.info(f"{self.source} API 키 {key.get('id')} 재활성화")
        
        if count > 0:
            self._save_config()
            
        return count
    
    def get_status(self) -> Dict[str, Any]:
        """
        로테이터 상태 정보 가져오기
        
        Returns:
            상태 정보 딕셔너리
        """
        total_keys = len(self.keys_config.get('keys', []))
        active_keys = len([k for k in self.keys_config.get('keys', []) if k.get('is_active', True)])
        
        # 총 사용량 계산
        total_usage = sum(k.get('daily_usage', 0) for k in self.keys_config.get('keys', []))
        
        # 오류율 계산
        total_errors = sum(k.get('error_count', 0) for k in self.keys_config.get('keys', []))
        error_rate = (total_errors / total_usage) if total_usage > 0 else 0
        
        return {
            'source': self.source,
            'total_keys': total_keys,
            'active_keys': active_keys,
            'rotation_method': self.rotation_method,
            'reset_interval': self.reset_interval,
            'total_usage': total_usage,
            'total_errors': total_errors,
            'error_rate': error_rate,
            'last_rotation_time': self.last_rotation_time
        }

# 싱글톤 인스턴스 관리
_rotators = {}

def get_api_key_rotator(source: str, config_path: Optional[str] = None) -> ApiKeyRotator:
    """
    ApiKeyRotator 싱글톤 인스턴스를 가져옴
    
    Args:
        source: API 소스 이름 (예: "naver", "kakao")
        config_path: 설정 파일의 기본 경로 (없으면 기본값 사용)
        
    Returns:
        ApiKeyRotator 인스턴스
    """
    global _rotators
    
    key = source.lower()
    if key not in _rotators:
        _rotators[key] = ApiKeyRotator(source, config_path)
        
    return _rotators[key]

def clear_rotators():
    """모든 로테이터 인스턴스 제거 (주로 테스트용)"""
    global _rotators
    _rotators = {}
