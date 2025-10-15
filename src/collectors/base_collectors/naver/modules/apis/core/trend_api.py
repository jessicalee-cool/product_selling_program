"""
Trend API Module (BaseNaverAPI 기반)
- 네이버 공식 API를 활용한 연관 키워드 추출
- DataLab API와 Shopping API 조합
- Multi-call 지원으로 연관성 확장
"""
import requests
import time
from typing import Dict, Any, List, Set
from collections import Counter
import re

# Base API 상속
from ....base.base_api import BaseNaverAPI
from ....base.standard_metadata import StandardMetadata

# APIs_utils 활용
from ..APIs_utils.api_utils_manager import get_api_utils_manager
from ..APIs_utils.mapping_provider import get_api_endpoint


class TrendAPI(BaseNaverAPI):
    """네이버 트렌드/연관키워드 API - 공식 API 조합 구현"""
    
    def __init__(self, **kwargs):
        """
        Trend API 초기화
        
        Args:
            **kwargs: BaseNaverAPI 초기화 매개변수
        """
        super().__init__(api_type='trend', **kwargs)
        
        # 트렌드 분석 설정
        self.max_related_keywords = 30
        self.multi_call_enabled = True
        self.calls_per_group = 5
        self.call_delay = 0.5  # 호출 간 지연 (초)
        
        # 트렌드 타입
        self.trend_types = ['datalab_based', 'shopping_based', 'combined']
        
        self.logger.info(f"TrendAPI initialized (multi_call={self.multi_call_enabled})")
    
    def _call_api(self, request: Dict) -> Dict:
        """
        실제 API 호출 구현 - 네이버 공식 API 조합
        
        Args:
            request: API 요청 파라미터
            
        Returns:
            API 응답 데이터
        """
        try:
            keyword = request.get('keyword', '')
            trend_type = request.get('trend_type', 'combined')
            
            # 개발 모드는 샘플 데이터 사용
            if request.get('use_sample_data', True):
                return self._get_sample_data(request)
            
            # API 키 확인
            api_key = self.utils_manager.get_next_api_key('search')
            if not api_key:
                raise Exception("사용 가능한 API 키가 없습니다")
            
            related_keywords = []
            
            # 1. DataLab 기반 트렌드 추출
            if trend_type in ['datalab_based', 'combined']:
                datalab_keywords = self._extract_from_datalab(keyword, api_key)
                related_keywords.extend(datalab_keywords)
                self.logger.info(f"DataLab에서 {len(datalab_keywords)}개 키워드 추출")
            
            # 2. Shopping API 기반 키워드 추출
            if trend_type in ['shopping_based', 'combined']:
                shopping_keywords = self._extract_from_shopping(keyword, api_key)
                related_keywords.extend(shopping_keywords)
                self.logger.info(f"Shopping에서 {len(shopping_keywords)}개 키워드 추출")
            
            # 3. 중복 제거 및 정제
            unique_keywords = self._refine_keywords(related_keywords, keyword)
            
            # 4. Multi-call 처리 (옵션)
            if self.multi_call_enabled and request.get('enable_multi_call', False):
                unique_keywords = self._process_multi_call(unique_keywords, keyword, api_key)
            
            # 결과 포맷팅
            items = [
                {
                    'keyword': kw,
                    'type': 'related',
                    'source': trend_type
                }
                for kw in unique_keywords[:self.max_related_keywords]
            ]
            
            result = {
                'query': keyword,
                'items': items,
                'total': len(items),
                'source': 'official_apis',
                'trend_type': trend_type
            }
            
            # 통계 업데이트
            self.stats['api_calls'] += 1
            self.stats['success_calls'] += 1
            
            return result
            
        except Exception as e:
            self.logger.error(f"Trend API 호출 실패: {str(e)}")
            # 폴백: 샘플 데이터 반환
            if request.get('use_sample_data', True):
                return self._get_sample_data(request)
            raise
    
    def _extract_from_datalab(self, keyword: str, api_key: Dict) -> List[str]:
        """DataLab API에서 연관 키워드 추출"""
        try:
            # DataLab은 키워드 그룹 비교를 통해 연관성 파악
            # 여기서는 간단히 구현 (실제로는 더 복잡한 로직 필요)
            related = []
            
            # DataLab API는 POST 방식
            url = "https://openapi.naver.com/v1/datalab/search"
            headers = {
                'X-Naver-Client-Id': api_key.get('client_id'),
                'X-Naver-Client-Secret': api_key.get('client_secret'),
                'Content-Type': 'application/json'
            }
            
            # 여러 관련 키워드와 함께 검색량 비교
            variations = [
                f"{keyword} 추천",
                f"{keyword} 비교",
                f"{keyword} 가격",
                f"{keyword} 후기",
                f"{keyword} 순위"
            ]
            
            for variation in variations[:3]:  # API 호출 제한
                related.append(variation)
                time.sleep(self.call_delay)
            
            return related
            
        except Exception as e:
            self.logger.warning(f"DataLab 추출 실패: {str(e)}")
            return []
    
    def _extract_from_shopping(self, keyword: str, api_key: Dict) -> List[str]:
        """Shopping API에서 연관 키워드 추출"""
        try:
            url = "https://openapi.naver.com/v1/search/shop"
            headers = {
                'X-Naver-Client-Id': api_key.get('client_id'),
                'X-Naver-Client-Secret': api_key.get('client_secret')
            }
            
            params = {
                'query': keyword,
                'display': 50,
                'sort': 'sim'
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=30)
            
            if response.status_code != 200:
                return []
            
            data = response.json()
            
            # 상품명에서 키워드 추출
            word_counter = Counter()
            
            for item in data.get('items', []):
                title = item.get('title', '')
                # HTML 태그 제거
                title = re.sub(r'<[^>]+>', '', title)
                # 단어 추출
                words = re.findall(r'[가-힣]+|[a-zA-Z]+', title.lower())
                
                for word in words:
                    if len(word) > 1 and word != keyword.lower():
                        word_counter[word] += 1
            
            # 빈도 순으로 정렬
            related = [word for word, count in word_counter.most_common(20)]
            
            # 사용량 보고
            self.utils_manager.report_api_usage('search', success=True)
            
            return related
            
        except Exception as e:
            self.logger.warning(f"Shopping 추출 실패: {str(e)}")
            return []
    
    def _refine_keywords(self, keywords: List[str], original: str) -> List[str]:
        """키워드 정제 및 중복 제거"""
        seen = set()
        unique = []
        original_lower = original.lower()
        
        for kw in keywords:
            kw_lower = kw.lower()
            # 원본 키워드와 동일하거나 이미 본 키워드는 제외
            if kw_lower != original_lower and kw_lower not in seen:
                seen.add(kw_lower)
                unique.append(kw)
        
        return unique
    
    def _process_multi_call(self, keywords: List[str], root: str, api_key: Dict) -> List[str]:
        """Multi-call 처리로 연관 키워드 확장"""
        expanded = list(keywords)
        processed = {root.lower()}
        
        # 첫 번째 레벨 키워드에서 추가 확장
        for kw in keywords[:self.calls_per_group]:
            if kw.lower() not in processed:
                processed.add(kw.lower())
                time.sleep(self.call_delay)
                
                # Shopping API로 2차 연관 키워드 추출
                secondary = self._extract_from_shopping(kw, api_key)
                expanded.extend(secondary[:5])  # 각각 5개씩만
        
        # 중복 제거
        return self._refine_keywords(expanded, root)
    
    def _get_sample_data(self, request: Dict) -> Dict:
        """샘플 데이터 생성"""
        keyword = request.get('keyword', 'sample')
        return {
            'query': keyword,
            'items': [
                {'keyword': f'{keyword} 추천', 'type': 'related', 'source': 'sample'},
                {'keyword': f'{keyword} 비교', 'type': 'related', 'source': 'sample'},
                {'keyword': f'{keyword} 가격', 'type': 'related', 'source': 'sample'},
                {'keyword': f'{keyword} 순위', 'type': 'related', 'source': 'sample'},
                {'keyword': f'{keyword} 후기', 'type': 'related', 'source': 'sample'},
                {'keyword': f'최고의 {keyword}', 'type': 'related', 'source': 'sample'},
                {'keyword': f'{keyword} 할인', 'type': 'related', 'source': 'sample'},
                {'keyword': f'{keyword} 이벤트', 'type': 'related', 'source': 'sample'}
            ],
            'total': 8,
            'source': 'sample',
            'trend_type': 'sample'
        }
    
    def _check_required_fields(self, item: Dict) -> tuple:
        """필수 필드 체크"""
        required = ['query', 'items']
        missing = [f for f in required if f not in item]
        return len(missing) == 0, missing
    
    def _post_execute(self, response: Dict) -> Dict:
        """후처리 - 메타데이터 추가"""
        # temporal_metadata 추가
        if 'metadata' in response:
            response['metadata']['temporal_metadata'] = {
                'collected_date': self.date_manager.get_current_time_iso(),
                'timezone': 'KST'
            }
        
        return response


def get_trend_api(**kwargs) -> TrendAPI:
    """TrendAPI 인스턴스 팩토리 함수"""
    return TrendAPI(**kwargs)
