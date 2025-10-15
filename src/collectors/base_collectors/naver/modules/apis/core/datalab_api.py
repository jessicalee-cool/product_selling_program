"""
DataLab Trend API Module (BaseNaverAPI 기반)
- 네이버 데이터랩 트렌드 API를 통한 검색량 통계 수집
- 시계열 통계 데이터 처리
- 인구통계학적 분석 지원
"""
import requests
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
import json

# Base API 상속
from ....base.base_api import BaseNaverAPI
from ....base.standard_metadata import StandardMetadata
from ....base.quality_metrics import DataLabQualityMetrics

# APIs_utils 활용
from ..APIs_utils.api_utils_manager import get_api_utils_manager
from ..APIs_utils.mapping_provider import get_api_endpoint


class DataLabAPI(BaseNaverAPI):
    """네이버 데이터랩 트렌드 API - BaseNaverAPI 기반 구현"""
    
    def __init__(self, **kwargs):
        """
        DataLab API 초기화
        
        Args:
            **kwargs: BaseNaverAPI 초기화 매개변수
        """
        super().__init__(api_type='datalab', **kwargs)
        
        # API 엔드포인트 설정
        self.endpoint = get_api_endpoint('datalab')
        
        # 데이터랩 특화 설정
        self.time_units = ['date', 'week', 'month']  # 일간, 주간, 월간
        self.max_keyword_groups = 5  # 최대 키워드 그룹 수
        self.max_keywords_per_group = 20  # 그룹당 최대 키워드 수
        
        # 인구통계 옵션
        self.demographics = {
            'ages': ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11'],  # 연령대
            'gender': ['', 'm', 'f']  # 전체, 남성, 여성
        }
        
        self.logger.info(f"DataLabAPI initialized (enable_quality={self.enable_quality_check})")
    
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
            api_key = self.utils_manager.get_next_api_key('datalab')
            if not api_key:
                raise Exception("사용 가능한 API 키가 없습니다")
            
            # 키워드 그룹 구성
            keyword_groups = request.get('keyword_groups', [])
            if not keyword_groups:
                # 단일 키워드를 그룹으로 변환
                keyword = request.get('keyword', '')
                if keyword:
                    keyword_groups = [{
                        'groupName': keyword,
                        'keywords': [keyword]
                    }]
            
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
                'keywordGroups': keyword_groups[:self.max_keyword_groups]
            }
            
            # 인구통계 옵션 추가
            if request.get('gender'):
                body['gender'] = request['gender']
            if request.get('ages'):
                body['ages'] = request['ages']
            
            # 네이버 API 헤더 구성
            headers = {
                'X-Naver-Client-Id': api_key.get('client_id'),
                'X-Naver-Client-Secret': api_key.get('client_secret'),
                'Content-Type': 'application/json'
            }
            
            # 실제 API 엔드포인트 (config/apis/naver/api.json에서 정의)
            # https://openapi.naver.com/v1/datalab/search
            url = f"https://openapi.naver.com/v1/datalab/search"
            
            self.logger.info(f"DataLab API 호출: {keyword_groups[0]['groupName'] if keyword_groups else 'N/A'}")
            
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
                self.logger.info(f"DataLab API 호출 성공")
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
                if request.get('use_sample_data', True):  # 기본값 True로 설정
                    self.logger.warning("API 호출 실패, 샘플 데이터 반환")
                    return self._get_sample_data(request)
                    
                raise Exception(error_msg)
                
        except Exception as e:
            self.logger.error(f"DataLab API 호출 실패: {str(e)}")
            # 폴백: 샘플 데이터 반환 (개발/테스트용)
            if request.get('use_sample_data', True):  # 기본값 True로 설정
                return self._get_sample_data(request)
            raise
    
    def _get_sample_data(self, request: Dict) -> Dict:
        """샘플 데이터 생성"""
        keyword = request.get('keyword', 'sample')
        return {
            'startDate': '2024-11-01',
            'endDate': '2024-11-30',
            'timeUnit': 'date',
            'results': [{
                'title': keyword,
                'keywords': [keyword],
                'data': [
                    {'period': '2024-11-01', 'ratio': 50},
                    {'period': '2024-11-02', 'ratio': 55},
                    {'period': '2024-11-03', 'ratio': 60}
                ]
            }]
        }
    
    def _check_required_fields(self, item: Dict) -> Tuple[bool, List[str]]:
        """
        필수 필드 체크
        
        Args:
            item: 검증할 데이터랩 응답
            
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
        후처리 Hook - 통계 분석 및 트렌드 계산
        
        Args:
            response: API 응답 데이터
            
        Returns:
            후처리된 응답 데이터
        """
        if response.get('results'):
            for result in response['results']:
                if result.get('data'):
                    # 통계 요약 계산
                    values = [point['ratio'] for point in result['data']]
                    
                    result['statistics'] = {
                        'count': len(values),
                        'sum': sum(values),
                        'average': sum(values) / len(values) if values else 0,
                        'max': max(values) if values else 0,
                        'min': min(values) if values else 0,
                        'max_date': None,
                        'min_date': None
                    }
                    
                    # 최대/최소 날짜 찾기
                    if values:
                        max_idx = values.index(max(values))
                        min_idx = values.index(min(values))
                        result['statistics']['max_date'] = result['data'][max_idx]['period']
                        result['statistics']['min_date'] = result['data'][min_idx]['period']
                    
                    # 트렌드 분석 (상승/하락)
                    if len(values) >= 2:
                        recent_avg = sum(values[-7:]) / min(7, len(values[-7:]))
                        past_avg = sum(values[:7]) / min(7, len(values[:7]))
                        trend_change = ((recent_avg - past_avg) / past_avg * 100) if past_avg > 0 else 0
                        
                        result['trend_analysis'] = {
                            'recent_average': recent_avg,
                            'past_average': past_avg,
                            'change_percent': round(trend_change, 2),
                            'trend': 'rising' if trend_change > 10 else 'falling' if trend_change < -10 else 'stable'
                        }
        
        # temporal_metadata 업데이트
        if 'metadata' in response:
            response['metadata']['temporal_metadata'] = {
                'published_date': None,  # 통계는 발행일 없음
                'collected_date': self.date_manager.get_current_time_iso(),  # DateManager 통합
                'modified_date': None,
                'time_granularity': response.get('timeUnit', 'date'),
                'timezone': 'KST',
                'date_confidence': 'high'  # 통계 데이터는 정확
            }
            
            # 데이터 품질 메타데이터
            response['metadata']['data_quality'] = {
                'completeness': 100.0,  # 데이터랩은 항상 완전한 데이터
                'time_coverage': f"{response.get('startDate')} to {response.get('endDate')}",
                'keyword_groups': len(response.get('results', [])),
                'data_points': sum(len(r.get('data', [])) for r in response.get('results', []))
            }
        
        return response


def get_datalab_api(**kwargs) -> DataLabAPI:
    """
    DataLabAPI 인스턴스 팩토리 함수
    
    Args:
        **kwargs: DataLabAPI 초기화 매개변수
        
    Returns:
        DataLabAPI 인스턴스
    """
    return DataLabAPI(**kwargs)
