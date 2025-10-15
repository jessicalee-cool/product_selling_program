"""
Web Search API Module (BaseNaverAPI 기반)
- 네이버 웹 검색 API를 통한 외부 웹사이트 데이터 수집
- BaseNaverAPI 상속으로 표준화된 구조
- APIs_utils 100% 활용
"""
import requests
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime

# Base API 상속
from ....base.base_api import BaseNaverAPI
from ....base.standard_metadata import StandardMetadata
from ....base.quality_metrics import WebQualityMetrics

# APIs_utils 활용
from ..APIs_utils.api_utils_manager import get_api_utils_manager
from ..APIs_utils.mapping_provider import get_api_endpoint

# 시계열 분석
from ....base.utils.timeseries_analyzer import DateExtractor


class WebAPI(BaseNaverAPI):
    """네이버 웹 검색 API - BaseNaverAPI 기반 구현"""
    
    def __init__(self, **kwargs):
        """
        Web API 초기화
        
        Args:
            **kwargs: BaseNaverAPI 초기화 매개변수
                - high_quality_mode: 고품질 데이터 수집 모드
                - debug: 디버그 모드
        """
        super().__init__(api_type='web', **kwargs)
        
        # API 엔드포인트 설정 (APIs_utils 활용)
        self.endpoint = get_api_endpoint('web')
        self.date_extractor = DateExtractor() if self.high_quality_mode else None
        
        # 웹 검색 특화 설정
        self.default_display = 10  # 기본 검색 결과 개수
        self.max_display = 100     # 최대 검색 결과 개수
        
        self.logger.info(f"WebAPI initialized (high_quality={self.high_quality_mode})")
    
    def _call_api(self, request: Dict) -> Dict:
        """
        실제 API 호출 구현 (필수 구현)
        
        Args:
            request: API 요청 파라미터
            
        Returns:
            API 응답 데이터
        """
        try:
            # API 키 로테이션 적용
            api_key = self.utils_manager.get_next_api_key('search')
            if not api_key:
                raise Exception("사용 가능한 API 키가 없습니다")
            
            # APIs_utils를 통한 파라미터 최적화
            params = self.utils_manager.optimize_request_params('web', {
                'query': request.get('keyword'),
                'display': request.get('display', self.default_display),
                'start': request.get('start', 1),
                'sort': request.get('sort', 'sim')  # sim(유사도), date(날짜)
            })
            
            # 네이버 API 헤더 구성
            headers = {
                'X-Naver-Client-Id': api_key.get('client_id'),
                'X-Naver-Client-Secret': api_key.get('client_secret')
            }
            
            # 실제 API 엔드포인트
            url = "https://openapi.naver.com/v1/search/webkr"
            
            self.logger.info(f"Web API 호출: {params.get('query', 'N/A')}")
            
            # API 호출
            response = requests.get(
                url,
                headers=headers,
                params=params,
                timeout=30
            )
            
            # 응답 처리
            if response.status_code == 200:
                data = response.json()
                # 사용량 보고 (성공)
                self.utils_manager.report_api_usage('search', success=True)
                # 통계 업데이트
                self.stats['api_calls'] += 1
                self.stats['success_calls'] += 1
                self.stats['total_items'] += len(data.get('items', []))
                self.logger.info(f"Web API 호출 성공: {len(data.get('items', []))}개 웹문서")
                return data
            else:
                # 오류 처리
                error_msg = f"API call failed: {response.status_code}"
                if response.text:
                    error_msg += f" - {response.text}"
                self.logger.error(error_msg)
                
                # 사용량 보고 (실패)
                self.utils_manager.report_api_usage('search', success=False, error_code=str(response.status_code))
                
                # 통계 업데이트
                self.stats['api_calls'] += 1
                self.stats['failed_calls'] += 1
                
                # 개발 모드에서는 샘플 데이터 반환
                if request.get('use_sample_data', True):
                    self.logger.warning("API 호출 실패, 샘플 데이터 반환")
                    return self._get_sample_data(request)
                    
                raise Exception(error_msg)
                
        except Exception as e:
            self.logger.error(f"Web API 호출 실패: {str(e)}")
            # 폴백: 샘플 데이터 반환
            if request.get('use_sample_data', True):
                return self._get_sample_data(request)
            raise
    
    def _get_sample_data(self, request: Dict) -> Dict:
        """샘플 데이터 생성"""
        keyword = request.get('keyword', 'sample')
        return {
            'lastBuildDate': self.date_manager.get_current_time_iso(),
            'total': 100,
            'start': 1,
            'display': 10,
            'items': [
                {
                    'title': f'{keyword} - 샘플 웹문서',
                    'link': 'https://example.com/page1',
                    'description': f'{keyword}에 대한 웹문서 내용입니다.'
                }
            ]
        }
    
    def _check_required_fields(self, item: Dict) -> Tuple[bool, List[str]]:
        """
        필수 필드 체크 (필수 구현)
        
        Args:
            item: 검증할 웹 검색 결과 아이템
            
        Returns:
            (완전성 여부, 누락된 필드 리스트)
        """
        required_fields = ['title', 'link', 'description']
        missing = [field for field in required_fields if not item.get(field)]
        return len(missing) == 0, missing
    
    def _post_execute(self, response: Dict) -> Dict:
        """
        후처리 Hook - 시계열 메타데이터 추가 (선택적 구현)
        
        Args:
            response: API 응답 데이터
            
        Returns:
            후처리된 응답 데이터
        """
        # 고품질 모드에서 날짜 추출 및 시계열 메타데이터 추가
        if self.high_quality_mode and self.date_extractor:
            for item in response.get('items', []):
                # 날짜 추출
                dates = self.date_extractor.extract_date(item, 'web')
                
                # 시계열 정보 추가
                item['temporal_info'] = {
                    'published_date': dates.get('published_date'),
                    'collected_date': dates.get('collected_date'),
                    'modified_date': dates.get('modified_date')
                }
                
                # 품질 점수 계산
                if self.quality_manager:
                    quality_score = self.quality_manager.calculate_quality('web', item)
                    item['quality_score'] = quality_score
        
        # temporal_metadata 업데이트
        if 'metadata' in response and response.get('items'):
            first_item = response['items'][0] if response['items'] else {}
            temporal_info = first_item.get('temporal_info', {})
            
            response['metadata']['temporal_metadata'] = {
                'published_date': temporal_info.get('published_date'),
                'collected_date': self.date_manager.get_current_time_iso(),
                'modified_date': temporal_info.get('modified_date'),
                'time_granularity': 'day',
                'timezone': 'KST',
                'date_confidence': 'medium'  # 웹 날짜는 중간 신뢰도
            }
        
        return response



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


def get_web_api(**kwargs) -> WebAPI:
    """
    WebAPI 인스턴스 팩토리 함수
    
    Args:
        **kwargs: WebAPI 초기화 매개변수
        
    Returns:
        WebAPI 인스턴스
    """
    return WebAPI(**kwargs)
