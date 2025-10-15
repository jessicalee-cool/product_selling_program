"""
확산 정보 감지 개선 모듈
Trend API와 다른 API의 expansion_info 위치 차이 처리
"""
from typing import Dict, Optional, List


class ExpansionDetector:
    """확산 정보 감지 및 표준화"""
    
    @staticmethod
    def detect_expansion_info(data: Dict) -> Optional[Dict]:
        """다양한 위치에서 expansion_info 찾기"""
        
        # 1. 최상위 레벨
        if 'expansion_info' in data:
            return data['expansion_info']
            
        # 2. data 레벨 (Trend API 등)
        if 'data' in data and isinstance(data['data'], dict):
            if 'expansion_info' in data['data']:
                return data['data']['expansion_info']
                
        # 3. metadata 레벨 (일부 API)
        if 'metadata' in data and isinstance(data['metadata'], dict):
            if 'expansion_info' in data['metadata']:
                return data['metadata']['expansion_info']
                
        # 4. results 내부
        if 'results' in data and isinstance(data['results'], dict):
            if 'expansion_info' in data['results']:
                return data['results']['expansion_info']
                
        return None
    
    @staticmethod
    def has_expansion(data: Dict) -> bool:
        """확산 여부 확인"""
        # expansion_info 확인
        if ExpansionDetector.detect_expansion_info(data):
            return True
            
        # 개별 필드 확인
        expansion_fields = [
            'expanded_from',
            'expansion_type', 
            'group_name',
            'source_keyword'
        ]
        
        # 다양한 위치에서 확인
        for field in expansion_fields:
            if field in data:
                return True
            if 'data' in data and field in data.get('data', {}):
                return True
            if 'metadata' in data and field in data.get('metadata', {}):
                return True
                
        return False
    
    @staticmethod
    def get_expansion_type(data: Dict) -> str:
        """확산 타입 추출"""
        # expansion_info에서 먼저 확인
        exp_info = ExpansionDetector.detect_expansion_info(data)
        if exp_info and 'type' in exp_info:
            return exp_info['type']
            
        # expansion_type 필드 확인
        if 'expansion_type' in data:
            return data['expansion_type']
        if 'data' in data and 'expansion_type' in data.get('data', {}):
            return data['data']['expansion_type']
            
        # 키워드로 추론
        keyword = data.get('keyword', '')
        if '성분' in keyword:
            return 'ingredient'
        elif any(x in keyword for x in ['시사', '뉴스', '트렌드']):
            return 'keyword'
            
        return 'none'
    
    @staticmethod
    def standardize_expansion_info(data: Dict) -> Dict:
        """확산 정보를 표준 위치로 이동"""
        standardized = data.copy()
        
        # expansion_info 찾기
        exp_info = ExpansionDetector.detect_expansion_info(data)
        
        if exp_info:
            # 표준 위치(최상위)로 이동
            standardized['expansion_info'] = exp_info
            
            # 기존 위치에서 제거 (선택적)
            # if 'data' in standardized and 'expansion_info' in standardized['data']:
            #     del standardized['data']['expansion_info']
                
        return standardized
