"""
설정 로더 모듈 (개선 버전)

이 모듈은 프로젝트의 설정 파일을 로드하는 개선된 유틸리티를 제공합니다.
기능:
- JSON 설정 파일 로드
- 기본값 지원
- 설정 병합
- 기본 유효성 검증
- 간단한 캐싱 기능
"""

import os
import json
import time
from typing import Dict, Optional, Any, List, Union


class ConfigLoader:
    """설정 로더 클래스 - 개선 버전"""
    
    def __init__(self):
        """ConfigLoader 초기화 - path_manager 의존성 제거"""
        self.project_root = self._find_project_root()
        
        # 캐싱 설정
        self.config_cache = {}  # 파일 경로 -> 설정 데이터
        self.cache_timestamps = {}  # 파일 경로 -> 로드 시간
        self.cache_duration = 300  # 캐시 유효 시간 (초)
    
    def _find_project_root(self) -> str:
        """프로젝트 루트 디렉토리 찾기 (path_manager 의존성 제거)"""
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
    
    def load_json_config(self, config_path: str, default: Optional[Dict] = None, 
                       validate: bool = False, required_fields: Optional[List[str]] = None,
                       refresh_cache: bool = False) -> Dict:
        """
        JSON 설정 파일 로드 (캐싱 및 기본 유효성 검증 지원)
        
        Args:
            config_path: 설정 파일 경로
            default: 기본 설정 (파일이 없거나 로드 실패시 사용)
            validate: 유효성 검증 수행 여부
            required_fields: 필수 필드 목록
            refresh_cache: 캐시 강제 갱신 여부
            
        Returns:
            로드된 설정 데이터
        """
        try:
            # 경로 관리자를 통한 절대 경로 변환
            if not os.path.isabs(config_path):
                config_path = os.path.join(self.project_root, config_path)
            
            # 파일 존재 확인
            if not os.path.exists(config_path):
                print(f"설정 파일을 찾을 수 없습니다: {config_path}")
                return default if default is not None else {}
            
            # 캐시 확인
            current_time = time.time()
            file_mtime = os.path.getmtime(config_path)
            
            use_cache = (
                not refresh_cache and
                config_path in self.config_cache and
                config_path in self.cache_timestamps and
                current_time - self.cache_timestamps[config_path] < self.cache_duration and
                file_mtime <= self.cache_timestamps.get(config_path, 0)
            )
            
            if use_cache:
                return self.config_cache[config_path]
            
            # 파일 로드
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # 유효성 검증 수행
            if validate and required_fields:
                if not self._validate_config(config, required_fields):
                    print(f"설정 파일 유효성 검증 실패: {config_path}")
                    return default if default is not None else {}
            
            # 캐시 업데이트
            self.config_cache[config_path] = config
            self.cache_timestamps[config_path] = current_time
            
            return config
        except Exception as e:
            print(f"설정 파일 로드 오류: {config_path}, {str(e)}")
            return default if default is not None else {}
    
    def _validate_config(self, config: Dict, required_fields: List[str]) -> bool:
        """
        기본 설정 유효성 검증
        
        Args:
            config: 검증할 설정
            required_fields: 필수 필드 목록
            
        Returns:
            검증 결과 (성공: True, 실패: False)
        """
        # 필수 필드 존재 확인
        for field in required_fields:
            if field not in config:
                print(f"필수 필드 누락: {field}")
                return False
        
        return True
    
    def merge_configs(self, base_config: Dict, override_config: Dict) -> Dict:
        """
        설정 병합
        
        Args:
            base_config: 기본 설정
            override_config: 덮어쓸 설정
            
        Returns:
            병합된 설정
        """
        result = base_config.copy()
        
        # 재귀적으로 병합
        def _merge(target, source):
            for key, value in source.items():
                if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                    _merge(target[key], value)
                else:
                    target[key] = value
        
        _merge(result, override_config)
        return result
    
    def load_platform_config(self, platform: str, config_type: str, 
                           default: Optional[Dict] = None,
                           required_fields: Optional[List[str]] = None) -> Dict:
        """
        플랫폼별 설정 로드 (유효성 검증 지원)
        
        Args:
            platform: 플랫폼 이름 (naver, kakao, google)
            config_type: 설정 유형 (api, collector 등)
            default: 기본 설정
            required_fields: 필수 필드 목록
            
        Returns:
            플랫폼별 설정 데이터
        """
        # 경로 직접 구성 (path_manager 의존성 제거)
        config_path = os.path.join(self.project_root, 'config', 'apis', platform, f"{config_type}.json")
        
        # 설정 로드 (유효성 검증 포함)
        return self.load_json_config(
            config_path, 
            default=default,
            validate=required_fields is not None,
            required_fields=required_fields
        )
    
    def clear_cache(self, config_path: Optional[str] = None):
        """
        캐시 초기화
        
        Args:
            config_path: 초기화할 설정 파일 경로 (None이면 전체 캐시 초기화)
        """
        if config_path is None:
            # 전체 캐시 초기화
            self.config_cache.clear()
            self.cache_timestamps.clear()
            print("설정 캐시 전체 초기화 완료")
        elif config_path in self.config_cache:
            # 특정 설정 파일 캐시만 초기화
            del self.config_cache[config_path]
            if config_path in self.cache_timestamps:
                del self.cache_timestamps[config_path]
            print(f"설정 캐시 초기화 완료: {config_path}")
        else:
            print(f"캐시에 없는 설정 파일: {config_path}")


# 싱글톤 인스턴스
_config_loader_instance = None

def get_config_loader() -> ConfigLoader:
    """
    ConfigLoader 싱글톤 인스턴스 가져오기
    
    Returns:
        ConfigLoader 인스턴스
    """
    global _config_loader_instance
    if _config_loader_instance is None:
        _config_loader_instance = ConfigLoader()
    return _config_loader_instance


def load_config(config_path: str, default: Optional[Dict] = None,
               required_fields: Optional[List[str]] = None) -> Dict:
    """
    설정 로드 유틸리티 함수 (유효성 검증 지원)
    
    Args:
        config_path: 설정 파일 경로
        default: 기본 설정
        required_fields: 필수 필드 목록
        
    Returns:
        로드된 설정
    """
    config_loader = get_config_loader()
    return config_loader.load_json_config(
        config_path, 
        default=default,
        validate=required_fields is not None,
        required_fields=required_fields
    )


def load_platform_config(platform: str, config_type: str, default: Optional[Dict] = None,
                       required_fields: Optional[List[str]] = None) -> Dict:
    """
    플랫폼별 설정 로드 유틸리티 함수 (유효성 검증 지원)
    
    Args:
        platform: 플랫폼 이름 (naver, kakao, google)
        config_type: 설정 유형 (api, collector 등)
        default: 기본 설정
        required_fields: 필수 필드 목록
        
    Returns:
        플랫폼별 설정 데이터
    """
    config_loader = get_config_loader()
    return config_loader.load_platform_config(platform, config_type, default, required_fields)


def refresh_config(config_path: str) -> Dict:
    """
    설정 파일 캐시 새로고침 및 재로드
    
    Args:
        config_path: 설정 파일 경로
        
    Returns:
        새로 로드된 설정
    """
    config_loader = get_config_loader()
    return config_loader.load_json_config(config_path, refresh_cache=True)


if __name__ == "__main__":
    # 모듈 테스트용 코드
    config_loader = get_config_loader()
    
    # 네이버 API 설정 로드 (캐싱 및 유효성 검증)
    naver_api_config = load_platform_config(
        'naver', 
        'api',
        required_fields=['version', 'endpoints']
    )
    print("네이버 API 설정 로드 결과:", naver_api_config.keys() if naver_api_config else "설정 없음")
    
    # 경로 설정 로드
    paths_config = load_config('config/data_path/paths.json')
    print("경로 설정 로드 결과:", paths_config.keys() if paths_config else "설정 없음")
    
    # 캐시 테스트
    for i in range(3):
        start_time = time.time()
        config = load_config('config/data_path/paths.json')
        end_time = time.time()
        print(f"로드 {i+1}번째: {(end_time - start_time) * 1000:.2f}ms")
    
    # 캐시 초기화
    config_loader.clear_cache()
    
    # 캐시 초기화 후 다시 로드
    start_time = time.time()
    config = load_config('config/data_path/paths.json')
    end_time = time.time()
    print(f"캐시 초기화 후 로드: {(end_time - start_time) * 1000:.2f}ms")
