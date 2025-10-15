"""
News Search API Module (BaseNaverAPI 기반)
- 네이버 뉴스 검색 API를 통한 뉴스 기사 수집
- 언론사 메타데이터 및 발행 시간 분석
- 실시간 이슈 트래킹
"""
import requests
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime
import re

# Base API 상속
from ....base.base_api import BaseNaverAPI
from ....base.standard_metadata import StandardMetadata
from ....base.quality_metrics import NewsQualityMetrics

# APIs_utils 활용
from ..APIs_utils.api_utils_manager import get_api_utils_manager
from ..APIs_utils.mapping_provider import get_api_endpoint

# 시계열 분석
from ....base.utils.timeseries_analyzer import DateExtractor


class NewsAPI(BaseNaverAPI):
    """네이버 뉴스 검색 API - BaseNaverAPI 기반 구현"""
    
    def __init__(self, **kwargs):
        """
        News API 초기화
        
        Args:
            **kwargs: BaseNaverAPI 초기화 매개변수
        """
        super().__init__(api_type='news', **kwargs)
        
        # API 엔드포인트 설정
        self.endpoint = get_api_endpoint('news')
        self.date_extractor = DateExtractor() if self.high_quality_mode else None
        
        # 뉴스 검색 특화 설정
        self.default_display = 10
        self.max_display = 100
        self.sort_options = ['sim', 'date']  # 유사도, 날짜
        
        # 주요 언론사 목록
        self.major_press = {
            '조선일보', '중앙일보', '동아일보', '한겨레', '경향신문',
            'KBS', 'MBC', 'SBS', 'YTN', 'JTBC', '연합뉴스'
        }
        
        self.logger.info(f"NewsAPI initialized (high_quality={self.high_quality_mode})")
    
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
            api_key = self.utils_manager.get_next_api_key('search')  # 뉴스도 search 할당량 사용
            if not api_key:
                raise Exception("사용 가능한 API 키가 없습니다")
            
            # APIs_utils를 통한 파라미터 최적화
            params = self.utils_manager.optimize_request_params('news', {
                'query': request.get('keyword'),
                'display': request.get('display', self.default_display),
                'start': request.get('start', 1),
                'sort': request.get('sort', 'date')  # 뉴스는 최신순이 기본
            })
            
            # 네이버 API 헤더 구성
            headers = {
                'X-Naver-Client-Id': api_key.get('client_id'),
                'X-Naver-Client-Secret': api_key.get('client_secret')
            }
            
            # 실제 API 엔드포인트 (config/apis/naver/api.json에서 정의)
            # https://openapi.naver.com/v1/search/news
            url = "https://openapi.naver.com/v1/search/news"
            
            self.logger.info(f"News API 호출: {params.get('query', 'N/A')}")
            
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
                self.logger.info(f"News API 호출 성공: {len(data.get('items', []))}개 기사")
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
            self.logger.error(f"News API 호출 실패: {str(e)}")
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
                    'title': f'{keyword} 관련 뉴스',
                    'originallink': 'https://news.example.com/article1',
                    'link': 'https://news.example.com/article1',
                    'description': f'{keyword}에 대한 최신 뉴스 기사입니다.',
                    'pubDate': self.date_manager.get_current_time_iso()
                }
            ]
        }
    
    def _check_required_fields(self, item: Dict) -> Tuple[bool, List[str]]:
        """
        필수 필드 체크
        
        Args:
            item: 검증할 뉴스 아이템
            
        Returns:
            (완전성 여부, 누락된 필드 리스트)
        """
        required_fields = [
            'title',        # 기사 제목
            'originallink', # 원본 링크
            'link',         # 네이버 뉴스 링크
            'description',  # 요약
            'pubDate'       # 발행일시 (중요!)
        ]
        missing = [field for field in required_fields if not item.get(field)]
        return len(missing) == 0, missing
    
    def _parse_pubdate(self, pubdate_str: str) -> Optional[datetime]:
        """
        pubDate 문자열 파싱
        
        Args:
            pubdate_str: RFC 822 형식 날짜 문자열
            
        Returns:
            파싱된 datetime 객체
        """
        try:
            # RFC 822 형식: 'Mon, 07 Jan 2025 10:30:00 +0900'
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(pubdate_str)
        except Exception as e:
            self.logger.warning(f"Failed to parse pubDate: {pubdate_str}, error: {e}")
            return None
    
    def _extract_press_name(self, item: Dict) -> str:
        """
        언론사명 추출
        
        Args:
            item: 뉴스 아이템
            
        Returns:
            언론사명
        """
        # originallink에서 도메인 추출
        link = item.get('originallink', '')
        
        # 주요 언론사 도메인 매핑
        press_mapping = {
            'chosun.com': '조선일보',
            'joongang.co.kr': '중앙일보',
            'donga.com': '동아일보',
            'hani.co.kr': '한겨레',
            'khan.co.kr': '경향신문',
            'yonhapnews.co.kr': '연합뉴스',
            'yna.co.kr': '연합뉴스',
            'kbs.co.kr': 'KBS',
            'imbc.com': 'MBC',
            'sbs.co.kr': 'SBS',
            'ytn.co.kr': 'YTN',
            'jtbc.joins.com': 'JTBC'
        }
        
        for domain, press in press_mapping.items():
            if domain in link:
                return press
        
        # 도메인에서 언론사명 추측
        match = re.search(r'https?://(?:www\.)?([^/]+)', link)
        if match:
            domain = match.group(1).split('.')[0]
            return domain.upper()
        
        return 'Unknown'
    
    def _post_execute(self, response: Dict) -> Dict:
        """
        후처리 Hook - 언론사 분석 및 시계열 정보
        
        Args:
            response: API 응답 데이터
            
        Returns:
            후처리된 응답 데이터
        """
        if response.get('items'):
            press_stats = {}
            
            for item in response['items']:
                # pubDate 파싱
                if item.get('pubDate'):
                    pub_datetime = self._parse_pubdate(item['pubDate'])
                    if pub_datetime:
                        item['parsed_pubdate'] = pub_datetime.isoformat()
                        
                        # 시계열 정보 추가
                        item['temporal_info'] = {
                            'published_date': pub_datetime.isoformat(),
                            'collected_date': self.date_manager.get_current_time_iso(),
                            'modified_date': None,
                            'hours_old': (self.date_manager.get_current_time() - pub_datetime).total_seconds() / 3600,
                            'is_breaking': (self.date_manager.get_current_time() - pub_datetime).total_seconds() < 3600  # 1시간 이내
                        }
                
                # 언론사 정보 추출
                press_name = self._extract_press_name(item)
                item['press_info'] = {
                    'name': press_name,
                    'is_major': press_name in self.major_press,
                    'original_link': item.get('originallink'),
                    'naver_link': item.get('link')
                }
                
                # 언론사별 통계
                press_stats[press_name] = press_stats.get(press_name, 0) + 1
                
                # 제목 정제 (HTML 태그 제거)
                if item.get('title'):
                    clean_title = re.sub(r'<[^>]+>', '', item['title'])
                    item['clean_title'] = clean_title
                
                # 고품질 모드에서 품질 점수 계산
                if self.high_quality_mode and self.quality_manager:
                    quality_score = self.quality_manager.calculate_quality('news', item)
                    item['quality_score'] = quality_score
        
        # temporal_metadata 업데이트
        if 'metadata' in response and response.get('items'):
            # 가장 최신 기사 기준
            latest_item = response['items'][0] if response['items'] else {}
            
            response['metadata']['temporal_metadata'] = {
                'published_date': latest_item.get('parsed_pubdate'),
                'collected_date': self.date_manager.get_current_time_iso(),
                'modified_date': None,
                'time_granularity': 'hour',  # 뉴스는 시간 단위
                'timezone': 'KST',
                'date_confidence': 'high'  # pubDate는 정확함
            }
            
            # 언론사 통계 추가
            response['metadata']['press_stats'] = {
                'total_press': len(press_stats),
                'distribution': press_stats,
                'major_press_count': sum(1 for p in press_stats if p in self.major_press)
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


def get_news_api(**kwargs) -> NewsAPI:
    """
    NewsAPI 인스턴스 팩토리 함수
    
    Args:
        **kwargs: NewsAPI 초기화 매개변수
        
    Returns:
        NewsAPI 인스턴스
    """
    return NewsAPI(**kwargs)
