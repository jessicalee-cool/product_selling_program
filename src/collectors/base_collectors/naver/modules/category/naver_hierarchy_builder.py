#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
네이버 카테고리 계층 구조 관리 모듈

이 모듈은 네이버 쇼핑 카테고리의 계층 구조를 관리하고
경로 조회, 관계 분석 등의 기능을 제공합니다.

Version: 2.1.0 (2025-05-11)
- 플랫폼별 분리 마스터 플랜 완전 적용
- 네이버 전용 설정 파일 사용으로 변경
- naver_category_hierarchy.json, naver_category_enhancement.json 활용
"""

import os
import json
from typing import Dict, List, Any, Optional, Tuple, Set
from utils.common.logging_utils import get_logger

# 로깅 설정
logger = get_logger(__name__)


class HierarchyBuilder:
    """카테고리 계층 구조 관리 클래스"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        HierarchyBuilder 초기화
        
        Args:
            config_path (Optional[str]): 설정 파일 경로
        """
        # 중앙 경로 관리 시스템 활용
        from utils.common.path_manager import get_path_manager
        from utils.common.config_loader import get_config_loader
        
        self.path_manager = get_path_manager()
        
        # 네이버 전용 설정 경로 (경로 관리 시스템 활용)
        base_config_path = os.path.join(self.path_manager.project_root, "config", "mapping", "naver")
        self.config_path = config_path or self.path_manager.ensure_directory(base_config_path)
        
        # 네이버 전용 설정 파일 로드
        self.hierarchy_config = self._load_config_file("naver_category_hierarchy.json")
        self.enhancement_config = self._load_config_file("naver_category_enhancement.json")
        
        # 카테고리 데이터 저장소
        self.category_map = {}  # ID -> 카테고리 정보
        self.name_to_id_map = {}  # 이름 -> ID 맵핑
        self.parent_child_map = {}  # 상위 -> 하위 맵핑
        self.child_parent_map = {}  # 하위 -> 상위 맵핑
        
        # 초기 카테고리 데이터 로드
        self._init_category_data()
    
    def _load_config_file(self, filename: str) -> Dict:
        """
        설정 파일을 로드하는 메서드
        
        Args:
            filename: 설정 파일명
            
        Returns:
            Dict: 설정 정보
        """
        try:
            filepath = os.path.join(self.config_path, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"설정 파일 로드 중 오류 발생: {str(e)}")
            return {}
    
    def _init_category_data(self) -> None:
        """
        카테고리 데이터 초기화
        네이버 전용 카테고리 계층 구조 파일에서 데이터 로드
        """
        try:
            # 향상 기능 플래그 확인
            if not self.enhancement_config.get("enabled", False):
                logger.info("네이버 카테고리 향상 기능이 비활성화되어 있습니다.")
                return
            
            # 네이버 카테고리 계층 구조 데이터 로드
            categories = self.hierarchy_config.get("categories", {})
            
            for category_id, category_info in categories.items():
                # 메타데이터나 특수 필드 제외
                if category_id.startswith("_") or not isinstance(category_info, dict):
                    continue
                
                # 대분류 카테고리 처리
                if category_info.get("level", 1) == 1:
                    self.category_map[category_id] = category_info
                    name = category_info.get("name", "").lower()
                    if name:
                        self.name_to_id_map[name] = category_id
                    
                    self.parent_child_map[category_id] = set()
                    
                    # 하위 카테고리 처리
                    subcategories = category_info.get("subcategories", {})
                    for sub_id, sub_info in subcategories.items():
                        if not isinstance(sub_info, dict):
                            continue
                        
                        self.category_map[sub_id] = sub_info
                        sub_name = sub_info.get("name", "").lower()
                        if sub_name:
                            self.name_to_id_map[sub_name] = sub_id
                        
                        self.parent_child_map[category_id].add(sub_id)
                        self.child_parent_map[sub_id] = category_id
                        
                        if sub_id not in self.parent_child_map:
                            self.parent_child_map[sub_id] = set()
                        
                        # 제3수준(소분류) 처리
                        if "subcategories" in sub_info:
                            for subsub_id, subsub_info in sub_info["subcategories"].items():
                                if not isinstance(subsub_info, dict):
                                    continue
                                
                                self.category_map[subsub_id] = subsub_info
                                subsub_name = subsub_info.get("name", "").lower()
                                if subsub_name:
                                    self.name_to_id_map[subsub_name] = subsub_id
                                
                                self.parent_child_map[sub_id].add(subsub_id)
                                self.child_parent_map[subsub_id] = sub_id
            
            logger.info(f"네이버 카테고리 데이터 초기화 완료: {len(self.category_map)}개 카테고리")
            
        except Exception as e:
            logger.error(f"네이버 카테고리 데이터 초기화 중 오류 발생: {str(e)}")
    
    def update_with_api_data(self, api_data: Dict) -> None:
        """
        API에서 수집한 카테고리 데이터로 업데이트
        
        Args:
            api_data (Dict): API에서 수집한 카테고리 데이터
        """
        try:
            if not api_data or "categories" not in api_data:
                logger.warning("API 데이터가 없거나 'categories' 필드가 없습니다.")
                return
                
            categories = api_data.get("categories", {})
            updated_count = 0
            
            # 대분류 카테고리 처리
            for category_id, category_info in categories.items():
                if category_id == "_hierarchy":
                    continue
                
                # 유효한 카테고리 ID 형식 확인
                if not isinstance(category_id, str) or not category_id.strip():
                    logger.warning(f"유효하지 않은 카테고리 ID 형식: '{category_id}'")
                    continue
                
                # 카테고리 정보가 딕셔너리인지 확인
                if not isinstance(category_info, dict):
                    logger.warning(f"유효하지 않은 카테고리 정보 형식: {type(category_info)}")
                    continue
                
                level = category_info.get("level", 1)
                
                # 대분류 카테고리 처리
                if level == 1:
                    self.category_map[category_id] = category_info
                    name = category_info.get("name", "")
                    if name:
                        self.name_to_id_map[name.lower()] = category_id
                    
                    if category_id not in self.parent_child_map:
                        self.parent_child_map[category_id] = set()
                    
                    updated_count += 1
                    
                    # 하위 카테고리 처리
                    if "subcategories" in category_info and isinstance(category_info["subcategories"], dict):
                        for sub_id, sub_info in category_info["subcategories"].items():
                            # 유효한 하위 카테고리 정보인지 확인
                            if not isinstance(sub_info, dict):
                                logger.warning(f"유효하지 않은 하위 카테고리 정보 형식: {type(sub_info)}")
                                continue
                                
                            # 부모-자식 관계 확인 및 보정
                            sub_parent_id = sub_info.get("parent_id")
                            if sub_parent_id and sub_parent_id != category_id:
                                logger.debug(f"하위 카테고리 '{sub_id}'의 parent_id({sub_parent_id})가 상위 카테고리 ID({category_id})와 일치하지 않습니다. 수정합니다.")
                                sub_info["parent_id"] = category_id
                            elif not sub_parent_id:
                                sub_info["parent_id"] = category_id
                            
                            # 수준 확인 및 보정
                            sub_level = sub_info.get("level", 2)
                            if sub_level != 2:
                                logger.debug(f"하위 카테고리 '{sub_id}'의 level({sub_level})이 예상값(2)과 일치하지 않습니다. 수정합니다.")
                                sub_info["level"] = 2
                            
                            self.category_map[sub_id] = sub_info
                            sub_name = sub_info.get("name", "")
                            if sub_name:
                                self.name_to_id_map[sub_name.lower()] = sub_id
                            
                            self.parent_child_map[category_id].add(sub_id)
                            self.child_parent_map[sub_id] = category_id
                            
                            if sub_id not in self.parent_child_map:
                                self.parent_child_map[sub_id] = set()
                                
                            updated_count += 1
                            
                            # 제3수준(소분류) 처리
                            if "subcategories" in sub_info and isinstance(sub_info["subcategories"], dict):
                                for subsub_id, subsub_info in sub_info["subcategories"].items():
                                    # 유효한 제3수준 카테고리 정보인지 확인
                                    if not isinstance(subsub_info, dict):
                                        logger.warning(f"유효하지 않은 제3수준 카테고리 정보 형식: {type(subsub_info)}")
                                        continue
                                        
                                    # 부모-자식 관계 확인 및 보정
                                    subsub_parent_id = subsub_info.get("parent_id")
                                    if subsub_parent_id and subsub_parent_id != sub_id:
                                        logger.debug(f"제3수준 카테고리 '{subsub_id}'의 parent_id({subsub_parent_id})가 상위 카테고리 ID({sub_id})와 일치하지 않습니다. 수정합니다.")
                                        subsub_info["parent_id"] = sub_id
                                    elif not subsub_parent_id:
                                        subsub_info["parent_id"] = sub_id
                                    
                                    # 수준 확인 및 보정
                                    subsub_level = subsub_info.get("level", 3)
                                    if subsub_level != 3:
                                        logger.debug(f"제3수준 카테고리 '{subsub_id}'의 level({subsub_level})이 예상값(3)과 일치하지 않습니다. 수정합니다.")
                                        subsub_info["level"] = 3
                                    
                                    self.category_map[subsub_id] = subsub_info
                                    subsub_name = subsub_info.get("name", "")
                                    if subsub_name:
                                        self.name_to_id_map[subsub_name.lower()] = subsub_id
                                    
                                    self.parent_child_map[sub_id].add(subsub_id)
                                    self.child_parent_map[subsub_id] = sub_id
                                    
                                    updated_count += 1
            
            logger.info(f"API 데이터로 카테고리 정보 업데이트 완료: {updated_count}개 카테고리 (총 {len(self.category_map)}개)")
            
        except Exception as e:
            logger.error(f"카테고리 API 데이터 업데이트 중 오류 발생: {str(e)}")
    
    def get_category_by_id(self, category_id: str) -> Optional[Dict]:
        """
        ID로 카테고리 정보 조회
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            Optional[Dict]: 카테고리 정보
        """
        return self.category_map.get(category_id)
    
    def get_category_by_name(self, name: str, case_sensitive: bool = False) -> Optional[Dict]:
        """
        이름으로 카테고리 정보 조회
        
        Args:
            name (str): 카테고리 이름
            case_sensitive (bool): 대소문자 구분 여부
            
        Returns:
            Optional[Dict]: 카테고리 정보
        """
        if case_sensitive:
            # 대소문자 구분 시 순회 검색
            for cat_id, cat_info in self.category_map.items():
                if cat_info.get("name") == name:
                    return cat_info
            return None
        else:
            # 대소문자 무시 시 맵 활용
            cat_id = self.name_to_id_map.get(name.lower())
            if cat_id:
                return self.category_map.get(cat_id)
            return None
    
    def find_categories_by_keyword(self, keyword: str, max_results: int = 10) -> List[Dict]:
        """
        키워드가 포함된 카테고리 검색
        
        Args:
            keyword (str): 검색 키워드
            max_results (int): 최대 결과 수
            
        Returns:
            List[Dict]: 검색된 카테고리 목록
        """
        results = []
        keyword = keyword.lower()
        
        # 이름 검색
        for cat_id, cat_info in self.category_map.items():
            if len(results) >= max_results:
                break
                
            name = cat_info.get("name", "").lower()
            if keyword in name:
                results.append(cat_info)
                continue
            
            # 키워드 배열 검색
            keywords = cat_info.get("keywords", [])
            for kw in keywords:
                if keyword in kw.lower():
                    results.append(cat_info)
                    break
        
        return results
    
    def get_subcategories(self, parent_id: str, include_disabled: bool = False) -> List[Dict]:
        """
        하위 카테고리 조회
        
        Args:
            parent_id (str): 상위 카테고리 ID
            include_disabled (bool): 비활성화된 카테고리 포함 여부
            
        Returns:
            List[Dict]: 하위 카테고리 목록
        """
        if parent_id not in self.parent_child_map:
            return []
        
        results = []
        for sub_id in self.parent_child_map[parent_id]:
            sub_info = self.category_map.get(sub_id)
            if not sub_info:
                continue
                
            if include_disabled or sub_info.get("enabled", True):
                results.append(sub_info)
        
        return results
    
    def get_parent_category(self, child_id: str) -> Optional[Dict]:
        """
        상위 카테고리 조회
        
        Args:
            child_id (str): 하위 카테고리 ID
            
        Returns:
            Optional[Dict]: 상위 카테고리 정보
        """
        parent_id = self.child_parent_map.get(child_id)
        if parent_id:
            return self.category_map.get(parent_id)
        return None
    
    def get_category_path(self, category_id: str) -> List[Dict]:
        """
        카테고리 경로 조회 (루트에서 해당 카테고리까지의 경로)
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            List[Dict]: 경로 상의 카테고리 목록 (루트->대상)
        """
        path = []
        current_id = category_id
        
        # 경로 역추적
        while current_id:
            category = self.category_map.get(current_id)
            if not category:
                break
                
            path.append(category)
            current_id = self.child_parent_map.get(current_id)
        
        # 역순으로 변환 (루트->대상)
        path.reverse()
        return path
    
    def get_category_depth(self, category_id: str) -> int:
        """
        카테고리 깊이 조회
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            int: 카테고리 깊이 (1: 대분류, 2: 중분류, 3: 소분류)
        """
        category = self.category_map.get(category_id)
        if category:
            return category.get("level", 1)
        return 0
    
    def is_ancestor_of(self, ancestor_id: str, descendant_id: str) -> bool:
        """
        조상-자손 관계 확인
        
        Args:
            ancestor_id (str): 조상 카테고리 ID
            descendant_id (str): 자손 카테고리 ID
            
        Returns:
            bool: 조상-자손 관계 여부
        """
        if ancestor_id == descendant_id:
            return False
            
        current_id = descendant_id
        while current_id:
            parent_id = self.child_parent_map.get(current_id)
            if parent_id == ancestor_id:
                return True
                
            if not parent_id:
                break
                
            current_id = parent_id
            
        return False
    
    def find_common_ancestor(self, category_id1: str, category_id2: str) -> Optional[str]:
        """
        공통 조상 찾기
        
        Args:
            category_id1 (str): 첫 번째 카테고리 ID
            category_id2 (str): 두 번째 카테고리 ID
            
        Returns:
            Optional[str]: 공통 조상 ID 또는 None
        """
        if category_id1 == category_id2:
            return category_id1
            
        # 첫 번째 카테고리의 모든 조상 수집
        ancestors1 = set()
        current_id = category_id1
        while current_id:
            ancestors1.add(current_id)
            current_id = self.child_parent_map.get(current_id)
        
        # 두 번째 카테고리의 조상 추적하며 공통 조상 찾기
        current_id = category_id2
        while current_id:
            if current_id in ancestors1:
                return current_id
                
            current_id = self.child_parent_map.get(current_id)
            
        return None
    
    def get_category_tree(self, root_id: Optional[str] = None) -> Dict:
        """
        카테고리 트리 구축
        
        Args:
            root_id (Optional[str]): 루트 카테고리 ID (None이면 전체 트리)
            
        Returns:
            Dict: 카테고리 트리 구조
        """
        if root_id and root_id not in self.category_map:
            return {}
            
        tree = {}
        
        # 루트 노드 선택
        if root_id:
            roots = [root_id]
        else:
            # 최상위 카테고리만 선택 (parent가 없는 카테고리)
            roots = [cat_id for cat_id, cat_info in self.category_map.items() 
                    if cat_info.get("level", 1) == 1]
        
        # 트리 구축
        for root in roots:
            tree[root] = self._build_subtree(root)
            
        return tree
    
    def _build_subtree(self, node_id: str) -> Dict:
        """
        하위 트리 구축 (재귀)
        
        Args:
            node_id (str): 노드 ID
            
        Returns:
            Dict: 하위 트리 구조
        """
        node = self.category_map.get(node_id, {})
        result = {
            "id": node_id,
            "name": node.get("name", ""),
            "level": node.get("level", 1)
        }
        
        # 하위 카테고리 추가
        if node_id in self.parent_child_map and self.parent_child_map[node_id]:
            children = {}
            for child_id in self.parent_child_map[node_id]:
                children[child_id] = self._build_subtree(child_id)
                
            result["children"] = children
            
        return result
    
    def export_to_json(self, filepath: Optional[str] = None) -> Optional[str]:
        """
        카테고리 계층 구조를 JSON 파일로 내보내기
        
        Args:
            filepath (Optional[str]): 저장할 파일 경로
            
        Returns:
            Optional[str]: 저장된 파일 경로 또는 None
        """
        try:
            if not filepath:
                filepath = os.path.join(self.config_path, "naver_category_hierarchy_export.json")
                
            data = {
                "version": self.enhancement_config.get("version", "1.0.0"),
                "timestamp": self.get_current_timestamp(),
                "platform": "naver",  # 네이버 전용임을 명시
                "categories": self.category_map,
                "hierarchy": self.get_category_tree(),
                "metadata": {
                    "total_categories": len(self.category_map),
                    "main_categories": sum(1 for info in self.category_map.values() if info.get("level", 1) == 1),
                    "subcategories": sum(1 for info in self.category_map.values() if info.get("level", 1) > 1)
                }
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
            logger.info(f"네이버 카테고리 계층 구조 내보내기 완료: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"네이버 카테고리 계층 구조 내보내기 중 오류 발생: {str(e)}")
            return None
    
    def import_from_json(self, filepath: str) -> bool:
        """
        JSON 파일에서 카테고리 계층 구조 가져오기
        
        Args:
            filepath (str): 파일 경로
            
        Returns:
            bool: 성공 여부
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            # 플랫폼 확인
            if data.get("platform") != "naver":
                logger.warning(f"파일이 네이버 전용이 아닙니다: {data.get('platform')}")
                
            # 카테고리 데이터 업데이트
            self.category_map = data.get("categories", {})
            
            # 관계 맵 재구축
            self.name_to_id_map = {}
            self.parent_child_map = {}
            self.child_parent_map = {}
            
            for cat_id, cat_info in self.category_map.items():
                name = cat_info.get("name", "")
                if name:
                    self.name_to_id_map[name.lower()] = cat_id
                
                parent_id = cat_info.get("parent_id")
                if parent_id:
                    if parent_id not in self.parent_child_map:
                        self.parent_child_map[parent_id] = set()
                        
                    self.parent_child_map[parent_id].add(cat_id)
                    self.child_parent_map[cat_id] = parent_id
                    
                if cat_id not in self.parent_child_map:
                    self.parent_child_map[cat_id] = set()
            
            logger.info(f"네이버 카테고리 계층 구조 가져오기 완료: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"네이버 카테고리 계층 구조 가져오기 중 오류 발생: {str(e)}")
            return False
    
    def get_current_timestamp(self) -> str:
        """현재 타임스탬프 반환"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_statistics(self) -> Dict:
        """
        카테고리 통계 정보 반환
        
        Returns:
            Dict: 통계 정보
        """
        main_categories = [info for info in self.category_map.values() if info.get("level", 1) == 1]
        subcategories = [info for info in self.category_map.values() if info.get("level", 1) == 2]
        subsubcategories = [info for info in self.category_map.values() if info.get("level", 1) == 3]
        
        stats = {
            "platform": "naver",
            "total_categories": len(self.category_map),
            "main_categories": len(main_categories),
            "subcategories": len(subcategories),
            "subsubcategories": len(subsubcategories),
            "enabled_categories": sum(1 for info in self.category_map.values() if info.get("enabled", True)),
            "disabled_categories": sum(1 for info in self.category_map.values() if not info.get("enabled", True)),
            "avg_children_per_category": self._calculate_avg_children(),
            "max_depth": max((info.get("level", 1) for info in self.category_map.values()), default=0),
            "categories_with_keywords": sum(1 for info in self.category_map.values() if info.get("keywords"))
        }
        
        return stats
    
    def _calculate_avg_children(self) -> float:
        """평균 하위 카테고리 수 계산"""
        if not self.parent_child_map:
            return 0.0
            
        total_children = sum(len(children) for children in self.parent_child_map.values())
        return total_children / len(self.parent_child_map)