#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
네이버 카테고리 수집기 모듈

이 모듈은 네이버 쇼핑 API를 통해 카테고리 정보를 수집만 하고,
매핑이나 추가 처리는 중재자를 통해 매핑/카테고리 매니저가 담당하도록 합니다.

Version: 3.0.0 (2025-05-11)
- 매핑 관련 기능 제거
- 순수 데이터 수집 기능만 남김
- 카테고리 매핑은 중재자가 처리하도록 위임
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
from utils.common.logging_utils import get_logger

# 로깅 설정
logger = get_logger(__name__)


class CategoryCollector:
    """네이버 카테고리 수집 클래스 - 순수 수집 기능만 담당"""

    def __init__(self, api_client, data_saver):
        """
        CategoryCollector 초기화
        
        Args:
            api_client: 네이버 API 클라이언트 객체
            data_saver: 데이터 저장 객체
        """
        self.api_client = api_client
        self.data_saver = data_saver
        
        # 결과 저장용 변수
        self.collected_categories = {}
    
    def collect(self, level: str = "all", include_subcategories: bool = True, max_depth: int = 3, **kwargs) -> Dict:
        """
        카테고리 데이터 수집 메인 메서드
        
        Args:
            level (str): 수집할 카테고리 수준 ('main', 'sub', 'all')
            include_subcategories (bool): 하위 카테고리 포함 여부
            max_depth (int): 최대 수집 깊이
            **kwargs: 추가 매개변수
            
        Returns:
            Dict: 수집된 원시 카테고리 데이터
        """
        logger.info(f"네이버 카테고리 수집 시작: level={level}, include_subcategories={include_subcategories}")
        
        try:
            # 대분류 카테고리 수집
            main_categories = self._collect_main_categories()
            
            # 카테고리 수준에 따라 하위 카테고리 수집
            if level in ["sub", "all"] and include_subcategories:
                for category_id, category_info in main_categories.items():
                    subcategories = self._collect_subcategories(category_id, depth=1, max_depth=max_depth)
                    if subcategories:
                        category_info["subcategories"] = subcategories
            
            # 결과 구성
            result = {
                "categories": main_categories,
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "source": "naver",
                    "level": level,
                    "total_categories": self._count_categories(main_categories)
                }
            }
            
            # 데이터 저장
            self._save_category_data(result)
            
            logger.info(f"네이버 카테고리 수집 완료: {result['metadata']['total_categories']}개 카테고리")
            return result
            
        except Exception as e:
            logger.error(f"카테고리 수집 중 오류 발생: {str(e)}")
            return {"categories": {}, "metadata": {"error": str(e)}}
    
    def _collect_main_categories(self) -> Dict:
        """
        대분류 카테고리 수집 메서드
        
        Returns:
            Dict: 대분류 카테고리 데이터
        """
        logger.info("대분류 카테고리 수집 중...")
        
        try:
            # 카테고리 API 호출
            response = self.api_client.get_shopping_categories()
            
            if not response:
                logger.warning("API 응답이 비어있습니다.")
                return {}
            
            # 결과 가공
            categories = {}
            for category in response.get("categories", []):
                category_id = category.get("id")
                if not category_id:
                    continue
                    
                categories[category_id] = {
                    "name": category.get("name"),
                    "id": category_id,
                    "product_count": category.get("productCount", 0),
                    "display_order": category.get("displayOrder", 0),
                    "level": 1
                }
            
            return categories
        
        except Exception as e:
            logger.error(f"대분류 카테고리 수집 중 오류 발생: {str(e)}")
            return {}
    
    def _collect_subcategories(self, parent_id: str, depth: int = 1, max_depth: int = 3) -> Dict:
        """
        하위 카테고리 수집 메서드
        
        Args:
            parent_id (str): 상위 카테고리 ID
            depth (int): 현재 깊이
            max_depth (int): 최대 깊이
            
        Returns:
            Dict: 하위 카테고리 데이터
        """
        # 최대 깊이 확인
        if depth >= max_depth:
            return {}
        
        logger.debug(f"하위 카테고리 수집 중: parent_id={parent_id}, depth={depth}")
        
        try:
            # 하위 카테고리 API 호출
            response = self.api_client.get_shopping_subcategories(parent_id)
            
            if not response:
                return {}
            
            subcategories = {}
            for category in response.get("categories", []):
                category_id = category.get("id")
                if not category_id:
                    continue
                    
                subcategory = {
                    "name": category.get("name"),
                    "id": category_id,
                    "product_count": category.get("productCount", 0),
                    "display_order": category.get("displayOrder", 0),
                    "level": depth + 1,
                    "parent_id": parent_id
                }
                
                # 더 깊은 하위 카테고리 수집 (재귀 호출)
                if depth + 1 < max_depth:
                    sub_subcategories = self._collect_subcategories(category_id, depth + 1, max_depth)
                    if sub_subcategories:
                        subcategory["subcategories"] = sub_subcategories
                
                subcategories[category_id] = subcategory
            
            return subcategories
        
        except Exception as e:
            logger.error(f"하위 카테고리 수집 중 오류 발생 (parent_id={parent_id}): {str(e)}")
            return {}
    
    def _count_categories(self, categories: Dict, count: int = 0) -> int:
        """
        카테고리 총 개수 계산 (재귀)
        
        Args:
            categories (Dict): 카테고리 데이터
            count (int): 현재까지의 개수
            
        Returns:
            int: 총 카테고리 개수
        """
        for category_id, category_info in categories.items():
            if isinstance(category_info, dict):
                count += 1
                if "subcategories" in category_info:
                    count = self._count_categories(category_info["subcategories"], count)
        return count
    
    def _save_category_data(self, data: Dict) -> None:
        """
        카테고리 데이터 저장 메서드
        
        Args:
            data (Dict): 저장할 카테고리 데이터
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d")
            filename = f"naver_categories_{timestamp}.json"
            
            # 데이터 저장
            self.data_saver.save_json_data(
                data=data,
                filename=filename,
                data_type="category",
                source="naver"
            )
            
            logger.info(f"카테고리 데이터 저장 완료: {filename}")
        except Exception as e:
            logger.error(f"카테고리 데이터 저장 중 오류 발생: {str(e)}")
