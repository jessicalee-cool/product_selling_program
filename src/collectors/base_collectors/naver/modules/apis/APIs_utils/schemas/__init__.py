"""
API 스키마 검증 패키지

이 패키지는 API 요청 및 응답 데이터를 검증하기 위한 스키마를 제공합니다.
주요 기능:
- API 요청 파라미터 유효성 검증
- API 응답 데이터 구조 검증
- 데이터 포맷 변환 및 표준화

API 매니저와 연동되어 데이터 무결성을 보장합니다.

Version: 2.0
Last Updated: 2025-05-21
"""

from .category_schema import CategorySchema, CategoryHierarchySchema
from .search_schema import SearchResultSchema, ShoppingResultSchema
from .trend_schema import TrendRequestData as TrendSchema, TrendResponseData as DatalabSchema

# 스키마 매핑
SCHEMA_MAP = {
    "category": CategorySchema,
    "category_hierarchy": CategoryHierarchySchema,
    "search": SearchResultSchema,
    "shopping": ShoppingResultSchema,
    "shop": ShoppingResultSchema,
    "blog": SearchResultSchema,
    "news": SearchResultSchema,
    "trend": TrendSchema,
    "datalab": DatalabSchema
}

def get_schema(schema_type):
    """
    스키마 유형에 맞는 스키마 클래스 반환
    
    Args:
        schema_type: 스키마 유형
        
    Returns:
        class: 스키마 클래스
    """
    return SCHEMA_MAP.get(schema_type)
    
def validate_schema(api_type, data):
    """
    API 유형에 맞는 스키마로 데이터 검증
    
    Args:
        api_type: API 유형
        data: 검증할 데이터
        
    Returns:
        Dict: 검증 결과, 성공 시 정제된 데이터, 실패 시 예외 발생
    """
    schema_cls = get_schema(api_type)
    
    if not schema_cls:
        # 스키마가 없으면 원본 데이터 그대로 반환
        return data
        
    # 스키마 검증
    schema = schema_cls()
    return schema.validate(data)
