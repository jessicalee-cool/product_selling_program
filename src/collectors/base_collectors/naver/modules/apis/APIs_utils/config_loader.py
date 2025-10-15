"""
API 설정 파일 로더 모듈

이 모듈은 API 관련 설정을 로드하고 관리하는 전용 유틸리티를 제공합니다.
주요 기능:
- API 설정 파일 로드 및 캐싱
- 환경별(개발, 테스트, 운영) 설정 관리 
- 기본 설정 자동 생성
- 설정 로드 성능 모니터링

2025-06-04 수정사항:
- mapping 타입 설정 파일 지원 추가
- config/mapping/naver/ 경로 지원
- ingredient_modules 포함한 기본 설정 제공
- 성분 확장 기능을 위한 최적화

Version: 2.1 (mapping 지원 추가)
Last Updated: 2025-06-04
"""

import os
import json
from typing import Dict, Any, Optional

# 중앙 경로 관리 시스템 가져오기 - 지연 임포트로 변경
# from utils.common.path_manager import get_path_manager
# 중앙 로깅 시스템 가져오기 - 지연 임포트로 변경
# from utils.common.logging_utils import get_logger

# 로거 설정 - 지연 임포트
logger = None

def _get_logger():
    """지연 로거 초기화"""
    global logger
    if logger is None:
        try:
            from utils.common.logging_utils import get_logger
            logger = get_logger("apis_utils.config_loader")
        except ImportError:
            import logging
            logger = logging.getLogger("apis_utils.config_loader")
    return logger

def _get_path_manager():
    """지연 path_manager 초기화"""
    try:
        from utils.common.path_manager import get_path_manager
        return get_path_manager()
    except ImportError:
        _get_logger().warning("path_manager를 찾을 수 없어 None 반환")
        return None

class ConfigLoader:
    """API 설정 파일 로더 클래스"""
    
    def __init__(self):
        """설정 로더 초기화"""
        self.path_manager = _get_path_manager()
        self._cache = {}  # 메모리 캐싱
        self._load_counts = {}  # 로드 횟수 추적
        
    # @performance_log(threshold_ms=50)
    # @log_errors()
    def load_config(self, config_type: str, provider: str = "naver", name: Optional[str] = None) -> Dict[str, Any]:
        """
        설정 파일 로드
        
        Args:
            config_type: 설정 유형 (mapping, api_config, ...)
            provider: API 제공자 (naver, kakao) - 구글 비활성화
            name: 설정 파일 이름
            
        Returns:
            Dict: 설정 데이터
        """
        # 캐시 키 생성
        cache_key = f"{config_type}:{provider}:{name}"
        
        # 로드 횟수 추적 (성능 분석용)
        self._load_counts[cache_key] = self._load_counts.get(cache_key, 0) + 1
        
        # 캐시 확인
        if cache_key in self._cache:
            _get_logger().debug(f"캐시에서 설정 로드: {cache_key}")
            return self._cache[cache_key]
            
        # 경로 관리자를 통한 경로 해결 - 파일 경로 처리 개선
        # 2025-06-04 수정: mapping 타입 지원 추가
        if config_type == "mapping":
            config_path = os.path.join("D:", os.sep, "구매대행분석", "config", "mapping", provider)
        else:
            config_path = os.path.join("D:", os.sep, "구매대행분석", "config", "apis", provider)
        try:
            # 디렉토리 존재 확인 (파일 접근 전에 디렉토리 권한 문제 점검)
            if not os.path.exists(config_path):
                _get_logger().warning(f"설정 디렉토리를 찾을 수 없음: {config_path}")
                return {}
                
            # 읽기 권한 확인
            try:
                # 디렉토리 내용 읽기 시도
                os.listdir(config_path)
            except PermissionError:
                _get_logger().error(f"설정 디렉토리 접근 권한 없음: {config_path}")
                # 권한 오류시 네이버 설정은 직접 메모리에서 제공
                if provider == "naver" and (config_type == "api_config" or config_type == "api"):
                    _get_logger().info("권한 문제로 네이버 API 설정을 메모리에서 직접 로드합니다.")
                    return self._get_default_config("api", "naver", None)
                return {}
            
            # 파일 경로 구성 - 2025-06-04 수정: mapping 타입 지원
            if config_type == "mapping":
                # mapping 타입의 경우 naver_로 시작하는 파일명 사용
                if name == "search_optimization":
                    file_path = os.path.join(config_path, "naver_search_optimization.json")
                elif name == "naver_search_optimization":  # 추가: 전체 이름도 지원
                    file_path = os.path.join(config_path, "naver_search_optimization.json")
                elif name:
                    # naver_ prefix가 없으면 추가
                    if not name.startswith("naver_"):
                        file_path = os.path.join(config_path, f"naver_{name}.json")
                    else:
                        file_path = os.path.join(config_path, f"{name}.json")
                else:
                    file_path = None
            elif config_type == "api_config" or config_type == "api":
                file_path = os.path.join(config_path, "api.json")
            elif config_type == "api_keys" or config_type == "naver_keys":
                file_path = os.path.join(config_path, "naver_keys.json")
            elif name:
                file_path = os.path.join(config_path, f"{name}.json")
            else:
                file_path = None
                
            # 파일 경로 유효성 검사
            if not file_path:
                _get_logger().warning(f"유효한 설정 파일 경로를 생성할 수 없음: {config_type}, {provider}, {name}")
                return {}
                
            # 파일 존재 확인
            if not os.path.exists(file_path):
                _get_logger().warning(f"설정 파일을 찾을 수 없음: {file_path}")
                default_config = self._get_default_config(config_type, provider, name)
                if default_config:
                    _get_logger().info(f"기본 설정 사용: {config_type}, {provider}, {name}")
                    self._cache[cache_key] = default_config
                    return default_config
                return {}
                
            # 파일 읽기 시도
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                    
                # 캐싱
                self._cache[cache_key] = config_data
                _get_logger().debug(f"설정 파일 로드 성공: {file_path}")
                
                return config_data
            except json.JSONDecodeError as e:
                _get_logger().error(f"설정 파일 JSON 파싱 오류: {file_path} - {str(e)}")
                return {}
            except PermissionError:
                _get_logger().error(f"설정 파일 접근 권한 없음: {file_path}")
                # 네이버 API 설정인 경우 기본값 제공
                if provider == "naver" and (config_type == "api_config" or config_type == "api"):
                    _get_logger().info("권한 문제로 네이버 API 설정을 메모리에서 직접 로드합니다.")
                    return self._get_default_config("api", "naver", None)
                return {}
            except Exception as e:
                _get_logger().error(f"설정 파일 로드 오류: {file_path} - {str(e)}")
                return {}
                
        except Exception as e:
            _get_logger().error(f"설정 파일 로드 중 예기치 않은 오류: {str(e)}")
            return {}
    
    def _get_default_config(self, config_type: str, provider: str, name: Optional[str]) -> Dict[str, Any]:
        """
        기본 설정 제공
        
        Args:
            config_type: 설정 유형
            provider: API 제공자
            name: 설정 파일 이름
            
        Returns:
            Dict: 기본 설정 데이터
        """
        # 네이버 API 기본 설정
        if provider == "naver":
            # API 기본 설정
            if (config_type == "api_config" or config_type == "api") and (name == "base" or name is None):
                return {
                    "base_url": "https://openapi.naver.com",
                    "retry_delay": 1.0,
                    "request_delay": 0.5,
                    "endpoints": {
                        "search": {
                            "web": "/v1/search/webkr",
                            "blog": "/v1/search/blog",
                            "news": "/v1/search/news",
                            "shop": "/v1/search/shop",
                            "book": "/v1/search/book",
                            "image": "/v1/search/image"
                        },
                        "trend": {
                            "datalab": "/v1/datalab/search"
                        }
                    },
                    "available_services": [
                        "web", "blog", "news", "shop", "book", "image", "datalab"
                    ]
                }
            
            # 검색 최적화 기본 설정 - 2025-06-04 수정: ingredient_modules 포함
            elif config_type == "mapping" and name == "search_optimization":
                return {
                    "api_settings": {
                        "shopping": {
                            "default_display": 10,
                            "default_sort": "sim"
                        },
                        "blog": {
                            "default_display": 10,
                            "default_sort": "sim"
                        },
                        "trend": {
                            "default_period_days": 30
                        }
                    },
                    "ingredient_modules": {
                        "enabled": True,
                        "base_path": "./ingredients/",
                        "modules": {
                            "cosmetics": {
                                "file": "cosmetics.json",
                                "description": "화장품 성분 데이터베이스",
                                "search_types": ["화장품", "탈모관리", "검버섯관리", "화장품마케팅", "화장품성분"]
                            },
                            "health_supplements": {
                                "file": "health_supplements.json", 
                                "description": "건강기능식품 성분 데이터베이스",
                                "search_types": ["건강기능식품", "건강기능식품마케팅", "건강기능식품성분"]
                            },
                            "herbs_foods": {
                                "file": "herbs_foods.json",
                                "description": "약초 및 건강식품 재료 데이터베이스", 
                                "search_types": ["건강식품"]
                            }
                        }
                    }
                }
            
            # API 키 기본 설정
            elif config_type == "api_keys" and name == "keys":
                return {
                    "keys": [
                        {
                            "client_id": "your_client_id",
                            "client_secret": "your_client_secret"
                        }
                    ],
                    "current": 0,
                    "rotation": True,
                    "rotation_interval": 100
                }
                
            # 쇼핑 인사이트 기본 설정
            elif (config_type == "api_config" or config_type == "api") and name == "shopping_insight":
                return {
                    "api": {
                        "base_url": "https://openapi.naver.com",
                        "endpoints": {
                            "shopping_insight": {
                                "categories": "/v1/datalab/shopping/categories",
                                "category_ages": "/v1/datalab/shopping/category-ages",
                                "category_gender": "/v1/datalab/shopping/category-gender"
                            }
                        }
                    },
                    "cache": {
                        "enabled": True,
                        "default_ttl": 21600,
                        "max_size": 500
                    },
                    "requests": {
                        "retry_count": 3,
                        "timeout": 30,
                        "delay_seconds": 0.2
                    }
                }
        
        # 다른 API 제공자에 대한 기본 설정 추가 가능
        
        # 지원하지 않는 설정 유형
        return {}
    
    # @log_errors()
    def clear_cache(self, cache_key: Optional[str] = None) -> None:
        """
        설정 캐시 초기화
        
        Args:
            cache_key: 초기화할 특정 캐시 키 (기본값: 모든 캐시)
        """
        if cache_key:
            if cache_key in self._cache:
                del self._cache[cache_key]
                _get_logger().debug(f"캐시 항목 초기화: {cache_key}")
        else:
            self._cache.clear()
            _get_logger().debug("전체 설정 캐시 초기화")
    
    def get_load_stats(self) -> Dict[str, int]:
        """
        설정 로드 통계 반환
        
        Returns:
            Dict: 설정 로드 횟수 통계
        """
        return self._load_counts.copy()

# 싱글톤 인스턴스
config_loader = ConfigLoader()

# 편의 함수
# @performance_log(threshold_ms=50)
# @log_errors()
def load_config(config_type: str, provider: str = "naver", name: Optional[str] = None) -> Dict[str, Any]:
    """
    설정 파일 로드 (편의 함수)
    
    Args:
        config_type: 설정 유형 (mapping, api_config, ...)
        provider: API 제공자 (naver, kakao) - 구글 비활성화
        name: 설정 파일 이름
        
    Returns:
        Dict: 설정 데이터
    """
    try:
        return config_loader.load_config(config_type, provider, name)
    except Exception as e:
        _get_logger().error(f"Error in load_config: {str(e)}")
        return {}