"""
나머지 API들에 collect_with_metadata 메서드 추가하는 스크립트
"""

import os

# 추가할 메서드 코드
METHOD_TEMPLATE = '''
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
'''

# 수정할 API 파일 목록
api_files = {
    'news_api.py': 'NewsAPI',
    'web_api.py': 'WebAPI', 
    'trend_api.py': 'TrendAPI',
    'datalab_api.py': 'DataLabAPI',
    'category_api.py': 'CategoryAPI',
    'shopping_insight_api.py': 'ShoppingInsightAPI'
}

base_path = r'D:\구매대행분석\src\collectors\base_collectors\naver\modules\apis\core'

for filename, api_name in api_files.items():
    file_path = os.path.join(base_path, filename)
    print(f"\n처리 중: {filename}")
    
    # 파일 읽기
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # collect_with_metadata가 이미 있는지 확인
    if 'def collect_with_metadata' in content:
        print(f"  - 이미 메서드가 존재합니다. 건너뜀.")
        continue
    
    # get_xxx_api 함수 찾기
    factory_func = f'def get_{filename.replace("_api.py", "")}_api'
    if factory_func not in content:
        print(f"  - 팩토리 함수를 찾을 수 없습니다.")
        continue
    
    # 팩토리 함수 전에 메서드 추가
    position = content.find(factory_func)
    if position > 0:
        # 클래스 끝 부분 찾기 (팩토리 함수 직전)
        new_content = content[:position] + METHOD_TEMPLATE + '\n\n' + content[position:]
        
        # 파일 저장
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  - OK: Method added successfully!")
    else:
        print(f"  - 적절한 위치를 찾을 수 없습니다.")

print("\nAll API files have been modified successfully!")
