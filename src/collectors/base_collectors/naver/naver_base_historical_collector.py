"""
네이버 과거 데이터 수집용 Historical Collector

작성일: 2025-07-28
목적: 과거 데이터 수집을 위한 전용 Collector
특징:
  - BaseCollector를 상속받아 기능 재사용
  - HistoricalAPIManager를 사용하여 날짜 강제
  - 저장 경로를 historical로 변경
"""

import os
from typing import Dict, Optional
from datetime import datetime

# 기본 수집기 상속
from .naver_base_collector import NaverBaseCollector

# Historical API Manager 사용
from .modules.apis.historical_api_manager import HistoricalAPIManager

# 로깅
from utils.common.logging_utils import get_logger


class NaverBaseHistoricalCollector(NaverBaseCollector):
    """
    과거 데이터 수집을 위한 Historical Collector
    
    BaseCollector의 모든 기능을 상속받되:
    1. HistoricalAPIManager 사용
    2. 저장 경로를 historical로 변경
    3. 날짜 폴더 형식 변경 (2025-07-28 → 2023)
    """
    
    def __init__(self):
        """Historical Collector 초기화"""
        # 부모 클래스 초기화
        super().__init__()
        
        # API Manager를 Historical로 교체
        self.api_manager = HistoricalAPIManager()
        
        # 로거 재설정
        self.logger = get_logger(self.__class__.__name__)
        self.logger.info("NaverBaseHistoricalCollector 초기화 완료")
        
    def _get_save_path(self, keyword: str, api_module: str) -> str:
        """
        저장 경로 생성 (오버라이드)
        
        기존: data/raw/naver/basic/trend/2025-07-28/
        변경: data/raw/naver/historical/timeseries/trend/2023/
              또는 data/raw/naver/historical/snapshot/blog/2023/
        
        Args:
            keyword: 검색 키워드
            api_module: API 모듈명
            
        Returns:
            저장 경로
        """
        # 환경변수에서 연도 추출
        start_date = os.getenv('HISTORICAL_FORCE_START_DATE', '')
        if start_date:
            year = start_date.split('-')[0]  # 2023-01-01 → 2023
        else:
            year = str(datetime.now().year)
            
        # historical 경로 생성
        # PathManager가 경로를 잘못 반환하므로 직접 구성
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
        historical_path = os.path.join(project_root, 'data', 'raw', 'naver', 'historical')
        
        # 시계열/스냅샷 구분
        timeseries_modules = ['trend', 'datalab', 'shopping_insight']
        if api_module in timeseries_modules:
            # historical/timeseries/trend/2023/
            save_path = os.path.join(historical_path, 'timeseries', api_module, year)
        else:
            # historical/snapshot/blog/2023/
            save_path = os.path.join(historical_path, 'snapshot', api_module, year)
        
        # 디렉토리 생성
        os.makedirs(save_path, exist_ok=True)
        
        return save_path
        
    def _save_result(self, result: Dict, keyword: str, api_module: str) -> None:
        """
        결과 저장 (오버라이드)
        
        파일명 형식 변경:
        기존: 20250728_161807_naver_trend_digital.json
        변경: 20230101_20231231_naver_trend_digital.json
        
        Args:
            result: 저장할 데이터
            keyword: 검색 키워드
            api_module: API 모듈명
        """
        try:
            # 저장 경로 가져오기
            save_path = self._get_save_path(keyword, api_module)
            
            # 날짜 범위 가져오기
            start_date = os.getenv('HISTORICAL_FORCE_START_DATE', '')
            end_date = os.getenv('HISTORICAL_FORCE_END_DATE', '')
            
            if start_date and end_date:
                # 날짜에서 - 제거 (2023-01-01 → 20230101)
                start_str = start_date.replace('-', '')
                end_str = end_date.replace('-', '')
                date_prefix = f"{start_str}_{end_str}"
            else:
                # 환경변수가 없으면 현재 시간 사용
                date_prefix = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # 파일명 생성
            # === 2025-07-28 특수문자 처리 추가 ===
            # Windows 파일명에 사용할 수 없는 문자 치환
            safe_keyword = keyword.replace(" ", "_").replace("/", "_").replace("\\", "_")
            safe_keyword = safe_keyword.replace(":", "_").replace("*", "_").replace("?", "_")
            safe_keyword = safe_keyword.replace('"', "_").replace("<", "_").replace(">", "_").replace("|", "_")
            # === 특수문자 처리 끝 ===
            
            filename = f"{date_prefix}_naver_{api_module}_{safe_keyword}.json"
            filepath = os.path.join(save_path, filename)
            
            # 메타데이터 추가 (강화 버전)
            self._add_metadata(result, api_module, keyword, safe_keyword, filepath, start_date, end_date)
            
            # JSON 파일로 저장
            import json
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
                
            self.logger.info(f"Historical 데이터 저장 완료: {filepath}")
            
        except Exception as e:
            self.logger.error(f"Historical 데이터 저장 실패: {str(e)}")
            raise
            
    def collect_by_keyword(self, keyword: str, options: Optional[Dict] = None) -> Dict:
        """
        키워드별 수집 (부모 메서드 호출 전 모듈 필터링)
        
        ⚠️ 2025-07-29: 스냅샷 모듈 Historical 수집 중단 
        - 시계열 데이터만 Historical 수집: trend, datalab, shopping_insight
        - 스냅샷 데이터는 Historical 수집 안함: blog, news, shopping, web, category, integrated
        
        환경변수가 설정되어 있어야 과거 날짜로 수집됨
        """
        # 환경변수 확인
        start_date = os.getenv('HISTORICAL_FORCE_START_DATE')
        end_date = os.getenv('HISTORICAL_FORCE_END_DATE')
        
        if not (start_date and end_date):
            self.logger.warning("환경변수가 설정되지 않음. 현재 날짜로 수집될 수 있습니다.")
            self.logger.info("설정 필요: HISTORICAL_FORCE_START_DATE, HISTORICAL_FORCE_END_DATE")
        else:
            self.logger.info(f"Historical 수집 기간: {start_date} ~ {end_date}")
        
        # === 2025-07-29: 스냅샷 모듈 수집 중단 ===
        # 시계열 데이터만 Historical 수집
        timeseries_modules = ['trend', 'datalab', 'shopping_insight']
        
        # 스냅샷 모듈들 (재활성화 시 주석 해제)
        # snapshot_modules = ['blog', 'news', 'shopping', 'web', 'category', 'integrated']
        
        self.logger.info(f"Historical 수집 제한: 시계열 모듈만 수집 ({timeseries_modules})")
        self.logger.info("스냅샷 모듈 수집 중단됨 (blog, news, shopping, web, category, integrated)")
        self.logger.info("재활성화 방법: _collect_timeseries_only = False로 변경")
        
        # 🔧 임시로 collector config를 덮어써서 시계열 모듈만 사용
        original_get_collector_config = self.path_manager.get_collector_config
        
        def filtered_get_collector_config(platform, collector_type):
            config = original_get_collector_config(platform, collector_type)
            if config and 'paths' in config:
                # 시계열 모듈만 남기도록 필터링
                config['paths'] = [module for module in config['paths'] if module in timeseries_modules]
                self.logger.info(f"필터링된 모듈: {config['paths']}")
            return config
        
        # 임시로 메서드 교체
        self.path_manager.get_collector_config = filtered_get_collector_config
        
        try:
            # 부모 클래스의 collect_by_keyword 호출
            result = super().collect_by_keyword(keyword, options)
        finally:
            # 원래 메서드로 복원
            self.path_manager.get_collector_config = original_get_collector_config
        
        return result
    
    def _add_metadata(self, data: Dict, api_module: str, keyword: str, 
                     safe_keyword: str, filepath: str, start_date: str, end_date: str) -> None:
        """
        Historical 메타데이터 추가 (강화 버전)
        
        Args:
            data: 메타데이터를 추가할 데이터
            api_module: API 모듈명
            keyword: 원본 키워드
            safe_keyword: 파일명용 안전한 키워드
            filepath: 저장 파일 경로
            start_date: 시작 날짜
            end_date: 종료 날짜
        """
        if not data:
            return
            
        # 기본 메타데이터
        data['metadata'] = data.get('metadata', {})
        data['metadata'].update({
            'collection_type': 'historical',
            'date_range': {
                'start': start_date,
                'end': end_date
            },
            'file_path': filepath,
            'api_module': api_module,
            'keyword': keyword,
            'safe_keyword': safe_keyword,
            'collected_at': datetime.now().isoformat()
        })
        
        # 데이터 특성 명시
        timeseries_modules = ['trend', 'datalab', 'shopping_insight']
        snapshot_modules = ['blog', 'news', 'web', 'shopping']
        
        data['metadata']['data_characteristics'] = {
            'data_type': 'timeseries' if api_module in timeseries_modules else 'snapshot',
            'time_series_capable': api_module in timeseries_modules,
            'actual_data_period': start_date if api_module in timeseries_modules else 'mixed_dates',
            'snapshot_date': datetime.now().strftime('%Y-%m-%d') if api_module in snapshot_modules else None
        }
        
        # 스냅샷 데이터에 대한 사용 가이드
        if api_module in snapshot_modules:
            data['metadata']['usage_guide'] = {
                'suitable_for': [
                    'content_longevity_analysis',
                    'seo_ranking_tracking',
                    'competitor_monitoring',
                    'content_lifespan_tracking'
                ],
                'not_suitable_for': [
                    'trend_analysis',
                    'seasonal_pattern_detection',
                    'historical_comparison',
                    'time_series_analysis'
                ],
                'warnings': [
                    f"이 데이터는 {datetime.now().strftime('%Y-%m-%d')}에 수집된 현재 검색 결과입니다",
                    "요청한 과거 날짜의 데이터가 아닙니다",
                    "시계열 분석에 사용하지 마세요"
                ]
            }
        else:
            # 시계열 데이터에 대한 사용 가이드
            data['metadata']['usage_guide'] = {
                'suitable_for': [
                    'trend_analysis',
                    'seasonal_pattern_detection',
                    'historical_comparison',
                    'time_series_analysis',
                    'growth_rate_calculation'
                ],
                'not_suitable_for': [],
                'notes': [
                    f"실제 {start_date} ~ {end_date} 기간의 데이터입니다",
                    "시계열 분석에 적합합니다"
                ]
            }
