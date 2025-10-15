"""
임시 수정 파일 - 새로운 구조 적용
"""

# Step 1: Helper 메서드 추가
def _get_module_type(self, module_name):
    """모듈 타입 반환"""
    type_map = {
        'trend': 'trend_data',
        'datalab': 'search_volume',
        'shopping_insight': 'market_data',
        'blog': 'content',
        'shopping': 'product',
        'news': 'article',
        'category': 'category',
        'web': 'webpage'
    }
    return type_map.get(module_name, 'unknown')

def _get_module_description(self, module_name):
    """모듈 설명 반환"""
    desc_map = {
        'trend': '검색 트렌드 데이터',
        'datalab': '검색량 통계 데이터',
        'shopping_insight': '쇼핑 인사이트 분석',
        'blog': '블로그 포스트 콘텐츠',
        'shopping': '쇼핑 상품 정보',
        'news': '뉴스 기사',
        'category': '카테고리 분류 정보',
        'web': '웹페이지 검색 결과'
    }
    return desc_map.get(module_name, '')

# Step 2: 새로운 result 구조
def create_new_result_structure():
    """
    새로운 결과 구조 생성
    """
    # Summary 정보 생성
    summary = {
        'total_items': total_item_count,
        'successful_modules': len(collection_metadata['successful_sources']),
        'failed_modules': len(collection_metadata['failed_sources']),
        'collection_time': datetime.now().isoformat()
    }
    
    # Items index 생성 (메타데이터만)
    items_index = []
    for source_name in priority_order:
        if source_name in sources:
            items_index.append({
                'module': source_name,
                'count': sources[source_name]['count'],
                'type': self._get_module_type(source_name),
                'description': self._get_module_description(source_name)
            })
    
    result = {
        'expansion_info': expansion_info,  # 최상단 유지
        'success': success,
        'schema_version': '2.0',  # 스키마 버전 추가
        'summary': summary,  # 전체 요약
        'sources_information': sources,  # 이름 변경
        'items_index': items_index,  # 인덱스로 변경
        'collected_data': collected_data,  # 실제 데이터
        'error_details': {},  # 에러 상세 (현재는 비어있음)
        'collection_metadata': collection_metadata  # 마지막
    }
    
    return result
