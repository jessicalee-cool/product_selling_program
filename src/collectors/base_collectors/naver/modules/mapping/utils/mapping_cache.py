"""
매핑 캐싱 유틸리티 모듈

네이버 매핑 모듈에서 사용하는 캐싱 메커니즘을 제공합니다.
매핑 결과의 캐싱을 통해 반복 요청 시 성능을 최적화합니다.
"""

import time
import logging
import threading
from collections import OrderedDict
from typing import Any, Dict, Optional, Tuple

# 공통 유틸리티 임포트
from utils.common.logging_utils import get_logger

class MappingCache:
    """매핑 결과 캐싱을 위한 클래스
    
    LRU(Least Recently Used) 알고리즘을 사용하여 캐시 크기를 관리합니다.
    스레드 세이프한 구현으로 다중 스레드 환경에서도 안전하게 사용할 수 있습니다.
    
    Attributes:
        name (str): 캐시 인스턴스 이름
        max_size (int): 최대 캐시 항목 수
        ttl_seconds (int): 캐시 항목 유효 시간(초)
        cache (OrderedDict): 캐시 데이터 저장소
        timestamps (Dict): 각 캐시 항목의 생성 시간
        lock (threading.RLock): 스레드 안전성을 위한 락
        logger (logging.Logger): 로깅을 위한 로거
    """
    
    def __init__(self, name: str, max_size: int = 1000, ttl_seconds: int = 3600):
        """MappingCache 초기화
        
        Args:
            name (str): 캐시 인스턴스 이름
            max_size (int, optional): 최대 캐시 항목 수. 기본값은 1000.
            ttl_seconds (int, optional): 캐시 항목 유효 시간(초). 기본값은 3600(1시간).
        """
        self.name = name
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self.cache: OrderedDict = OrderedDict()
        self.timestamps: Dict[str, float] = {}
        self.lock = threading.RLock()
        self.logger = get_logger(f"mapping_cache_{name}")
        
        self.logger.info(f"MappingCache '{name}' 초기화: max_size={max_size}, ttl={ttl_seconds}초")
    
    def get(self, key: str) -> Optional[Any]:
        """캐시에서 키에 해당하는 값을 조회
        
        Args:
            key (str): 조회할 캐시 키
            
        Returns:
            Optional[Any]: 캐시된 값 또는 키가 없는 경우 None
        """
        with self.lock:
            # 만료된 항목 확인
            current_time = time.time()
            if key in self.timestamps and (current_time - self.timestamps[key]) > self.ttl_seconds:
                self.logger.debug(f"캐시 항목 '{key}' 만료됨")
                self.cache.pop(key, None)
                self.timestamps.pop(key, None)
                return None
                
            # 캐시에서 항목 조회
            if key in self.cache:
                # 가장 최근에 사용한 항목으로 이동 (LRU 갱신)
                self.cache.move_to_end(key)
                self.logger.debug(f"캐시 히트: '{key}'")
                return self.cache[key]
            
            self.logger.debug(f"캐시 미스: '{key}'")
            return None
    
    def set(self, key: str, value: Any) -> None:
        """캐시에 키-값 쌍을 저장
        
        Args:
            key (str): 캐시 키
            value (Any): 저장할 값
        """
        with self.lock:
            # 이미 존재하는 키인 경우 제거 후 새로 추가
            if key in self.cache:
                self.cache.pop(key)
            
            # 크기 제한 확인 및 오래된 항목 제거
            if len(self.cache) >= self.max_size:
                # 가장 오래된 항목(맨 앞 항목) 제거
                oldest_key, _ = self.cache.popitem(last=False)
                self.timestamps.pop(oldest_key, None)
                self.logger.debug(f"캐시 최대 크기 도달: 가장 오래된 항목 '{oldest_key}' 제거")
            
            # 새 항목 추가
            self.cache[key] = value
            self.timestamps[key] = time.time()
            self.logger.debug(f"캐시 항목 추가: '{key}'")
    
    def invalidate(self, key: str) -> bool:
        """특정 캐시 항목 무효화
        
        Args:
            key (str): 무효화할 캐시 키
            
        Returns:
            bool: 무효화 성공 여부
        """
        with self.lock:
            if key in self.cache:
                self.cache.pop(key)
                self.timestamps.pop(key, None)
                self.logger.debug(f"캐시 항목 무효화: '{key}'")
                return True
            return False
    
    def clear(self) -> None:
        """모든 캐시 항목 초기화"""
        with self.lock:
            self.cache.clear()
            self.timestamps.clear()
            self.logger.info(f"MappingCache '{self.name}' 전체 초기화")
    
    def resize(self, new_max_size: int) -> None:
        """캐시 최대 크기 조정
        
        Args:
            new_max_size (int): 새로운 최대 캐시 항목 수
        """
        with self.lock:
            if new_max_size < self.max_size:
                # 캐시 크기가 줄어든 경우, 오래된 항목부터 제거
                while len(self.cache) > new_max_size:
                    oldest_key, _ = self.cache.popitem(last=False)
                    self.timestamps.pop(oldest_key, None)
            
            self.max_size = new_max_size
            self.logger.info(f"캐시 크기 조정: {new_max_size}")
    
    def get_stats(self) -> Dict[str, Any]:
        """캐시 통계 정보 조회
        
        Returns:
            Dict[str, Any]: 캐시 통계 정보
        """
        with self.lock:
            return {
                'name': self.name,
                'current_size': len(self.cache),
                'max_size': self.max_size,
                'ttl_seconds': self.ttl_seconds,
                'oldest_item_age': max(time.time() - min(self.timestamps.values()), 0) if self.timestamps else 0,
            }

# 캐시 인스턴스 보관소
_cache_instances: Dict[str, MappingCache] = {}
_cache_lock = threading.RLock()

def get_mapping_cache(name: str, max_size: int = 1000, ttl_seconds: int = 3600) -> MappingCache:
    """캐시 인스턴스 조회 또는 생성
    
    동일한 이름으로 여러 번 호출해도 항상 같은 캐시 인스턴스를 반환합니다.
    
    Args:
        name (str): 캐시 인스턴스 이름
        max_size (int, optional): 최대 캐시 항목 수. 기본값은 1000.
        ttl_seconds (int, optional): 캐시 항목 유효 시간(초). 기본값은 3600(1시간).
        
    Returns:
        MappingCache: 캐시 인스턴스
    """
    with _cache_lock:
        if name not in _cache_instances:
            _cache_instances[name] = MappingCache(name, max_size, ttl_seconds)
        return _cache_instances[name]
