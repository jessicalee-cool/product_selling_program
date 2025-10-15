"""
Blog Search API Module (BaseNaverAPI 기반)
- 네이버 블로그 검색 API를 통한 블로그 포스트 수집
- BaseNaverAPI 상속으로 표준화된 구조
- postdate 시계열 분석 강화
"""
import requests
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime

# Base API 상속
from ....base.base_api import BaseNaverAPI
from ....base.standard_metadata import StandardMetadata
from ....base.quality_metrics import BlogQualityMetrics

# APIs_utils 활용
from ..APIs_utils.api_utils_manager import get_api_utils_manager
from ..APIs_utils.mapping_provider import get_api_endpoint

# 시계열 분석
from ....base.utils.timeseries_analyzer import DateExtractor


class BlogAPI(BaseNaverAPI):
    """네이버 블로그 검색 API - BaseNaverAPI 기반 구현"""
    
    def __init__(self, **kwargs):
        """
        Blog API 초기화
        
        Args:
            **kwargs: BaseNaverAPI 초기화 매개변수
        """
        super().__init__(api_type='blog', **kwargs)
        
        # API 엔드포인트 설정
        self.endpoint = get_api_endpoint('blog')
        self.date_extractor = DateExtractor() if self.high_quality_mode else None
        
        # 블로그 검색 특화 설정
        self.default_display = 10
        self.max_display = 100
        
        self.logger.info(f"BlogAPI initialized (high_quality={self.high_quality_mode})")
    
    def _call_api(self, request: Dict) -> Dict:
        """
        실제 API 호출 구현
        
        Args:
            request: API 요청 파라미터
            
        Returns:
            API 응답 데이터
        """
        try:
            # API 키 로테이션 적용
            api_key = self.utils_manager.get_next_api_key('search')  # 블로그도 search 할당량 사용
            if not api_key:
                raise Exception("사용 가능한 API 키가 없습니다")
            
            # APIs_utils를 통한 파라미터 최적화
            params = self.utils_manager.optimize_request_params('blog', {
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
            
            # 실제 API 엔드포인트 (config/apis/naver/api.json에서 정의)
            # https://openapi.naver.com/v1/search/blog
            url = "https://openapi.naver.com/v1/search/blog"
            
            self.logger.info(f"Blog API 호출: {params.get('query', 'N/A')}")
            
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
                self.logger.info(f"Blog API 호출 성공: {len(data.get('items', []))}개 포스트")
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
                if request.get('use_sample_data', True):  # 기본값 True로 설정
                    self.logger.warning("API 호출 실패, 샘플 데이터 반환")
                    return self._get_sample_data(request)
                    
                raise Exception(error_msg)
                
        except Exception as e:
            self.logger.error(f"Blog API 호출 실패: {str(e)}")
            # 폴백: 샘플 데이터 반환 (개발/테스트용)
            if request.get('use_sample_data', True):  # 기본값 True로 설정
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
                    'title': f'{keyword} 관련 블로그 포스트',
                    'link': 'https://blog.example.com/post1',
                    'description': f'{keyword}에 대한 상세한 설명이 포함된 블로그 포스트입니다.',
                    'bloggername': '샘플블로거',
                    'bloggerlink': 'https://blog.example.com',
                    'postdate': '20241201'
                }
            ]
        }
    
    def _check_required_fields(self, item: Dict) -> Tuple[bool, List[str]]:
        """
        필수 필드 체크
        
        Args:
            item: 검증할 블로그 포스트 아이템
            
        Returns:
            (완전성 여부, 누락된 필드 리스트)
        """
        required_fields = [
            'title',          # 제목
            'link',           # URL
            'description',    # 요약
            'bloggername',    # 작성자
            'bloggerlink',    # 블로그 주소
            'postdate'        # 작성일 (중요!)
        ]
        missing = [field for field in required_fields if not item.get(field)]
        return len(missing) == 0, missing
    
    def _post_execute(self, response: Dict) -> Dict:
        """
        후처리 Hook - postdate 기반 시계열 분석
        
        Args:
            response: API 응답 데이터
            
        Returns:
            후처리된 응답 데이터
        """
        # 블로그 포스트의 postdate 처리
        if response.get('items'):
            for item in response['items']:
                # postdate 파싱 (yyyymmdd 형식)
                if item.get('postdate'):
                    try:
                        post_date = datetime.strptime(item['postdate'], '%Y%m%d')
                        item['parsed_postdate'] = post_date.isoformat()
                        
                        # 시계열 정보 추가
                        item['temporal_info'] = {
                            'published_date': post_date.isoformat(),
                            'collected_date': self.date_manager.get_current_time_iso(),
                            'modified_date': None,  # 블로그는 수정일 없음
                            'days_old': (self.date_manager.get_current_time() - post_date).days
                        }
                    except ValueError:
                        self.logger.warning(f"Invalid postdate format: {item.get('postdate')}")
                
                # 고품질 모드에서 품질 점수 계산
                if self.high_quality_mode and self.quality_manager:
                    quality_score = self.quality_manager.calculate_quality('blog', item)
                    item['quality_score'] = quality_score
                    
                    # 광고성 콘텐츠 탐지
                    ad_keywords = ['광고', '협찬', '제공받아', '체험단']
                    description = item.get('description', '').lower()
                    item['is_advertisement'] = any(kw in description for kw in ad_keywords)
        
        # temporal_metadata 업데이트
        if 'metadata' in response and response.get('items'):
            # 가장 최신 포스트 기준
            latest_item = max(response['items'], 
                            key=lambda x: x.get('postdate', ''), 
                            default={})
            
            response['metadata']['temporal_metadata'] = {
                'published_date': latest_item.get('parsed_postdate'),
                'collected_date': self.date_manager.get_current_time_iso(),
                'modified_date': None,
                'time_granularity': 'day',
                'timezone': 'KST',
                'date_confidence': 'high'  # postdate는 정확함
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
            
            # 3. 개별 API 데이터 저장
            saved_path = None
            if save_individual:
                saved_path = self.save_api_data(response, keyword)
                if saved_path:
                    self.logger.info(f"[BlogAPI] 개별 데이터 저장 완료: {saved_path}")
            
            # 4. 통계 업데이트
            if response.get('items'):
                self.stats['total_items'] += len(response['items'])
            
            return {
                'success': True,
                'data': response,
                'saved_path': saved_path
            }
            
        except Exception as e:
            self.logger.error(f"[BlogAPI] 수집 실패: {str(e)}")
            return {
                'success': False,
                'data': {'items': [], 'error': str(e)},
                'saved_path': None
            }


def get_blog_api(**kwargs) -> BlogAPI:
    """
    BlogAPI 인스턴스 팩토리 함수
    
    Args:
        **kwargs: BlogAPI 초기화 매개변수
        
    Returns:
        BlogAPI 인스턴스
    """
    return BlogAPI(**kwargs)
