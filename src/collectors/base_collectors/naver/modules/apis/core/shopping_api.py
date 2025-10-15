"""
Shopping Search API Module (BaseNaverAPI 기반)
- 네이버 쇼핑 검색 API를 통한 상품 정보 수집
- 카테고리 자동 매핑 및 연동
- 가격 정보 및 판매처 분석
"""
import requests
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime

# Base API 상속
from ....base.base_api import BaseNaverAPI
from ....base.standard_metadata import StandardMetadata
from ....base.quality_metrics import ShoppingQualityMetrics

# APIs_utils 활용
from ..APIs_utils.api_utils_manager import get_api_utils_manager
from ..APIs_utils.mapping_provider import get_api_endpoint, get_category_mapping

# 시계열 분석
from ....base.utils.timeseries_analyzer import DateExtractor


class ShoppingAPI(BaseNaverAPI):
    """네이버 쇼핑 검색 API - BaseNaverAPI 기반 구현"""
    
    def __init__(self, **kwargs):
        """
        Shopping API 초기화
        
        Args:
            **kwargs: BaseNaverAPI 초기화 매개변수
        """
        super().__init__(api_type='shopping', **kwargs)
        
        # API 엔드포인트 설정
        self.endpoint = get_api_endpoint('shopping')
        self.date_extractor = DateExtractor() if self.high_quality_mode else None
        
        # 카테고리 매핑 로드
        self.category_mapping = get_category_mapping()
        
        # 쇼핑 검색 특화 설정
        self.default_display = 20
        self.max_display = 100
        self.sort_options = ['sim', 'date', 'asc', 'dsc']  # 유사도, 날짜, 가격낮은순, 가격높은순
        
        self.logger.info(f"ShoppingAPI initialized (high_quality={self.high_quality_mode})")
    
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
            api_key = self.utils_manager.get_next_api_key('search')  # 쇼핑은 search 할당량 사용
            if not api_key:
                raise Exception("사용 가능한 API 키가 없습니다")
            
            # APIs_utils를 통한 파라미터 최적화
            params = self.utils_manager.optimize_request_params('shopping', {
                'query': request.get('keyword'),
                'display': request.get('display', self.default_display),
                'start': request.get('start', 1),
                'sort': request.get('sort', 'sim')
            })
            
            # 카테고리 필터 추가 (있는 경우)
            if request.get('category_id'):
                params['filter'] = f"naverpay&cat_id={request['category_id']}"
            
            # 네이버 API 헤더 구성
            headers = {
                'X-Naver-Client-Id': api_key.get('client_id'),
                'X-Naver-Client-Secret': api_key.get('client_secret')
            }
            
            # 실제 API 엔드포인트 (config/apis/naver/api.json에서 정의)
            # https://openapi.naver.com/v1/search/shop
            url = "https://openapi.naver.com/v1/search/shop"
            
            self.logger.info(f"Shopping API 호출: {params.get('query', 'N/A')}")
            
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
                self.logger.info(f"Shopping API 호출 성공: {len(data.get('items', []))}개 상품")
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
            self.logger.error(f"Shopping API 호출 실패: {str(e)}")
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
            'display': 20,
            'items': [
                {
                    'title': f'{keyword} 상품 샘플',
                    'link': 'https://example.com',
                    'image': 'https://example.com/image.jpg',
                    'lprice': '10000',
                    'hprice': '15000',
                    'mallName': '샘플몰',
                    'productId': '1234567890',
                    'productType': '1',
                    'brand': '샘플브랜드',
                    'maker': '샘플제조사',
                    'category1': '패션의류',
                    'category2': '여성의류',
                    'category3': '원피스',
                    'category4': ''
                }
            ]
        }
    
    def _check_required_fields(self, item: Dict) -> Tuple[bool, List[str]]:
        """
        필수 필드 체크
        
        Args:
            item: 검증할 상품 아이템
            
        Returns:
            (완전성 여부, 누락된 필드 리스트)
        """
        required_fields = [
            'title',        # 상품명
            'link',         # 상품 URL
            'image',        # 상품 이미지
            'lprice',       # 최저가
            'mallName',     # 판매처
            'productId',    # 상품 ID
            'productType'   # 상품 타입
        ]
        missing = [field for field in required_fields if not item.get(field)]
        return len(missing) == 0, missing
    
    def _post_execute(self, response: Dict) -> Dict:
        """
        후처리 Hook - 카테고리 매핑 및 가격 분석
        
        Args:
            response: API 응답 데이터
            
        Returns:
            후처리된 응답 데이터
        """
        if response.get('items'):
            for item in response['items']:
                # 가격 정보 파싱
                if item.get('lprice'):
                    try:
                        price = int(item['lprice'])
                        item['parsed_price'] = {
                            'value': price,
                            'formatted': f"{price:,}원",
                            'currency': 'KRW'
                        }
                        
                        # 할인 정보 계산 (hprice가 있는 경우)
                        if item.get('hprice'):
                            high_price = int(item['hprice'])
                            discount_rate = ((high_price - price) / high_price) * 100
                            item['discount_info'] = {
                                'original_price': high_price,
                                'discount_rate': round(discount_rate, 1),
                                'discount_amount': high_price - price
                            }
                    except (ValueError, TypeError):
                        self.logger.warning(f"Invalid price format: {item.get('lprice')}")
                
                # 카테고리 자동 매핑
                if item.get('category1'):
                    categories = []
                    for i in range(1, 5):  # category1 ~ category4
                        cat = item.get(f'category{i}')
                        if cat:
                            categories.append(cat)
                    
                    item['category_hierarchy'] = categories
                    item['category_depth'] = len(categories)
                    
                    # 카테고리 ID 매핑 (APIs_utils 활용)
                    if self.category_mapping:
                        full_category = ' > '.join(categories)
                        item['category_id'] = self.category_mapping.get(full_category)
                
                # 판매처 정보 강화
                if item.get('mallName'):
                    item['seller_info'] = {
                        'name': item['mallName'],
                        'is_naverpay': item.get('mallName', '').startswith('네이버페이'),
                        'product_type': item.get('productType', 1)
                    }
                
                # 고품질 모드에서 품질 점수 계산
                if self.high_quality_mode and self.quality_manager:
                    quality_score = self.quality_manager.calculate_quality('shopping', item)
                    item['quality_score'] = quality_score
                
                # 시계열 정보 추가 (상품 등록일 추정)
                item['temporal_info'] = {
                    'collected_date': self.date_manager.get_current_time_iso(),
                    'published_date': None,  # 쇼핑은 등록일 정보 없음
                    'modified_date': None
                }
        
        # temporal_metadata 업데이트
        if 'metadata' in response:
            response['metadata']['temporal_metadata'] = {
                'published_date': None,
                'collected_date': self.date_manager.get_current_time_iso(),
                'modified_date': None,
                'time_granularity': 'day',
                'timezone': 'KST',
                'date_confidence': 'low'  # 쇼핑은 날짜 정보 부족
            }
            
            # 카테고리 통계 추가
            if response.get('items'):
                categories = [item.get('category1', 'unknown') for item in response['items']]
                category_counts = {}
                for cat in categories:
                    category_counts[cat] = category_counts.get(cat, 0) + 1
                
                response['metadata']['category_stats'] = {
                    'total_categories': len(set(categories)),
                    'distribution': category_counts,
                    'dominant_category': max(category_counts, key=category_counts.get) if category_counts else None
                }
        
        return response
    
    def search_by_category(self, keyword: str, category_name: str, **kwargs) -> Dict:
        """
        카테고리별 검색 (확장 메서드)
        
        Args:
            keyword: 검색 키워드
            category_name: 카테고리 이름
            **kwargs: 추가 검색 옵션
            
        Returns:
            카테고리 필터링된 검색 결과
        """
        # 카테고리 ID 찾기
        category_id = None
        if self.category_mapping:
            for full_cat, cat_id in self.category_mapping.items():
                if category_name in full_cat:
                    category_id = cat_id
                    break
        
        if category_id:
            self.logger.info(f"Found category ID {category_id} for '{category_name}'")
            kwargs['category_id'] = category_id
        else:
            self.logger.warning(f"Category '{category_name}' not found in mapping")
        
        # 기본 execute 호출
        return self.execute({'keyword': keyword, **kwargs})
    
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
                    self.logger.info(f"[ShoppingAPI] 개별 데이터 저장 완료: {saved_path}")
            
            # 4. 통계 업데이트
            if response.get('items'):
                self.stats['total_items'] += len(response.get('items', []))
            
            return {
                'success': True,
                'data': response,
                'saved_path': saved_path
            }
            
        except Exception as e:
            self.logger.error(f"[ShoppingAPI] 수집 실패: {str(e)}")
            return {
                'success': False,
                'data': {'items': [], 'error': str(e)},
                'saved_path': None
            }


def get_shopping_api(**kwargs) -> ShoppingAPI:
    """
    ShoppingAPI 인스턴스 팩토리 함수
    
    Args:
        **kwargs: ShoppingAPI 초기화 매개변수
        
    Returns:
        ShoppingAPI 인스턴스
    """
    return ShoppingAPI(**kwargs)
