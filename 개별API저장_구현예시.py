"""
BlogAPI 수정 예시 - 개별 저장 기능 추가

이 파일은 실제 blog_api.py에 추가할 메서드 예시입니다.
"""

class BlogAPI(BaseNaverAPI):
    # ... 기존 코드 ...
    
    def collect_with_metadata(
        self, 
        keyword: str, 
        expansion_info: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        메타데이터가 포함된 데이터 수집 + 개별 저장
        
        Args:
            keyword: 검색 키워드
            expansion_info: 확산 정보
            
        Returns:
            수집된 데이터와 메타데이터
        """
        try:
            # 1. 데이터 수집 (기존 로직)
            request = {
                'keyword': keyword,
                'display': self.default_display,
                'start': 1,
                'sort': 'sim'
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
            
            # 3. ⭐ 개별 API 데이터 저장 (새로 추가!)
            saved_path = self.save_api_data(response, keyword)
            if saved_path:
                self.logger.info(f"[BlogAPI] 개별 데이터 저장 완료: {saved_path}")
            
            # 4. 통계 업데이트
            self.stats['collections'] += 1
            if response.get('items'):
                self.stats['total_items'] += len(response['items'])
            
            return {
                'success': True,
                'data': response,
                'saved_path': saved_path  # 저장 경로 포함
            }
            
        except Exception as e:
            self.logger.error(f"[BlogAPI] 수집 실패: {str(e)}")
            return {
                'success': False,
                'data': {'items': [], 'error': str(e)},
                'saved_path': None
            }
