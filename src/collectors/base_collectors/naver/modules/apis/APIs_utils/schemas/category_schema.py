"""
카테고리 스키마 정의 모듈

이 모듈은 네이버 카테고리 데이터의 구조를 정의합니다.
- 카테고리 기본 스키마
- 카테고리 계층 구조 스키마
"""

from typing import Dict, List, Optional, Any, TypedDict, Union
from datetime import datetime

class CategoryItem(TypedDict, total=False):
    """카테고리 항목 스키마"""
    id: str  # 카테고리 ID
    name: str  # 카테고리 이름
    level: int  # 카테고리 수준 (1: 대분류, 2: 중분류, 3: 소분류)
    parent_id: Optional[str]  # 상위 카테고리 ID
    productCount: Optional[int]  # 상품 수
    displayOrder: Optional[int]  # 표시 순서


class CategoryHierarchyItem(TypedDict, total=False):
    """카테고리 계층 구조 항목 스키마"""
    id: str  # 카테고리 ID
    name: str  # 카테고리 이름
    level: int  # 카테고리 수준
    parent: Optional[str]  # 상위 카테고리 이름
    grand: Optional[str]  # 최상위 카테고리 이름
    children: Dict[str, Any]  # 하위 카테고리 목록


class CategorySchema:
    """카테고리 데이터 스키마"""
    
    @staticmethod
    def validate(data: Dict[str, Any]) -> bool:
        """
        카테고리 데이터 유효성 검증
        
        Args:
            data: 검증할 카테고리 데이터
            
        Returns:
            bool: 유효성 여부
        """
        # 필수 키 확인
        if "categories" not in data:
            return False
            
        # 타입 확인
        if not isinstance(data["categories"], list):
            return False
            
        # 항목 유효성 확인
        for item in data.get("categories", []):
            # 필수 필드 확인
            if "id" not in item or "name" not in item:
                return False
        
        return True
    
    @staticmethod
    def format(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        카테고리 데이터 표준 형식으로 변환
        
        Args:
            data: 변환할 카테고리 데이터
            
        Returns:
            Dict: 표준화된 카테고리 데이터
        """
        # 입력 데이터가 유효하지 않으면 기본값 반환
        if not CategorySchema.validate(data):
            return {
                "categories": [],
                "timestamp": datetime.now().isoformat(),
                "metadata": {
                    "source": "naver",
                    "type": "category",
                    "count": 0
                }
            }
        
        # 메타데이터 표준화
        if "metadata" not in data:
            data["metadata"] = {
                "source": "naver",
                "type": "category",
                "count": len(data.get("categories", [])),
                "collection_time": datetime.now().isoformat()
            }
        
        # 시간 정보 추가
        if "timestamp" not in data:
            data["timestamp"] = datetime.now().isoformat()
        
        return data


class CategoryHierarchySchema:
    """카테고리 계층 구조 스키마"""
    
    @staticmethod
    def validate(data: Dict[str, Any]) -> bool:
        """
        카테고리 계층 구조 유효성 검증
        
        Args:
            data: 검증할 카테고리 계층 구조 데이터
            
        Returns:
            bool: 유효성 여부
        """
        # 필수 키 확인
        if "categories" not in data or "hierarchy" not in data:
            return False
            
        # 타입 확인
        if not isinstance(data["categories"], dict) or not isinstance(data["hierarchy"], dict):
            return False
        
        return True
    
    @staticmethod
    def format(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        카테고리 계층 구조 표준 형식으로 변환
        
        Args:
            data: 변환할 카테고리 계층 구조 데이터
            
        Returns:
            Dict: 표준화된 카테고리 계층 구조 데이터
        """
        # 입력 데이터가 유효하지 않으면 기본값 반환
        if not CategoryHierarchySchema.validate(data):
            return {
                "categories": {},
                "hierarchy": {},
                "timestamp": datetime.now().isoformat(),
                "metadata": {
                    "source": "naver",
                    "type": "category_hierarchy",
                    "count": 0
                }
            }
        
        # 메타데이터 표준화
        if "metadata" not in data:
            data["metadata"] = {
                "source": "naver",
                "type": "category_hierarchy",
                "count": len(data.get("categories", {})),
                "collection_time": datetime.now().isoformat()
            }
        
        # 시간 정보 추가
        if "timestamp" not in data:
            data["timestamp"] = datetime.now().isoformat()
        
        # 관계 정보 추가 (없는 경우)
        if "relations" not in data:
            data["relations"] = CategoryHierarchySchema._extract_relations(data["hierarchy"])
        
        return data
    
    @staticmethod
    def _extract_relations(hierarchy: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        계층 구조에서 관계 정보 추출
        
        Args:
            hierarchy: 카테고리 계층 구조
            
        Returns:
            Dict: 관계 정보 (부모 -> 자식 목록)
        """
        relations = {}
        
        for parent_name, parent_data in hierarchy.items():
            children = []
            
            if "children" in parent_data:
                # 자식 목록 추출
                for child_name in parent_data["children"].keys():
                    children.append(child_name)
            
            if children:
                relations[parent_name] = children
        
        return relations