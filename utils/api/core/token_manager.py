"""
카카오 API 토큰 관리 모듈

이 모듈은 카카오 API의 OAuth 토큰을 관리합니다. 토큰의 유효성 검사, 자동 갱신,
상태 모니터링, 안전한 저장 등의 기능을 제공합니다. 싱글톤 패턴으로 구현되어
전체 시스템에서 일관된 토큰 관리가 가능합니다.
"""

import os
import json
import time
import logging
import threading
import requests
import base64
import hashlib
import traceback
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Callable, Union

from utils.core.config import load_config, merge_configs
from utils.core.errors import ApiError, ConfigError

# 로거 설정
logger = logging.getLogger(__name__)

class TokenStatus:
    """토큰 상태 열거형"""
    VALID = 'valid'             # 유효함
    EXPIRING_SOON = 'expiring'  # 곧 만료됨
    EXPIRED = 'expired'         # 만료됨
    INVALID = 'invalid'         # 유효하지 않음
    REFRESHING = 'refreshing'   # 갱신 중
    UNKNOWN = 'unknown'         # 알 수 없음

class TokenValidationError(Exception):
    """토큰 유효성 검증 오류"""
    pass

class TokenRefreshError(Exception):
    """토큰 갱신 오류"""
    pass

class TokenStorageError(Exception):
    """토큰 저장 오류"""
    pass

class TokenValidator:
    """토큰 유효성 검증 클래스"""
    
    def __init__(self, api_config: Dict[str, Any]):
        """
        TokenValidator 초기화
        
        Args:
            api_config: API 설정 딕셔너리
        """
        self.api_config = api_config
        
    def validate(self, token_info: Dict[str, Any]) -> Tuple[bool, str, Optional[str]]:
        """
        토큰 유효성 검증
        
        Args:
            token_info: 토큰 정보 딕셔너리
            
        Returns:
            (유효 여부, 상태 코드, 오류 메시지)
        """
        # 필수 필드 확인
        if not token_info.get('access_token'):
            return False, TokenStatus.INVALID, "액세스 토큰이 없음"
            
        # 만료 시간 확인
        expires_at = token_info.get('token_expires_at')
        if not expires_at:
            return False, TokenStatus.UNKNOWN, "만료 시간 정보가 없음"
            
        # 만료 시간을 datetime으로 변환
        try:
            expires_datetime = datetime.fromisoformat(expires_at)
            # 시간대 정보 제거 (naive datetime으로 변환)
            if expires_datetime.tzinfo is not None:
                expires_datetime = expires_datetime.replace(tzinfo=None)
        except ValueError:
            return False, TokenStatus.UNKNOWN, f"만료 시간 형식 오류: {expires_at}"
            
        # 현재 시간과 비교
        now = datetime.now()
        
        # 이미 만료됨
        if now >= expires_datetime:
            return False, TokenStatus.EXPIRED, "토큰이 만료됨"
            
        # 10분 내로 만료 예정
        if now >= expires_datetime - timedelta(minutes=10):
            return True, TokenStatus.EXPIRING_SOON, "토큰이 곧 만료됨"
            
        # 테스트 API 호출로 실제 유효성 확인 (선택적)
        if self._should_test_api_call():
            is_valid, error_msg = self._test_api_call(token_info['access_token'])
            if not is_valid:
                return False, TokenStatus.INVALID, f"API 테스트 실패: {error_msg}"
                
        return True, TokenStatus.VALID, None
        
    def _should_test_api_call(self) -> bool:
        """
        API 테스트 호출이 필요한지 확인
        
        Returns:
            테스트 필요 여부
        """
        # 1시간에 한 번 정도 테스트 (현재 시간의 분이 0~4분 사이일 때)
        current_minute = datetime.now().minute
        return 0 <= current_minute <= 4
        
    def _test_api_call(self, access_token: str) -> Tuple[bool, Optional[str]]:
        """
        테스트 API 호출로 토큰 유효성 확인
        
        Args:
            access_token: 테스트할 액세스 토큰
            
        Returns:
            (유효 여부, 오류 메시지)
        """
        try:
            # 사용자 정보 엔드포인트로 테스트
            url = "https://kapi.kakao.com/v2/user/me"
            headers = {
                "Authorization": f"Bearer {access_token}"
            }
            
            response = requests.get(url, headers=headers, timeout=5)
            
            if response.status_code == 200:
                return True, None
            else:
                return False, f"상태 코드: {response.status_code}, 응답: {response.text[:100]}"
                
        except requests.RequestException as e:
            return False, f"요청 오류: {str(e)}"
        except Exception as e:
            return False, f"알 수 없는 오류: {str(e)}"

class TokenRefresher:
    """토큰 갱신 클래스"""
    
    def __init__(self, api_config: Dict[str, Any]):
        """
        TokenRefresher 초기화
        
        Args:
            api_config: API 설정 딕셔너리
        """
        self.api_config = api_config
        self.max_retries = 3
        self.retry_delay = 2  # 초
        
    def refresh(self, token_info: Dict[str, Any]) -> Tuple[bool, Dict[str, Any], Optional[str]]:
        """
        토큰 갱신
        
        Args:
            token_info: 갱신할 토큰 정보
            
        Returns:
            (성공 여부, 새 토큰 정보, 오류 메시지)
        """
        # 리프레시 토큰 확인
        refresh_token = token_info.get('refresh_token')
        if not refresh_token:
            return False, token_info, "리프레시 토큰이 없음"
            
        # API 키 확인
        client_id = token_info.get('rest_api_key')
        if not client_id:
            return False, token_info, "REST API 키가 없음"
            
        # 반복 시도
        for attempt in range(1, self.max_retries + 1):
            try:
                # 토큰 갱신 요청
                url = "https://kauth.kakao.com/oauth/token"
                data = {
                    "grant_type": "refresh_token",
                    "client_id": client_id,
                    "refresh_token": refresh_token
                }
                
                logger.info(f"카카오 토큰 갱신 시도 ({attempt}/{self.max_retries})")
                response = requests.post(url, data=data, timeout=10)
                
                if response.status_code == 200:
                    # 응답 파싱
                    token_response = response.json()
                    
                    # 새 토큰 정보 구성
                    new_token_info = token_info.copy()
                    new_token_info['access_token'] = token_response.get('access_token')
                    
                    # 리프레시 토큰도 함께 제공된 경우 업데이트
                    if 'refresh_token' in token_response:
                        new_token_info['refresh_token'] = token_response.get('refresh_token')
                        new_token_info['refresh_token_expires_in'] = token_response.get('refresh_token_expires_in')
                    
                    # 만료 시간 계산
                    expires_in = token_response.get('expires_in', 21599)  # 기본값: 약 6시간
                    new_token_info['token_expires_at'] = (datetime.now() + timedelta(seconds=expires_in)).isoformat()
                    new_token_info['token_expires_in'] = expires_in
                    new_token_info['last_refresh'] = datetime.now().isoformat()
                    new_token_info['refresh_count'] = token_info.get('refresh_count', 0) + 1
                    
                    logger.info("카카오 액세스 토큰 갱신 성공")
                    return True, new_token_info, None
                    
                else:
                    error_msg = f"토큰 갱신 실패: 상태 코드 {response.status_code}, 응답: {response.text[:100]}"
                    logger.warning(error_msg)
                    
                    # 재시도 전 대기
                    if attempt < self.max_retries:
                        wait_time = self.retry_delay * (2 ** (attempt - 1))  # 지수 백오프
                        logger.info(f"{wait_time}초 후 재시도...")
                        time.sleep(wait_time)
                    
            except requests.RequestException as e:
                error_msg = f"토큰 갱신 요청 오류: {str(e)}"
                logger.warning(error_msg)
                
                # 재시도 전 대기
                if attempt < self.max_retries:
                    wait_time = self.retry_delay * (2 ** (attempt - 1))
                    logger.info(f"{wait_time}초 후 재시도...")
                    time.sleep(wait_time)
                    
            except Exception as e:
                error_msg = f"토큰 갱신 중 알 수 없는 오류: {str(e)}"
                logger.error(error_msg)
                logger.error(traceback.format_exc())
                return False, token_info, error_msg
                
        # 모든 시도 실패
        return False, token_info, f"최대 시도 횟수({self.max_retries})를 초과하여 갱신 실패"

class TokenStorageManager:
    """토큰 저장 관리 클래스"""
    
    def __init__(self, config_path: str):
        """
        TokenStorageManager 초기화
        
        Args:
            config_path: 설정 파일 경로
        """
        self.config_path = config_path
        self.keys_path = os.path.join(config_path, "kakao_keys.json")
        self.history_path = os.path.join(config_path, "token_history.json")
        
    def load_tokens(self) -> Dict[str, Any]:
        """
        토큰 설정 로드
        
        Returns:
            토큰 설정 딕셔너리
        """
        try:
            with open(self.keys_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"토큰 파일을 찾을 수 없음: {self.keys_path}")
            raise TokenStorageError(f"토큰 파일을 찾을 수 없음: {self.keys_path}")
        except json.JSONDecodeError:
            logger.error(f"토큰 파일 형식 오류: {self.keys_path}")
            raise TokenStorageError(f"토큰 파일 형식 오류: {self.keys_path}")
        except Exception as e:
            logger.error(f"토큰 파일 로드 중 오류: {str(e)}")
            raise TokenStorageError(f"토큰 파일 로드 중 오류: {str(e)}")
            
    def save_tokens(self, token_config: Dict[str, Any]) -> bool:
        """
        토큰 설정 저장
        
        Args:
            token_config: 저장할 토큰 설정
            
        Returns:
            저장 성공 여부
        """
        try:
            # 백업 생성
            self._create_backup()
            
            # 저장
            with open(self.keys_path, 'w', encoding='utf-8') as f:
                json.dump(token_config, f, indent=2, ensure_ascii=False)
                
            logger.debug(f"토큰 설정 저장 완료: {self.keys_path}")
            return True
            
        except Exception as e:
            logger.error(f"토큰 설정 저장 실패: {str(e)}")
            return False
            
    def _create_backup(self) -> bool:
        """
        현재 토큰 파일 백업
        
        Returns:
            백업 성공 여부
        """
        try:
            # 원본 파일이 없으면 백업 생성 안 함
            if not os.path.exists(self.keys_path):
                return False
                
            # 백업 디렉토리 생성
            backup_dir = os.path.join(self.config_path, "backups")
            os.makedirs(backup_dir, exist_ok=True)
            
            # 백업 파일명 (타임스탬프 포함)
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            backup_filename = f"kakao_keys_{timestamp}.json"
            backup_path = os.path.join(backup_dir, backup_filename)
            
            # 파일 복사
            with open(self.keys_path, 'r', encoding='utf-8') as src:
                content = src.read()
                
            with open(backup_path, 'w', encoding='utf-8') as dst:
                dst.write(content)
                
            logger.debug(f"토큰 파일 백업 생성: {backup_path}")
            return True
            
        except Exception as e:
            logger.warning(f"토큰 파일 백업 실패: {str(e)}")
            return False
            
    def record_event(self, event_type: str, token_id: str, details: Dict[str, Any]) -> bool:
        """
        토큰 이벤트 기록
        
        Args:
            event_type: 이벤트 유형 (refresh, validation, error 등)
            token_id: 토큰 ID
            details: 이벤트 상세 정보
            
        Returns:
            기록 성공 여부
        """
        try:
            # 기존 이력 로드
            history = []
            if os.path.exists(self.history_path):
                try:
                    with open(self.history_path, 'r', encoding='utf-8') as f:
                        history = json.load(f)
                except:
                    history = []
            
            # 새 이벤트 추가
            event = {
                "timestamp": datetime.now().isoformat(),
                "event_type": event_type,
                "token_id": token_id,
                "details": details
            }
            
            history.append(event)
            
            # 이력이 너무 길면 최근 100개만 유지
            if len(history) > 100:
                history = history[-100:]
            
            # 저장
            with open(self.history_path, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
                
            return True
            
        except Exception as e:
            logger.warning(f"토큰 이벤트 기록 실패: {str(e)}")
            return False

class KakaoTokenManager:
    """카카오 API 토큰 관리 클래스"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        KakaoTokenManager 초기화
        
        Args:
            config_path: 설정 파일의 기본 경로 (없으면 기본값 사용)
        """
        # 설정 파일 경로
        self.config_path = config_path
        if self.config_path is None:
            self.config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
                "config", "apis", "kakao"
            )
        
        # API 설정 로드
        self.api_path = os.path.join(self.config_path, "api.json")
        self.api_config = self._load_api_config()
        
        # 하위 모듈 초기화
        self.validator = TokenValidator(self.api_config)
        self.refresher = TokenRefresher(self.api_config)
        self.storage = TokenStorageManager(self.config_path)
        
        # 토큰 설정 로드
        self.token_config = self.storage.load_tokens()
        
        # 상태 변수
        self.is_refreshing = False
        self.refresh_lock = threading.Lock()
        self.last_check_time = datetime.now()
        self.status = TokenStatus.UNKNOWN
        
        # 자동 검증 스케줄러 시작
        self._start_validation_scheduler()
        
        # 초기 토큰 검증
        self._validate_tokens()
        
        logger.info("카카오 토큰 매니저 초기화 완료")
    
    def _load_api_config(self) -> Dict[str, Any]:
        """API 설정 로드"""
        try:
            return load_config(self.api_path)
        except Exception as e:
            logger.error(f"API 설정 로드 실패: {str(e)}")
            return {}
    
    def _start_validation_scheduler(self) -> None:
        """토큰 유효성 검증 스케줄러 시작"""
        def scheduler_thread():
            while True:
                try:
                    # 1시간마다 검증
                    time.sleep(3600)
                    self._validate_tokens()
                except Exception as e:
                    logger.error(f"스케줄러 오류: {str(e)}")
                    time.sleep(60)  # 오류 발생 시 1분 후 재시도
        
        # 데몬 스레드로 실행
        thread = threading.Thread(target=scheduler_thread, daemon=True)
        thread.start()
        logger.debug("토큰 유효성 검증 스케줄러 시작")
    
    def _validate_tokens(self) -> bool:
        """
        모든 토큰 유효성 검증
        
        Returns:
            검증 성공 여부
        """
        # 활성화된 키 찾기
        active_key = None
        for key in self.token_config.get('keys', []):
            if key.get('is_active', True):
                active_key = key
                break
        
        if not active_key:
            logger.error("활성화된 카카오 API 키를 찾을 수 없음")
            self.status = TokenStatus.INVALID
            return False
        
        # 토큰 검증
        is_valid, status, error_msg = self.validator.validate(active_key)
        self.status = status
        self.last_check_time = datetime.now()
        
        # 검증 이벤트 기록
        self.storage.record_event(
            "validation", 
            active_key.get('id', 'unknown'), 
            {"status": status, "error": error_msg}
        )
        
        # 유효하지 않거나 곧 만료되는 경우 갱신
        if not is_valid or status == TokenStatus.EXPIRING_SOON:
            logger.info(f"토큰 상태: {status}, 오류: {error_msg}")
            return self._refresh_active_token()
        
        logger.debug(f"토큰 상태: {status}")
        return True
    
    def _refresh_active_token(self) -> bool:
        """
        활성 토큰 갱신
        
        Returns:
            갱신 성공 여부
        """
        # 이미 갱신 중이면 건너뜀
        with self.refresh_lock:
            if self.is_refreshing:
                logger.debug("이미 토큰 갱신 중, 건너뜀")
                return False
            
            self.is_refreshing = True
            self.status = TokenStatus.REFRESHING
        
        try:
            # 활성화된 키 찾기
            active_key = None
            active_key_index = -1
            
            for i, key in enumerate(self.token_config.get('keys', [])):
                if key.get('is_active', True):
                    active_key = key
                    active_key_index = i
                    break
            
            if not active_key or active_key_index == -1:
                logger.error("활성화된 카카오 API 키를 찾을 수 없음")
                return False
            
            # 토큰 갱신
            success, new_token_info, error_msg = self.refresher.refresh(active_key)
            
            # 갱신 이벤트 기록
            self.storage.record_event(
                "refresh", 
                active_key.get('id', 'unknown'), 
                {"success": success, "error": error_msg}
            )
            
            if success:
                # 토큰 정보 업데이트
                self.token_config['keys'][active_key_index] = new_token_info
                
                # 설정 저장
                self.storage.save_tokens(self.token_config)
                
                # 상태 업데이트
                self.status = TokenStatus.VALID
                logger.info("토큰 갱신 완료")
                return True
            else:
                # 갱신 실패 처리
                logger.error(f"토큰 갱신 실패: {error_msg}")
                
                # 백업 토큰 활성화 시도
                if not self._activate_backup_token():
                    # 백업 토큰도 없으면 현재 토큰 유지
                    self.status = TokenStatus.INVALID
                    return False
                
                return True
        
        except Exception as e:
            logger.error(f"토큰 갱신 중 오류 발생: {str(e)}")
            logger.error(traceback.format_exc())
            self.status = TokenStatus.UNKNOWN
            return False
        
        finally:
            # 갱신 상태 초기화
            with self.refresh_lock:
                self.is_refreshing = False
    
    def _activate_backup_token(self) -> bool:
        """
        백업 토큰 활성화
        
        Returns:
            성공 여부
        """
        # 현재 활성 키 찾기
        active_key = None
        active_key_index = -1
        
        for i, key in enumerate(self.token_config.get('keys', [])):
            if key.get('is_active', True):
                active_key = key
                active_key_index = i
                break
        
        # 백업 키 찾기
        backup_key = None
        backup_key_index = -1
        
        for i, key in enumerate(self.token_config.get('keys', [])):
            if i != active_key_index and key.get('access_token') and key.get('refresh_token'):
                # 백업 키 유효성 검증
                is_valid, status, _ = self.validator.validate(key)
                if is_valid:
                    backup_key = key
                    backup_key_index = i
                    break
        
        if not backup_key or backup_key_index == -1:
            logger.warning("사용 가능한 백업 토큰이 없음")
            return False
        
        try:
            # 현재 키 비활성화
            if active_key:
                self.token_config['keys'][active_key_index]['is_active'] = False
            
            # 백업 키 활성화
            self.token_config['keys'][backup_key_index]['is_active'] = True
            
            # 설정 저장
            self.storage.save_tokens(self.token_config)
            
            # 상태 업데이트
            self.status = TokenStatus.VALID
            
            logger.info(f"백업 토큰으로 전환 (ID: {backup_key.get('id', 'unknown')})")
            return True
            
        except Exception as e:
            logger.error(f"백업 토큰 활성화 중 오류: {str(e)}")
            return False
    
    def get_access_token(self) -> str:
        """
        유효한 액세스 토큰 가져오기
        
        Returns:
            액세스 토큰
            
        Raises:
            ApiError: 유효한 토큰이 없는 경우
        """
        # 토큰이 유효하지 않으면 검증 및 갱신 시도
        if self.status not in [TokenStatus.VALID, TokenStatus.EXPIRING_SOON]:
            self._validate_tokens()
        
        # 상태가 여전히 유효하지 않으면 오류
        if self.status not in [TokenStatus.VALID, TokenStatus.EXPIRING_SOON]:
            raise ApiError(f"유효한 카카오 액세스 토큰이 없음 (상태: {self.status})")
        
        # 활성화된 키 찾기
        for key in self.token_config.get('keys', []):
            if key.get('is_active', True):
                return key.get('access_token', '')
        
        raise ApiError("활성화된 카카오 API 키를 찾을 수 없음")
    
    def get_token_info(self) -> Dict[str, Any]:
        """
        현재 토큰 상태 정보 가져오기
        
        Returns:
            토큰 상태 정보
        """
        # 활성화된 키 찾기
        active_key = None
        for key in self.token_config.get('keys', []):
            if key.get('is_active', True):
                active_key = key
                break
        
        if not active_key:
            return {
                "status": self.status,
                "active_token": None,
                "expires_in": None,
                "refresh_token": None,
                "refresh_token_expires_in": None,
                "last_checked": self.last_check_time.isoformat(),
                "total_tokens": len(self.token_config.get('keys', [])),
                "active_tokens": 0
            }
        
        # 만료까지 남은 시간 계산
        expires_at = None
        expires_in_seconds = None
        
        if active_key.get('token_expires_at'):
            try:
                expires_at = datetime.fromisoformat(active_key['token_expires_at'])
                # 시간대 정보 제거 (naive datetime으로 변환)
                if expires_at.tzinfo is not None:
                    expires_at = expires_at.replace(tzinfo=None)
                expires_in_seconds = (expires_at - datetime.now()).total_seconds()
            except:
                pass
        
        # 활성화된 토큰 수 계산
        active_tokens = sum(1 for k in self.token_config.get('keys', []) if k.get('is_active', True))
        
        return {
            "status": self.status,
            "active_token_id": active_key.get('id'),
            "expires_at": active_key.get('token_expires_at'),
            "expires_in_seconds": expires_in_seconds,
            "expires_in_formatted": self._format_time_delta(expires_in_seconds) if expires_in_seconds else None,
            "refresh_count": active_key.get('refresh_count', 0),
            "last_refreshed": active_key.get('last_refresh'),
            "last_checked": self.last_check_time.isoformat(),
            "total_tokens": len(self.token_config.get('keys', [])),
            "active_tokens": active_tokens
        }
    
    def _format_time_delta(self, seconds: float) -> str:
        """
        시간 차이를 읽기 쉬운 형식으로 포맷팅
        
        Args:
            seconds: 초 단위 시간
            
        Returns:
            포맷팅된 시간 문자열
        """
        if seconds < 0:
            return "만료됨"
            
        hours, remainder = divmod(int(seconds), 3600)
        minutes, seconds = divmod(remainder, 60)
        
        if hours > 0:
            return f"{hours}시간 {minutes}분"
        elif minutes > 0:
            return f"{minutes}분 {seconds}초"
        else:
            return f"{seconds}초"
    
    def force_refresh(self) -> bool:
        """
        강제 토큰 갱신
        
        Returns:
            갱신 성공 여부
        """
        logger.info("토큰 강제 갱신 요청")
        return self._refresh_active_token()
    
    def get_status(self) -> str:
        """
        현재 토큰 상태 코드 가져오기
        
        Returns:
            토큰 상태 코드
        """
        return self.status
    
    def is_valid(self) -> bool:
        """
        토큰이 유효한지 확인
        
        Returns:
            유효 여부
        """
        return self.status in [TokenStatus.VALID, TokenStatus.EXPIRING_SOON]
    
    def add_token(self, token_info: Dict[str, Any]) -> bool:
        """
        새 토큰 추가
        
        Args:
            token_info: 추가할 토큰 정보
            
        Returns:
            추가 성공 여부
        """
        try:
            # 필수 필드 확인
            required_fields = ['access_token', 'refresh_token']
            for field in required_fields:
                if field not in token_info:
                    logger.error(f"토큰 추가 실패: 필수 필드 누락 - {field}")
                    return False
            
            # ID 생성
            if 'id' not in token_info:
                token_info['id'] = f"kakao-key-{len(self.token_config.get('keys', [])) + 1}"
            
            # 상태 필드 추가
            if 'is_active' not in token_info:
                token_info['is_active'] = False
            
            # 만료 시간 필드 추가
            if 'token_expires_in' in token_info and 'token_expires_at' not in token_info:
                expires_in = token_info['token_expires_in']
                token_info['token_expires_at'] = (datetime.now() + timedelta(seconds=expires_in)).isoformat()
            
            # 토큰 추가
            self.token_config.setdefault('keys', []).append(token_info)
            
            # 설정 저장
            self.storage.save_tokens(self.token_config)
            
            logger.info(f"새 토큰 추가 완료 (ID: {token_info['id']})")
            return True
            
        except Exception as e:
            logger.error(f"토큰 추가 중 오류: {str(e)}")
            return False

# 싱글톤 인스턴스
_token_manager = None

def get_kakao_token_manager() -> KakaoTokenManager:
    """
    KakaoTokenManager 싱글톤 인스턴스 가져오기
    
    Returns:
        KakaoTokenManager 인스턴스
    """
    global _token_manager
    
    if _token_manager is None:
        _token_manager = KakaoTokenManager()
    
    return _token_manager

# 편의 함수
def get_kakao_access_token() -> str:
    """
    카카오 액세스 토큰 가져오기
    
    Returns:
        액세스 토큰
        
    Raises:
        ApiError: 유효한 토큰이 없는 경우
    """
    return get_kakao_token_manager().get_access_token()

def get_kakao_token_status() -> Dict[str, Any]:
    """
    카카오 토큰 상태 정보 가져오기
    
    Returns:
        토큰 상태 정보
    """
    return get_kakao_token_manager().get_token_info()
