"""
Category Management API Module (BaseNaverAPI 기반)
- 네이버 쇼핑 카테고리 관리 및 매핑
- 카테고리 계층 구조 관리
- 카테고리별 상품 검색 지원
"""
import requests
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime
import json

# Base API 상속
from ....base.base_api import BaseNaverAPI
from ....base.standard_metadata import StandardMetadata
from ....base.quality_metrics import CategoryQualityMetrics

# APIs_utils 활용
from ..APIs_utils.api_utils_manager import get_api_utils_manager
from ..APIs_utils.mapping_provider import get_api_endpoint, get_category_mapping


class CategoryAPI(BaseNaverAPI):
    """네이버 카테고리 관리 API - BaseNaverAPI 기반 구현"""
    
    def __init__(self, **kwargs):
        """
        Category API 초기화
        
        Args:
            **kwargs: BaseNaverAPI 초기화 매개변수
        """
        super().__init__(api_type='category', **kwargs)
        
        # API 엔드포인트 설정
        self.endpoint = get_api_endpoint('category')
        
        # 카테고리 매핑 로드
        self.category_mapping = get_category_mapping() or {}
        self.category_hierarchy = self._build_hierarchy()
        
        # 카테고리 특화 설정
        self.max_depth = 4  # 최대 카테고리 깊이
        self.cache_enabled = True  # 카테고리 캐싱
        self.category_cache = {}
        
        self.logger.info(f"CategoryAPI initialized with {len(self.category_mapping)} categories")
    
    def _build_hierarchy(self) -> Dict:
        """카테고리 계층 구조 구축"""
        hierarchy = {}
        
        for full_path, cat_id in self.category_mapping.items():
            parts = full_path.split(' > ')
            current = hierarchy
            
            for i, part in enumerate(parts):
                if part not in current:
                    current[part] = {
                        'id': cat_id if i == len(parts) - 1 else None,
                        'level': i + 1,
                        'full_path': ' > '.join(parts[:i+1]),
                        'children': {}
                    }
                current = current[part]['children']
        
        return hierarchy
    
    def _call_api(self, request: Dict) -> Dict:
        """
        실제 API 호출 구현
        
        Args:
            request: API 요청 파라미터
            
        Returns:
            API 응답 데이터
        """
        operation = request.get('operation', 'list')
        
        if operation == 'list':
            # 카테고리 목록 조회
            return self._list_categories(request)
        elif operation == 'search':
            # 카테고리별 상품 검색
            return self._search_by_category(request)
        elif operation == 'info':
            # 카테고리 정보 조회
            return self._get_category_info(request)
        else:
            raise ValueError(f"Unknown operation: {operation}")
    
    def _list_categories(self, request: Dict) -> Dict:
        """카테고리 목록 조회"""
        parent_id = request.get('parent_id')
        level = request.get('level', 1)
        
        # 캐시 확인
        cache_key = f"list_{parent_id}_{level}"
        if self.cache_enabled and cache_key in self.category_cache:
            self.logger.debug(f"Cache hit for {cache_key}")
            self.stats['cache_hits'] += 1
            return self.category_cache[cache_key]
        
        # 계층 구조에서 카테고리 추출
        categories = []
        
        if parent_id:
            # 특정 부모 카테고리의 하위 카테고리
            parent_path = self._find_category_path(parent_id)
            if parent_path:
                parent_node = self._get_node_by_path(parent_path)
                if parent_node and 'children' in parent_node:
                    for name, info in parent_node['children'].items():
                        categories.append({
                            'id': info['id'],
                            'name': name,
                            'level': info['level'],
                            'full_path': info['full_path'],
                            'has_children': len(info.get('children', {})) > 0
                        })
        else:
            # 최상위 카테고리
            for name, info in self.category_hierarchy.items():
                categories.append({
                    'id': info['id'],
                    'name': name,
                    'level': info['level'],
                    'full_path': info['full_path'],
                    'has_children': len(info.get('children', {})) > 0
                })
        
        result = {
            'categories': categories,
            'total': len(categories),
            'parent_id': parent_id,
            'level': level
        }
        
        # 캐시 저장
        if self.cache_enabled:
            self.category_cache[cache_key] = result
        
        self.stats['api_calls'] += 1
        self.stats['success_calls'] += 1
        
        return result
    
    def _search_by_category(self, request: Dict) -> Dict:
        """카테고리별 상품 검색"""
        category_id = request.get('category_id')
        keyword = request.get('keyword', '')
        
        if not category_id:
            raise ValueError("category_id is required for search")
        
        # APIs_utils를 통한 쇼핑 API 호출
        params = self.utils_manager.optimize_request_params('shopping', {
            'query': keyword,
            'display': request.get('display', 20),
            'start': request.get('start', 1),
            'sort': request.get('sort', 'sim'),
            'filter': f"naverpay&cat_id={category_id}"
        })
        
        # 쇼핑 API 엔드포인트 사용
        shopping_endpoint = get_api_endpoint('shopping')
        headers = self.utils_manager.get_api_headers('shopping')
        
        response = requests.get(shopping_endpoint, headers=headers, params=params)
        
        if response.status_code != 200:
            self.logger.error(f"Shopping API call failed: {response.status_code}")
            raise Exception(f"API call failed with status {response.status_code}")
        
        data = response.json()
        
        # 카테고리 정보 추가
        category_path = self._find_category_path(category_id)
        data['category_info'] = {
            'id': category_id,
            'path': category_path,
            'name': category_path.split(' > ')[-1] if category_path else 'Unknown'
        }
        
        self.stats['api_calls'] += 1
        self.stats['success_calls'] += 1
        self.stats['total_items'] += len(data.get('items', []))
        
        return data
    
    def _get_category_info(self, request: Dict) -> Dict:
        """카테고리 정보 조회"""
        category_id = request.get('category_id')
        category_name = request.get('category_name')
        
        if category_id:
            path = self._find_category_path(category_id)
        elif category_name:
            path = self._find_category_by_name(category_name)
        else:
            raise ValueError("category_id or category_name is required")
        
        if not path:
            return {'error': 'Category not found'}
        
        node = self._get_node_by_path(path)
        
        if not node:
            return {'error': 'Invalid category path'}
        
        # 카테고리 정보 구성
        info = {
            'id': node['id'],
            'name': path.split(' > ')[-1],
            'full_path': path,
            'level': node['level'],
            'parent': ' > '.join(path.split(' > ')[:-1]) if node['level'] > 1 else None,
            'children_count': len(node.get('children', {})),
            'children': []
        }
        
        # 하위 카테고리 정보
        for child_name, child_info in node.get('children', {}).items():
            info['children'].append({
                'id': child_info['id'],
                'name': child_name,
                'full_path': child_info['full_path']
            })
        
        self.stats['api_calls'] += 1
        self.stats['success_calls'] += 1
        
        return info
    
    def _check_required_fields(self, item: Dict) -> Tuple[bool, List[str]]:
        """
        필수 필드 체크
        
        Args:
            item: 검증할 카테고리 데이터
            
        Returns:
            (완전성 여부, 누락된 필드 리스트)
        """
        required_fields = ['id', 'name']
        missing = [field for field in required_fields if field not in item]
        return len(missing) == 0, missing
    
    def _post_execute(self, response: Dict) -> Dict:
        """
        후처리 Hook - 카테고리 메타데이터 추가
        
        Args:
            response: API 응답 데이터
            
        Returns:
            후처리된 응답 데이터
        """
        # 카테고리 통계 추가
        if response.get('categories'):
            level_distribution = {}
            for cat in response['categories']:
                level = cat.get('level', 0)
                level_distribution[level] = level_distribution.get(level, 0) + 1
            
            response['statistics'] = {
                'total_categories': len(response['categories']),
                'level_distribution': level_distribution,
                'max_level': max(level_distribution.keys()) if level_distribution else 0,
                'has_subcategories': any(cat.get('has_children') for cat in response['categories'])
            }
        
        # temporal_metadata 업데이트
        if 'metadata' not in response:
            response['metadata'] = {}
        
        response['metadata']['temporal_metadata'] = {
            'published_date': None,
            'collected_date': self.date_manager.get_current_time_iso(),
            'modified_date': None,
            'time_granularity': 'day',
            'timezone': 'KST',
            'date_confidence': 'high'
        }
        
        # 카테고리 메타데이터
        response['metadata']['category_metadata'] = {
            'total_mapped': len(self.category_mapping),
            'hierarchy_depth': self.max_depth,
            'cache_enabled': self.cache_enabled,
            'cache_size': len(self.category_cache)
        }
        
        return response
    
    def _find_category_path(self, category_id: str) -> Optional[str]:
        """카테고리 ID로 전체 경로 찾기"""
        for path, cid in self.category_mapping.items():
            if cid == category_id:
                return path
        return None
    
    def _find_category_by_name(self, name: str) -> Optional[str]:
        """카테고리 이름으로 경로 찾기"""
        for path in self.category_mapping.keys():
            if name in path:
                return path
        return None
    
    def _get_node_by_path(self, path: str) -> Optional[Dict]:
        """경로로 노드 찾기"""
        parts = path.split(' > ')
        current = self.category_hierarchy
        
        for part in parts:
            if part in current:
                node = current[part]
                current = node.get('children', {})
            else:
                return None
        
        return node
    
    def get_category_tree(self, max_depth: int = 2) -> Dict:
        """
        카테고리 트리 조회 (확장 메서드)
        
        Args:
            max_depth: 최대 깊이
            
        Returns:
            카테고리 트리 구조
        """
        def build_tree(node: Dict, current_depth: int) -> Dict:
            if current_depth >= max_depth:
                return {
                    'id': node['id'],
                    'level': node['level'],
                    'children_count': len(node.get('children', {}))
                }
            
            result = {
                'id': node['id'],
                'level': node['level'],
                'children': {}
            }
            
            for name, child in node.get('children', {}).items():
                result['children'][name] = build_tree(child, current_depth + 1)
            
            return result
        
        tree = {}
        for name, node in self.category_hierarchy.items():
            tree[name] = build_tree(node, 0)
        
        return {
            'tree': tree,
            'total_categories': len(self.category_mapping),
            'max_depth': max_depth
        }



    def collect_with_metadata(
        self,
        keyword: str,
        expansion_info: Optional[Dict] = None,
        save_individual: bool = True
    ) -> Dict[str, Any]:
        """
        메타데이터가 포함된 데이터 수집 + 개별 저장
        
        Args:
            keyword: 검색 키워드
            expansion_info: 확산 정보
            save_individual: 개별 저장 여부 (기본값: True)
            
        Returns:
            수집된 데이터와 메타데이터
        """
        try:
            # 1. 데이터 수집
            request = {
                'keyword': keyword,
                'display': getattr(self, 'default_display', 10),
                'start': 1
            }
            
            # API 실행
            response = self.execute(request)
            
            # 2. 메타데이터 추가
            if self.metadata_creator:
                response = self.metadata_creator.create_response_with_metadata(
                    api_type=self.api_type,
                    keyword=keyword,
                    data=response,
                    expansion_type=expansion_info.get('type', 'none') if expansion_info else 'none'
                )
            
            # 3. 개별 API 데이터 저장
            saved_path = None
            if save_individual:
                saved_path = self.save_api_data(response, keyword)
                if saved_path:
                    self.logger.info(f"[{self.api_type.upper()}API] 개별 데이터 저장 완료: {saved_path}")
            
            # 4. 통계 업데이트
            if response.get('items'):
                self.stats['total_items'] += len(response.get('items', []))
            
            return {
                'success': True,
                'data': response,
                'saved_path': saved_path
            }
            
        except Exception as e:
            self.logger.error(f"[{self.api_type.upper()}API] 수집 실패: {str(e)}")
            return {
                'success': False,
                'data': {'items': [], 'error': str(e)},
                'saved_path': None
            }


def get_category_api(**kwargs) -> CategoryAPI:
    """
    CategoryAPI 인스턴스 팩토리 함수
    
    Args:
        **kwargs: CategoryAPI 초기화 매개변수
        
    Returns:
        CategoryAPI 인스턴스
    """
    return CategoryAPI(**kwargs)
