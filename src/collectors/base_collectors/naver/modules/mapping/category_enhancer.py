"""
카테고리 향상 기능 모듈

이 모듈은 기본 카테고리 정보를 넘어 추가적인 카테고리 기능을 제공합니다.
search_trend_config.json 파일을 기반으로 카테고리 메타데이터를 확장하고,
트렌드 분석 및 관련 카테고리 추천 기능을 지원합니다.

2025-05-28 업데이트: simple_config_loader 사용으로 변경

주요 기능:
- 카테고리 메타데이터 확장
- 트렌드 기반 카테고리 강화
- 시간/계절 기반 카테고리 중요도 조정
- 관련 카테고리 추천
- 카테고리 인기도 및 성장성 분석
- 15개 카테고리 지원 (신규 9개 카테고리 추가)

사용 예:
    category_enhancer = CategoryEnhancer()
    # 특정 카테고리의 확장 메타데이터 조회
    metadata = category_enhancer.get_enhanced_metadata(category)
    # 특정 카테고리의 관련 카테고리 추천
    related = category_enhancer.get_related_categories(category)
    # 현재 시즌에 인기 있는 카테고리 조회
    seasonal = category_enhancer.get_seasonal_categories()
"""

import os
import sys
import json
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple, Any, Union
import threading
from pathlib import Path

# 유틸리티 임포트
from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager
# from utils.common.config_loader import load_config  # archived - use PathManager instead

# 로거 설정
logger = get_logger(__name__)

# simple_config_loader import
try:
    # deployment_settings 사용
    sys.path.insert(0, 'D:/구매대행분석')
    from deployment_settings.settings import INSTALL_DIR
    
    # config/paths 디렉토리를 sys.path에 추가
    config_paths_dir = INSTALL_DIR / 'config' / 'paths'
    if str(config_paths_dir) not in sys.path:
        sys.path.insert(0, str(config_paths_dir))
    
    from simple_config_loader import SimpleConfigLoader
    SIMPLE_LOADER_AVAILABLE = True
except ImportError:
    logger.warning("simple_config_loader를 찾을 수 없습니다. 기본 로더 사용")
    SIMPLE_LOADER_AVAILABLE = False

class CategoryEnhancer:
    """
    네이버 카테고리 향상 기능 클래스
    
    기본 카테고리 정보를 확장하고 다양한 추가 기능을 제공합니다.
    15개 카테고리를 모두 지원합니다.
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """싱글톤 패턴 구현"""
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(CategoryEnhancer, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(self):
        """CategoryEnhancer 초기화"""
        # 이미 초기화되었으면 중복 초기화 방지
        if self._initialized:
            return
            
        # 경로 관리자 및 설정 로더 초기화
        self.path_manager = get_path_manager()
        self.enhancement_file_path = self.path_manager.get_path('mapping_naver_category_enhancement')
        self.trend_config_path = self.path_manager.get_config_path('paths', 'search_trend_config.json')
        
        # SimpleConfigLoader 초기화
        self.simple_loader = SimpleConfigLoader() if SIMPLE_LOADER_AVAILABLE else None
        
        # 데이터 구조 초기화
        self._enhancement_data = {}  # 카테고리 향상 데이터
        self._trend_config = {}      # 트렌드 설정
        self._metadata_cache = {}    # 메타데이터 캐시
        self._related_cache = {}     # 관련 카테고리 캐시
        self._popularity_data = {}   # 인기도 데이터
        self._growth_data = {}       # 성장성 데이터
        self._seasonal_data = {}     # 계절성 데이터
        
        # 데이터 로드
        self._load_enhancement_data()
        self._load_trend_config()
        
        # 메타데이터 전처리
        self._preprocess_metadata()
        
        self._initialized = True
        logger.info("CategoryEnhancer가 성공적으로 초기화되었습니다.")
    
    def _load_enhancement_data(self) -> None:
        """
        카테고리 향상 데이터 로드
        
        naver_category_enhancement.json 파일을 로드하고 초기화합니다.
        파일이 없거나 형식이 잘못된 경우 오류를 기록하고 빈 데이터로 초기화합니다.
        """
        try:
            self._enhancement_data = load_config(self.enhancement_file_path)
            if not self._enhancement_data:
                logger.warning(f"카테고리 향상 파일이 비어 있습니다: {self.enhancement_file_path}")
                self._enhancement_data = {}
            logger.info(f"카테고리 향상 데이터 로드 완료. {len(self._enhancement_data)} 개의 카테고리.")
        except Exception as e:
            logger.error(f"카테고리 향상 파일 로드 중 오류 발생: {str(e)}")
            self._enhancement_data = {}
    
    def _load_trend_config(self) -> None:
        """
        트렌드 설정 로드
        
        search_trend_config.json 파일을 로드하고 초기화합니다.
        SimpleConfigLoader가 있으면 우선 사용합니다.
        """
        try:
            if self.simple_loader:
                # SimpleConfigLoader 사용
                self._trend_config = {
                    "search_types": self.simple_loader.get_search_types(),
                    "category_attributes": self.simple_loader.config.get("category_attributes", {}),
                    "collection_intervals": self.simple_loader.config.get("collection_intervals", {}),
                    "trend_analysis_settings": self.simple_loader.get_trend_analysis_settings()
                }
                logger.info(f"트렌드 설정 로드 완료 (SimpleConfigLoader). 카테고리 수: {len(self._trend_config.get('search_types', {}))}")
            else:
                # 기존 방식
                self._trend_config = load_config(self.trend_config_path)
                if not self._trend_config:
                    logger.warning(f"트렌드 설정 파일이 비어 있습니다: {self.trend_config_path}")
                    self._trend_config = {}
                logger.info(f"트렌드 설정 로드 완료 (기본 로더).")
        except Exception as e:
            logger.error(f"트렌드 설정 파일 로드 중 오류 발생: {str(e)}")
            self._trend_config = {}
    
    def _preprocess_metadata(self) -> None:
        """
        메타데이터 전처리
        
        로드된 데이터를 기반으로 인기도, 성장성, 계절성 등의 데이터를 전처리합니다.
        새로운 카테고리 속성도 처리합니다.
        """
        # 기존 enhancement 데이터가 있으면 처리
        if self._enhancement_data:
            try:
                # 인기도 데이터 추출 - 타입 검증 추가
                self._popularity_data = {}
                for cat_id, data in self._enhancement_data.items():
                    if isinstance(data, dict) and 'popularity' in data:
                        self._popularity_data[cat_id] = data.get('popularity', 0.0)
                
                # 성장성 데이터 추출 - 타입 검증 추가
                self._growth_data = {}
                for cat_id, data in self._enhancement_data.items():
                    if isinstance(data, dict) and 'growth_rate' in data:
                        self._growth_data[cat_id] = data.get('growth_rate', 0.0)
                
                # 계절성 데이터 추출 - 타입 검증 추가
                self._seasonal_data = {}
                for cat_id, data in self._enhancement_data.items():
                    if isinstance(data, dict) and 'seasonality' in data:
                        self._seasonal_data[cat_id] = data.get('seasonality', {})
                
                logger.info(f"메타데이터 전처리 완료. 인기도: {len(self._popularity_data)}, "
                          f"성장성: {len(self._growth_data)}, 계절성: {len(self._seasonal_data)}")
            except Exception as e:
                logger.error(f"메타데이터 처리 중 오류 발생: {str(e)}")
        
        # 새로운 카테고리 속성에서 추가 데이터 처리
        if self._trend_config and "category_attributes" in self._trend_config:
            try:
                category_attributes = self._trend_config["category_attributes"]
                if isinstance(category_attributes, dict):
                    for category, attributes in category_attributes.items():
                        if not isinstance(attributes, dict):
                            continue
                            
                        # 카테고리명 정규화 (예: "디지털" -> "디지털", "패션_의류" -> "패션")
                        simple_category = category.split('_')[0] if '_' in category else category
                        
                        # collection_intervals에서 변동성 정보 추출
                        volatility = self._get_category_volatility(simple_category)
                        
                        # 기본 메타데이터 생성
                        if simple_category not in self._enhancement_data:
                            self._enhancement_data[simple_category] = {}
                        
                        # 속성 정보 추가 - 타입 안전성 보장
                        if isinstance(self._enhancement_data[simple_category], dict):
                            self._enhancement_data[simple_category].update({
                                "attributes": attributes,
                                "volatility": volatility,
                                "keywords": attributes.get("검색키워드", []) if isinstance(attributes, dict) else []
                            })
                        
                    logger.info(f"새로운 카테고리 속성 처리 완료. 총 카테고리: {len(self._enhancement_data)}")
            except Exception as e:
                logger.error(f"카테고리 속성 처리 중 오류: {str(e)}")
    
    def _get_category_volatility(self, category: str) -> str:
        """카테고리의 변동성 정보 추출"""
        if not self._trend_config or "collection_intervals" not in self._trend_config:
            return "medium"
        
        intervals = self._trend_config["collection_intervals"]
        
        for volatility, info in intervals.items():
            if category in info.get("categories", []):
                return volatility
        
        return "medium"  # 기본값
    
    def reload(self) -> bool:
        """
        데이터 다시 로드
        
        파일 변경 또는 수동 갱신이 필요한 경우 호출합니다.
        
        Returns:
            bool: 다시 로드 성공 여부
        """
        try:
            self._load_enhancement_data()
            self._load_trend_config()
            self._preprocess_metadata()
            
            # 캐시 초기화
            self._metadata_cache = {}
            self._related_cache = {}
            
            logger.info("카테고리 향상 데이터 다시 로드 성공")
            return True
        except Exception as e:
            logger.error(f"카테고리 향상 데이터 다시 로드 중 오류 발생: {str(e)}")
            return False
    
    def get_enhanced_metadata(self, category: str) -> Dict[str, Any]:
        """
        지정된 카테고리의 확장 메타데이터 조회
        
        Args:
            category: 카테고리명 (예: "디지털", "화장품", "가전" 등)
            
        Returns:
            Dict[str, Any]: 확장 메타데이터 또는 없으면 빈 사전
        """
        # 캐싱된 결과가 있으면 반환
        if category in self._metadata_cache:
            return self._metadata_cache[category].copy()
        
        metadata = {}
        
        # SimpleConfigLoader에서 카테고리 정보 가져오기
        if self.simple_loader:
            category_config = self.simple_loader.get_category_config(category)
            if category_config:
                metadata.update({
                    "search_settings": category_config.get("search_settings", {}),
                    "attributes": category_config.get("attributes", {}),
                    "collection_interval": category_config.get("collection_interval", {}),
                    "keywords": category_config.get("attributes", {}).get("검색키워드", [])
                })
        
        # 기존 enhancement 데이터가 있으면 병합
        if category in self._enhancement_data:
            metadata.update(self._enhancement_data[category])
        
        # 현재 시간 기반 계절성 조정
        current_month = datetime.now().month
        season = self._get_current_season(current_month)
        
        # 계절성 데이터가 있으면 현재 계절 정보 추가
        if isinstance(metadata, dict) and 'seasonality' in metadata:
            seasonality_data = metadata['seasonality']
            if isinstance(seasonality_data, dict):
                metadata['current_season'] = season
                metadata['seasonal_score'] = seasonality_data.get(season, 0.5)
        
        # 결과 캐싱
        self._metadata_cache[category] = metadata.copy()
        
        return metadata
    
    def get_all_categories(self) -> List[str]:
        """
        사용 가능한 모든 카테고리 목록 반환
        
        Returns:
            List[str]: 카테고리 목록
        """
        if self.simple_loader:
            return self.simple_loader.get_category_list()
        elif self._trend_config and "search_types" in self._trend_config:
            return list(self._trend_config["search_types"].keys())
        else:
            return list(self._enhancement_data.keys())
    
    def get_related_categories(self, category: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        지정된 카테고리와 관련된 카테고리 목록 조회
        
        Args:
            category: 카테고리명
            limit: 최대 반환 수 (기본 5개)
            
        Returns:
            List[Dict[str, Any]]: 관련 카테고리 정보 목록
        """
        # 캐싱된 결과가 있으면 반환
        cache_key = f"{category}_{limit}"
        if cache_key in self._related_cache:
            return self._related_cache[cache_key].copy()
        
        related = []
        
        # 키워드 기반 관련성 분석
        category_metadata = self.get_enhanced_metadata(category)
        if not category_metadata:
            return []
        
        source_keywords = set(category_metadata.get("keywords", []))
        if not source_keywords:
            return []
        
        # 모든 카테고리와 비교
        all_categories = self.get_all_categories()
        
        for other_category in all_categories:
            if other_category == category:
                continue
            
            other_metadata = self.get_enhanced_metadata(other_category)
            other_keywords = set(other_metadata.get("keywords", []))
            
            if not other_keywords:
                continue
            
            # 키워드 유사도 계산
            common = len(source_keywords.intersection(other_keywords))
            total = len(source_keywords.union(other_keywords))
            similarity = common / total if total > 0 else 0
            
            if similarity > 0.1:
                related.append({
                    'category': other_category,
                    'similarity': similarity,
                    'reason': '키워드 유사성',
                    'common_keywords': list(source_keywords.intersection(other_keywords))
                })
        
        # 유사도 기준 정렬
        related.sort(key=lambda x: x['similarity'], reverse=True)
        related = related[:limit]
        
        # 결과 캐싱
        self._related_cache[cache_key] = related.copy()
        
        return related
    
    def get_trending_categories(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        현재 인기 있는 트렌딩 카테고리 목록 조회
        15개 카테고리 중에서 선택
        
        Args:
            limit: 최대 반환 수 (기본 10개)
            
        Returns:
            List[Dict[str, Any]]: 트렌딩 카테고리 정보 목록
        """
        trending_scores = []
        
        # 변동성이 높은 카테고리를 트렌딩으로 간주
        high_volatility_categories = []
        if self._trend_config and "collection_intervals" in self._trend_config:
            high_vol = self._trend_config["collection_intervals"].get("high_volatility", {})
            high_volatility_categories = high_vol.get("categories", [])
        
        all_categories = self.get_all_categories()
        
        for category in all_categories:
            # 기본 점수
            score = 0.5
            
            # 높은 변동성 카테고리는 보너스
            if category in high_volatility_categories:
                score += 0.3
            
            # 인기도와 성장성 데이터가 있으면 추가
            popularity = self._popularity_data.get(category, 0.0)
            growth = self._growth_data.get(category, 0.0)
            score += (popularity * 0.4) + (growth * 0.3)
            
            trending_scores.append({
                'category': category,
                'score': score,
                'volatility': 'high' if category in high_volatility_categories else 'medium'
            })
        
        # 점수 기준 정렬
        trending_scores.sort(key=lambda x: x['score'], reverse=True)
        
        return trending_scores[:limit]
    
    def get_seasonal_categories(self, season: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        지정된 시즌(또는 현재 시즌)에 인기 있는 카테고리 목록 조회
        
        Args:
            season: 시즌 (spring, summer, fall, winter 중 하나, None이면 현재 시즌)
            
        Returns:
            List[Dict[str, Any]]: 시즌 카테고리 정보 목록
        """
        # 시즌 결정
        if season is None:
            current_month = datetime.now().month
            season = self._get_current_season(current_month)
        
        seasonal_categories = []
        
        # 계절별 특성이 있는 카테고리 정의
        seasonal_mapping = {
            'spring': ['패션', '화장품', '스포츠/레저', '가구/인테리어'],
            'summer': ['패션', '화장품', '스포츠/레저', '가전', '식품'],
            'fall': ['패션', '가전', '가구/인테리어', '건강기능식품'],
            'winter': ['패션', '가전', '건강기능식품', '건강식품']
        }
        
        seasonal_cats = seasonal_mapping.get(season, [])
        
        for category in seasonal_cats:
            seasonal_categories.append({
                'category': category,
                'seasonal_score': 0.8,
                'season': season
            })
        
        return seasonal_categories
    
    def get_categories_by_keyword(self, keyword: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        키워드에 관련된 카테고리 목록 조회
        
        Args:
            keyword: 검색 키워드
            limit: 최대 반환 수 (기본 5개)
            
        Returns:
            List[Dict[str, Any]]: 관련 카테고리 정보 목록
        """
        keyword = keyword.lower()
        relevant_categories = []
        
        all_categories = self.get_all_categories()
        
        for category in all_categories:
            metadata = self.get_enhanced_metadata(category)
            
            # 카테고리명 자체에 키워드가 포함된 경우
            if keyword in category.lower():
                relevance = 1.0
            else:
                # 검색키워드에서 확인
                cat_keywords = [k.lower() for k in metadata.get("keywords", [])]
                
                if keyword in cat_keywords:
                    relevance = 0.9
                elif any(keyword in k or k in keyword for k in cat_keywords):
                    relevance = 0.7
                else:
                    continue
            
            relevant_categories.append({
                'category': category,
                'relevance': relevance,
                'keywords': metadata.get("keywords", [])
            })
        
        # 관련성 기준 정렬
        relevant_categories.sort(key=lambda x: x['relevance'], reverse=True)
        
        return relevant_categories[:limit]
    
    def get_category_keywords(self, category: str) -> List[str]:
        """
        카테고리와 관련된 키워드 목록 조회
        
        Args:
            category: 카테고리명
            
        Returns:
            List[str]: 키워드 목록
        """
        metadata = self.get_enhanced_metadata(category)
        return metadata.get("keywords", [])
    
    def _get_current_season(self, month: int) -> str:
        """
        월을 기준으로 현재 계절 반환
        
        Args:
            month: 월 (1-12)
            
        Returns:
            str: 계절 (spring, summer, fall, winter 중 하나)
        """
        if 3 <= month <= 5:
            return 'spring'
        elif 6 <= month <= 8:
            return 'summer'
        elif 9 <= month <= 11:
            return 'fall'
        else:  # 12, 1, 2
            return 'winter'
    
    def _get_seasonal_weight(self, category: str) -> float:
        """
        현재 시즌 기준 카테고리의 계절성 가중치 계산
        
        Args:
            category: 카테고리명
            
        Returns:
            float: 계절성 가중치 (0.5-2.0 범위)
        """
        # 계절성 데이터가 있으면 사용
        if category in self._seasonal_data:
            current_month = datetime.now().month
            season = self._get_current_season(current_month)
            seasonal_score = self._seasonal_data[category].get(season, 0.5)
            
            # 가중치 계산
            weight = 0.5 + (3 * (seasonal_score - 0.5))
            return max(0.5, min(2.0, weight))
        
        return 1.0  # 기본 가중치


def get_category_enhancer() -> CategoryEnhancer:
    """
    CategoryEnhancer 싱글톤 인스턴스 반환
    
    Returns:
        CategoryEnhancer: 싱글톤 인스턴스
    """
    return CategoryEnhancer()
