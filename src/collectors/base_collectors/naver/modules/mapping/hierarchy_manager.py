"""
카테고리 계층 구조 관리 모듈

이 모듈은 네이버 카테고리의 계층 구조를 관리하고, 계층 관계 쿼리 및 탐색 기능을 제공합니다.
naver_category_hierarchy.json 파일을 기반으로 카테고리 간의 계층 관계를 구성합니다.

주요 기능:
- 계층 구조 로드 및 초기화
- 부모-자식 관계 쿼리
- 형제 카테고리 조회
- 조상 및 자손 카테고리 탐색
- 계층 간 경로 탐색 및 변환
- 계층 기반 카테고리 필터링

사용 예:
    hierarchy_manager = HierarchyManager()
    # 특정 카테고리의 부모 카테고리 조회
    parent_category = hierarchy_manager.get_parent(category_id)
    # 특정 카테고리의 자식 카테고리 목록 조회
    children = hierarchy_manager.get_children(category_id)
    # 최상위에서 해당 카테고리까지의 경로 조회
    path = hierarchy_manager.get_path_to_category(category_id)
"""

import os
import json
from typing import Dict, List, Optional, Set, Tuple, Any, Union
import threading

# 유틸리티 임포트
from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager
# from utils.common.config_loader import load_config  # archived - use PathManager instead

# 로거 설정
logger = get_logger(__name__)

class HierarchyManager:
    """
    네이버 카테고리 계층 구조 관리 클래스
    
    카테고리 간의 계층 관계를 로드하고 관리하며, 다양한 계층 탐색 및 쿼리 기능을 제공합니다.
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """싱글톤 패턴 구현"""
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(HierarchyManager, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(self):
        """HierarchyManager 초기화"""
        # 이미 초기화되었으면 중복 초기화 방지
        if self._initialized:
            return
            
        # 경로 관리자 및 설정 로더 초기화
        self.path_manager = get_path_manager()
        self.hierarchy_file_path = self.path_manager.get_path('mapping_naver_category_hierarchy')
        
        # 데이터 구조 초기화
        self._hierarchy_data = {}  # 원본 계층 데이터
        self._parent_map = {}      # 카테고리 ID -> 부모 카테고리 ID
        self._children_map = {}    # 카테고리 ID -> 자식 카테고리 ID 목록
        self._siblings_map = {}    # 카테고리 ID -> 형제 카테고리 ID 목록
        self._level_map = {}       # 카테고리 ID -> 계층 레벨 (0: 최상위)
        self._path_cache = {}      # 카테고리 ID -> 경로 캐시
        
        # 계층 데이터 로드
        self._load_hierarchy_data()
        
        # 추가 데이터 구조 구축
        self._build_relationship_maps()
        
        self._initialized = True
        logger.info("HierarchyManager가 성공적으로 초기화되었습니다.")
    
    def _load_hierarchy_data(self) -> None:
        """
        카테고리 계층 구조 데이터 로드
        
        네이버 카테고리 계층 구조 파일을 로드하고 초기 데이터 구조를 구성합니다.
        파일이 없거나 형식이 잘못된 경우 오류를 기록하고 빈 데이터로 초기화합니다.
        """
        try:
            full_data = load_config(self.hierarchy_file_path)
            if not full_data:
                logger.warning(f"계층 구조 파일이 비어 있습니다: {self.hierarchy_file_path}")
                self._hierarchy_data = {}
            else:
                # categories 섹션만 추출
                self._hierarchy_data = full_data.get('categories', {})
            logger.info(f"계층 구조 데이터 로드 완료. {len(self._hierarchy_data)} 개의 최상위 카테고리.")
        except Exception as e:
            logger.error(f"계층 구조 파일 로드 중 오류 발생: {str(e)}")
            self._hierarchy_data = {}
    
    def _build_relationship_maps(self) -> None:
        """
        카테고리 간 관계 데이터 구조 구축
        
        로드된 계층 구조를 기반으로 부모-자식 관계, 형제 관계, 
        레벨 정보 등의 빠른 접근을 위한 맵 데이터를 구축합니다.
        """
        # 맵 초기화
        self._parent_map = {}
        self._children_map = {}
        self._siblings_map = {}
        self._level_map = {}
        
        # 계층 구조 탐색 및 관계 맵 구축 (재귀적 접근)
        self._traverse_hierarchy(self._hierarchy_data, None, 0)
        
        logger.info(f"계층 관계 맵 구축 완료. 총 {len(self._parent_map)} 개의 카테고리.")
    
    def _traverse_hierarchy(self, node: Dict[str, Any], parent_id: Optional[str], level: int) -> None:
        """
        계층 구조를 재귀적으로 탐색하며 관계 맵 구축
        
        Args:
            node: 현재 탐색 중인 계층 노드
            parent_id: 부모 카테고리 ID (최상위는 None)
            level: 현재 계층 레벨 (0부터 시작)
        """
        # node가 딕셔너리가 아니면 처리하지 않음
        if not isinstance(node, dict):
            return
            
        # 각 카테고리에 대해 처리
        for category_id, category_data in node.items():
            # 기본 관계 맵 업데이트
            self._parent_map[category_id] = parent_id
            self._level_map[category_id] = level
            
            # 자식 목록 초기화
            if category_id not in self._children_map:
                self._children_map[category_id] = []
            
            # 부모의 자식 목록에 현재 카테고리 추가
            if parent_id:
                if parent_id not in self._children_map:
                    self._children_map[parent_id] = []
                self._children_map[parent_id].append(category_id)
            
            # category_data가 딕셔너리인 경우에만 자식 노드 처리
            if isinstance(category_data, dict):
                children = category_data.get('subcategories', {})
                if children and isinstance(children, dict):
                    self._traverse_hierarchy(children, category_id, level + 1)
        
        # 형제 관계 맵 구축
        if parent_id and parent_id in self._children_map:
            siblings = self._children_map[parent_id]
            for category_id in siblings:
                self._siblings_map[category_id] = [s for s in siblings if s != category_id]
    
    def reload(self) -> bool:
        """
        계층 구조 데이터 다시 로드
        
        파일 변경 또는 수동 갱신이 필요한 경우 호출합니다.
        
        Returns:
            bool: 다시 로드 성공 여부
        """
        try:
            self._load_hierarchy_data()
            self._build_relationship_maps()
            # 캐시 초기화
            self._path_cache = {}
            logger.info("계층 구조 데이터 다시 로드 성공")
            return True
        except Exception as e:
            logger.error(f"계층 구조 데이터 다시 로드 중 오류 발생: {str(e)}")
            return False
    
    def get_parent(self, category_id: str) -> Optional[str]:
        """
        지정된 카테고리의 부모 카테고리 ID 반환
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            Optional[str]: 부모 카테고리 ID 또는 최상위 카테고리인 경우 None
        """
        return self._parent_map.get(category_id)
    
    def get_children(self, category_id: str) -> List[str]:
        """
        지정된 카테고리의 자식 카테고리 ID 목록 반환
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            List[str]: 자식 카테고리 ID 목록
        """
        return self._children_map.get(category_id, [])
    
    def get_siblings(self, category_id: str) -> List[str]:
        """
        지정된 카테고리의 형제 카테고리 ID 목록 반환
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            List[str]: 형제 카테고리 ID 목록 (자기 자신 제외)
        """
        return self._siblings_map.get(category_id, [])
    
    def get_level(self, category_id: str) -> Optional[int]:
        """
        지정된 카테고리의 계층 레벨 반환
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            Optional[int]: 계층 레벨 (0: 최상위) 또는 없으면 None
        """
        return self._level_map.get(category_id)
    
    def is_ancestor(self, ancestor_id: str, descendant_id: str) -> bool:
        """
        ancestor_id가 descendant_id의 조상인지 확인
        
        Args:
            ancestor_id: 조상 후보 카테고리 ID
            descendant_id: 자손 후보 카테고리 ID
            
        Returns:
            bool: 조상-자손 관계 여부
        """
        current_id = descendant_id
        while current_id:
            parent_id = self.get_parent(current_id)
            if parent_id == ancestor_id:
                return True
            current_id = parent_id
        return False
    
    def get_ancestors(self, category_id: str) -> List[str]:
        """
        지정된 카테고리의 모든 조상 카테고리 ID 목록 반환 (부모 -> 조부모 -> ... 순)
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            List[str]: 조상 카테고리 ID 목록 (가까운 순)
        """
        ancestors = []
        current_id = category_id
        while True:
            parent_id = self.get_parent(current_id)
            if parent_id is None:
                break
            ancestors.append(parent_id)
            current_id = parent_id
        return ancestors
    
    def get_descendants(self, category_id: str, max_depth: int = -1) -> List[str]:
        """
        지정된 카테고리의 모든 자손 카테고리 ID 목록 반환
        
        Args:
            category_id: 카테고리 ID
            max_depth: 최대 깊이 (-1: 무제한)
            
        Returns:
            List[str]: 자손 카테고리 ID 목록
        """
        descendants = []
        self._collect_descendants(category_id, descendants, max_depth, 0)
        return descendants
    
    def _collect_descendants(self, category_id: str, descendants: List[str], 
                             max_depth: int, current_depth: int) -> None:
        """
        자손 카테고리를 재귀적으로 수집
        
        Args:
            category_id: 현재 카테고리 ID
            descendants: 자손 목록 (수정됨)
            max_depth: 최대 깊이
            current_depth: 현재 깊이
        """
        if max_depth >= 0 and current_depth >= max_depth:
            return
            
        children = self.get_children(category_id)
        for child_id in children:
            descendants.append(child_id)
            self._collect_descendants(child_id, descendants, max_depth, current_depth + 1)
    
    def get_path_to_category(self, category_id: str) -> List[str]:
        """
        최상위 카테고리에서 지정된 카테고리까지의 경로 반환
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            List[str]: 카테고리 ID 목록 (최상위 -> ... -> 지정 카테고리 순)
        """
        # 캐싱된 결과가 있으면 반환
        if category_id in self._path_cache:
            return self._path_cache[category_id].copy()
            
        # 조상 목록 가져오기
        ancestors = self.get_ancestors(category_id)
        # 역순으로 변환 (최상위부터 시작)
        path = list(reversed(ancestors))
        # 현재 카테고리 추가
        path.append(category_id)
        
        # 결과 캐싱
        self._path_cache[category_id] = path.copy()
        
        return path
    
    def get_root_categories(self) -> List[str]:
        """
        모든 최상위 카테고리 ID 목록 반환
        
        Returns:
            List[str]: 최상위 카테고리 ID 목록
        """
        return [cat_id for cat_id, parent_id in self._parent_map.items() if parent_id is None]
    
    def get_leaf_categories(self) -> List[str]:
        """
        모든 리프(자식이 없는) 카테고리 ID 목록 반환
        
        Returns:
            List[str]: 리프 카테고리 ID 목록
        """
        return [cat_id for cat_id in self._parent_map.keys() 
                if cat_id not in self._children_map or not self._children_map[cat_id]]
    
    def get_categories_at_level(self, level: int) -> List[str]:
        """
        지정된 계층 레벨의 모든 카테고리 ID 목록 반환
        
        Args:
            level: 계층 레벨 (0: 최상위)
            
        Returns:
            List[str]: 해당 레벨의 카테고리 ID 목록
        """
        return [cat_id for cat_id, cat_level in self._level_map.items() if cat_level == level]
    
    def get_common_ancestor(self, category_id1: str, category_id2: str) -> Optional[str]:
        """
        두 카테고리의 가장 가까운 공통 조상 찾기
        
        Args:
            category_id1: 첫 번째 카테고리 ID
            category_id2: 두 번째 카테고리 ID
            
        Returns:
            Optional[str]: 공통 조상 카테고리 ID 또는 없으면 None
        """
        path1 = self.get_path_to_category(category_id1)
        path2 = self.get_path_to_category(category_id2)
        
        # 공통 경로 찾기
        common_ancestor = None
        for i in range(min(len(path1), len(path2))):
            if path1[i] == path2[i]:
                common_ancestor = path1[i]
            else:
                break
                
        return common_ancestor
    
    def get_relationship_distance(self, category_id1: str, category_id2: str) -> int:
        """
        두 카테고리 간의 관계 거리 계산
        
        Args:
            category_id1: 첫 번째 카테고리 ID
            category_id2: 두 번째 카테고리 ID
            
        Returns:
            int: 관계 거리 (동일: 0, 부모-자식: 1, 형제: 2, 없으면 -1)
        """
        # 동일 카테고리
        if category_id1 == category_id2:
            return 0
            
        # 부모-자식 관계
        if self.get_parent(category_id1) == category_id2 or self.get_parent(category_id2) == category_id1:
            return 1
            
        # 형제 관계
        if self.get_parent(category_id1) == self.get_parent(category_id2) and self.get_parent(category_id1) is not None:
            return 2
            
        # 관계 없음 또는 먼 관계
        return -1
    
    def get_category_depth(self, category_id: str) -> int:
        """
        카테고리의 깊이 (루트에서의 거리) 반환
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            int: 카테고리 깊이 (최상위는 0)
        """
        return self._level_map.get(category_id, -1)
    
    def is_category_valid(self, category_id: str) -> bool:
        """
        카테고리 ID가 유효한지 확인
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            bool: 유효성 여부
        """
        return category_id in self._parent_map
    
    def find_categories_by_condition(self, condition_func) -> List[str]:
        """
        조건을 만족하는 카테고리 ID 목록 반환
        
        Args:
            condition_func: 카테고리 ID를 입력받아 조건 만족 여부를 반환하는 함수
            
        Returns:
            List[str]: 조건을 만족하는 카테고리 ID 목록
        """
        return [cat_id for cat_id in self._parent_map.keys() if condition_func(cat_id)]


def get_hierarchy_manager() -> HierarchyManager:
    """
    HierarchyManager 싱글톤 인스턴스 반환
    
    Returns:
        HierarchyManager: 싱글톤 인스턴스
    """
    return HierarchyManager()
