"""
Shopping Insight API Module (BaseNaverAPI 기반)
- 네이버 쇼핑 인사이트 API를 통한 쇼핑 트렌드 분석
- 카테고리별 검색량 및 클릭량 분석
- 성별, 연령대별 쇼핑 패턴 분석
"""
import requests
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
import json

# Base API 상속
from ....base.base_api import BaseNaverAPI
from ....base.standard_metadata import StandardMetadata
from ....base.quality_metrics import ShoppingInsightQualityMetrics

# APIs_utils 활용
from ..APIs_utils.api_utils_manager import get_api_utils_manager
from ..APIs_utils.mapping_provider import get_api_endpoint, get_category_mapping


class ShoppingInsightAPI(BaseNaverAPI):
    """네이버 쇼핑 인사이트 API - BaseNaverAPI 기반 구현"""
    
    def __init__(self, **kwargs):
        """
        Shopping Insight API 초기화
        
        Args:
            **kwargs: BaseNaverAPI 초기화 매개변수
        """
        super().__init__(api_type='shopping_insight', **kwargs)
        
        # API 엔드포인트 설정
        self.endpoint = get_api_endpoint('shopping_insight')
        
        # 카테고리 매핑 로드
        self.category_mapping = get_category_mapping()
        
        # 쇼핑 인사이트 특화 설정
        self.metrics = ['click', 'click_pct', 'cart', 'purchase']  # 지표 타입
        self.time_units = ['date', 'week', 'month', 'quarter']  # 시간 단위
        self.devices = ['all', 'pc', 'mobile']  # 디바이스
        self.genders = ['all', 'm', 'f']  # 성별
        self.ages = ['all', '10', '20', '30', '40', '50', '60']  # 연령대
        
        self.logger.info(f"ShoppingInsightAPI initialized (enable_quality={self.enable_quality_check})")
    
    def _call_api(self, request: Dict) -> Dict:
        """
        실제 API 호출 구현 - 네이버 쇼핑 인사이트 API
        
        Args:
            request: API 요청 파라미터
            
        Returns:
            API 응답 데이터
        """
        try:
            # API 키 로테이션 적용
            api_key = self.utils_manager.get_next_api_key('datalab')  # 쇼핑 인사이트는 datalab 할당량 사용
            if not api_key:
                raise Exception("사용 가능한 API 키가 없습니다")
            
            keyword = request.get('keyword', '')
            category_id = request.get('category_id')
            insight_type = request.get('insight_type', 'age')  # age, gender, device
            
            # 기간 설정 - DateManager 활용
            if request.get('start_date') and request.get('end_date'):
                start_date = datetime.fromisoformat(request['start_date'])
                end_date = datetime.fromisoformat(request['end_date'])
            else:
                # DateManager를 통한 기본 날짜 설정
                date_range = self.get_date_range('30d')
                start_date = datetime.strptime(date_range['start'], '%Y-%m-%d')
                end_date = datetime.strptime(date_range['end'], '%Y-%m-%d')
            
            # API 요청 바디 구성
            body = {
                'startDate': start_date.strftime('%Y-%m-%d'),
                'endDate': end_date.strftime('%Y-%m-%d'),
                'timeUnit': request.get('time_unit', 'date'),
                'keyword': keyword,
                'device': request.get('device', ''),  # 빈 문자열 = 전체
                'gender': request.get('gender', ''),  # 빈 문자열 = 전체
                'ages': request.get('ages', [])  # 빈 배열 = 전체
            }
            
            # 카테고리 지정
            if category_id:
                body['category'] = category_id
            elif keyword and self.category_mapping:
                # 키워드에서 카테고리 자동 추론
                for cat_name, cat_id in self.category_mapping.items():
                    if keyword in cat_name:
                        body['category'] = cat_id
                        self.logger.info(f"Auto-detected category {cat_id} for keyword '{keyword}'")
                        break
            
            # 네이버 API 헤더 구성
            headers = {
                'X-Naver-Client-Id': api_key.get('client_id'),
                'X-Naver-Client-Secret': api_key.get('client_secret'),
                'Content-Type': 'application/json'
            }
            
            # 실제 API 엔드포인트 (config/apis/naver/api.json에서 정의)
            # insight_type에 따라 다른 엔드포인트 사용
            if insight_type == 'age':
                url = "https://openapi.naver.com/v1/datalab/shopping/category/keyword/age"
            elif insight_type == 'gender':
                url = "https://openapi.naver.com/v1/datalab/shopping/category/keyword/gender"
            elif insight_type == 'device':
                url = "https://openapi.naver.com/v1/datalab/shopping/category/keyword/device"
            else:
                url = "https://openapi.naver.com/v1/datalab/shopping/category/keywords"
            
            self.logger.info(f"Shopping Insight API 호출: {keyword} ({insight_type})")
            
            # API 호출
            response = requests.post(
                url,
                headers=headers,
                data=json.dumps(body),
                timeout=30
            )
            
            # 응답 처리
            if response.status_code == 200:
                data = response.json()
                # 사용량 보고 (성공)
                self.utils_manager.report_api_usage('datalab', success=True)
                # 통계 업데이트
                self.stats['api_calls'] += 1
                self.stats['success_calls'] += 1
                self.logger.info(f"Shopping Insight API 호출 성공")
                return data
            else:
                # 오류 처리
                error_msg = f"API call failed: {response.status_code}"
                if response.text:
                    error_msg += f" - {response.text}"
                self.logger.error(error_msg)
                
                # 사용량 보고 (실패)
                self.utils_manager.report_api_usage('datalab', success=False, error_code=str(response.status_code))
                
                # 통계 업데이트
                self.stats['api_calls'] += 1
                self.stats['failed_calls'] += 1
                
                # 개발 모드에서는 샘플 데이터 반환
                if request.get('use_sample_data', True):
                    self.logger.warning("API 호출 실패, 샘플 데이터 반환")
                    return self._get_sample_data(request)
                    
                raise Exception(error_msg)
                
        except Exception as e:
            self.logger.error(f"Shopping Insight API 호출 실패: {str(e)}")
            # 폴백: 샘플 데이터 반환
            if request.get('use_sample_data', True):
                return self._get_sample_data(request)
            raise
    
    def _get_sample_data(self, request: Dict) -> Dict:
        """샘플 데이터 생성"""
        keyword = request.get('keyword', 'sample')
        insight_type = request.get('insight_type', 'age')
        
        if insight_type == 'age':
            return {
                'startDate': '2024-11-01',
                'endDate': '2024-11-30',
                'timeUnit': 'date',
                'results': [{
                    'keyword': keyword,
                    'data': [
                        {'period': '2024-11-01', '10': 10, '20': 25, '30': 35, '40': 20, '50': 10}
                    ]
                }]
            }
        else:
            return {
                'startDate': '2024-11-01',
                'endDate': '2024-11-30',
                'timeUnit': 'date',
                'results': [{'keyword': keyword, 'data': []}]
            }
    
    def _check_required_fields(self, item: Dict) -> Tuple[bool, List[str]]:
        """
        필수 필드 체크
        
        Args:
            item: 검증할 인사이트 데이터
            
        Returns:
            (완전성 여부, 누락된 필드 리스트)
        """
        required_fields = [
            'startDate',
            'endDate',
            'timeUnit',
            'results'
        ]
        missing = [field for field in required_fields if field not in item]
        return len(missing) == 0, missing
    
    def _post_execute(self, response: Dict) -> Dict:
        """
        후처리 Hook - 인사이트 분석 및 트렌드 계산
        
        Args:
            response: API 응답 데이터
            
        Returns:
            후처리된 응답 데이터
        """
        if response.get('results'):
            for result in response['results']:
                if result.get('data'):
                    # 클릭량 데이터 분석
                    click_values = []
                    purchase_values = []
                    
                    for point in result['data']:
                        if 'click' in point:
                            click_values.append(point['click'])
                        if 'purchase' in point:
                            purchase_values.append(point['purchase'])
                    
                    # 통계 계산
                    result['click_stats'] = self._calculate_stats(click_values, 'click')
                    result['purchase_stats'] = self._calculate_stats(purchase_values, 'purchase')
                    
                    # 전환율 계산
                    if click_values and purchase_values:
                        conversion_rates = []
                        for i in range(min(len(click_values), len(purchase_values))):
                            if click_values[i] > 0:
                                rate = (purchase_values[i] / click_values[i]) * 100
                                conversion_rates.append(rate)
                        
                        if conversion_rates:
                            result['conversion_analysis'] = {
                                'average_rate': sum(conversion_rates) / len(conversion_rates),
                                'max_rate': max(conversion_rates),
                                'min_rate': min(conversion_rates),
                                'trend': 'improving' if conversion_rates[-1] > conversion_rates[0] else 'declining'
                            }
                    
                    # 카테고리 트렌드 분석
                    if result.get('category'):
                        result['category_trend'] = {
                            'category_id': result['category'],
                            'category_name': self._get_category_name(result['category']),
                            'market_share': result.get('ratio', 0),
                            'growth_rate': self._calculate_growth_rate(result['data'])
                        }
                    
                    # 고품질 모드에서 추가 분석
                    if self.enable_quality_check:  # 통일된 속성 사용
                        # 주간 패턴 분석
                        if response.get('timeUnit') == 'date':
                            result['weekly_pattern'] = self._analyze_weekly_pattern(result['data'])
                        
                        # 시즌성 분석
                        result['seasonality'] = self._detect_seasonality(result['data'])
        
        # temporal_metadata 업데이트
        if 'metadata' in response:
            response['metadata']['temporal_metadata'] = {
                'published_date': None,
                'collected_date': self.date_manager.get_current_time_iso(),
                'modified_date': None,
                'time_granularity': response.get('timeUnit', 'date'),
                'timezone': 'KST',
                'date_confidence': 'high'
            }
            
            # 인사이트 메타데이터
            response['metadata']['insight_summary'] = {
                'period': f"{response.get('startDate')} to {response.get('endDate')}",
                'device': response.get('device', 'all'),
                'demographic': {
                    'gender': response.get('gender', 'all'),
                    'age': response.get('age', 'all')
                },
                'data_points': sum(len(r.get('data', [])) for r in response.get('results', []))
            }
        
        return response
    
    def _calculate_stats(self, values: List[float], metric_name: str) -> Dict:
        """통계 계산 헬퍼 메서드"""
        if not values:
            return {}
        
        return {
            f'total_{metric_name}': sum(values),
            f'average_{metric_name}': sum(values) / len(values),
            f'max_{metric_name}': max(values),
            f'min_{metric_name}': min(values),
            'data_points': len(values)
        }
    
    def _calculate_growth_rate(self, data: List[Dict]) -> float:
        """성장률 계산"""
        if len(data) < 2:
            return 0.0
        
        first_value = data[0].get('click', 0)
        last_value = data[-1].get('click', 0)
        
        if first_value == 0:
            return 100.0 if last_value > 0 else 0.0
        
        return ((last_value - first_value) / first_value) * 100
    
    def _get_category_name(self, category_id: str) -> str:
        """카테고리 ID로 이름 찾기"""
        if self.category_mapping:
            for name, cid in self.category_mapping.items():
                if cid == category_id:
                    return name
        return category_id
    
    def _analyze_weekly_pattern(self, data: List[Dict]) -> Dict:
        """주간 패턴 분석"""
        weekday_clicks = [0] * 7
        weekday_counts = [0] * 7
        
        for point in data:
            if 'period' in point and 'click' in point:
                date = datetime.strptime(point['period'], '%Y-%m-%d')
                weekday = date.weekday()
                weekday_clicks[weekday] += point['click']
                weekday_counts[weekday] += 1
        
        weekday_avg = []
        for i in range(7):
            if weekday_counts[i] > 0:
                weekday_avg.append(weekday_clicks[i] / weekday_counts[i])
            else:
                weekday_avg.append(0)
        
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        
        return {
            'pattern': {days[i]: weekday_avg[i] for i in range(7)},
            'peak_day': days[weekday_avg.index(max(weekday_avg))] if weekday_avg else None,
            'low_day': days[weekday_avg.index(min(weekday_avg))] if weekday_avg else None
        }
    
    def _detect_seasonality(self, data: List[Dict]) -> Dict:
        """시즌성 감지"""
        if len(data) < 30:  # 최소 30일 데이터 필요
            return {'detected': False, 'reason': 'insufficient_data'}
        
        # 월별 평균 계산
        monthly_data = {}
        for point in data:
            if 'period' in point and 'click' in point:
                date = datetime.strptime(point['period'], '%Y-%m-%d')
                month_key = date.strftime('%Y-%m')
                
                if month_key not in monthly_data:
                    monthly_data[month_key] = []
                monthly_data[month_key].append(point['click'])
        
        if len(monthly_data) >= 2:
            monthly_avg = {k: sum(v)/len(v) for k, v in monthly_data.items()}
            values = list(monthly_avg.values())
            
            # 변동계수 계산 (표준편차/평균)
            mean = sum(values) / len(values)
            variance = sum((x - mean) ** 2 for x in values) / len(values)
            std_dev = variance ** 0.5
            cv = (std_dev / mean) if mean > 0 else 0
            
            return {
                'detected': cv > 0.3,  # CV > 30%면 시즌성 있음
                'coefficient_of_variation': round(cv, 3),
                'monthly_averages': monthly_avg
            }
        
        return {'detected': False, 'reason': 'insufficient_months'}
    
    def get_category_insights(self, category_name: str, **kwargs) -> Dict:
        """
        카테고리별 인사이트 조회 (확장 메서드)
        
        Args:
            category_name: 카테고리 이름
            **kwargs: 추가 옵션
            
        Returns:
            카테고리 인사이트 데이터
        """
        # 카테고리 ID 찾기
        category_id = None
        if self.category_mapping:
            for name, cid in self.category_mapping.items():
                if category_name in name:
                    category_id = cid
                    break
        
        if not category_id:
            error_msg = f"Category '{category_name}' not found in mapping"
            self.logger.error(error_msg)
            raise ValueError(error_msg)
        
        return self.execute({
            'keyword': '',  # 카테고리 전체 트렌드
            'category_id': category_id,
            **kwargs
        })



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


def get_shopping_insight_api(**kwargs) -> ShoppingInsightAPI:
    """
    ShoppingInsightAPI 인스턴스 팩토리 함수
    
    Args:
        **kwargs: ShoppingInsightAPI 초기화 매개변수
        
    Returns:
        ShoppingInsightAPI 인스턴스
    """
    return ShoppingInsightAPI(**kwargs)
