#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
네이버 카테고리 데이터 검증 모듈

이 모듈은 네이버 쇼핑 카테고리 데이터의 유효성을 검사하고
데이터 정제 및 표준화 기능을 제공합니다.

Version: 2.1.0 (2025-05-11)
- 플랫폼별 분리 마스터 플랜 완전 적용
- 네이버 전용 설정 파일 사용으로 변경
- naver_category_hierarchy.json, naver_category_enhancement.json 활용
"""

import os
import json
import re
from typing import Dict, List, Any, Optional, Tuple, Set
from utils.common.logging_utils import get_logger

# 로깅 설정
logger = get_logger(__name__)


class DataValidator:
    """카테고리 데이터 검증 클래스"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        DataValidator 초기화
        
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
        
        # 네이버 설정 로드
        self.naver_settings = self._load_config_file("naver_settings.json")
        
        # 최소 신뢰도 점수 - 네이버 향상 설정에서 가져오기
        self.min_confidence = self.enhancement_config.get("data_collection", {}).get("min_confidence", 0.7)
        
        # 카테고리 ID 패턴 (네이버 카테고리 ID 형식)
        self.category_id_pattern = re.compile(r'^\d{8}$')
        self.subcategory_id_pattern = re.compile(r'^\d{8}_[a-zA-Z0-9_]+$')
    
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
    
    def validate_category_data(self, data: Dict) -> Tuple[bool, List[str]]:
        """
        카테고리 데이터 전체 검증
        
        Args:
            data (Dict): 검증할 카테고리 데이터
            
        Returns:
            Tuple[bool, List[str]]: 유효성 여부와 오류 메시지 목록
        """
        is_valid = True
        errors = []
        
        # 네이버 향상 기능 확인
        if not self.enhancement_config.get("enabled", False):
            logger.warning("네이버 카테고리 향상 기능이 비활성화되어 있습니다.")
        
        # 카테고리 데이터 형식 검증
        if "categories" not in data:
            is_valid = False
            errors.append("카테고리 데이터에 'categories' 필드가 없습니다.")
            return is_valid, errors
        
        categories = data["categories"]
        if not isinstance(categories, dict):
            is_valid = False
            errors.append("'categories' 필드가 딕셔너리 형식이 아닙니다.")
            return is_valid, errors
        
        # 플랫폼 확인 (네이버인지)
        if data.get("metadata", {}).get("platform") and data["metadata"]["platform"] != "naver":
            logger.warning(f"데이터가 네이버 플랫폼용이 아닙니다: {data['metadata']['platform']}")
        
        # 개별 카테고리 검증
        for category_id, category_info in categories.items():
            if category_id == "_hierarchy":
                continue
                
            # 카테고리 ID 검증
            if not self.validate_category_id(category_id):
                is_valid = False
                errors.append(f"카테고리 ID '{category_id}'가 네이버 형식에 맞지 않습니다.")
            
            # 카테고리 정보 검증
            category_valid, category_errors = self.validate_category_info(category_info)
            if not category_valid:
                is_valid = False
                errors.extend([f"카테고리 '{category_id}': {err}" for err in category_errors])
            
            # 하위 카테고리 검증
            if "subcategories" in category_info:
                subcategories = category_info["subcategories"]
                if not isinstance(subcategories, dict):
                    is_valid = False
                    errors.append(f"카테고리 '{category_id}'의 'subcategories' 필드가 딕셔너리 형식이 아닙니다.")
                    continue
                
                for sub_id, sub_info in subcategories.items():
                    # 하위 카테고리 ID 검증
                    if not self.validate_subcategory_id(sub_id):
                        is_valid = False
                        errors.append(f"하위 카테고리 ID '{sub_id}'가 네이버 형식에 맞지 않습니다.")
                    
                    # 하위 카테고리 정보 검증
                    sub_valid, sub_errors = self.validate_category_info(sub_info, is_subcategory=True)
                    if not sub_valid:
                        is_valid = False
                        errors.extend([f"하위 카테고리 '{sub_id}': {err}" for err in sub_errors])
                    
                    # 부모-자식 관계 검증
                    if "parent_id" in sub_info and sub_info["parent_id"] != category_id:
                        is_valid = False
                        errors.append(f"하위 카테고리 '{sub_id}'의 parent_id가 상위 카테고리 ID와 일치하지 않습니다.")
                    
                    # 제3수준 하위 카테고리 검증
                    if "subcategories" in sub_info:
                        subsub_categories = sub_info["subcategories"]
                        if not isinstance(subsub_categories, dict):
                            is_valid = False
                            errors.append(f"하위 카테고리 '{sub_id}'의 'subcategories' 필드가 딕셔너리 형식이 아닙니다.")
                            continue
                        
                        for subsub_id, subsub_info in subsub_categories.items():
                            # 제3수준 하위 카테고리 ID 검증
                            if not self.validate_subcategory_id(subsub_id, level=3):
                                is_valid = False
                                errors.append(f"제3수준 하위 카테고리 ID '{subsub_id}'가 네이버 형식에 맞지 않습니다.")
                            
                            # 제3수준 하위 카테고리 정보 검증
                            subsub_valid, subsub_errors = self.validate_category_info(subsub_info, is_subcategory=True, level=3)
                            if not subsub_valid:
                                is_valid = False
                                errors.extend([f"제3수준 하위 카테고리 '{subsub_id}': {err}" for err in subsub_errors])
                            
                            # 부모-자식 관계 검증
                            if "parent_id" in subsub_info and subsub_info["parent_id"] != sub_id:
                                is_valid = False
                                errors.append(f"제3수준 하위 카테고리 '{subsub_id}'의 parent_id가 상위 카테고리 ID와 일치하지 않습니다.")
        
        # 계층 구조 검증
        if "_hierarchy" in categories:
            hierarchy_valid, hierarchy_errors = self.validate_hierarchy(categories["_hierarchy"], categories)
            if not hierarchy_valid:
                is_valid = False
                errors.extend([f"계층 구조: {err}" for err in hierarchy_errors])
        
        return is_valid, errors
    
    def validate_category_info(self, info: Dict, is_subcategory: bool = False, level: int = 1) -> Tuple[bool, List[str]]:
        """
        개별 카테고리 정보 검증
        
        Args:
            info (Dict): 검증할 카테고리 정보
            is_subcategory (bool): 하위 카테고리 여부
            level (int): 카테고리 수준 (1: 대분류, 2: 중분류, 3: 소분류)
            
        Returns:
            Tuple[bool, List[str]]: 유효성 여부와 오류 메시지 목록
        """
        is_valid = True
        errors = []
        
        # 필수 필드 검증
        required_fields = ["name", "id"]
        for field in required_fields:
            if field not in info:
                is_valid = False
                errors.append(f"필수 필드 '{field}'가 없습니다.")
        
        # 이름 형식 검증
        if "name" in info:
            name = info["name"]
            if not isinstance(name, str) or not name.strip():
                is_valid = False
                errors.append("'name' 필드가 유효한 문자열이 아닙니다.")
        
        # ID 형식 검증
        if "id" in info:
            category_id = info["id"]
            if not isinstance(category_id, str) or not category_id.strip():
                is_valid = False
                errors.append("'id' 필드가 유효한 문자열이 아닙니다.")
        
        # 하위 카테고리 전용 필드 검증
        if is_subcategory:
            # parent_id 필드 검증
            if "parent_id" not in info:
                is_valid = False
                errors.append("하위 카테고리에 'parent_id' 필드가 없습니다.")
            elif not isinstance(info["parent_id"], str) or not info["parent_id"].strip():
                is_valid = False
                errors.append("'parent_id' 필드가 유효한 문자열이 아닙니다.")
            
            # 수준 검증
            if "level" in info and info["level"] != level:
                is_valid = False
                errors.append(f"카테고리 수준이 일치하지 않습니다. 예상: {level}, 실제: {info['level']}")
        
        # 키워드 필드 검증
        if "keywords" in info:
            keywords = info["keywords"]
            if not isinstance(keywords, list):
                is_valid = False
                errors.append("'keywords' 필드가 리스트 형식이 아닙니다.")
            else:
                for keyword in keywords:
                    if not isinstance(keyword, str) or not keyword.strip():
                        is_valid = False
                        errors.append("'keywords' 리스트에 유효하지 않은 항목이 있습니다.")
                        break
        
        return is_valid, errors
    
    def validate_category_id(self, category_id: str) -> bool:
        """
        대분류 카테고리 ID 검증 (네이버 형식)
        
        Args:
            category_id (str): 카테고리 ID
            
        Returns:
            bool: 유효성 여부
        """
        # 유효한 문자열인지 확인
        if not isinstance(category_id, str) or not category_id.strip():
            return False
            
        # 네이버 대분류 카테고리 ID 패턴 검증 (8자리 숫자)
        is_valid = bool(self.category_id_pattern.match(category_id))
        
        # 유효하지 않으면 로깅
        if not is_valid:
            logger.debug(f"유효하지 않은 네이버 대분류 카테고리 ID: {category_id}")
            
        return is_valid
    
    def validate_subcategory_id(self, subcategory_id: str, level: int = 2) -> bool:
        """
        하위 카테고리 ID 검증 (네이버 형식)
        
        Args:
            subcategory_id (str): 하위 카테고리 ID
            level (int): 카테고리 수준 (2: 중분류, 3: 소분류)
            
        Returns:
            bool: 유효성 여부
        """
        # 유효한 문자열인지 확인
        if not isinstance(subcategory_id, str) or not subcategory_id.strip():
            logger.debug(f"빈 하위 카테고리 ID가 제공되었습니다.")
            return False
            
        # ID 구조 분석
        parts = subcategory_id.split('_')
        
        # 기본 패턴 검증 (대분류ID_식별자)
        if level == 2:
            # 형식 검증: 대분류ID_식별자
            if len(parts) < 2:
                logger.debug(f"유효하지 않은 네이버 하위 카테고리 ID 형식: {subcategory_id} (규칙: 대분류ID_식별자)")
                return False
                
            # 대분류 ID 부분 검증
            if not self.category_id_pattern.match(parts[0]):
                logger.debug(f"네이버 하위 카테고리 ID의 대분류 부분이 유효하지 않음: {parts[0]}")
                return False
                
            # 전체 형식 검증
            is_valid = bool(self.subcategory_id_pattern.match(subcategory_id))
            
            if not is_valid:
                logger.debug(f"유효하지 않은 네이버 하위 카테고리 ID: {subcategory_id}")
                
            return is_valid
                
        elif level == 3:
            # 형식 검증: 대분류ID_중분류식별자_소분류식별자
            if len(parts) < 3:
                logger.debug(f"유효하지 않은 네이버 제3수준 카테고리 ID 형식: {subcategory_id} (규칙: 대분류ID_중분류식별자_소분류식별자)")
                return False
                
            # 대분류 ID 부분 검증
            if not self.category_id_pattern.match(parts[0]):
                logger.debug(f"네이버 제3수준 카테고리 ID의 대분류 부분이 유효하지 않음: {parts[0]}")
                return False
                
            return True
        
        logger.warning(f"지원되지 않는 카테고리 레벨: {level}")
        return False
    
    def validate_hierarchy(self, hierarchy: Dict, categories: Dict) -> Tuple[bool, List[str]]:
        """
        계층 구조 검증
        
        Args:
            hierarchy (Dict): 검증할 계층 구조
            categories (Dict): 카테고리 정보
            
        Returns:
            Tuple[bool, List[str]]: 유효성 여부와 오류 메시지 목록
        """
        is_valid = True
        errors = []
        
        # 계층 구조 형식 검증
        if not isinstance(hierarchy, dict):
            is_valid = False
            errors.append("계층 구조가 딕셔너리 형식이 아닙니다.")
            return is_valid, errors
        
        # 각 노드 검증
        checked_ids = set()
        for node_id, node_info in hierarchy.items():
            # 노드 ID가 카테고리에 존재하는지 검증
            if node_id != "_hierarchy" and node_id not in categories:
                is_valid = False
                errors.append(f"계층 구조의 노드 ID '{node_id}'가 카테고리 목록에 없습니다.")
            
            # 중복 노드 검증
            if node_id in checked_ids:
                is_valid = False
                errors.append(f"계층 구조에 중복 노드 ID '{node_id}'가 있습니다.")
            
            checked_ids.add(node_id)
            
            # 자식 노드 검증
            if "children" in node_info:
                children = node_info["children"]
                if not isinstance(children, dict):
                    is_valid = False
                    errors.append(f"노드 '{node_id}'의 'children' 필드가 딕셔너리 형식이 아닙니다.")
                    continue
                
                for child_id, child_info in children.items():
                    # 자식 노드 ID가 카테고리에 존재하는지 검증
                    if child_id not in categories:
                        is_valid = False
                        errors.append(f"노드 '{node_id}'의 자식 노드 ID '{child_id}'가 카테고리 목록에 없습니다.")
                    
                    # 부모-자식 관계 검증
                    if "parent_id" in child_info and child_info["parent_id"] != node_id:
                        is_valid = False
                        errors.append(f"자식 노드 '{child_id}'의 parent_id가 부모 노드 ID '{node_id}'와 일치하지 않습니다.")
                    
                    # 중복 노드 검증
                    if child_id in checked_ids:
                        is_valid = False
                        errors.append(f"계층 구조에 중복 노드 ID '{child_id}'가 있습니다.")
                    
                    checked_ids.add(child_id)
                    
                    # 손자 노드 검증
                    if "children" in child_info:
                        grandchildren = child_info["children"]
                        if not isinstance(grandchildren, dict):
                            is_valid = False
                            errors.append(f"노드 '{child_id}'의 'children' 필드가 딕셔너리 형식이 아닙니다.")
                            continue
                        
                        for grandchild_id, grandchild_info in grandchildren.items():
                            # 손자 노드 ID가 카테고리에 존재하는지 검증
                            if grandchild_id not in categories:
                                is_valid = False
                                errors.append(f"노드 '{child_id}'의 자식 노드 ID '{grandchild_id}'가 카테고리 목록에 없습니다.")
                            
                            # 부모-자식 관계 검증
                            if "parent_id" in grandchild_info and grandchild_info["parent_id"] != child_id:
                                is_valid = False
                                errors.append(f"손자 노드 '{grandchild_id}'의 parent_id가 부모 노드 ID '{child_id}'와 일치하지 않습니다.")
                            
                            # 중복 노드 검증
                            if grandchild_id in checked_ids:
                                is_valid = False
                                errors.append(f"계층 구조에 중복 노드 ID '{grandchild_id}'가 있습니다.")
                            
                            checked_ids.add(grandchild_id)
        
        # 모든 카테고리가 계층 구조에 포함되어 있는지 검증
        missing_categories = []
        for category_id in categories:
            if category_id != "_hierarchy" and category_id not in checked_ids:
                missing_categories.append(category_id)
                
        # 개별 로깅 대신 요약 정보만 로깅
        if missing_categories:
            # 최대 5개만 표시하고 나머지는 개수로 표시
            display_categories = missing_categories[:5]
            remaining = len(missing_categories) - 5
            
            logger.warning(f"계층 구조에 포함되지 않은 카테고리 ID: {', '.join(display_categories)}"
                          f"{f' 외 {remaining}개' if remaining > 0 else ''}")
        
        return is_valid, errors
    
    def normalize_category_data(self, data: Dict) -> Dict:
        """
        카테고리 데이터 정규화
        
        Args:
            data (Dict): 정규화할 카테고리 데이터
            
        Returns:
            Dict: 정규화된 카테고리 데이터
        """
        if "categories" not in data:
            return data
        
        normalized_data = {
            "categories": {}, 
            "metadata": data.get("metadata", {})
        }
        
        # 플랫폼 정보 확인 또는 추가
        if "platform" not in normalized_data["metadata"]:
            normalized_data["metadata"]["platform"] = "naver"
        
        categories = data["categories"]
        
        # 각 카테고리 정규화
        for category_id, category_info in categories.items():
            if category_id == "_hierarchy":
                continue
                
            normalized_category = self.normalize_category_info(category_info)
            normalized_data["categories"][category_id] = normalized_category
            
            # 하위 카테고리 정규화
            if "subcategories" in category_info:
                normalized_category["subcategories"] = {}
                for sub_id, sub_info in category_info["subcategories"].items():
                    normalized_sub = self.normalize_category_info(sub_info, is_subcategory=True)
                    normalized_sub["parent_id"] = category_id
                    normalized_category["subcategories"][sub_id] = normalized_sub
                    
                    # 제3수준 하위 카테고리 정규화
                    if "subcategories" in sub_info:
                        normalized_sub["subcategories"] = {}
                        for subsub_id, subsub_info in sub_info["subcategories"].items():
                            normalized_subsub = self.normalize_category_info(subsub_info, is_subcategory=True, level=3)
                            normalized_subsub["parent_id"] = sub_id
                            normalized_sub["subcategories"][subsub_id] = normalized_subsub
        
        # 계층 구조 정규화
        if "_hierarchy" in categories:
            normalized_data["categories"]["_hierarchy"] = self.normalize_hierarchy(categories["_hierarchy"])
        
        return normalized_data
    
    def normalize_category_info(self, info: Dict, is_subcategory: bool = False, level: int = 1) -> Dict:
        """
        개별 카테고리 정보 정규화
        
        Args:
            info (Dict): 정규화할 카테고리 정보
            is_subcategory (bool): 하위 카테고리 여부
            level (int): 카테고리 수준 (1: 대분류, 2: 중분류, 3: 소분류)
            
        Returns:
            Dict: 정규화된 카테고리 정보
        """
        normalized = {}
        
        # 기본 필드 정규화
        if "id" in info:
            normalized["id"] = info["id"]
        
        if "name" in info:
            normalized["name"] = self.normalize_category_name(info["name"])
        
        # 수준 필드 정규화
        normalized["level"] = info.get("level", level)
        
        # 상태 필드 정규화
        normalized["enabled"] = info.get("enabled", True)
        
        # 설명 필드 정규화
        if "description" in info:
            normalized["description"] = info["description"]
        
        # 카운트 필드 정규화
        if "count" in info:
            normalized["count"] = int(info["count"])
        
        # 하위 카테고리 전용 필드 정규화
        if is_subcategory:
            if "parent_id" in info:
                normalized["parent_id"] = info["parent_id"]
            
            if "original_id" in info:
                normalized["original_id"] = info["original_id"]
        
        # 외부 ID 필드 정규화
        if "external_ids" in info:
            normalized["external_ids"] = info["external_ids"]
        
        # 네이버 ID 필드 정규화
        if "naver_id" in info:
            normalized["naver_id"] = info["naver_id"]
        
        # 키워드 필드 정규화
        if "keywords" in info:
            normalized["keywords"] = [self.normalize_keyword(kw) for kw in info["keywords"] if kw and isinstance(kw, str)]
        
        # 표시 순서 필드 정규화
        if "display_order" in info:
            normalized["display_order"] = int(info["display_order"])
        
        # 추가 필드 복사
        for key, value in info.items():
            if key not in normalized and key != "subcategories":
                normalized[key] = value
        
        return normalized
    
    def normalize_category_name(self, name: str) -> str:
        """
        카테고리 이름 정규화
        
        Args:
            name (str): 카테고리 이름
            
        Returns:
            str: 정규화된 카테고리 이름
        """
        if not name:
            return ""
        
        # 앞뒤 공백 제거
        normalized = name.strip()
        
        # 중복 공백 제거
        normalized = re.sub(r'\s+', ' ', normalized)
        
        return normalized
    
    def normalize_keyword(self, keyword: str) -> str:
        """
        키워드 정규화
        
        Args:
            keyword (str): 키워드
            
        Returns:
            str: 정규화된 키워드
        """
        if not keyword:
            return ""
        
        # 앞뒤 공백 제거
        normalized = keyword.strip()
        
        # 중복 공백 제거
        normalized = re.sub(r'\s+', ' ', normalized)
        
        return normalized
    
    def normalize_hierarchy(self, hierarchy: Dict) -> Dict:
        """
        계층 구조 정규화
        
        Args:
            hierarchy (Dict): 정규화할 계층 구조
            
        Returns:
            Dict: 정규화된 계층 구조
        """
        normalized = {}
        
        for node_id, node_info in hierarchy.items():
            normalized_node = {
                "id": node_info.get("id", node_id),
                "name": self.normalize_category_name(node_info.get("name", "")),
                "level": node_info.get("level", 1)
            }
            
            # 네이버 ID 정규화
            if "naver_id" in node_info:
                normalized_node["naver_id"] = node_info["naver_id"]
            
            # 부모 ID 정규화
            if "parent_id" in node_info:
                normalized_node["parent_id"] = node_info["parent_id"]
            
            # 자식 노드 정규화
            if "children" in node_info:
                normalized_node["children"] = self.normalize_hierarchy(node_info["children"])
            
            normalized[node_id] = normalized_node
        
        return normalized
    
    def clean_categories(self, data: Dict) -> Dict:
        """
        카테고리 데이터 정제 (불필요한 데이터 제거)
        
        Args:
            data (Dict): 정제할 카테고리 데이터
            
        Returns:
            Dict: 정제된 카테고리 데이터
        """
        if "categories" not in data:
            return data
        
        cleaned_data = {
            "categories": {}, 
            "metadata": data.get("metadata", {})
        }
        
        # 플랫폼 정보 유지
        if "platform" not in cleaned_data["metadata"]:
            cleaned_data["metadata"]["platform"] = "naver"
            
        categories = data["categories"]
        
        # 각 카테고리 정제
        for category_id, category_info in categories.items():
            if category_id == "_hierarchy":
                continue
                
            # 비활성화된 카테고리 제거
            if not category_info.get("enabled", True):
                continue
            
            cleaned_category = {}
            # 필요한 필드만 선택
            for field in ["id", "name", "level", "description", "count", "external_ids", "naver_id"]:
                if field in category_info:
                    cleaned_category[field] = category_info[field]
            
            cleaned_data["categories"][category_id] = cleaned_category
            
            # 하위 카테고리 정제
            if "subcategories" in category_info:
                cleaned_category["subcategories"] = {}
                for sub_id, sub_info in category_info["subcategories"].items():
                    # 비활성화된 하위 카테고리 제거
                    if not sub_info.get("enabled", True):
                        continue
                    
                    cleaned_sub = {}
                    # 필요한 필드만 선택
                    for field in ["id", "name", "level", "parent_id", "keywords", "naver_id"]:
                        if field in sub_info:
                            cleaned_sub[field] = sub_info[field]
                    
                    cleaned_category["subcategories"][sub_id] = cleaned_sub
                    
                    # 제3수준 하위 카테고리 정제
                    if "subcategories" in sub_info:
                        cleaned_sub["subcategories"] = {}
                        for subsub_id, subsub_info in sub_info["subcategories"].items():
                            # 비활성화된 제3수준 하위 카테고리 제거
                            if not subsub_info.get("enabled", True):
                                continue
                            
                            cleaned_subsub = {}
                            # 필요한 필드만 선택
                            for field in ["id", "name", "level", "parent_id", "keywords", "naver_id"]:
                                if field in subsub_info:
                                    cleaned_subsub[field] = subsub_info[field]
                            
                            cleaned_sub["subcategories"][subsub_id] = cleaned_subsub
        
        # 계층 구조 정제
        if "_hierarchy" in categories:
            cleaned_data["categories"]["_hierarchy"] = self._clean_hierarchy(categories["_hierarchy"])
        
        return cleaned_data
    
    def _clean_hierarchy(self, hierarchy: Dict) -> Dict:
        """
        계층 구조 정제 (불필요한 데이터 제거)
        
        Args:
            hierarchy (Dict): 정제할 계층 구조
            
        Returns:
            Dict: 정제된 계층 구조
        """
        cleaned = {}
        
        for node_id, node_info in hierarchy.items():
            cleaned_node = {
                "id": node_info.get("id", node_id),
                "name": node_info.get("name", "")
            }
            
            # 네이버 ID 유지
            if "naver_id" in node_info:
                cleaned_node["naver_id"] = node_info["naver_id"]
            
            # 자식 노드 정제
            if "children" in node_info:
                cleaned_node["children"] = self._clean_hierarchy(node_info["children"])
            
            cleaned[node_id] = cleaned_node
        
        return cleaned
    
    def fix_category_relationships(self, data: Dict) -> Dict:
        """
        카테고리 관계 보정 (불일치하는 부모-자식 관계 수정)
        
        Args:
            data (Dict): 보정할 카테고리 데이터
            
        Returns:
            Dict: 보정된 카테고리 데이터
        """
        if "categories" not in data:
            return data
        
        fixed_data = {
            "categories": {}, 
            "metadata": data.get("metadata", {})
        }
        
        # 플랫폼 정보 유지
        if "platform" not in fixed_data["metadata"]:
            fixed_data["metadata"]["platform"] = "naver"
            
        categories = data["categories"]
        
        # 카테고리 아이디 유효성 검사
        valid_ids = set(categories.keys()) - {"_hierarchy"}
        
        # 각 카테고리 관계 보정
        for category_id, category_info in categories.items():
            if category_id == "_hierarchy":
                continue
                
            fixed_data["categories"][category_id] = category_info.copy()
            
            # 하위 카테고리 관계 보정
            if "subcategories" in category_info:
                for sub_id, sub_info in category_info["subcategories"].items():
                    # 부모 ID 보정
                    fixed_sub_info = sub_info.copy()
                    fixed_sub_info["parent_id"] = category_id
                    
                    # 하위 카테고리 맵에 추가
                    if "subcategories" not in fixed_data["categories"][category_id]:
                        fixed_data["categories"][category_id]["subcategories"] = {}
                    
                    fixed_data["categories"][category_id]["subcategories"][sub_id] = fixed_sub_info
                    
                    # 제3수준 하위 카테고리 관계 보정
                    if "subcategories" in sub_info:
                        for subsub_id, subsub_info in sub_info["subcategories"].items():
                            # 부모 ID 보정
                            fixed_subsub_info = subsub_info.copy()
                            fixed_subsub_info["parent_id"] = sub_id
                            
                            # 제3수준 하위 카테고리 맵에 추가
                            if "subcategories" not in fixed_data["categories"][category_id]["subcategories"][sub_id]:
                                fixed_data["categories"][category_id]["subcategories"][sub_id]["subcategories"] = {}
                            
                            fixed_data["categories"][category_id]["subcategories"][sub_id]["subcategories"][subsub_id] = fixed_subsub_info
        
        # 계층 구조 보정
        if "_hierarchy" in categories:
            fixed_data["categories"]["_hierarchy"] = self._fix_hierarchy_relationships(categories["_hierarchy"], valid_ids)
        
        return fixed_data
    
    def _fix_hierarchy_relationships(self, hierarchy: Dict, valid_ids: Set[str]) -> Dict:
        """
        계층 구조 관계 보정
        
        Args:
            hierarchy (Dict): 보정할 계층 구조
            valid_ids (Set[str]): 유효한 카테고리 ID 집합
            
        Returns:
            Dict: 보정된 계층 구조
        """
        fixed = {}
        
        for node_id, node_info in hierarchy.items():
            # 유효하지 않은 ID 제외
            if node_id not in valid_ids:
                continue
                
            fixed_node = node_info.copy()
            
            # 자식 노드 보정
            if "children" in node_info:
                fixed_children = {}
                for child_id, child_info in node_info["children"].items():
                    # 유효하지 않은 ID 제외
                    if child_id not in valid_ids:
                        continue
                        
                    fixed_child = child_info.copy()
                    fixed_child["parent_id"] = node_id
                    
                    # 손자 노드 보정
                    if "children" in child_info:
                        fixed_grandchildren = {}
                        for grandchild_id, grandchild_info in child_info["children"].items():
                            # 유효하지 않은 ID 제외
                            if grandchild_id not in valid_ids:
                                continue
                                
                            fixed_grandchild = grandchild_info.copy()
                            fixed_grandchild["parent_id"] = child_id
                            fixed_grandchildren[grandchild_id] = fixed_grandchild
                        
                        if fixed_grandchildren:
                            fixed_child["children"] = fixed_grandchildren
                        elif "children" in fixed_child:
                            del fixed_child["children"]
                    
                    fixed_children[child_id] = fixed_child
                
                if fixed_children:
                    fixed_node["children"] = fixed_children
                elif "children" in fixed_node:
                    del fixed_node["children"]
            
            fixed[node_id] = fixed_node
        
        return fixed
    
    def get_category_confidence(self, query: str, category_id: str, threshold: Optional[float] = None) -> float:
        """
        검색어에 대한 카테고리 신뢰도 점수 계산
        
        Args:
            query (str): 검색어
            category_id (str): 카테고리 ID
            threshold (Optional[float]): 신뢰도 임계값
            
        Returns:
            float: 신뢰도 점수 (0.0 ~ 1.0)
        """
        if not query or not category_id:
            return 0.0
        
        # 임계값 설정
        threshold = threshold or self.min_confidence
        
        # 쿼리 정규화
        query = self.normalize_keyword(query.lower())
        
        # 네이버 카테고리 데이터에서 정보 확인
        category_info = None
        hierarchy_categories = self.hierarchy_config.get("categories", {})
        
        # 직접 카테고리 찾기
        if category_id in hierarchy_categories:
            category_info = hierarchy_categories[category_id]
        else:
            # 하위 카테고리에서 검색
            for cat_id, cat_info in hierarchy_categories.items():
                if "subcategories" in cat_info:
                    for sub_id, sub_info in cat_info["subcategories"].items():
                        if sub_id == category_id:
                            category_info = sub_info
                            category_info["parent"] = cat_info
                            break
                        
                        # 제3수준 카테고리에서 검색
                        if "subcategories" in sub_info:
                            for subsub_id, subsub_info in sub_info["subcategories"].items():
                                if subsub_id == category_id:
                                    category_info = subsub_info
                                    category_info["parent"] = sub_info
                                    category_info["grandparent"] = cat_info
                                    break
        
        if not category_info:
            return 0.0
        
        # 기본 점수
        score = 0.0
        
        # 카테고리 이름 일치 검사
        category_name = category_info.get("name", "").lower()
        if category_name == query:
            # 완전 일치
            score = max(score, 1.0)
        elif category_name in query:
            # 포함 관계
            score = max(score, 0.8)
        elif query in category_name:
            # 반대 포함 관계
            score = max(score, 0.6)
        
        # 부모 카테고리 검사
        if "parent" in category_info:
            parent_name = category_info["parent"].get("name", "").lower()
            if parent_name == query:
                score = max(score, 0.7)
            elif parent_name in query:
                score = max(score, 0.5)
            elif query in parent_name:
                score = max(score, 0.3)
        
        # 조부모 카테고리 검사 (제3수준의 경우)
        if "grandparent" in category_info:
            grandparent_name = category_info["grandparent"].get("name", "").lower()
            if grandparent_name == query:
                score = max(score, 0.6)
            elif grandparent_name in query:
                score = max(score, 0.4)
            elif query in grandparent_name:
                score = max(score, 0.2)
        
        # 키워드 검사
        keywords = category_info.get("keywords", [])
        for keyword in keywords:
            keyword = keyword.lower()
            if keyword == query:
                # 완전 일치
                score = max(score, 0.9)
            elif keyword in query:
                # 포함 관계
                score = max(score, 0.7)
            elif query in keyword:
                # 반대 포함 관계
                score = max(score, 0.5)
        
        # 점수가 임계값 미만이면 0.0 반환
        if score < threshold:
            return 0.0
            
        return score