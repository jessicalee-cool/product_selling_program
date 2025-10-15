"""
매핑 관련 설정 제공 모듈

이 모듈은 네이버 매핑 시스템의 다양한 설정을 관리하고 제공합니다.
naver_settings.json 파일을 기반으로 매핑 설정을 로드하고 유효성을 검증합니다.

주요 기능:
- 매핑 관련 설정 로드 및 관리
- 설정 유효성 검증
- 설정 업데이트 및 저장
- 기본값 제공
- 환경별 설정 지원

사용 예:
    settings_provider = SettingsProvider()
    # 특정 설정 값 조회
    api_limit = settings_provider.get('api_call_limit')
    # 중첩된 설정 값 조회
    timeout = settings_provider.get('timeouts.api_request')
    # 기본값과 함께 조회
    cache_ttl = settings_provider.get('cache_ttl', default=3600)
"""

import os
import json
import copy
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple, Any, Union
import threading

# 유틸리티 임포트
from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager
# from utils.common.config_loader import load_config  # archived - use PathManager instead

# 로거 설정
logger = get_logger(__name__)

class SettingsProvider:
    """
    네이버 매핑 설정 제공 클래스
    
    매핑 관련 설정을 로드하고 관리하며, 다양한 설정 접근 기능을 제공합니다.
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """싱글톤 패턴 구현"""
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(SettingsProvider, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(self):
        """SettingsProvider 초기화"""
        # 이미 초기화되었으면 중복 초기화 방지
        if self._initialized:
            return
            
        # 경로 관리자 및 설정 로더 초기화
        self.path_manager = get_path_manager()
        self.settings_file_path = self.path_manager.get_path('mapping_naver_settings')
        
        # 데이터 구조 초기화
        self._settings = {}            # 현재 설정 데이터
        self._default_settings = {}    # 기본 설정 데이터
        self._validation_rules = {}    # 유효성 검증 규칙
        self._last_loaded = None       # 마지막 로드 시간
        self._environment = None       # 현재 환경 (dev, prod 등)
        
        # 설정 로드
        self._load_settings()
        # 기본 설정 초기화
        self._initialize_default_settings()
        # 유효성 검증 규칙 초기화
        self._initialize_validation_rules()
        
        # 환경 설정
        self._detect_environment()
        
        self._initialized = True
        logger.info("SettingsProvider가 성공적으로 초기화되었습니다.")
    
    def _load_settings(self) -> None:
        """
        매핑 설정 데이터 로드
        
        naver_settings.json 파일을 로드하고 초기화합니다.
        파일이 없거나 형식이 잘못된 경우 오류를 기록하고 기본 설정으로 초기화합니다.
        """
        try:
            self._settings = load_config(self.settings_file_path)
            if not self._settings:
                logger.warning(f"설정 파일이 비어 있습니다: {self.settings_file_path}")
                self._settings = {}
            self._last_loaded = datetime.now()
            logger.info(f"매핑 설정 데이터 로드 완료. {len(self._settings)} 개의 설정 항목.")
        except Exception as e:
            logger.error(f"설정 파일 로드 중 오류 발생: {str(e)}")
            self._settings = {}
            self._apply_default_settings()
    
    def _initialize_default_settings(self) -> None:
        """
        기본 설정 초기화
        
        파일이 없거나 설정이 누락된 경우 사용할 기본 설정을 정의합니다.
        """
        self._default_settings = {
            # API 관련 설정
            "api": {
                "call_limit": 5000,           # 일일 API 호출 제한
                "batch_size": 100,            # API 배치 요청 크기
                "timeout": 30,                # API 요청 타임아웃 (초)
                "retry": {
                    "max_attempts": 3,        # 최대 재시도 횟수
                    "backoff_factor": 2,      # 재시도 간격 증가 배수
                    "initial_wait": 1         # 초기 대기 시간 (초)
                }
            },
            
            # 캐싱 관련 설정
            "cache": {
                "ttl": 3600,                  # 캐시 유효 시간 (초)
                "max_size": 1000,             # 최대 캐시 항목 수
                "cleanup_interval": 600       # 캐시 정리 주기 (초)
            },
            
            # 매핑 관련 설정
            "mapping": {
                "confidence_threshold": 0.7,  # 매핑 신뢰도 임계값
                "max_results": 10,            # 최대 결과 수
                "fallback_enabled": True,     # 대체 매핑 사용 여부
                "cross_platform": {
                    "enabled": True,          # 플랫폼 간 매핑 사용 여부
                    "min_confidence": 0.5     # 최소 신뢰도 임계값
                }
            },
            
            # 로깅 관련 설정
            "logging": {
                "level": "INFO",              # 로그 레벨
                "rotation_size": 10485760,    # 로그 파일 순환 크기 (10MB)
                "retention_count": 5,         # 보관할 로그 파일 수
                "detailed_errors": True       # 상세 오류 로깅 여부
            },
            
            # 검색 관련 설정
            "search": {
                "default_sort": "sim",        # 기본 정렬 방식
                "filter_adult": True,         # 성인 콘텐츠 필터링 여부
                "max_depth": 3,               # 최대 검색 깊이
                "related_keywords": {
                    "enabled": True,          # 연관 키워드 사용 여부
                    "max_count": 5            # 최대 연관 키워드 수
                }
            },
            
            # 업데이트 관련 설정
            "updates": {
                "check_interval": 86400,      # 업데이트 확인 주기 (초)
                "auto_update": False,         # 자동 업데이트 여부
                "notify_changes": True        # 변경 사항 알림 여부
            }
        }
    
    def _initialize_validation_rules(self) -> None:
        """
        유효성 검증 규칙 초기화
        
        설정 값의 유효성을 검증하기 위한 규칙을 정의합니다.
        """
        self._validation_rules = {
            # API 관련 검증 규칙
            "api.call_limit": {
                "type": "int",
                "min": 1,
                "max": 1000000
            },
            "api.batch_size": {
                "type": "int",
                "min": 1,
                "max": 1000
            },
            "api.timeout": {
                "type": "int",
                "min": 1,
                "max": 300
            },
            "api.retry.max_attempts": {
                "type": "int",
                "min": 0,
                "max": 10
            },
            
            # 캐싱 관련 검증 규칙
            "cache.ttl": {
                "type": "int",
                "min": 60,
                "max": 86400
            },
            "cache.max_size": {
                "type": "int",
                "min": 100,
                "max": 100000
            },
            
            # 매핑 관련 검증 규칙
            "mapping.confidence_threshold": {
                "type": "float",
                "min": 0.0,
                "max": 1.0
            },
            "mapping.max_results": {
                "type": "int",
                "min": 1,
                "max": 100
            },
            "mapping.fallback_enabled": {
                "type": "bool"
            },
            
            # 로깅 관련 검증 규칙
            "logging.level": {
                "type": "enum",
                "values": ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
            },
            
            # 검색 관련 검증 규칙
            "search.default_sort": {
                "type": "enum",
                "values": ["sim", "date", "asc", "dsc"]
            },
            "search.filter_adult": {
                "type": "bool"
            }
        }
    
    def _apply_default_settings(self) -> None:
        """
        설정 파일이 없거나 누락된 경우 기본 설정 적용
        """
        self._settings = copy.deepcopy(self._default_settings)
        logger.info("기본 설정이 적용되었습니다.")
    
    def _detect_environment(self) -> None:
        """
        현재 환경(개발, 테스트, 운영 등) 감지
        
        환경 변수 또는 기타 신호를 기반으로 현재 환경을 감지합니다.
        """
        # 환경 변수에서 확인
        env = os.environ.get('NAVER_MAPPING_ENV', 'dev')
        
        # 환경별 설정 오버라이드
        if env in self._settings.get('environments', {}):
            self._environment = env
            env_settings = self._settings['environments'][env]
            
            # 환경별 설정을 기본 설정에 재귀적으로 병합
            self._merge_settings(env_settings)
            
            logger.info(f"환경 '{env}'에 대한 설정이 적용되었습니다.")
        else:
            self._environment = 'dev'  # 기본 환경
            logger.info(f"기본 환경 'dev'를 사용합니다.")
    
    def _merge_settings(self, override_settings: Dict[str, Any], 
                         target: Optional[Dict[str, Any]] = None, 
                         path: str = "") -> None:
        """
        설정 재귀적 병합
        
        Args:
            override_settings: 오버라이드할 설정
            target: 대상 설정 (None이면 self._settings 사용)
            path: 현재 경로 (로깅용)
        """
        if target is None:
            target = self._settings
            
        for key, value in override_settings.items():
            current_path = f"{path}.{key}" if path else key
            
            # 중첩된 사전인 경우 재귀적으로 병합
            if isinstance(value, dict) and isinstance(target.get(key), dict):
                if key not in target:
                    target[key] = {}
                self._merge_settings(value, target[key], current_path)
            else:
                # 유효성 검증
                if current_path in self._validation_rules:
                    if not self._validate_setting(current_path, value):
                        logger.warning(f"유효하지 않은 설정 무시: {current_path}={value}")
                        continue
                        
                # 값 설정
                target[key] = value
                logger.debug(f"설정 병합: {current_path}={value}")
    
    def _validate_setting(self, path: str, value: Any) -> bool:
        """
        설정 값 유효성 검증
        
        Args:
            path: 설정 경로
            value: 설정 값
            
        Returns:
            bool: 유효성 여부
        """
        # 유효성 규칙이 없으면 유효하다고 간주
        if path not in self._validation_rules:
            return True
            
        rule = self._validation_rules[path]
        
        # 타입 검증
        if rule.get('type') == 'int':
            if not isinstance(value, int):
                logger.warning(f"설정 '{path}'는 정수여야 합니다: {value}")
                return False
            if 'min' in rule and value < rule['min']:
                logger.warning(f"설정 '{path}'는 최소 {rule['min']} 이상이어야 합니다: {value}")
                return False
            if 'max' in rule and value > rule['max']:
                logger.warning(f"설정 '{path}'는 최대 {rule['max']} 이하여야 합니다: {value}")
                return False
                
        elif rule.get('type') == 'float':
            if not isinstance(value, (int, float)):
                logger.warning(f"설정 '{path}'는 실수여야 합니다: {value}")
                return False
            if 'min' in rule and value < rule['min']:
                logger.warning(f"설정 '{path}'는 최소 {rule['min']} 이상이어야 합니다: {value}")
                return False
            if 'max' in rule and value > rule['max']:
                logger.warning(f"설정 '{path}'는 최대 {rule['max']} 이하여야 합니다: {value}")
                return False
                
        elif rule.get('type') == 'bool':
            if not isinstance(value, bool):
                logger.warning(f"설정 '{path}'는 불리언이어야 합니다: {value}")
                return False
                
        elif rule.get('type') == 'str':
            if not isinstance(value, str):
                logger.warning(f"설정 '{path}'는 문자열이어야 합니다: {value}")
                return False
            if 'min_length' in rule and len(value) < rule['min_length']:
                logger.warning(f"설정 '{path}'는 최소 {rule['min_length']} 글자 이상이어야 합니다: {value}")
                return False
            if 'max_length' in rule and len(value) > rule['max_length']:
                logger.warning(f"설정 '{path}'는 최대 {rule['max_length']} 글자 이하여야 합니다: {value}")
                return False
                
        elif rule.get('type') == 'enum':
            if value not in rule.get('values', []):
                logger.warning(f"설정 '{path}'는 다음 중 하나여야 합니다: {rule.get('values')}, 현재: {value}")
                return False
                
        return True
    
    def reload(self) -> bool:
        """
        설정 다시 로드
        
        파일 변경 또는 수동 갱신이 필요한 경우 호출합니다.
        
        Returns:
            bool: 다시 로드 성공 여부
        """
        try:
            self._load_settings()
            self._detect_environment()
            logger.info("설정 다시 로드 성공")
            return True
        except Exception as e:
            logger.error(f"설정 다시 로드 중 오류 발생: {str(e)}")
            return False
    
    def get(self, path: str, default: Any = None) -> Any:
        """
        설정 값 조회
        
        점 표기법으로 중첩된 설정 접근 가능 (예: "api.timeout")
        
        Args:
            path: 설정 경로
            default: 설정이 없을 경우 반환할 기본값
            
        Returns:
            Any: 설정 값 또는 기본값
        """
        # 점 표기법 분리
        parts = path.split('.')
        
        # 기본 설정에서 값 조회
        if not self._settings:
            value = self._get_from_nested_dict(self._default_settings, parts)
            if value is not None:
                return value
            return default
            
        # 현재 설정에서 값 조회
        value = self._get_from_nested_dict(self._settings, parts)
        if value is not None:
            return value
            
        # 기본 설정에서 값 조회
        value = self._get_from_nested_dict(self._default_settings, parts)
        if value is not None:
            return value
            
        # 없으면 기본값 반환
        return default
    
    def _get_from_nested_dict(self, source_dict: Dict[str, Any], keys: List[str]) -> Any:
        """
        중첩된 사전에서 값 조회
        
        Args:
            source_dict: 소스 사전
            keys: 키 목록
            
        Returns:
            Any: 찾은 값 또는 없으면 None
        """
        current = source_dict
        for key in keys:
            if not isinstance(current, dict) or key not in current:
                return None
            current = current[key]
        return current
    
    def set(self, path: str, value: Any, persist: bool = False) -> bool:
        """
        설정 값 설정
        
        점 표기법으로 중첩된 설정 접근 가능 (예: "api.timeout")
        
        Args:
            path: 설정 경로
            value: 설정 값
            persist: 디스크에 영구 저장 여부
            
        Returns:
            bool: 설정 성공 여부
        """
        # 유효성 검증
        if path in self._validation_rules and not self._validate_setting(path, value):
            return False
            
        # 점 표기법 분리
        parts = path.split('.')
        
        # 중첩된 사전 탐색 및 생성
        current = self._settings
        for i, part in enumerate(parts[:-1]):
            if part not in current:
                current[part] = {}
            elif not isinstance(current[part], dict):
                # 경로 중간이 사전이 아닌 경우
                logger.error(f"설정 경로 충돌: {'.'.join(parts[:i+1])}는 사전이 아닙니다.")
                return False
            current = current[part]
            
        # 값 설정
        current[parts[-1]] = value
        
        # 디스크에 저장
        if persist:
            return self._save_settings()
            
        return True
    
    def _save_settings(self) -> bool:
        """
        설정 파일 저장
        
        Returns:
            bool: 저장 성공 여부
        """
        try:
            # 디렉토리 확인 및 생성
            directory = os.path.dirname(self.settings_file_path)
            if not os.path.exists(directory):
                os.makedirs(directory)
                
            # 설정 저장
            with open(self.settings_file_path, 'w', encoding='utf-8') as f:
                json.dump(self._settings, f, indent=2, ensure_ascii=False)
                
            logger.info(f"설정 파일 저장 완료: {self.settings_file_path}")
            return True
        except Exception as e:
            logger.error(f"설정 파일 저장 중 오류 발생: {str(e)}")
            return False
    
    def get_all(self) -> Dict[str, Any]:
        """
        모든 설정 값 조회
        
        Returns:
            Dict[str, Any]: 모든 설정 값
        """
        # 설정이 없으면 기본 설정 반환
        if not self._settings:
            return copy.deepcopy(self._default_settings)
            
        return copy.deepcopy(self._settings)
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """
        특정 섹션의 모든 설정 값 조회
        
        Args:
            section: 섹션 이름
            
        Returns:
            Dict[str, Any]: 섹션 설정 값 또는 빈 사전
        """
        # 현재 설정에서 섹션 조회
        if section in self._settings and isinstance(self._settings[section], dict):
            return copy.deepcopy(self._settings[section])
            
        # 기본 설정에서 섹션 조회
        if section in self._default_settings and isinstance(self._default_settings[section], dict):
            return copy.deepcopy(self._default_settings[section])
            
        # 없으면 빈 사전 반환
        return {}
    
    def reset(self, path: Optional[str] = None) -> bool:
        """
        설정 초기화
        
        지정된 경로 또는 모든 설정을 기본값으로 초기화합니다.
        
        Args:
            path: 초기화할 설정 경로 (None이면 모두 초기화)
            
        Returns:
            bool: 초기화 성공 여부
        """
        try:
            if path is None:
                # 모든 설정 초기화
                self._settings = copy.deepcopy(self._default_settings)
                logger.info("모든 설정이 기본값으로 초기화되었습니다.")
            else:
                # 특정 설정만 초기화
                parts = path.split('.')
                
                # 기본 설정에서 값 조회
                default_value = self._get_from_nested_dict(self._default_settings, parts)
                if default_value is None:
                    logger.warning(f"초기화할 기본 설정을 찾을 수 없습니다: {path}")
                    return False
                    
                # 현재 설정에 값 설정
                current = self._settings
                for i, part in enumerate(parts[:-1]):
                    if part not in current:
                        current[part] = {}
                    current = current[part]
                    
                current[parts[-1]] = copy.deepcopy(default_value)
                logger.info(f"설정 '{path}'가 기본값으로 초기화되었습니다.")
                
            return True
        except Exception as e:
            logger.error(f"설정 초기화 중 오류 발생: {str(e)}")
            return False
    
    def get_environment(self) -> str:
        """
        현재 환경 반환
        
        Returns:
            str: 현재 환경 (dev, test, prod 등)
        """
        return self._environment
    
    def get_last_loaded_time(self) -> Optional[datetime]:
        """
        마지막 설정 로드 시간 반환
        
        Returns:
            Optional[datetime]: 마지막 로드 시간 또는 None
        """
        return self._last_loaded


def get_settings_provider() -> SettingsProvider:
    """
    SettingsProvider 싱글톤 인스턴스 반환
    
    Returns:
        SettingsProvider: 싱글톤 인스턴스
    """
    return SettingsProvider()
