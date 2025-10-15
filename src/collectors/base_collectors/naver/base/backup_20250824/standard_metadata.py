"""
네이버 API 표준 메타데이터 모듈
- 모든 API에서 공통으로 사용하는 메타데이터 구조 정의
- 일관된 메타데이터 생성 및 관리
- AI 분석 준비도 100% 보장
"""
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging


class StandardMetadata:
    """모든 네이버 API 공통 메타데이터 표준"""
    
    # API 타입 상수
    API_TYPES = {
        'blog': 'blog_search',
        'shopping': 'shopping_search', 
        'trend': 'trend_search',
        'datalab': 'datalab_trend',
        'news': 'news_search',
        'web': 'web_search'
    }
    
    # 확산 타입 상수
    EXPANSION_TYPES = {
        'none': '일반',
        'ingredient': '성분확산',
        'keyword_expansion': '키워드확산'
    }
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @staticmethod
    def create(
        api_type: str,
        keyword: str,
        expansion_type: str = "none",
        **kwargs
    ) -> Dict[str, Any]:
        """
        표준 메타데이터 생성
        
        Args:
            api_type: API 타입 (blog, shopping, trend, datalab, news, web)
            keyword: 검색 키워드
            expansion_type: 확산 타입 (none, ingredient, keyword_expansion)
            **kwargs: 추가 메타데이터 정보
            
        Returns:
            Dict: 표준화된 메타데이터 구조
        """
        
        # 현재 시간 (ISO 형식)
        current_time = datetime.now().isoformat()
        timestamp = time.time()
        
        return {
            "metadata": {
                # === 1. 필수 공통 필드 (모든 API 동일) ===
                "source": "naver",
                "api_type": api_type,  # blog, shopping, trend, datalab, news, web
                "keyword": keyword,
                "timestamp": current_time,  # ISO 형식 (문자열)
                "collection_time": timestamp,  # Unix timestamp (숫자)
                "collection_method": kwargs.get("method", "api"),
                
                # === 2. 확산 정보 (통일된 위치와 구조) ===
                "expansion_info": {
                    "type": expansion_type,  # none, ingredient, keyword_expansion
                    "expanded_from": kwargs.get("expanded_from"),  # 원본 키워드
                    "expansion_type": kwargs.get("expansion_type"),  # 세부 타입
                    "expansion_method": kwargs.get("expansion_method"),  # 확산 방법
                    "group_name": kwargs.get("group_name"),  # 그룹명
                    "group_index": kwargs.get("group_index"),  # 그룹 인덱스
                    "source_keyword": kwargs.get("source_keyword"),  # 소스 키워드
                    "group_count": kwargs.get("group_count", 0),  # 총 그룹 수
                    "group_size": kwargs.get("group_size", 0),  # 그룹당 아이템 수
                    "expanded_count": kwargs.get("expanded_count", 0),  # 확장된 키워드 수
                    "category": kwargs.get("expansion_category")  # 확산 카테고리
                },
                
                # === 3. 다중 호출 정보 ===
                "multi_call_info": {
                    "enabled": kwargs.get("multi_call_enabled", False),
                    "total_calls": kwargs.get("total_calls", 1),
                    "current_call": kwargs.get("current_call", 1),
                    "calls_per_group": kwargs.get("calls_per_group", 1),
                    "total_groups": kwargs.get("total_groups", 1),
                    "batch_size": kwargs.get("batch_size", 10),
                    "call_delay": kwargs.get("call_delay", 0.1)
                },
                
                # === 4. 에러 정보 ===
                "error_info": {
                    "has_error": kwargs.get("has_error", False),
                    "error_type": kwargs.get("error_type"),
                    "error_code": kwargs.get("error_code"),
                    "error_message": kwargs.get("error_message"),
                    "retry_count": kwargs.get("retry_count", 0),
                    "max_retries": kwargs.get("max_retries", 3),
                    "fallback_used": kwargs.get("fallback_used", False)
                },
                
                # === 5. 통계 정보 ===
                "stats": {
                    "total_items": kwargs.get("total_items", 0),
                    "unique_items": kwargs.get("unique_items", 0),
                    "duplicate_items": kwargs.get("duplicate_items", 0),
                    "api_calls": kwargs.get("api_calls", 1),
                    "cache_hit": kwargs.get("cache_hit", False),
                    "cache_ratio": kwargs.get("cache_ratio", 0.0),
                    "processing_time": kwargs.get("processing_time", 0),
                    "response_time": kwargs.get("response_time", 0)
                },
                
                # === 6. 요청 파라미터 정보 ===
                "request_params": {
                    "display": kwargs.get("display", 10),
                    "start": kwargs.get("start", 1),
                    "sort": kwargs.get("sort", "sim"),
                    "filter": kwargs.get("filter"),
                    "exclude": kwargs.get("exclude"),
                    **kwargs.get("custom_params", {})
                },
                
                # === 7. 카테고리/매핑 정보 ===
                "category_info": {
                    "id": kwargs.get("category_id"),
                    "name": kwargs.get("category_name"),
                    "path": kwargs.get("category_path"),
                    "depth": kwargs.get("category_depth"),
                    "parent_id": kwargs.get("parent_category_id")
                },
                
                "mapping_info": {
                    "confidence": kwargs.get("mapping_confidence", 0.0),
                    "mapping_type": kwargs.get("mapping_type"),
                    "mapping_source": kwargs.get("mapping_source"),
                    "mapped_categories": kwargs.get("mapped_categories", [])
                },
                
                # === 8. 데이터 품질 정보 ===
                "quality_info": {
                    "data_completeness": kwargs.get("data_completeness", 1.0),
                    "data_validity": kwargs.get("data_validity", True),
                    "validation_errors": kwargs.get("validation_errors", []),
                    "warning_count": kwargs.get("warning_count", 0)
                },
                
                # === 9. 추적 정보 ===
                "tracking_info": {
                    "session_id": kwargs.get("session_id"),
                    "request_id": kwargs.get("request_id"),
                    "user_agent": kwargs.get("user_agent"),
                    "ip_address": kwargs.get("ip_address"),
                    "api_version": kwargs.get("api_version", "v1")
                },
                
                # === 10. API 특화 정보 (각 API별 고유 정보) ===
                "api_specific": kwargs.get("api_specific", {})
            }
        }
    
    @staticmethod
    def merge_metadata(base_metadata: Dict, new_metadata: Dict) -> Dict:
        """
        기존 메타데이터와 새 메타데이터 병합
        
        Args:
            base_metadata: 기본 메타데이터
            new_metadata: 추가할 메타데이터
            
        Returns:
            Dict: 병합된 메타데이터
        """
        import copy
        result = copy.deepcopy(base_metadata)
        
        def deep_merge(target, source):
            """재귀적 딕셔너리 병합"""
            for key, value in source.items():
                if key in target:
                    if isinstance(target[key], dict) and isinstance(value, dict):
                        deep_merge(target[key], value)
                    elif value is not None:  # None이 아닌 값만 덮어쓰기
                        target[key] = value
                else:
                    target[key] = value
        
        if 'metadata' in result and 'metadata' in new_metadata:
            deep_merge(result['metadata'], new_metadata['metadata'])
        
        return result
    
    @staticmethod
    def validate_metadata(metadata: Dict) -> tuple[bool, List[str]]:
        """
        메타데이터 유효성 검증
        
        Args:
            metadata: 검증할 메타데이터
            
        Returns:
            tuple: (유효성 여부, 오류 메시지 리스트)
        """
        errors = []
        
        # 필수 필드 확인
        required_fields = ['source', 'api_type', 'keyword', 'timestamp']
        
        if 'metadata' not in metadata:
            errors.append("메타데이터 루트 키 'metadata'가 없습니다")
            return False, errors
        
        meta = metadata['metadata']
        
        for field in required_fields:
            if field not in meta:
                errors.append(f"필수 필드 '{field}'가 없습니다")
        
        # expansion_info 구조 검증
        if 'expansion_info' in meta:
            exp_info = meta['expansion_info']
            if 'type' not in exp_info:
                errors.append("expansion_info에 'type' 필드가 없습니다")
            elif exp_info['type'] not in ['none', 'ingredient', 'keyword_expansion']:
                errors.append(f"잘못된 expansion type: {exp_info['type']}")
        
        # API 타입 검증
        if 'api_type' in meta:
            valid_types = ['blog', 'shopping', 'trend', 'datalab', 'news', 'web']
            if meta['api_type'] not in StandardMetadata.API_TYPES.values():
                # API 타입 키로도 확인
                api_type_key = None
                for key, value in StandardMetadata.API_TYPES.items():
                    if value == meta['api_type']:
                        api_type_key = key
                        break
                
                if not api_type_key and meta['api_type'] not in valid_types:
                    errors.append(f"잘못된 API 타입: {meta['api_type']}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def extract_expansion_info(data: Dict) -> Dict:
        """
        데이터에서 확산 정보 추출
        
        Args:
            data: 원본 데이터
            
        Returns:
            Dict: 추출된 확산 정보
        """
        expansion_info = {
            'type': 'none',
            'expanded_from': None,
            'group_count': 0,
            'expanded_count': 0
        }
        
        # 다양한 위치에서 확산 정보 찾기
        if 'expansion_info' in data:
            return data['expansion_info']
        
        if 'metadata' in data and 'expansion_info' in data['metadata']:
            return data['metadata']['expansion_info']
        
        # 레거시 필드에서 추출
        if 'expanded_from' in data:
            expansion_info['expanded_from'] = data['expanded_from']
            expansion_info['type'] = 'ingredient' if '성분' in str(data.get('expansion_type', '')) else 'keyword_expansion'
        
        if 'expansion_type' in data:
            if data['expansion_type'] == 'ingredient':
                expansion_info['type'] = 'ingredient'
            elif data['expansion_type'] == 'keyword_expansion':
                expansion_info['type'] = 'keyword_expansion'
        
        return expansion_info
    
    @classmethod
    def create_api_specific_metadata(cls, api_type: str, **kwargs) -> Dict:
        """
        API별 특화 메타데이터 생성
        
        Args:
            api_type: API 타입
            **kwargs: API별 특화 정보
            
        Returns:
            Dict: API 특화 메타데이터
        """
        api_specific = {}
        
        if api_type == 'blog':
            api_specific = {
                'blog_name': kwargs.get('blog_name'),
                'blogger_name': kwargs.get('blogger_name'),
                'post_date': kwargs.get('post_date')
            }
        elif api_type == 'shopping':
            api_specific = {
                'category_id': kwargs.get('category_id'),
                'price_range': kwargs.get('price_range'),
                'brand': kwargs.get('brand'),
                'mall_name': kwargs.get('mall_name')
            }
        elif api_type == 'trend':
            api_specific = {
                'trend_period': kwargs.get('trend_period'),
                'trend_score': kwargs.get('trend_score'),
                'related_keywords': kwargs.get('related_keywords', [])
            }
        elif api_type == 'datalab':
            api_specific = {
                'period': kwargs.get('period'),
                'device': kwargs.get('device'),
                'gender': kwargs.get('gender'),
                'age_group': kwargs.get('age_group')
            }
        elif api_type == 'news':
            api_specific = {
                'press': kwargs.get('press'),
                'publication_date': kwargs.get('publication_date'),
                'category': kwargs.get('category')
            }
        elif api_type == 'web':
            api_specific = {
                'site_name': kwargs.get('site_name'),
                'site_url': kwargs.get('site_url'),
                'page_rank': kwargs.get('page_rank')
            }
        
        # None 값 제거
        return {k: v for k, v in api_specific.items() if v is not None}
    
    @staticmethod
    def get_timestamp_formats() -> Dict[str, str]:
        """
        표준 타임스탬프 형식 반환
        
        Returns:
            Dict: 타임스탬프 형식 정보
        """
        return {
            'iso': datetime.now().isoformat(),
            'unix': time.time(),
            'formatted': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'date_only': datetime.now().strftime("%Y-%m-%d"),
            'time_only': datetime.now().strftime("%H:%M:%S")
        }


# 싱글톤 인스턴스
_metadata_creator = None

def get_metadata_creator() -> StandardMetadata:
    """
    표준 메타데이터 생성기 싱글톤 인스턴스 반환
    
    Returns:
        StandardMetadata: 메타데이터 생성기 인스턴스
    """
    global _metadata_creator
    
    if _metadata_creator is None:
        _metadata_creator = StandardMetadata()
    
    return _metadata_creator


# 테스트 코드
if __name__ == "__main__":
    # 로깅 설정
    logging.basicConfig(level=logging.INFO)
    
    # 메타데이터 생성기
    creator = get_metadata_creator()
    
    # 테스트 1: 일반 키워드 메타데이터
    print("=== 일반 키워드 메타데이터 ===")
    normal_meta = StandardMetadata.create(
        api_type="blog",
        keyword="테스트",
        total_items=100,
        api_calls=1
    )
    print(json.dumps(normal_meta, indent=2, ensure_ascii=False))
    
    # 테스트 2: 성분확산 메타데이터
    print("\n=== 성분확산 메타데이터 ===")
    ingredient_meta = StandardMetadata.create(
        api_type="shopping",
        keyword="비타민C",
        expansion_type="ingredient",
        expanded_from="건강기능식품성분",
        group_count=40,
        expanded_count=200,
        total_items=500
    )
    print(json.dumps(ingredient_meta, indent=2, ensure_ascii=False))
    
    # 테스트 3: 메타데이터 검증
    print("\n=== 메타데이터 검증 ===")
    is_valid, errors = StandardMetadata.validate_metadata(normal_meta)
    print(f"유효성: {is_valid}")
    if errors:
        print(f"오류: {errors}")
