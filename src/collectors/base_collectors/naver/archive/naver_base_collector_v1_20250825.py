"""
네이버 기본 수집기 (Naver Base Collector)

이 모듈은 네이버 플랫폼에서 키워드, 카테고리, 트렌드 등의 데이터를 수집하는
기본 수집기를 구현합니다.

---------------------------------------------------
# 구현 모듈 핵심 특징

1. 직접적인 매니저 구조:
   - 중재자 패턴을 사용하지 않고 NaverCollector가 각 매니저를 직접 호출
   - API 매니저, 카테고리 매니저, 매핑 매니저 간의 직접적인 통신
   - 코드 흐름이 명확하고 추적이 용이함

2. 캐시 매니저의 역할과 위치:
   - 각 매니저가 자신만의 전용 캐시 메커니즘 보유
   - NaverCategoryManager는 자체 NaverCacheManager 사용
   - MappingManager도 자체 캐싱 로직 보유
   - 기본 수집기 자체는 캐시 매니저를 직접 사용하지 않음

3. 저장 구조:
   - paths.json에 정의된 경로 구조 준수
   - shopping, blog, trend, shopping_insight, category, integrated 경로에 데이터 저장
   - 경로 관리는 PathManager를 통해 일관되게 처리

4. API 매니저 구조:
   - 개별 API 클라이언트 관리 및 재사용성 향상
   - API 호출, 오류 처리, 재시도 로직 중앙화
   - 다양한 API 엔드포인트에 대한 일관된 인터페이스 제공

5. 데이터 흐름:
   - 데이터 수집(API 호출) → 데이터 처리(매핑/카테고리 연결) → 데이터 저장
   - 각 단계별 명확한 책임 분리
   - 결과 메타데이터 추가로 추적성 향상

---------------------------------------------------
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Optional

from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager
from utils.common.config_loader import load_config

# 매니저 클래스 임포트
from .modules.apis.naver_api_manager import NaverAPIManager
from .modules.category.naver_category_manager import NaverCategoryManager
from .modules.mapping.mapping_manager import MappingManager

# API 클라이언트 임포트
from .modules.apis.naver_integrated_api import NaverIntegratedAPI

class NaverBaseCollector:
    """네이버 기본 수집기 클래스.
    
    모든 네이버 데이터 수집 작업의 중앙 접점으로, API 호출, 카테고리 관리,
    매핑 등의 기능을 통합적으로 관리합니다.
    
    주요 특징:
    1. 중재자 패턴을 사용하지 않고 각 매니저 직접 호출
    2. 높은 수준의 인터페이스 제공 (키워드/카테고리 기반 검색, 트렌드 분석 등)
    3. paths.json에 정의된 경로 구조에 따라 데이터 저장
    """
    
    def __init__(self):
        """네이버 수집기 초기화.
        
        각 매니저(API, 카테고리, 매핑)를 초기화하고 설정을 로드합니다.
        각 매니저는 자체 캐싱 메커니즘을 가지고 있습니다.
        """
        # 로거 초기화
        self.logger = get_logger(__name__)
        self.logger.info("네이버 수집기 초기화 중...")
        
        # 경로 관리자 초기화
        self.path_manager = get_path_manager()
        
        # API 설정 로드
        self.config = self._load_config()
        
        # 필요한 매니저 초기화 - 명확한 책임 분리
        # NaverBaseCollector는 조정자 역할만 수행
        self.api_manager = NaverAPIManager()          # 순수 API 호출 담당
        self.category_manager = NaverCategoryManager()  # 카테고리 + 캐시 관리
        self.mapping_manager = MappingManager()       # 키워드-카테고리 매핑 관리
        
        # 통합 API 초기화 - collector 전달
        self.integrated_api = NaverIntegratedAPI(collector=self)
        
        # 수집기 메타데이터 설정
        collector_config = self.path_manager.get_collector_config('naver', 'basic')
        self.collector_id = collector_config.get('collector_id', 'naver_basic_collector')
        self.collector_version = collector_config.get('collector_version', '1.0.0')
        
        self.logger.info(f"네이버 수집기 초기화 완료 (ID: {self.collector_id}, 버전: {self.collector_version})")
    
    def _load_config(self) -> Dict:
        """설정 파일 로드.
        
        paths.json에 정의된 경로 구조를 따라 API 설정을 로드합니다.
        """
        config_path = self.path_manager.get_config_path('apis', 'naver', 'api.json')
        return load_config(config_path)
    
    def collect_by_keyword(self, keyword: str, options: Optional[Dict] = None) -> Dict:
        """키워드 기반 모든 API 모듈 데이터 수집.
        
        모든 API 모듈(shopping, blog, trend, shopping_insight, category, integrated)에서
        자동으로 데이터를 수집하고 각각의 날짜 폴더에 저장합니다.
        
        데이터 흐름:
        1. 카테고리 정보 조회 (카테고리 매니저)
        2. 매핑 정보 조회 (매핑 매니저)
        3. 검색 옵션 최적화 (내부 함수)
        4. 모든 API 모듈에서 순차적 데이터 수집
        5. 각 모듈별 결과 메타데이터 추가
        6. 각 모듈별 데이터 저장 (날짜 폴더 구조)
        
        Args:
            keyword: 검색 키워드
            options: 검색 옵션 (선택 사항)
            
        Returns:
            모든 모듈의 수집 결과 및 상태 정보
        """
        self.logger.info(f"키워드 '{keyword}' 전체 모듈 데이터 수집 시작")
        options = options or {}
        
        # 수집기 설정에서 지원하는 모든 API 모듈 가져오기
        collector_config = self.path_manager.get_collector_config('naver', 'basic')
        api_modules = collector_config.get('paths', ['shopping', 'blog', 'datalab', 'trend', 'news', 'shopping_insight', 'category', 'web'])
        
        # 결과 저장 변수
        results = {}
        success_count = 0
        failure_count = 0
        error_details = {}
        
        self.logger.info(f"수집 대상 API 모듈: {api_modules} ({len(api_modules)}개)")
        
        try:
            # 1. 공통 정보 조회 (모든 모듈에서 재사용)
            try:
                categories_result = self.category_manager.search_categories(keyword)
                self.logger.info(f"카테고리 검색 결과: {categories_result}, 타입: {type(categories_result)}")
                
                # 카테고리 결과 처리 - 실제로 활용!
                if isinstance(categories_result, list):
                    categories = categories_result
                    self.logger.info(f"키워드 '{keyword}'에 대한 {len(categories)}개 카테고리 발견")
                    
                    # 상위 3개 카테고리 로깅
                    for idx, cat in enumerate(categories[:3]):
                        cat_id = cat.get("id") or cat.get("category_id")
                        cat_name = cat.get("name") or cat.get("category_name")
                        confidence = cat.get("confidence", 0)
                        self.logger.info(f"  [{idx+1}] {cat_name} (ID: {cat_id}, 신뢰도: {confidence:.2f})")
                else:
                    categories = []
                    self.logger.warning(f"카테고리 검색 결과가 리스트가 아님: {type(categories_result)}")
                    
            except Exception as e:
                self.logger.error(f"카테고리 검색 실패: {e}")
                categories = []
            
            # 2. 키워드 관련 매핑 정보 조회
            try:
                mappings = self.mapping_manager.get_keyword_mapping(keyword)
                self.logger.info(f"매핑 정보 조회 성공: {keyword}")
            except Exception as e:
                self.logger.warning(f"매핑 정보 조회 실패: {e}")
                mappings = {}
            
            # 3. 검색 설정 최적화 (매핑 + 카테고리 정보 기반)
            base_search_options = self._optimize_search_options(keyword, categories, mappings, options)
            
            # 4. 모든 API 모듈에서 순차적으로 데이터 수집
            for api_module in api_modules:
                module_start_time = datetime.now()
                self.logger.info(f"[시작] {api_module} 모듈 데이터 수집 시작...")
                
                try:
                    # 모듈별 데이터 수집
                    module_result = self._collect_single_module(keyword, api_module, base_search_options, categories, mappings)
                    
                    # 성공 결과 저장
                    results[api_module] = {
                        "status": "success",
                        "data": module_result,
                        "collection_time": (datetime.now() - module_start_time).total_seconds()
                    }
                    success_count += 1
                    
                    self.logger.info(f"[완료] {api_module} 모듈 수집 성공 (소요시간: {results[api_module]['collection_time']:.2f}초)")
                    
                except Exception as e:
                    # 실패 결과 저장
                    results[api_module] = {
                        "status": "failed",
                        "error": str(e),
                        "collection_time": (datetime.now() - module_start_time).total_seconds()
                    }
                    failure_count += 1
                    error_details[api_module] = str(e)
                    
                    self.logger.error(f"[실패] {api_module} 모듈 수집 실패: {e}")
            
            # 5. 최종 결과 구성
            overall_status = self._determine_overall_status(success_count, failure_count, len(api_modules))
            
            final_result = {
                "keyword": keyword,
                "timestamp": self._get_current_timestamp(),
                "collector_info": {
                    "collector_id": self.collector_id,
                    "collector_version": self.collector_version
                },
                "summary": {
                    "total_modules": len(api_modules),
                    "success_count": success_count,
                    "failure_count": failure_count,
                    "overall_status": overall_status
                },
                "modules": api_modules,
                "results": results,
                "error_details": error_details if error_details else None
            }
            
            # 6. 최종 결과 로깅
            self._log_collection_summary(keyword, final_result)
            
            return final_result
            
        except Exception as e:
            self.logger.error(f"키워드 '{keyword}' 전체 수집 프로세스 실패: {str(e)}")
            # 전체 실패 시에도 구조화된 결과 반환
            return {
                "keyword": keyword,
                "timestamp": self._get_current_timestamp(),
                "summary": {
                    "total_modules": len(api_modules),
                    "success_count": 0,
                    "failure_count": len(api_modules),
                    "overall_status": "failed"
                },
                "error": str(e),
                "results": {}
            }
    
    def collect_by_category(self, category_id: str, options: Optional[Dict] = None) -> Dict:
        """카테고리 기반 데이터 수집.
        
        카테고리 ID를 기반으로 해당 카테고리의 데이터를 수집합니다.
        카테고리 매니저는 자체 캐시를 사용하여 반복적인 카테고리 정보 조회를 최적화합니다.
        
        Args:
            category_id: 카테고리 ID
            options: 검색 옵션 (선택 사항)
            
        Returns:
            수집된 데이터
        """
        self.logger.info(f"카테고리 '{category_id}' 데이터 수집 시작")
        options = options or {}
        
        try:
            # 1. 카테고리 정보 조회
            category_info = self.category_manager.get_category_by_id(category_id)
            if not category_info:
                raise ValueError(f"카테고리 ID '{category_id}'를 찾을 수 없습니다")
            
            # 2. 카테고리 관련 매핑 정보 조회
            mappings = self.mapping_manager.get_category_mapping(category_id)
            
            # 3. 검색 설정 최적화
            search_options = self._optimize_category_search_options(
                category_id, category_info, mappings, options
            )
            
            # 4. API를 통한 데이터 수집
            api_data = self.api_manager.collect_data_by_category(
                category_id=category_id,
                category_info=category_info,
                mappings=mappings,
                options=search_options
            )
            
            # 5. 결과 후처리 및 메타데이터 추가
            result = self._enrich_category_result_with_metadata(
                api_data, category_id, category_info, mappings
            )
            
            # 6. 데이터 저장
            self._save_result(result, category_info.get("name", category_id), "category")
            
            self.logger.info(f"카테고리 '{category_id}' 데이터 수집 완료")
            return result
            
        except Exception as e:
            self.logger.error(f"카테고리 '{category_id}' 데이터 수집 실패: {str(e)}")
            raise
    
    def update_categories(self, force_refresh: bool = False) -> bool:
        """카테고리 정보 업데이트.
        
        카테고리 매니저를 통해 카테고리 정보를 업데이트하고,
        성공 시 매핑 캐시도 함께 갱신합니다.
        
        Args:
            force_refresh: 강제 갱신 여부
            
        Returns:
            성공 여부
        """
        self.logger.info("카테고리 정보 업데이트 시작")
        
        try:
            # 카테고리 매니저를 통한 업데이트
            result = self.category_manager.update_categories(force_refresh=force_refresh)
            
            # 매핑 캐시 갱신
            if result:
                self.mapping_manager.invalidate_mapping_cache("category")
                
            self.logger.info("카테고리 정보 업데이트 완료")
            return result
            
        except Exception as e:
            self.logger.error(f"카테고리 정보 업데이트 실패: {str(e)}")
            raise
    
    def get_related_keywords(self, keyword: str, limit: int = 10) -> List[str]:
        """관련 키워드 조회.
        
        쇼핑 인사이트 API를 통해 주어진 키워드의 관련 키워드를 조회합니다.
        결과는 shopping_insight 경로에 저장됩니다.
        
        Args:
            keyword: 기준 키워드
            limit: 최대 결과 수
            
        Returns:
            관련 키워드 목록
        """
        self.logger.info(f"키워드 '{keyword}'의 관련 키워드 조회 시작")
        
        try:
            # API 매니저를 통한 관련 키워드 조회
            related_keywords = self.api_manager.get_related_keywords(
                keyword=keyword,
                limit=limit
            )
            
            # 결과 저장
            result = {
                "keyword": keyword,
                "related_keywords": related_keywords,
                "timestamp": self._get_current_timestamp(),
                "collector_id": self.collector_id,
                "collector_version": self.collector_version
            }
            
            self._save_result(result, keyword, "shopping_insight")
            
            self.logger.info(f"키워드 '{keyword}'의 관련 키워드 조회 완료, {len(related_keywords)}개 결과")
            return related_keywords
            
        except Exception as e:
            self.logger.error(f"키워드 '{keyword}'의 관련 키워드 조회 실패: {str(e)}")
            raise
            
    def analyze_keyword_trends(self, keyword: str, timeframe: str = "month", options: Optional[Dict] = None) -> Dict:
        """키워드 트렌드 분석.
        
        특정 키워드의 시간에 따른 트렌드 데이터를 수집하고 분석합니다.
        인구통계 정보를 활용하여 타겟층별 트렌드도 분석합니다.
        
        Args:
            keyword: 분석 키워드
            timeframe: 분석 기간 (day, week, month, year)
            options: 분석 옵션 (선택 사항)
        
        Returns:
            트렌드 분석 결과
        """
        self.logger.info(f"키워드 '{keyword}' 트렌드 분석 시작")
        options = options or {}
        
        try:
            # 1. 인구통계 정보 조회
            demographics = self.mapping_manager.get_keyword_mapping(keyword).get("demographics", {})
            
            # 2. 트렌드 API 클라이언트를 통한 데이터 수집
            trend_client = self.api_manager.get_api_client("trend")
            trend_data = trend_client.get_keyword_trend(
                keyword=keyword,
                timeframe=timeframe,
                demographics=demographics,
                options=options
            )
            
            # 3. 결과 구성
            result = {
                "keyword": keyword,
                "timeframe": timeframe,
                "demographics": demographics,
                "trend_data": trend_data,
                "timestamp": self._get_current_timestamp(),
                "collector_id": self.collector_id,
                "collector_version": self.collector_version
            }
            
            # 4. 결과 저장
            self._save_result(result, keyword, "trend")
            
            self.logger.info(f"키워드 '{keyword}' 트렌드 분석 완료")
            return result
            
        except Exception as e:
            self.logger.error(f"키워드 '{keyword}' 트렌드 분석 실패: {str(e)}")
            raise
    
    
    def _optimize_search_options(self, keyword: str, categories: List[Dict], mappings: Dict, options: Dict) -> Dict:
        """검색 옵션 최적화.
        
        카테고리 정보와 매핑 정보를 기반으로 검색 옵션을 최적화합니다.
        이를 통해 더 관련성 높은 검색 결과를 얻을 수 있습니다.
        
        Args:
            keyword: 검색 키워드
            categories: 관련 카테고리 목록
            mappings: 매핑 정보
            options: 원본 검색 옵션
        
        Returns:
            최적화된 검색 옵션
        """
        optimized = options.copy()
        
        # 카테고리 기반 최적화
        if categories and len(categories) > 0:
            # 가장 관련성 높은 카테고리 기준으로 설정
            top_category = categories[0]
            category_id = top_category.get("id") or top_category.get("category_id")
            
            # 카테고리 ID를 검색 옵션에 추가
            optimized["category_id"] = category_id
            optimized["category_name"] = top_category.get("name") or top_category.get("category_name")
            
            # 카테고리별 최적 정렬 방식 적용
            category_metadata = top_category.get("metadata", {})
            if "recommended_sort" in category_metadata:
                optimized["sort"] = category_metadata["recommended_sort"]
            
            # 카테고리 신뢰도 추가
            optimized["category_confidence"] = top_category.get("confidence", 0.0)
        
        # 매핑 정보 기반 최적화
        if mappings:
            # 가격 범위 적용
            price_range = mappings.get("price_range", {})
            if price_range:
                min_price = price_range.get("min")
                max_price = price_range.get("max")
                
                if min_price is not None:
                    optimized["min_price"] = min_price
                
                if max_price is not None:
                    optimized["max_price"] = max_price
            
            # 인구통계 정보 적용
            demographics = mappings.get("demographics", {})
            if demographics:
                if "age_group" in demographics:
                    optimized["age_group"] = demographics["age_group"]
                
                if "gender" in demographics:
                    optimized["gender"] = demographics["gender"]
                
                if "region" in demographics:
                    optimized["region"] = demographics["region"]
            
            # 검색 설정 적용 (새로 추가!)
            search_settings = mappings.get("search_settings", {})
            if search_settings:
                # 필터링 옵션
                if "filter_options" in search_settings:
                    optimized["filters"] = search_settings["filter_options"]
                
                # 제외 키워드
                if "exclude_keywords" in search_settings:
                    optimized["exclude"] = search_settings["exclude_keywords"]
                
                # 우선순위 키워드
                if "priority_keywords" in search_settings:
                    optimized["priority"] = search_settings["priority_keywords"]
        
        return optimized
        
    def _collect_single_module(self, keyword: str, api_module: str, search_options: Dict, categories: List[Dict], mappings: Dict) -> Dict:
        """단일 API 모듈에서 데이터 수집.
        
        명확한 책임 분리:
        1. NaverAPIManager: 순수 API 호출만 담당
        2. NaverBaseCollector: 결과 후처리 및 저장 담당
        3. ShoppingInsightAPI: 실제 인사이트 데이터 수집 담당
        
        Args:
            keyword: 검색 키워드
            api_module: API 모듈명 (shopping, blog, trend 등)
            search_options: 검색 옵션
            categories: 카테고리 정보
            mappings: 매핑 정보
            
        Returns:
            수집된 데이터
        """
        # API 모듈에 따른 서비스 타입 매핑
        service_mapping = {
            'shopping': 'shop',
            'blog': 'blog', 
            'datalab': 'datalab',  # DataLab API 추가
            'trend': 'trend',  # 트렌드는 DataLab Trend API 사용
            'news': 'news',  # News API 추가
            'shopping_insight': 'shopping_insight',  # 실제 쇼핑 인사이트 API 사용
            'category': 'category',  # 카테고리는 카테고리 전용 로직 사용
            'web': 'web',  # 웹 검색은 웹 검색 사용
            'integrated': 'integrated'  # 통합은 진짜 통합 기능 사용
        }
        
        service_type = service_mapping.get(api_module, 'web')
        
        # API를 통한 데이터 수집
        if service_type == 'shopping_insight':
            # 실제 쇼핑 인사이트 API 사용
            api_data = self._collect_shopping_insight_data(keyword, search_options, categories, mappings)
        elif service_type == 'trend':
            # DataLab Trend API 직접 사용
            api_data = self._collect_trend_data(keyword, search_options, categories, mappings)
        elif service_type == 'category':
            # 카테고리 전용 로직 사용
            api_data = self._collect_category_data(keyword, search_options, categories, mappings)
        elif service_type == 'integrated':
            # 통합 API 사용 - integrated_api 인스턴스 사용
            api_data = self.integrated_api.collect_integrated_data(
                keyword=keyword,
                options={
                    'include_sources': ['blog', 'shopping', 'trend', 'shopping_insight', 'category', 'web'],
                    'max_results_per_source': search_options.get("display", 10),
                    'enable_deduplication': True,
                    'enable_normalization': True
                }
            )
        else:
            # 개별 API 모듈 사용
            # Blog, Shopping, Web API에는 카테고리/매핑 정보 전달
            if service_type in ['blog', 'shop', 'web']:
                # 카테고리/매핑 정보와 함께 API 호출
                api_data = self.api_manager.search(
                    query=keyword,
                    service=service_type,
                    categories=categories,      # 카테고리 정보 전달
                    mappings=mappings,         # 매핑 정보 전달
                    search_options=search_options,  # 최적화된 옵션 전달
                    display=search_options.get("display", 100),
                    start=search_options.get("start", 1),
                    sort=search_options.get("sort", "sim")
                )
            else:
                # 기타 API는 기존 방식 유지
                api_data = self.api_manager.search(
                    query=keyword,
                    service=service_type,
                    display=search_options.get("display", 100),
                    start=search_options.get("start", 1),
                    sort=search_options.get("sort", "sim")
                )
        
        # NaverBaseCollector에서 결과 후처리 및 메타데이터 추가
        result = self._enrich_result_with_metadata(
            api_data, keyword, categories, mappings
        )
        
        # 모듈별 추가 메타데이터
        result["api_module"] = api_module
        result["service_type"] = service_type
        
        # 데이터 저장 (NaverBaseCollector 책임)
        self._save_result(result, keyword, api_module)
        
        return result
    
    def _collect_trend_data(self, keyword: str, search_options: Dict, categories: List[Dict], mappings: Dict) -> Dict:
        """트렌드 데이터 수집.
        
        실제 NaverTrendAPI를 사용하여 DataLab Trend 데이터를 수집합니다.
        Shopping Insight Enhanced와 통합된 향상된 트렌드 분석을 제공합니다.
        
        Args:
            keyword: 검색 키워드
            search_options: 검색 옵션
            categories: 카테고리 정보
            mappings: 매핑 정보
            
        Returns:
            향상된 트렌드 데이터 (Shopping Insight Enhanced 포함)
        """
        try:
            # NaverTrendAPI 임포트
            from .modules.apis.naver_trend_api import NaverTrendAPI
            
            # 트렌드 API 인스턴스 생성
            trend_api = NaverTrendAPI()
            
            self.logger.info(f"향상된 트렌드 데이터 수집 시작: '{keyword}'")
            
            # 트렌드 파라미터 구성 - collect_data 사용으로 Shopping Insight Enhanced 자동 적용
            trend_params = {
                "keywords": keyword,
                "start_date": search_options.get("start_date", "2025-04-28"),
                "end_date": search_options.get("end_date", "2025-05-28"),
                "time_unit": search_options.get("time_unit", "week"),
                "device": search_options.get("device", "pc"),
                "gender": search_options.get("gender", ""),
                "ages": ["1", "2", "3", "4", "5", "6"],
                "always_use_insight": True,  # Shopping Insight Enhanced 항상 사용
                "merge_strategy": "complement"  # 보완 전략 사용
            }
            
            # collect_data 메서드 사용 - Shopping Insight Enhanced 포함
            trend_data = trend_api.collect_data(trend_params)
            
            # 수집 결과 검증
            if trend_data and trend_data.get('success'):
                # 성공적으로 데이터 수집 (Trend API + Shopping Insight Enhanced)
                collection_method = trend_data.get('collection_method', 'enhanced')
                self.logger.info(f"향상된 트렌드 데이터 수집 성공: {keyword} (방법: {collection_method})")
                
                # 데이터 유형 확인
                has_trend_analysis = bool(trend_data.get('trend_analysis'))
                has_pattern_analysis = bool(trend_data.get('pattern_analysis'))
                has_predictions = bool(trend_data.get('predictions'))
                
                if has_trend_analysis or has_pattern_analysis or has_predictions:
                    self.logger.info(f"Shopping Insight Enhanced 분석 포함 확인됨: 트렌드분석={has_trend_analysis}, 패턴분석={has_pattern_analysis}, 예측={has_predictions}")
                
                return trend_data
            else:
                # 데이터 수집 실패
                self.logger.warning(f"향상된 트렌드 데이터 수집 실패: {keyword}")
                
                # 기본 오류 구조 반환 (하지만 Shopping Insight Enhanced 시도는 완료)
                return {
                    "original_keyword": keyword,
                    "collection_time": datetime.now().isoformat(),
                    "method": "enhanced_failed",
                    "success": False,
                    "error": True,
                    "error_message": trend_data.get('error_message', '향상된 트렌드 데이터 수집 실패'),
                    "attempted_methods": trend_data.get('metadata', {}).get('attempted_methods', ['trend_api', 'shopping_insight_enhanced'])
                }
                
        except Exception as e:
            error_message = str(e)
            if hasattr(e, '__class__'):
                error_type = e.__class__.__name__
                error_message = f"{error_type}: {error_message}"
                
            self.logger.error(f"향상된 트렌드 데이터 수집 중 오류: {error_message}")
            
            return {
                "error": True,
                "error_message": error_message,
                "keyword": keyword,
                "collection_time": datetime.now().isoformat(),
                "method": "enhanced_error",
                "attempted_methods": ["trend_api", "shopping_insight_enhanced"]
            }
    
    def _collect_category_data(self, keyword: str, search_options: Dict, categories: List[Dict], mappings: Dict) -> Dict:
        """카테고리 데이터 수집.
        
        NaverCategoryAPI를 사용하여 카테고리 관련 데이터를 수집합니다.
        
        Args:
            keyword: 검색 키워드
            search_options: 검색 옵션
            categories: 카테고리 정보
            mappings: 매핑 정보
            
        Returns:
            카테고리 데이터
        """
        try:
            # 카테고리 API 임포트
            from .modules.apis.naver_category_api import NaverCategoryAPI
            
            # 카테고리 API 인스턴스 생성 - 카테고리 매니저 주입
            category_api = NaverCategoryAPI(
                category_manager=self.category_manager,  # 카테고리 매니저 주입
                path_manager=self.path_manager
            )
            
            self.logger.info(f"카테고리 데이터 수집 시작: '{keyword}'")
            
            # 카테고리 파라미터 구성
            category_params = {
                "keyword": keyword,  # 키워드 전달 (무시되지만 일관성 위해)
                "level": search_options.get("level", "all"),
                "include_hierarchy": search_options.get("include_hierarchy", False)
            }
            
            # collect_data 메서드 사용
            category_data = category_api.collect_data(category_params)
            
            # 수집 결과 검증
            if category_data and category_data.get('success'):
                # 성공적으로 데이터 수집
                items = category_data.get('items', [])
                total_categories = category_data.get('total_categories', 0)
                
                self.logger.info(f"카테고리 데이터 수집 성공: {keyword} ({total_categories}개 카테고리)")
                
                # 키워드 매칭 추가 (검색 기능)
                matched_categories = []
                if keyword:
                    # 키워드와 관련된 카테고리 필터링
                    keyword_lower = keyword.lower()
                    for item in items:
                        item_name = item.get('name', '').lower()
                        item_keywords = item.get('keywords', [])
                        
                        # 이름에 키워드가 포함되거나 키워드 리스트에 있는 경우
                        if (keyword_lower in item_name or 
                            any(keyword_lower in kw.lower() for kw in item_keywords)):
                            matched_categories.append(item)
                
                # 결과 보강
                category_data['matched_categories'] = matched_categories
                category_data['matched_count'] = len(matched_categories)
                category_data['keyword'] = keyword
                
                return category_data
            else:
                # 데이터 수집 실패
                self.logger.warning(f"카테고리 데이터 수집 실패: {keyword}")
                
                # 기본 오류 구조 반환
                return {
                    "keyword": keyword,
                    "collection_time": datetime.now().isoformat(),
                    "method": "category_api",
                    "success": False,
                    "error": True,
                    "error_message": category_data.get('error_message', '카테고리 데이터 수집 실패'),
                    "items": [],
                    "total_categories": 0
                }
                
        except Exception as e:
            error_message = str(e)
            if hasattr(e, '__class__'):
                error_type = e.__class__.__name__
                error_message = f"{error_type}: {error_message}"
                
            self.logger.error(f"카테고리 데이터 수집 중 오류: {error_message}")
            
            return {
                "error": True,
                "error_message": error_message,
                "keyword": keyword,
                "collection_time": datetime.now().isoformat(),
                "method": "category_api_error",
                "items": [],
                "total_categories": 0
            }
    
    def _collect_shopping_insight_data(self, keyword: str, search_options: Dict, categories: List[Dict], mappings: Dict) -> Dict:
        """쇼핑 인사이트 데이터 수집.
        
        실제 NaverShoppingInsightAPI를 사용하여 진짜 인사이트 데이터를 수집합니다.
        
        Args:
            keyword: 검색 키워드
            search_options: 검색 옵션
            categories: 카테고리 정보 (리스트 형태)
            mappings: 매핑 정보
            
        Returns:
            쇼핑 인사이트 데이터
        """
        try:
            # Enhanced Shopping Insight API 임포트
            from .modules.apis.naver_enhanced_shopping_insight_api import get_enhanced_shopping_insight_api
            
            # Enhanced 쇼핑 인사이트 API 인스턴스 생성
            insight_api = get_enhanced_shopping_insight_api()
            
            # 카테고리 매핑 시도 - categories는 리스트이므로 안전하게 처리
            category_id = None
            category_name = None
            
            # 1순위: 전달받은 카테고리 정보 사용
            if categories and isinstance(categories, list) and len(categories) > 0:
                # 첫 번째 카테고리 사용
                first_category = categories[0]
                if isinstance(first_category, dict):
                    # 카테고리 객체에서 ID 추출
                    category_id = first_category.get("id") or first_category.get("category_id")
                    category_name = first_category.get("name") or first_category.get("category_name")
                    
                    self.logger.info(f"카테고리 정보 사용: {category_name} (ID: {category_id})")
            
            # 2순위: 매핑 정보에서 카테고리 추출
            if not category_id and mappings:
                mapped_categories = mappings.get("categories", [])
                if mapped_categories and len(mapped_categories) > 0:
                    category_id = mapped_categories[0].get("category_id")
                    category_name = mapped_categories[0].get("category_name")
                    self.logger.info(f"매핑에서 카테고리 발견: {category_name} (ID: {category_id})")
            
            # 3순위: 키워드 기반 추정
            if not category_id:
                # 화장품 관련 키워드
                if any(word in keyword for word in ["화장품", "뷰티", "스킨케어", "코스메틱"]):
                    category_id = "50000002"  # 화장품/미용
                    category_name = "화장품/미용"
                # 건강기능식품 관련
                elif any(word in keyword for word in ["건강기능식품", "영양제", "비타민", "홍삼"]):
                    category_id = "50000006"  # 식품
                    category_name = "건강기능식품"
                # 패션 관련
                elif any(word in keyword for word in ["패션", "의류", "옷", "의상"]):
                    category_id = "50000001"  # 패션의류/잡화
                    category_name = "패션의류/잡화"
                # 디지털/가전 관련
                elif any(word in keyword for word in ["노트북", "스마트폰", "가전", "디지털"]):
                    category_id = "50000003"  # 디지털/가전
                    category_name = "디지털/가전"
                else:
                    category_id = "50000000"  # 기본 카테고리
                    category_name = "전체"
                
                self.logger.info(f"키워드 기반 카테고리 추정: {category_name} (ID: {category_id})")
            
            # 매핑 정보에서 고급 파라미터 추출
            demographics = mappings.get("demographics", {})
            
            # 성별 처리 (매핑 정보 우선, 없으면 search_options 사용)
            gender = demographics.get("gender", search_options.get("gender", ""))
            
            # 연령대 처리 (매핑 정보 우선, 없으면 search_options 사용)
            age_groups = demographics.get("age_groups", search_options.get("ages", []))
            if isinstance(age_groups, str):
                # "20-30대" 형식을 ["20", "30"]으로 변환
                age_groups = [age.strip().replace("대", "") for age in age_groups.split("-") if age.strip()]
            
            # 기기 처리
            device = search_options.get("device", "")
            
            # Enhanced 쇼핑 인사이트 데이터 수집 (트렌드 분석 포함)
            insight_data = insight_api.get_enhanced_shopping_data(
                keyword=keyword,
                category_id=category_id,
                start_date=search_options.get("start_date"),
                end_date=search_options.get("end_date"),
                include_trend_analysis=True  # 트렌드 분석 포함
            )
            
            self.logger.info(f"Enhanced 쇼핑 인사이트 데이터 수집 성공: {keyword} (카테고리: {category_id})")
            return insight_data
            
        except Exception as e:
            self.logger.error(f"Enhanced 쇼핑 인사이트 데이터 수집 실패: {str(e)}")
            
            # 실패 시 기본 구조 반환
            return {
                "error": True,
                "error_message": str(e),
                "results": [],
                "keyword": keyword,
                "category_id": category_id if 'category_id' in locals() else None,
                "collection_time": datetime.now().isoformat(),
                "enhanced": False
            }
    
    def _determine_overall_status(self, success_count: int, failure_count: int, total_count: int) -> str:
        """전체 수집 상태 결정.
        
        Args:
            success_count: 성공한 모듈 수
            failure_count: 실패한 모듈 수
            total_count: 전체 모듈 수
            
        Returns:
            전체 상태 (complete/partial/failed)
        """
        if failure_count == 0:
            return "complete"
        elif success_count > 0:
            return "partial"
        else:
            return "failed"
    
    def _log_collection_summary(self, keyword: str, result: Dict) -> None:
        """수집 결과 요약 로깅.
        
        Args:
            keyword: 검색 키워드
            result: 수집 결과
        """
        summary = result.get("summary", {})
        total = summary.get("total_modules", 0)
        success = summary.get("success_count", 0)
        failure = summary.get("failure_count", 0)
        status = summary.get("overall_status", "unknown")
        
        self.logger.info(f"[요약] 키워드 '{keyword}' 수집 완료 요약:")
        self.logger.info(f"   - 전체 모듈: {total}개")
        self.logger.info(f"   - 성공: {success}개 [성공]")
        self.logger.info(f"   - 실패: {failure}개 [실패]")
        self.logger.info(f"   - 전체 상태: {status.upper()}")
        
        if failure > 0:
            error_details = result.get("error_details", {})
            self.logger.warning(f"   실패한 모듈 상세:")
            for module, error in error_details.items():
                self.logger.warning(f"     - {module}: {error}")
    
    def _get_data_type_by_service(self, service_type: str) -> str:
        """서비스 유형에 따라 적절한 데이터 유형을 반환합니다.
        
        paths.json에 정의된 경로 구조에 따라 API 서비스 유형을 직접 데이터 저장 경로로 
        사용합니다. 특수 케이스만 별도 처리합니다.
        
        Args:
            service_type: 서비스 유형 (web, blog, shop 등)
            
        Returns:
            데이터 유형 (integrated, blog, shopping 등)
        """
        # 수집기 설정에서 허용된 경로 목록 가져오기
        collector_config = self.path_manager.get_collector_config('naver', 'basic')
        allowed_paths = collector_config.get('paths', [])
        
        # 특수 케이스 처리
        if service_type == "web":
            # 웹 검색은 integrated로 저장 (원래 웹 데이터도 integrated 폴더에 저장됨)
            data_type = "web"  # web은 web 폴더에 저장되어야 함
        elif service_type == "shop":
            # shop -> shopping 변환 (API 이름과 경로 이름이 다른 경우)
            data_type = "shopping"
        elif service_type == "news":
            # 뉴스도 통합 데이터로 저장
            data_type = "integrated"
        else:
            # 나머지는 service_type을 그대로 사용
            data_type = service_type
        
        # 허용된 경로인지 확인하고, 아니면 통합 경로 사용
        if data_type not in allowed_paths:
            self.logger.warning(f"서비스 유형 '{service_type}'의 데이터 유형 '{data_type}'이 허용된 경로에 없습니다. 'integrated'로 대체합니다.")
            data_type = "integrated"
        
        self.logger.debug(f"서비스 유형 '{service_type}'을(를) 데이터 유형 '{data_type}'(으)로 매핑")
        return data_type
    
    def _optimize_category_search_options(self, category_id: str, category_info: Dict, mappings: Dict, options: Dict) -> Dict:
        """카테고리 검색 옵션 최적화.
        
        카테고리 정보와 매핑 정보를 기반으로 카테고리 검색 옵션을 최적화합니다.
        
        Args:
            category_id: 카테고리 ID
            category_info: 카테고리 정보
            mappings: 매핑 정보
            options: 원본 검색 옵션
        
        Returns:
            최적화된 검색 옵션
        """
        optimized = options.copy()
        
        # 카테고리 메타데이터 기반 최적화
        metadata = category_info.get("metadata", {})
        
        if "recommended_sort" in metadata:
            optimized["sort"] = metadata["recommended_sort"]
        
        if "recommended_display" in metadata:
            optimized["display"] = metadata["recommended_display"]
        
        # 매핑 정보 기반 최적화
        if mappings:
            # 가격 범위 적용
            price_range = mappings.get("price_range", {})
            if price_range:
                min_price = price_range.get("min")
                max_price = price_range.get("max")
                
                if min_price is not None:
                    optimized["min_price"] = min_price
                
                if max_price is not None:
                    optimized["max_price"] = max_price
        
        return optimized
    
    def _enrich_result_with_metadata(self, result: Dict, keyword: str, categories: List[Dict], mappings: Dict) -> Dict:
        """검색 결과에 메타데이터 추가.
        
        수집된 결과에 다양한 메타데이터를 추가하여 추적성과 분석을 돕습니다.
        
        Args:
            result: 원본 검색 결과
            keyword: 검색 키워드
            categories: 관련 카테고리 목록
            mappings: 매핑 정보
        
        Returns:
            메타데이터가 추가된 검색 결과
        """
        # 카테고리 정보 추가
        if categories:
            result["related_categories"] = []
            for c in categories[:5]:  # 상위 5개만 포함
                category_info = {
                    "id": c.get("id") or c.get("category_id"),
                    "name": c.get("name") or c.get("category_name")
                }
                
                # 카테고리 경로 정보가 이미 있으면 사용
                if "path" in c:
                    category_info["path"] = c.get("path")
                # 또는 카테고리 레벨 정보가 있으면 사용
                elif "level" in c:
                    category_info["level"] = c.get("level")
                
                result["related_categories"].append(category_info)
        
        # 매핑 정보 추가
        result["mapping_confidence"] = mappings.get("confidence", 0.0)
        
        # 🔧 수정: 기존 메타데이터 보존하면서 추가 메타데이터 병합
        # 기존 metadata가 없으면 새로 생성
        if "metadata" not in result:
            result["metadata"] = {}
        
        # 기존 메타데이터를 보존하면서 추가 정보 병합
        additional_metadata = {
            "search_time": self._get_current_timestamp(),
            "query_type": "keyword",
            "keyword": keyword,
            "collector_id": self.collector_id,
            "collector_version": self.collector_version
        }
        
        # 기존 메타데이터 덮어쓰지 않고 업데이트
        result["metadata"].update(additional_metadata)
        
        return result
    
    def _enrich_category_result_with_metadata(self, result: Dict, category_id: str, category_info: Dict, mappings: Dict) -> Dict:
        """카테고리 검색 결과에 메타데이터 추가.
        
        카테고리 검색 결과에 다양한 메타데이터를 추가합니다.
        
        Args:
            result: 원본 검색 결과
            category_id: 카테고리 ID
            category_info: 카테고리 정보
            mappings: 매핑 정보
        
        Returns:
            메타데이터가 추가된 검색 결과
        """
        # 카테고리 정보 추가
        category_dict = {
            "id": category_id,
            "name": category_info.get("name")
        }
        
        # 카테고리 경로나 레벨 정보가 있으면 추가
        if "path" in category_info:
            category_dict["path"] = category_info.get("path")
        elif "level" in category_info:
            category_dict["level"] = category_info.get("level")
        
        result["category"] = category_dict
        
        # 상위/하위 카테고리 정보는 category_info에 이미 있으면 사용
        if "parent_categories" in category_info:
            result["parent_categories"] = [
                {
                    "id": c.get("id") or c.get("category_id"),
                    "name": c.get("name") or c.get("category_name")
                }
                for c in category_info.get("parent_categories", [])
            ]
        
        if "child_categories" in category_info:
            result["child_categories"] = [
                {
                    "id": c.get("id") or c.get("category_id"),
                    "name": c.get("name") or c.get("category_name")
                }
                for c in category_info.get("child_categories", [])
            ]
        
        # 매핑 정보 추가
        result["mapping_confidence"] = mappings.get("confidence", 0.0)
        
        # 추가 메타데이터 산출
        result["metadata"] = {
            "search_time": self._get_current_timestamp(),
            "query_type": "category",
            "category_id": category_id,
            "collector_id": self.collector_id,
            "collector_version": self.collector_version
        }
        
        return result
    
    def _save_result(self, data: Dict, keyword: str, data_type: str) -> str:
        """데이터 결과 저장.
        
        paths.json에 정의된 경로 구조에 따라 데이터를 저장합니다.
        저장 경로는 data_type(shopping, blog 등)에 따라 결정됩니다.
        
        Args:
            data: 저장할 데이터
            keyword: 키워드
            data_type: 데이터 유형 (shopping, blog, trend 등)
        
        Returns:
            저장된 파일 경로
        """
        try:
            # 안전한 키워드 생성 (파일명에 사용)
            safe_keyword = keyword.replace(" ", "_").replace("/", "_").replace("\\", "_")
            
            # 수집기 설정에서 허용된 경로 목록 가져오기
            collector_config = self.path_manager.get_collector_config('naver', 'basic')
            allowed_paths = collector_config.get('paths', [])
            
            # 허용된 경로인지 다시 확인하고, 아니면 통합 경로 사용
            if data_type not in allowed_paths:
                self.logger.warning(f"데이터 유형 '{data_type}'이 허용된 경로에 없습니다. 'integrated'로 대체합니다.")
                data_type = "integrated"
            
            # 파일 경로 생성 (path_manager 사용)
            file_path = self.path_manager.generate_file_path('naver', data_type, safe_keyword)
            
            # 파일 경로를 메타데이터에 추가 (추적성 향상)
            if "metadata" not in data:
                data["metadata"] = {}
            data["metadata"]["file_path"] = file_path
            data["metadata"]["data_type"] = data_type
            
            # 데이터 저장
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"데이터 저장 완료: {file_path}")
            return file_path
            
        except Exception as e:
            self.logger.error(f"데이터 저장 실패: {str(e)}")
            # 저장 실패해도 원본 프로세스는 계속 진행하도록 예외 전파하지 않음
            return ""
    
    def _decompose_keyword(self, keyword: str) -> List[str]:
        """키워드를 분해하여 관련 키워드 리스트 생성.
        
        복잡한 키워드를 더 일반적인 키워드들로 분해합니다.
        예: "화장품 위탁판매" → ["화장품", "위탁판매"]
        예: "미국인기 화장품 성분" → ["미국 화장품", "화장품 성분", "인기 화장품"]
        
        Args:
            keyword: 원본 키워드
            
        Returns:
            분해된 키워드 리스트
        """
        # 키워드를 공백으로 분리
        words = keyword.split()
        decomposed = []
        
        # 1. 간단한 경우: 공백으로 분리된 단어들을 그대로 사용
        if len(words) == 2:
            # "화장품 위탁판매" → ["화장품", "위탁판매"]
            decomposed = words
        elif len(words) == 1:
            # 단일 키워드는 그대로 반환
            return [keyword]
        else:
            # 3개 이상의 단어인 경우
            
            # 1. 각 단어를 개별적으로 추가 (중요한 단어만)
            important_words = [word for word in words if len(word) >= 2 and word not in ["의", "를", "을", "에", "와", "과"]]
            decomposed.extend(important_words[:3])  # 최대 3개만
            
            # 2. 인접한 2단어 조합 생성
            for i in range(len(words) - 1):
                two_word = f"{words[i]} {words[i+1]}"
                if two_word not in decomposed:
                    decomposed.append(two_word)
            
            # 3. 특정 패턴 인식 및 분해
            # 국가명 + 제품 패턴
            country_keywords = ["미국", "일본", "중국", "유럽", "한국", "프랑스", "영국", "독일"]
            product_keywords = ["화장품", "의류", "가전", "식품", "건강기능식품", "패션", "뷰티"]
            
            for country in country_keywords:
                if country in keyword:
                    for product in product_keywords:
                        if product in keyword:
                            # 국가 + 제품 조합
                            country_product = f"{country} {product}"
                            if country_product not in decomposed and country_product != keyword:
                                decomposed.append(country_product)
            
            # 4. "인기" 키워드 처리
            if "인기" in keyword:
                # "인기" 제거한 버전
                without_popular = keyword.replace("인기", "").strip()
                if without_popular and without_popular not in decomposed:
                    decomposed.append(without_popular)
        
        # 중복 제거 및 빈 문자열 제거
        seen = set()
        result = []
        for kw in decomposed:
            if kw and kw not in seen and kw.strip():
                seen.add(kw)
                result.append(kw)
        
        # 결과가 없으면 원본 키워드 반환
        if not result:
            return [keyword]
        
        # 최대 5개까지만 반환
        return result[:5]
    
    def _get_current_timestamp(self) -> str:
        """현재 타임스탬프 반환."""
        return datetime.now().isoformat()


def main():
    """메인 실행 함수 - 명령줄에서 직접 실행할 때 사용됩니다."""
    import sys
    import argparse
    
    # 명령줄 인자 파서 설정
    parser = argparse.ArgumentParser(
        description='네이버 기본 수집기 - 키워드 기반 데이터 수집',
        epilog='예시: python naver_base_collector.py "화장품 OEM성공" --display 10 --sort sim'
    )
    
    parser.add_argument(
        'keyword',
        help='검색할 키워드'
    )
    
    parser.add_argument(
        '--display',
        type=int,
        default=10,
        help='모듈당 수집할 결과 수 (기본값: 10)'
    )
    
    parser.add_argument(
        '--sort',
        choices=['sim', 'date'],
        default='sim',
        help='정렬 방식: sim(유사도순), date(날짜순) (기본값: sim)'
    )
    
    parser.add_argument(
        '--start',
        type=int,
        default=1,
        help='검색 시작 위치 (기본값: 1)'
    )
    
    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='상세 로그 출력'
    )
    
    # 인자 파싱
    args = parser.parse_args()
    
    try:
        # 로거 설정
        logger = get_logger(__name__)
        
        if args.verbose:
            logger.info(f"네이버 기본 수집기 실행 시작")
            logger.info(f"키워드: '{args.keyword}'")
            logger.info(f"옵션: display={args.display}, sort={args.sort}, start={args.start}")
        
        # 네이버 기본 수집기 초기화
        collector = NaverBaseCollector()
        
        # 수집 옵션 설정
        options = {
            "display": args.display,
            "sort": args.sort,
            "start": args.start
        }
        
        # 데이터 수집 실행
        result = collector.collect_by_keyword(args.keyword, options)
        
        # 결과 요약 출력
        if result:
            summary = result.get("summary", {})
            total_modules = summary.get("total_modules", 0)
            success_count = summary.get("success_count", 0)
            failure_count = summary.get("failure_count", 0)
            overall_status = summary.get("overall_status", "unknown")
            
            print(f"\n{'='*60}")
            print(f"네이버 기본 수집기 실행 완료")
            print(f"{'='*60}")
            print(f"키워드: {args.keyword}")
            print(f"전체 모듈: {total_modules}개")
            print(f"성공: {success_count}개")
            print(f"실패: {failure_count}개") 
            print(f"전체 상태: {overall_status.upper()}")
            
            # 모듈별 결과 요약
            modules_results = result.get("results", {})
            print(f"\n모듈별 결과:")
            for module_name, module_result in modules_results.items():
                status = module_result.get("status", "unknown")
                collection_time = module_result.get("collection_time", 0)
                
                if status == "success":
                    data = module_result.get("data", {})
                    items_count = len(data.get("items", [])) if data.get("items") else 0
                    print(f"  [성공] {module_name}: {status} ({collection_time:.2f}초, {items_count}개 결과)")
                else:
                    error = module_result.get("error", "알 수 없는 오류")
                    print(f"  [실패] {module_name}: {status} ({collection_time:.2f}초) - {error}")
            
            # 성공/실패에 따른 종료 코드
            if overall_status == "complete":
                print(f"\n[완료] 모든 모듈이 성공적으로 완료되었습니다!")
                sys.exit(0)
            elif overall_status == "partial":
                print(f"\n[경고] 일부 모듈에서 문제가 발생했습니다.")
                sys.exit(1)
            else:
                print(f"\n[오류] 대부분의 모듈에서 문제가 발생했습니다.")
                sys.exit(1)
        else:
            print("[오류] 수집 결과가 없습니다.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n사용자에 의해 중단되었습니다.")
        sys.exit(130)
    except Exception as e:
        print(f"\n[오류] 오류 발생: {str(e)}")
        if args.verbose:
            import traceback
            print(f"상세 오류:\n{traceback.format_exc()}")
        sys.exit(1)


if __name__ == "__main__":
    main()



