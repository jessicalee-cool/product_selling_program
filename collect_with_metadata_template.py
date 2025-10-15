"""
개별 API 저장 기능 추가를 위한 공통 메서드 템플릿
각 API 파일의 마지막 부분(get_xxx_api 함수 전)에 추가
"""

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
        # 1. 데이터 수집 - API별로 파라미터 조정 필요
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
