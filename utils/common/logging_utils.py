"""
로깅 유틸리티 모듈 - 완전 통합 버전
기존 logging_utils.py + unified_logger.py 기능 통합
"""

import os
import sys
import json
import time
import shutil
import logging
import logging.handlers
import gzip
import re
import glob
import psutil
import threading
import traceback
from datetime import datetime, timedelta
from typing import Dict, Optional, Union, List, Set, Any
from collections import defaultdict, deque
from pathlib import Path
from functools import wraps


class LoggingUtils:
    """완전 통합된 로깅 관리 클래스"""
    
    # 로그 레벨 매핑
    LOG_LEVELS = {
        'debug': logging.DEBUG,
        'info': logging.INFO,
        'warning': logging.WARNING,
        'error': logging.ERROR,
        'critical': logging.CRITICAL
    }
    
    # 카테고리별 기본 설정 (새로 추가)
    CATEGORY_CONFIGS = {
        'api': {
            'level': 'DEBUG',
            'format': 'json',
            'dir': 'api',
            'rotation_size': 10 * 1024 * 1024  # 10MB
        },
        'collectors': {
            'level': 'INFO',
            'format': 'json',
            'dir': 'collectors',
            'rotation_size': 10 * 1024 * 1024
        },
        'utils': {
            'level': 'WARNING',
            'format': 'standard',
            'dir': 'utils',
            'rotation_size': 5 * 1024 * 1024
        },
        'errors': {
            'level': 'ERROR',
            'format': 'detailed',
            'dir': 'errors',
            'rotation_size': 5 * 1024 * 1024
        },
        'performance': {
            'level': 'INFO',
            'format': 'json',
            'dir': 'performance',
            'rotation_size': 10 * 1024 * 1024
        },
        'general': {
            'level': 'INFO',
            'format': 'standard',
            'dir': 'general',
            'rotation_size': 5 * 1024 * 1024
        }
    }
    
    def __init__(self):
        """통합 LoggingUtils 초기화"""
        # 프로젝트 루트 직접 설정 (순환 의존성 방지)
        self.project_root = self._find_project_root()
                    
        # 설정 파일 경로
        self.config_path = os.path.join(self.project_root, 'config', 'logging', 'logging.json')
        
        # 설정 로드
        self.config = self._load_config()
        
        # 현재 환경 감지 및 설정
        self.current_environment = self._detect_environment()
        self.env_config = self._get_environment_config()
        
        # 로거 캐시 (카테고리 지원 추가)
        self.loggers = {}
        
        # 포맷터 딕셔너리 (새로 추가)
        self.formatters = self._create_formatters()
        
        # 로깅 통계 및 모니터링
        self.log_stats = defaultdict(int)
        self.log_volume_tracker = deque(maxlen=60)  # 1분간 로그 볼륨 추적
        self.last_volume_check = time.time()
        
        # 오버플로우 방지 상태
        self.overflow_state = {
            'current_level': 0,  # 0: 정상, 1-3: 에스컬레이션 레벨
            'escalation_time': None,
            'original_levels': {},  # 원본 레벨 백업
            'emergency_mode': False
        }
        
        # 시스템 모니터링
        self.system_monitor = {
            'enabled': self.config.get('auto_management', {}).get('enabled', True),
            'last_check': time.time(),
            'check_interval': 300,  # 5분
            'cpu_history': deque(maxlen=10),
            'memory_history': deque(maxlen=10)
        }
        
        # 로그 디렉토리 확인 및 생성
        self.log_dir = self._ensure_log_directory()
        
        # 카테고리별 서브 디렉토리 생성 (새로 추가)
        self._create_category_directories()
        
        # 오래된 로그 파일 관리 설정
        self.cleanup_enabled = self.config.get('storage', {}).get('cleanup', {}).get('enabled', True)
        self.cleanup_days = self.config.get('storage', {}).get('cleanup', {}).get('older_than_days', 30)
        
        # 로그 파일 압축 설정
        self.compression_enabled = self.config.get('storage', {}).get('compression', {}).get('enabled', True)
        self.compression_days = self.config.get('storage', {}).get('compression', {}).get('older_than_days', 7)
        
        # 백그라운드 모니터링 시작
        if self.system_monitor['enabled']:
            self._start_background_monitoring()
        
        # 오래된 로그 파일 정리 실행
        if self.cleanup_enabled or self.compression_enabled:
            self._manage_log_files()
    
    def _find_project_root(self) -> str:
        """프로젝트 루트 디렉토리 찾기 (PathManager 의존성 없이)"""
        # 현재 파일 위치에서 시작
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 상위 디렉토리로 이동하면서 프로젝트 루트 찾기
        for _ in range(5):  # 최대 5단계 상위까지 검색
            # 프로젝트 루트 식별 파일들 확인
            indicators = ['config', 'src', 'utils', 'data']
            if all(os.path.exists(os.path.join(current_dir, indicator)) for indicator in indicators):
                return current_dir
            
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:  # 루트 디렉토리에 도달
                break
            current_dir = parent_dir
        
        # 대체 경로들 시도
        alt_paths = [
            "D:\\구매대행분석",
            "D:/구매대행분석", 
            f"D:{os.sep}구매대행분석"
        ]
        
        for path in alt_paths:
            if os.path.exists(path):
                return path
                
        # 기본값 반환
        return "D:\\구매대행분석"
    
    def _create_formatters(self) -> Dict[str, logging.Formatter]:
        """포맷터 생성 (새로 추가)"""
        formatters = {
            'standard': logging.Formatter(
                '%(asctime)s | %(name)s | %(levelname)-8s | %(message)s',
                '%Y-%m-%d %H:%M:%S'
            ),
            'detailed': logging.Formatter(
                '%(asctime)s | %(name)s | %(levelname)-8s | %(funcName)s:%(lineno)d | %(message)s',
                '%Y-%m-%d %H:%M:%S'
            ),
            'json': JsonFormatter()  # JSON 포맷터 추가
        }
        return formatters
    
    def _create_category_directories(self):
        """카테고리별 서브 디렉토리 생성 (새로 추가)"""
        for category, config in self.CATEGORY_CONFIGS.items():
            category_dir = os.path.join(self.log_dir, config['dir'])
            os.makedirs(category_dir, exist_ok=True)
    
    def _load_config(self) -> Dict:
        """로깅 설정 파일 로드"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 카테고리 설정 병합 (새로 추가)
                    if 'categories' not in config:
                        config['categories'] = self.CATEGORY_CONFIGS
                    return config
        except Exception as e:
            print(f"로깅 설정 파일 로드 오류: {e}")
        
        # 기본 설정 반환
        return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """기본 설정 반환"""
        return {
            "global": {
                "version": 1,
                "disable_existing_loggers": False,
                "log_directory": os.path.join(self.project_root, "logs"),
                "log_format": "%(asctime)s | %(name)s | %(levelname)-8s | %(message)s",
                "date_format": "%Y-%m-%d %H:%M:%S"
            },
            "categories": self.CATEGORY_CONFIGS,  # 카테고리 설정 추가
            "default_level": "info",
            "console_logging": True,
            "file_logging": True,
            "overflow_prevention": {
                "enabled": True,
                "message_max_length": 500,
                "duplicate_interval_seconds": 30,
                "rate_limit": {
                    "enabled": True,
                    "max_per_second": 5,
                    "burst_size": 10
                }
            },
            "storage": {
                "rotation": {
                    "max_size_mb": 10,
                    "backup_count": 5
                },
                "cleanup": {
                    "enabled": True,
                    "older_than_days": 30
                },
                "compression": {
                    "enabled": True,
                    "older_than_days": 7
                }
            },
            "environments": {
                "development": {
                    "root_level": "DEBUG",
                    "console_level": "INFO"
                },
                "testing": {
                    "root_level": "INFO",
                    "console_level": "WARNING"
                },
                "production": {
                    "root_level": "WARNING",
                    "console_level": "ERROR"
                }
            },
            "current_environment": "development"
        }
    
    def _detect_environment(self) -> str:
        """현재 실행 환경 감지"""
        detection_config = self.config.get('environment_detection', {})
        
        if not detection_config.get('enabled', True):
            return self.config.get('current_environment', 'development')
        
        # 1. 환경 변수 확인
        env_var_name = detection_config.get('env_var_name', 'LOGGING_ENVIRONMENT')
        env_from_var = os.environ.get(env_var_name)
        if env_from_var and env_from_var in ['development', 'testing', 'production']:
            return env_from_var
        
        # 2. 파일 마커 확인
        file_markers = detection_config.get('file_markers', {})
        for env_name, markers in file_markers.items():
            for marker in markers:
                marker_path = os.path.join(self.project_root, marker)
                if os.path.exists(marker_path):
                    return env_name
        
        # 3. 실행 위치 기반 추정
        current_dir = os.path.dirname(os.path.abspath(__file__))
        if 'test' in current_dir.lower():
            return 'testing'
        elif 'prod' in current_dir.lower():
            return 'production'
        
        # 4. 기본 환경 반환
        return detection_config.get('default_environment', 'development')
    
    def _get_environment_config(self) -> Dict:
        """현재 환경에 맞는 설정 반환"""
        environments = self.config.get('environments', {})
        env_config = environments.get(self.current_environment, {})
        
        # 기본값 설정
        default_config = {
            'root_level': 'INFO',
            'console_level': 'INFO',
            'logger_levels': {},
            'handler_levels': {}
        }
        
        # 환경 설정과 기본값 병합
        for key, value in default_config.items():
            if key not in env_config:
                env_config[key] = value
        
        return env_config
    
    def _ensure_log_directory(self) -> str:
        """로그 디렉토리 존재 확인 및 생성"""
        # 기본 로그 디렉토리
        log_dir = self.config.get('global', {}).get('log_directory')
        if not log_dir:
            log_dir = os.path.join(self.project_root, "logs")
            
        try:
            # 로그 디렉토리 생성
            os.makedirs(log_dir, exist_ok=True)
            
            # 카테고리별 하위 디렉토리 생성 (새로 추가)
            for category, config in self.CATEGORY_CONFIGS.items():
                category_dir = os.path.join(log_dir, config['dir'])
                os.makedirs(category_dir, exist_ok=True)
                
        except Exception as e:
            print(f"로그 디렉토리 생성 오류: {e}")
        
        return log_dir
    
    def get_logger(self, name: str, level: Optional[str] = None, category: str = 'general') -> logging.Logger:
        """
        통합 로거 가져오기 (카테고리 지원 추가)
        
        Args:
            name: 로거 이름
            level: 로그 레벨 (선택사항)
            category: 로그 카테고리 (api, collectors, utils, errors, performance, general)
            
        Returns:
            환경별 설정이 적용된 로거 인스턴스
        """
        # 카테고리 포함된 로거 이름
        logger_key = f"{category}.{name}" if category != 'general' else name
        
        # 로거 캐시 확인
        if logger_key in self.loggers:
            return self.loggers[logger_key]
        
        # 새 로거 생성
        logger = logging.getLogger(logger_key)
        
        # 카테고리별 설정 가져오기
        category_config = self.CATEGORY_CONFIGS.get(category, self.CATEGORY_CONFIGS['general'])
        
        # 로거 레벨 설정 (우선순위: 파라미터 > 카테고리 설정 > 환경설정 > 루트레벨)
        if level:
            logger_level = self.LOG_LEVELS.get(level.lower(), logging.INFO)
        else:
            category_level = category_config.get('level', 'INFO')
            logger_level = self.LOG_LEVELS.get(category_level.lower(), logging.INFO)
        
        logger.setLevel(logger_level)
        
        # 기존 핸들러 제거
        if logger.handlers:
            logger.handlers.clear()
        
        # 콘솔 핸들러 추가
        console_level = self.env_config.get('console_level', 'INFO')
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.LOG_LEVELS.get(console_level.lower(), logging.INFO))
        
        # 포맷터 선택
        format_type = category_config.get('format', 'standard')
        console_handler.setFormatter(self.formatters.get(format_type, self.formatters['standard']))
        logger.addHandler(console_handler)
        
        # 파일 핸들러 추가 (카테고리별)
        try:
            # 카테고리별 디렉토리
            category_dir = os.path.join(self.log_dir, category_config['dir'])
            os.makedirs(category_dir, exist_ok=True)
            
            # 로거명에 따른 파일 경로 결정
            if format_type == 'json':
                log_file_name = f"{category}.json"
            else:
                log_file_name = f"{category}.log"
            
            log_file_path = os.path.join(category_dir, log_file_name)
            
            # 회전 파일 핸들러
            file_handler = logging.handlers.RotatingFileHandler(
                log_file_path,
                maxBytes=category_config.get('rotation_size', 10*1024*1024),
                backupCount=5,
                encoding='utf-8'
            )
            
            file_handler.setLevel(logger_level)
            file_handler.setFormatter(self.formatters.get(format_type, self.formatters['standard']))
            logger.addHandler(file_handler)
            
        except Exception as e:
            pass  # 파일 핸들러 실패해도 계속
        
        # 오버플로우 방지 설정
        overflow_config = self.config.get('overflow_prevention', {})
        if overflow_config.get('enabled', True):
            self._setup_overflow_prevention(logger)
            
            # 메시지 길이 제한
            max_length = overflow_config.get('message_max_length', 1000)
            if max_length > 0:
                self._setup_message_truncation(logger, max_length)
        
        # 로거 비활성화 방지
        logger.disabled = False
        
        # 로거 캐시에 저장
        self.loggers[logger_key] = logger
        
        return logger
    
    # === 새로 추가된 메서드들 (데코레이터 등) ===
    
    @staticmethod
    def log_api_call(func):
        """API 호출 로깅 데코레이터"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            from utils.common.logging_utils import get_logger
            logger = get_logger(func.__module__, category='api')
            
            # 시작 로그
            logger.info(f"API Call Started: {func.__name__}")
            start_time = datetime.now()
            
            try:
                result = func(*args, **kwargs)
                
                # 성공 로그
                elapsed = (datetime.now() - start_time).total_seconds()
                logger.info(f"API Call Success: {func.__name__} ({elapsed:.2f}s)")
                
                return result
                
            except Exception as e:
                # 에러 로그
                elapsed = (datetime.now() - start_time).total_seconds()
                logger.error(f"API Call Failed: {func.__name__} ({elapsed:.2f}s): {str(e)}")
                raise
        
        return wrapper
    
    @staticmethod
    def measure_performance(category: str = 'performance'):
        """성능 측정 데코레이터"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                from utils.common.logging_utils import get_logger
                logger = get_logger(func.__module__, category=category)
                
                start_time = datetime.now()
                
                try:
                    result = func(*args, **kwargs)
                    elapsed = (datetime.now() - start_time).total_seconds()
                    
                    logger.info(f"Performance: {func.__name__} completed in {elapsed:.2f}s")
                    
                    return result
                    
                except Exception as e:
                    elapsed = (datetime.now() - start_time).total_seconds()
                    logger.error(f"Performance Error: {func.__name__} failed after {elapsed:.2f}s: {str(e)}")
                    raise
            
            return wrapper
        return decorator
    
    @staticmethod
    def log_collector_action(action: str):
        """수집기 액션 로깅 데코레이터"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                from utils.common.logging_utils import get_logger
                logger = get_logger(func.__module__, category='collectors')
                
                logger.info(f"Collector Action: {action} - {func.__name__}")
                
                try:
                    result = func(*args, **kwargs)
                    logger.debug(f"Collector Action Complete: {action}")
                    return result
                except Exception as e:
                    logger.error(f"Collector Action Failed: {action}: {str(e)}")
                    raise
            
            return wrapper
        return decorator
    
    # === 기존 메서드들 유지 ===
    
    def change_environment(self, new_environment: str) -> bool:
        """런타임에 환경 변경 및 모든 로거 재설정"""
        if new_environment not in ['development', 'testing', 'production']:
            print(f"[LOGGING] 유효하지 않은 환경: {new_environment}")
            return False
        
        print(f"[LOGGING] 환경 변경: {self.current_environment} → {new_environment}")
        
        # 환경 설정 업데이트
        self.current_environment = new_environment
        self.env_config = self._get_environment_config()
        
        # 기존 로거들 재설정
        for name, logger in self.loggers.items():
            self._reconfigure_logger(logger, name)
        
        print(f"[LOGGING] 환경 변경 완료 - 총 {len(self.loggers)}개 로거 재설정")
        return True
    
    def _reconfigure_logger(self, logger: logging.Logger, name: str):
        """기존 로거를 현재 환경 설정에 맞게 재설정"""
        # 로거 레벨 재설정
        logger_levels = self.env_config.get('logger_levels', {})
        if name in logger_levels:
            new_level = self.LOG_LEVELS.get(logger_levels[name].lower(), logging.ERROR)
        else:
            root_level = self.env_config.get('root_level', 'ERROR')
            new_level = self.LOG_LEVELS.get(root_level.lower(), logging.ERROR)
        
        logger.setLevel(new_level)
        
        # 핸들러 레벨 재설정
        handler_levels = self.env_config.get('handler_levels', {})
        console_level = self.env_config.get('console_level', 'ERROR')
        
        for handler in logger.handlers:
            if isinstance(handler, logging.StreamHandler) and not isinstance(handler, logging.FileHandler):
                # 콘솔 핸들러
                handler.setLevel(self.LOG_LEVELS.get(console_level.lower(), logging.ERROR))
            elif isinstance(handler, logging.FileHandler):
                # 파일 핸들러
                file_level = handler_levels.get('file_info', self.env_config.get('root_level', 'ERROR'))
                handler.setLevel(self.LOG_LEVELS.get(file_level.lower(), logging.ERROR))
    
    def get_current_environment(self) -> str:
        """현재 환경 반환"""
        return self.current_environment
    
    def _start_background_monitoring(self):
        """백그라운드 시스템 모니터링 시작"""
        def monitor_system():
            while True:
                try:
                    time.sleep(self.system_monitor['check_interval'])
                    self._check_system_health()
                    self._check_log_volume()
                    self._adaptive_level_adjustment()
                except Exception as e:
                    print(f"[LOGGING] 모니터링 오류: {e}")
        
        monitor_thread = threading.Thread(target=monitor_system, daemon=True)
        monitor_thread.start()
    
    def _check_system_health(self):
        """시스템 상태 확인"""
        try:
            # CPU 사용률
            cpu_percent = psutil.cpu_percent(interval=1)
            self.system_monitor['cpu_history'].append(cpu_percent)
            
            # 메모리 사용률
            memory = psutil.virtual_memory()
            memory_mb = memory.used / 1024 / 1024
            self.system_monitor['memory_history'].append(memory_mb)
            
            # 디스크 사용률
            disk = psutil.disk_usage(self.log_dir)
            disk_free_mb = disk.free / 1024 / 1024
            
            # 긴급 대응 임계값 확인
            emergency_config = self.config.get('overflow_prevention', {}).get('emergency_response', {})
            
            if emergency_config.get('enabled', True):
                cpu_threshold = emergency_config.get('cpu_threshold_percent', 80)
                memory_threshold = emergency_config.get('memory_threshold_mb', 1000)
                disk_threshold = emergency_config.get('disk_space_threshold_mb', 500)
                
                # CPU 과부하 감지
                if cpu_percent > cpu_threshold:
                    self._trigger_emergency_response('cpu_overload', cpu_percent)
                
                # 메모리 과부하 감지
                if memory_mb > memory_threshold:
                    self._trigger_emergency_response('memory_overload', memory_mb)
                
                # 디스크 공간 부족 감지
                if disk_free_mb < disk_threshold:
                    self._trigger_emergency_response('disk_space_low', disk_free_mb)
            
        except Exception as e:
            print(f"[LOGGING] 시스템 상태 확인 오류: {e}")
    
    def _check_log_volume(self):
        """로그 볼륨 확인 및 오버플로우 대응"""
        current_time = time.time()
        
        # 1분 단위로 로그 볼륨 추적
        if current_time - self.last_volume_check >= 60:
            total_logs = sum(self.log_stats.values())
            self.log_volume_tracker.append(total_logs)
            self.last_volume_check = current_time
            
            # 최근 1분간 로그 볼륨 계산
            if len(self.log_volume_tracker) >= 2:
                recent_volume = self.log_volume_tracker[-1] - self.log_volume_tracker[-2]
            else:
                recent_volume = total_logs
            
            # 오버플로우 임계값 확인
            self._check_overflow_thresholds(recent_volume)
    
    def _check_overflow_thresholds(self, volume_per_minute: int):
        """오버플로우 임계값 확인 및 에스컬레이션"""
        emergency_config = self.config.get('overflow_prevention', {}).get('emergency_response', {})
        auto_escalation = emergency_config.get('auto_escalation', {})
        
        current_level = self.overflow_state['current_level']
        new_level = current_level
        
        # 에스컬레이션 레벨 결정
        for level_name, level_config in auto_escalation.items():
            threshold = level_config.get('threshold', 0)
            if volume_per_minute > threshold:
                level_num = int(level_name.split('_')[1])
                if level_num > new_level:
                    new_level = level_num
        
        # 레벨 변경이 필요한 경우
        if new_level != current_level:
            if new_level > current_level:
                self._escalate_logging_level(new_level, volume_per_minute)
            else:
                self._de_escalate_logging_level(new_level)
    
    def _escalate_logging_level(self, level: int, volume: int):
        """로깅 레벨 에스컬레이션"""
        if level == self.overflow_state['current_level']:
            return
        
        print(f"[LOGGING] 오버플로우 감지: {volume}건/분 - 레벨 {level} 에스컬레이션")
        
        # 원본 레벨 백업 (처음 에스컬레이션 시에만)
        if self.overflow_state['current_level'] == 0:
            for name, logger in self.loggers.items():
                self.overflow_state['original_levels'][name] = logger.level
        
        self.overflow_state['current_level'] = level
        self.overflow_state['escalation_time'] = time.time()
        
        # 에스컬레이션 액션 적용
        emergency_config = self.config.get('overflow_prevention', {}).get('emergency_response', {})
        auto_escalation = emergency_config.get('auto_escalation', {})
        level_config = auto_escalation.get(f'level_{level}', {})
        action = level_config.get('action', '')
        
        if action == 'reduce_debug_to_info':
            self._apply_level_reduction(logging.DEBUG, logging.INFO)
        elif action == 'reduce_info_to_warning':
            self._apply_level_reduction(logging.INFO, logging.WARNING)
        elif action == 'error_only_mode':
            self._apply_emergency_mode()
        
        print(f"[LOGGING] 에스컬레이션 완료: {action}")
    
    def _apply_level_reduction(self, from_level: int, to_level: int):
        """특정 레벨에서 다른 레벨로 축소"""
        for logger in self.loggers.values():
            if logger.level == from_level:
                logger.setLevel(to_level)
                for handler in logger.handlers:
                    if handler.level == from_level:
                        handler.setLevel(to_level)
    
    def _apply_emergency_mode(self):
        """비상 모드 적용 (ERROR만 출력)"""
        self.overflow_state['emergency_mode'] = True
        for logger in self.loggers.values():
            logger.setLevel(logging.ERROR)
            for handler in logger.handlers:
                handler.setLevel(logging.ERROR)
    
    def _de_escalate_logging_level(self, level: int):
        """로깅 레벨 하향 조정"""
        if level >= self.overflow_state['current_level']:
            return
        
        print(f"[LOGGING] 로그 볼륨 안정화 - 레벨 {level}로 하향 조정")
        
        self.overflow_state['current_level'] = level
        
        # 완전 정상화인 경우 원본 레벨 복원
        if level == 0:
            self._restore_original_levels()
    
    def _restore_original_levels(self):
        """원본 로깅 레벨 복원"""
        print("[LOGGING] 원본 로깅 레벨 복원 중...")
        
        for name, original_level in self.overflow_state['original_levels'].items():
            if name in self.loggers:
                logger = self.loggers[name]
                logger.setLevel(original_level)
                
                # 핸들러 레벨도 복원
                self._reconfigure_logger(logger, name)
        
        # 상태 초기화
        self.overflow_state = {
            'current_level': 0,
            'escalation_time': None,
            'original_levels': {},
            'emergency_mode': False
        }
        
        print("[LOGGING] 원본 로깅 레벨 복원 완료")
    
    def _trigger_emergency_response(self, trigger_type: str, value: float):
        """긴급 상황 대응 트리거"""
        print(f"[LOGGING] 긴급 상황 감지: {trigger_type} = {value}")
        
        # 즉시 비상 모드 적용
        if not self.overflow_state['emergency_mode']:
            self._apply_emergency_mode()
            print("[LOGGING] 비상 모드 활성화")
    
    def _adaptive_level_adjustment(self):
        """적응형 로깅 레벨 조정"""
        adaptive_config = self.config.get('auto_management', {}).get('adaptive_logging', {})
        
        if not adaptive_config.get('enabled', True):
            return
        
        # 시간 기반 조정
        if adaptive_config.get('time_based'):
            self._time_based_adjustment(adaptive_config['time_based'])
        
        # 부하 기반 조정
        if adaptive_config.get('workload_based'):
            self._load_based_adjustment(adaptive_config.get('load_based', {}))
    
    def _time_based_adjustment(self, time_config: Dict):
        """시간 기반 로깅 레벨 조정"""
        current_time = datetime.now().time()
        
        # 업무 시간 확인
        business_hours = time_config.get('business_hours', {})
        if business_hours:
            start_time = datetime.strptime(business_hours.get('start', '09:00'), '%H:%M').time()
            end_time = datetime.strptime(business_hours.get('end', '18:00'), '%H:%M').time()
            
            if start_time <= current_time <= end_time:
                target_level = business_hours.get('level', 'INFO')
                self._adjust_environment_level(target_level)
                return
        
        # 유지보수 시간 확인
        maintenance = time_config.get('maintenance_window', {})
        if maintenance:
            start_time = datetime.strptime(maintenance.get('start', '02:00'), '%H:%M').time()
            end_time = datetime.strptime(maintenance.get('end', '04:00'), '%H:%M').time()
            
            if start_time <= current_time <= end_time:
                target_level = maintenance.get('level', 'DEBUG')
                self._adjust_environment_level(target_level)
                return
        
        # 기본 야간 시간
        off_hours = time_config.get('off_hours', {})
        if off_hours:
            target_level = off_hours.get('level', 'WARNING')
            self._adjust_environment_level(target_level)
    
    def _load_based_adjustment(self, load_config: Dict):
        """부하 기반 로깅 레벨 조정"""
        if not self.system_monitor['cpu_history']:
            return
        
        # 평균 CPU 사용률 계산
        avg_cpu = sum(self.system_monitor['cpu_history']) / len(self.system_monitor['cpu_history'])
        
        # 부하 수준에 따른 레벨 결정
        for load_level in ['low_load', 'medium_load', 'high_load']:
            load_setting = load_config.get(load_level, {})
            threshold = load_setting.get('cpu_threshold', 100)
            
            if avg_cpu <= threshold:
                target_level = load_setting.get('level', 'INFO')
                self._adjust_environment_level(target_level)
                break
    
    def _adjust_environment_level(self, target_level: str):
        """환경 레벨 조정 (오버플로우 상태가 아닌 경우에만)"""
        if self.overflow_state['current_level'] > 0:
            return  # 오버플로우 상태에서는 적응형 조정 무시
        
        # 현재 환경 설정과 다른 경우에만 조정
        current_root_level = self.env_config.get('root_level', 'ERROR')
        if current_root_level != target_level.upper():
            # 임시로 환경 설정 업데이트
            self.env_config['root_level'] = target_level.upper()
            self.env_config['console_level'] = target_level.upper()
            
            # 모든 로거 재설정
            for name, logger in self.loggers.items():
                self._reconfigure_logger(logger, name)
    
    def get_environment_info(self) -> Dict:
        """현재 환경 설정 정보 반환"""
        return {
            'current_environment': self.current_environment,
            'root_level': self.env_config.get('root_level'),
            'console_level': self.env_config.get('console_level'),
            'active_loggers': len(self.loggers),
            'logger_names': list(self.loggers.keys()),
            'categories': list(self.CATEGORY_CONFIGS.keys())  # 카테고리 정보 추가
        }
    
    def _setup_overflow_prevention(self, logger):
        """로그 오버플로우 방지 설정"""
        # 오류 카운터 및 패턴 설정
        logger.error_counter = {}
        logger.recent_errors = []
        logger.error_patterns = {}
        logger.last_error_time = {}
        logger._original_error = logger.error
        logger._original_warning = logger.warning
        
        # 중복 간격 설정
        duplicate_interval = self.config.get('overflow_prevention', {}).get('duplicate_interval_seconds', 30)
        
        # 오류 제한 함수 정의
        def smart_error(msg, *args, **kwargs):
            current_time = time.time()
            
            # 1. 정확히 같은 메시지에 대한 처리
            msg_key = str(msg)
            if msg_key in logger.error_counter:
                # 마지막 로깅 시간과 비교
                if msg_key in logger.last_error_time:
                    time_diff = current_time - logger.last_error_time[msg_key]
                    if time_diff < duplicate_interval:
                        # 중복 간격 내 메시지는 카운트만 증가
                        logger.error_counter[msg_key] += 1
                        return
                
                logger.error_counter[msg_key] += 1
                logger.last_error_time[msg_key] = current_time
                
                # 특정 횟수마다 요약 정보 로깅
                if logger.error_counter[msg_key] <= 10:
                    logger._original_error(msg, *args, **kwargs)
                elif logger.error_counter[msg_key] % 100 == 0:
                    summary = f"반복 오류 (지금까지 {logger.error_counter[msg_key]}번 발생): {msg}"
                    logger._original_error(summary, *args, **kwargs)
            else:
                # 처음 발생한 오류
                logger.error_counter[msg_key] = 1
                logger.last_error_time[msg_key] = current_time
                logger._original_error(msg, *args, **kwargs)
                
                # 최근 오류 목록 업데이트
                logger.recent_errors.append(msg_key)
                if len(logger.recent_errors) > 100:
                    logger.recent_errors.pop(0)
            
            # 2. 패턴 기반 유사 오류 감지
            self._detect_error_patterns(logger, msg_key)
        
        # 경고 제한 함수 정의
        def smart_warning(msg, *args, **kwargs):
            # 동일한 로직 적용 (필요에 따라 조정)
            current_time = time.time()
            msg_key = str(msg)
            
            if msg_key in logger.error_counter:
                # 마지막 로깅 시간과 비교
                if msg_key in logger.last_error_time:
                    time_diff = current_time - logger.last_error_time[msg_key]
                    if time_diff < duplicate_interval:
                        # 중복 간격 내 메시지는 카운트만 증가
                        logger.error_counter[msg_key] += 1
                        return
                
                logger.error_counter[msg_key] += 1
                logger.last_error_time[msg_key] = current_time
                
                # 특정 횟수마다 요약 정보 로깅
                if logger.error_counter[msg_key] <= 20:  # 경고는 더 많이 허용
                    logger._original_warning(msg, *args, **kwargs)
                elif logger.error_counter[msg_key] % 200 == 0:  # 경고는 더 적게 요약
                    summary = f"반복 경고 (지금까지 {logger.error_counter[msg_key]}번 발생): {msg}"
                    logger._original_warning(summary, *args, **kwargs)
            else:
                # 처음 발생한 경고
                logger.error_counter[msg_key] = 1
                logger.last_error_time[msg_key] = current_time
                logger._original_warning(msg, *args, **kwargs)
        
        # 오류 및 경고 함수 교체
        logger.error = smart_error
        logger.warning = smart_warning
        
        # 오류 요약 출력 함수 추가
        def print_error_summary():
            if not logger.error_counter:
                logger._original_info("로그 요약: 기록된 오류 없음")
                return
                
            logger._original_info("===== 로그 오류 요약 =====")
            for msg, count in sorted(logger.error_counter.items(), key=lambda x: x[1], reverse=True)[:10]:
                logger._original_info(f"- {count}회 발생: {msg[:100]}...")
            
            if logger.error_patterns:
                logger._original_info("===== 오류 패턴 요약 =====")
                for pattern, count in sorted(logger.error_patterns.items(), key=lambda x: x[1], reverse=True)[:5]:
                    logger._original_info(f"- 패턴 '{pattern}': {count}회 발생")
        
        # 요약 함수 추가
        logger.print_error_summary = print_error_summary
    
    def _detect_error_patterns(self, logger, msg):
        """오류 메시지에서 패턴 감지"""
        # 경로 패턴 검출
        path_pattern = re.search(r'[D|C|E]:\\[\\a-zA-Z0-9_\-\.]+', msg)
        if path_pattern:
            pattern = "PATH:" + path_pattern.group(0).split('\\')[1]
            if pattern in logger.error_patterns:
                logger.error_patterns[pattern] += 1
            else:
                logger.error_patterns[pattern] = 1
                
        # 오류 유형 패턴 검출
        error_type = re.search(r'(Error|Exception|실패|오류|불가능):', msg)
        if error_type:
            pattern = "ERROR_TYPE:" + error_type.group(1)
            if pattern in logger.error_patterns:
                logger.error_patterns[pattern] += 1
            else:
                logger.error_patterns[pattern] = 1
    
    def _setup_message_truncation(self, logger, max_length):
        """메시지 길이 제한 설정"""
        # 원본 로깅 메서드 저장
        for level_name in ['debug', 'info', 'warning', 'error', 'critical']:
            if not hasattr(logger, f'_original_{level_name}'):
                setattr(logger, f'_original_{level_name}', getattr(logger, level_name))
            
            # 메시지 길이 제한 함수 정의
            def truncate_message(original_func, msg, *args, **kwargs):
                if isinstance(msg, str) and len(msg) > max_length:
                    truncated_msg = msg[:max_length] + f" ... (truncated, original length: {len(msg)})"
                    return original_func(truncated_msg, *args, **kwargs)
                return original_func(msg, *args, **kwargs)
            
            # 메시지 길이 제한 함수 적용 (각 로그 레벨별로)
            original_func = getattr(logger, f'_original_{level_name}')
            setattr(logger, level_name, lambda msg, *args, level=level_name, **kwargs: 
                   truncate_message(getattr(logger, f'_original_{level}'), msg, *args, **kwargs))
    
    def _manage_log_files(self):
        """오래된 로그 파일 관리 (압축 및 삭제)"""
        try:
            # 로그 디렉토리가 없으면 아무것도 하지 않음
            if not os.path.exists(self.log_dir):
                return
                
            now = datetime.now()
            
            # 모든 로그 파일 목록 가져오기
            log_files = []
            for ext in ['*.log', '*.log.*', '*.json', '*.json.*']:
                log_files.extend(glob.glob(os.path.join(self.log_dir, ext)))
                
                # 카테고리별 하위 디렉토리도 포함
                for category_config in self.CATEGORY_CONFIGS.values():
                    subdir_path = os.path.join(self.log_dir, category_config['dir'])
                    if os.path.exists(subdir_path):
                        log_files.extend(glob.glob(os.path.join(subdir_path, ext)))
            
            # 로그 파일 압축
            if self.compression_enabled:
                self._compress_old_logs(log_files, now)
            
            # 오래된 로그 파일 삭제
            if self.cleanup_enabled:
                self._remove_old_logs(now)
                
        except Exception as e:
            print(f"로그 파일 관리 중 오류: {e}")
    
    def _compress_old_logs(self, log_files, now):
        """오래된 로그 파일 압축"""
        compression_date = now - timedelta(days=self.compression_days)
        
        for log_file in log_files:
            # 이미 압축된 파일은 건너뜀
            if log_file.endswith('.gz'):
                continue
                
            # 파일 수정 시간 확인
            mod_time = datetime.fromtimestamp(os.path.getmtime(log_file))
            
            # 압축 대상 파일인지 확인
            if mod_time < compression_date:
                try:
                    gz_file = log_file + '.gz'
                    
                    # 파일 압축
                    with open(log_file, 'rb') as f_in:
                        with gzip.open(gz_file, 'wb') as f_out:
                            shutil.copyfileobj(f_in, f_out)
                    
                    # 원본 파일 삭제
                    os.remove(log_file)
                    print(f"로그 파일 압축: {os.path.basename(log_file)}")
                except Exception as e:
                    print(f"로그 파일 압축 오류 {log_file}: {e}")
    
    def _remove_old_logs(self, now):
        """오래된 로그 파일 삭제 (압축 파일 포함)"""
        cleanup_date = now - timedelta(days=self.cleanup_days)
        
        # 압축된 로그 파일 목록
        gz_files = []
        for ext in ['*.log.gz', '*.log.*.gz', '*.json.gz']:
            gz_files.extend(glob.glob(os.path.join(self.log_dir, ext)))
            
            # 카테고리별 하위 디렉토리도 포함
            for category_config in self.CATEGORY_CONFIGS.values():
                subdir_path = os.path.join(self.log_dir, category_config['dir'])
                if os.path.exists(subdir_path):
                    gz_files.extend(glob.glob(os.path.join(subdir_path, ext)))
        
        for gz_file in gz_files:
            # 파일 수정 시간 확인
            mod_time = datetime.fromtimestamp(os.path.getmtime(gz_file))
            
            # 삭제 대상 파일인지 확인
            if mod_time < cleanup_date:
                try:
                    os.remove(gz_file)
                    print(f"오래된 로그 파일 삭제: {os.path.basename(gz_file)}")
                except Exception as e:
                    print(f"로그 파일 삭제 오류 {gz_file}: {e}")


# === JSON 포맷터 클래스 추가 ===
class JsonFormatter(logging.Formatter):
    """JSON 형식 로그 포맷터"""
    
    def format(self, record: logging.LogRecord) -> str:
        """로그 레코드를 JSON 형식으로 변환"""
        log_data = {
            'timestamp': datetime.fromtimestamp(record.created).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # 추가 필드 처리
        if hasattr(record, '__dict__'):
            for key, value in record.__dict__.items():
                if key not in ['name', 'msg', 'args', 'created', 'filename', 
                              'funcName', 'levelname', 'levelno', 'lineno', 
                              'module', 'msecs', 'message', 'pathname', 'process',
                              'processName', 'relativeCreated', 'thread', 'threadName',
                              'exc_info', 'exc_text', 'stack_info']:
                    log_data[key] = value
        
        # 예외 정보 추가
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_data, ensure_ascii=False, default=str)


# === 싱글톤 인스턴스 ===
_logging_utils_instance = None

def get_logging_utils() -> LoggingUtils:
    """LoggingUtils 싱글톤 인스턴스 가져오기"""
    global _logging_utils_instance
    if _logging_utils_instance is None:
        _logging_utils_instance = LoggingUtils()
    return _logging_utils_instance


# === 유틸리티 함수들 (기존 + 새로운) ===

def get_logger(name: str = None, level: Optional[str] = None, category: str = 'general') -> logging.Logger:
    """
    통합 로거 가져오기 유틸리티 함수
    
    Args:
        name: 로거 이름 (__name__ 권장)
        level: 로그 레벨 (선택사항)
        category: 로그 카테고리 (api, collectors, utils, errors, performance, general)
        
    Returns:
        설정된 로거 인스턴스
    """
    if name is None:
        import inspect
        frame = inspect.currentframe()
        if frame and frame.f_back:
            name = frame.f_back.f_globals.get('__name__', 'unknown')
        else:
            name = 'unknown'
    
    utils = get_logging_utils()
    return utils.get_logger(name, level, category)


# 카테고리별 편의 함수
def get_api_logger(name: str) -> logging.Logger:
    """API 로거 가져오기"""
    return get_logger(name, category='api')

def get_collector_logger(name: str) -> logging.Logger:
    """수집기 로거 가져오기"""
    return get_logger(name, category='collectors')

def get_util_logger(name: str) -> logging.Logger:
    """유틸리티 로거 가져오기"""
    return get_logger(name, category='utils')

def get_error_logger(name: str) -> logging.Logger:
    """에러 로거 가져오기"""
    return get_logger(name, category='errors')

def get_performance_logger(name: str) -> logging.Logger:
    """성능 로거 가져오기"""
    return get_logger(name, category='performance')


# 데코레이터 export
log_api_call = LoggingUtils.log_api_call
measure_performance = LoggingUtils.measure_performance
log_collector_action = LoggingUtils.log_collector_action


def setup_optimized_logging(name: str) -> logging.Logger:
    """오버플로우 방지를 위한 최적화된 로깅 설정 (하위 호환)"""
    return get_logger(name)


def manage_log_files():
    """로그 파일 관리 시작 함수 (수동 호출용)"""
    utils = get_logging_utils()
    utils._manage_log_files()


if __name__ == "__main__":
    # 모듈 테스트용 코드
    print("=" * 50)
    print("통합 로깅 시스템 테스트")
    print("=" * 50)
    
    # 카테고리별 로거 테스트
    api_logger = get_api_logger("test_api")
    api_logger.info("API 로거 테스트")
    
    collector_logger = get_collector_logger("test_collector")
    collector_logger.info("수집기 로거 테스트")
    
    # 데코레이터 테스트
    @log_api_call
    def test_api_function():
        return "API 호출 성공"
    
    @measure_performance('performance')
    def test_performance():
        import time
        time.sleep(0.1)
        return "성능 측정 완료"
    
    @log_collector_action("테스트 수집")
    def test_collector():
        return "수집 완료"
    
    # 실행
    test_api_function()
    test_performance()
    test_collector()
    
    # 로그 파일 관리
    manage_log_files()
    
    print("\n✅ 통합 로깅 시스템 테스트 완료")
