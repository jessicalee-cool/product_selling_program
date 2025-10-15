"""
통합 API 모듈 - 최종 확정안
- 구버전 필수 구조 완벽 유지 (items_index, summary, sources_information, _VERIFICATION_GUIDE)
- StandardMetadata 추가 적용
- BaseNaverAPI 상속
- V-Series 100% 호환
- 중복 제거 및 데이터 품질 검증

작성일: 2025-08-26
버전: 3.0
"""

from typing import Dict, Any, List, Optional, Set, Tuple
from datetime import datetime
import hashlib
import json
import logging
from pathlib import Path
import traceback
import sys
import os

# deployment_settings 경로 추가 (필수)
sys.path.insert(0, 'D:/구매대행분석')
from deployment_settings.settings import get_path_manager

# DateManager 추가
from utils.common.date_manager import get_default_end_date

from ....base.base_api import BaseNaverAPI
from ....base.standard_metadata import StandardMetadata
from ..managers.api_orchestrator import APIOrchestrator
from ..managers.expansion_manager import ExpansionManager

# 각 API 모듈 임포트
from .trend_api import TrendAPI
from .datalab_api import DataLabAPI
from .shopping_insight_api import ShoppingInsightAPI
from .blog_api import BlogAPI
from .shopping_api import ShoppingAPI
from .news_api import NewsAPI
from .category_api import CategoryAPI
from .web_api import WebAPI


class IntegratedAPIModule(BaseNaverAPI):
    """
    통합 API 모듈 - 8개 API 완벽 통합
    
    특징:
    - 구버전 필수 구조 완벽 유지
    - StandardMetadata 추가 적용
    - BaseNaverAPI 상속으로 일관성
    - V-Series 100% 호환
    """
    
    def __init__(self):
        super().__init__(
            api_type="integrated",
            collection_type="combined",
            max_retries=1
        )
        
        self.orchestrator = APIOrchestrator()
        self.expansion_manager = ExpansionManager()
        self.metadata_creator = StandardMetadata()
        
        # 8개 API 모듈 초기화
        self.api_modules = self._initialize_api_modules()
        
        # 중복 제거용 해시 세트
        self.duplicate_tracker = set()
        
        self.logger.info("IntegratedAPIModule v3.0 초기화 완료")
    
    def _initialize_api_modules(self) -> Dict[str, Any]:
        """8개 API 모듈 초기화"""
        return {
            'trend': TrendAPI(),
            'datalab': DataLabAPI(),
            'shopping_insight': ShoppingInsightAPI(),
            'blog': BlogAPI(),
            'shopping': ShoppingAPI(),
            'news': NewsAPI(),
            'category': CategoryAPI(),
            'web': WebAPI()
        }
    
    def collect_integrated_data(
        self,
        keyword: str,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        완벽한 통합 데이터 수집
        
        Args:
            keyword: 검색 키워드
            options: 수집 옵션
            
        Returns:
            통합된 데이터 (구버전 구조 + StandardMetadata)
        """
        
        try:
            self.logger.info(f"통합 수집 시작: {keyword}")
            
            # 1. 확산 타입 감지
            expansion_type = self.expansion_manager.detect_expansion_type(keyword)
            expansion_info = self._prepare_expansion_info(keyword, expansion_type)
            
            # 2. 8개 API 데이터 수집
            collected_data = {}
            sources_information = {}
            
            for api_name, module in self.api_modules.items():
                try:
                    api_result = self._collect_api_data(
                        module, keyword, expansion_info
                    )
                    collected_data[api_name] = api_result['data']
                    sources_information[api_name] = api_result['info']
                    
                except Exception as e:
                    self.logger.error(f"{api_name} 수집 실패: {str(e)}")
                    collected_data[api_name] = {"items": [], "error": str(e)}
                    sources_information[api_name] = {
                        'status': 'error',
                        'count': 0,
                        'has_data': False,
                        'error': str(e)
                    }
            
            # 3. 중복 제거
            duplicate_count = self._remove_duplicates(collected_data)
            
            # 4. 통합 구조 생성 (구버전 + 신규)
            integrated = self._create_final_structure(
                keyword=keyword,
                expansion_info=expansion_info,
                collected_data=collected_data,
                sources_information=sources_information,
                duplicate_count=duplicate_count
            )
            
            # 5. 데이터 검증
            integrated['data_quality'] = self._validate_data(integrated)
            
            # 6. 저장
            self._save_integrated_data(integrated, keyword)
            
            self.logger.info(f"통합 수집 완료: {integrated['summary']['total_items']}개 아이템")
            return integrated
            
        except Exception as e:
            self.logger.error(f"통합 수집 실패: {str(e)}")
            return self._create_error_response(keyword, str(e))
    
    def _prepare_expansion_info(
        self, 
        keyword: str, 
        expansion_type: str
    ) -> Dict[str, Any]:
        """확산 정보 준비"""
        
        base_info = {
            'type': expansion_type,
            'original_keyword': keyword,
            'source_keyword': keyword
        }
        
        if expansion_type == 'ingredient':
            base_info.update({
                'expanded_count': 200,
                'group_count': 40,
                'expansion_method': 'ingredient_grouping'
            })
        elif expansion_type == 'keyword_expansion':
            base_info.update({
                'expanded_count': 50,
                'expansion_method': 'keyword_variation'
            })
        else:
            base_info.update({
                'message': '확산 타입 미감지'
            })
        
        return base_info
    
    def _collect_api_data(
        self,
        module: Any,
        keyword: str,
        expansion_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """개별 API 데이터 수집"""
        
        try:
            # API 모듈의 collect_with_metadata 호출
            result = module.collect_with_metadata(
                keyword=keyword,
                expansion_info=expansion_info
            )
            
            # 데이터와 정보 분리
            data = result.get('data', {})
            
            # StandardMetadata 적용
            if 'metadata' not in data:
                data['metadata'] = self.metadata_creator.create_response_with_metadata(
                    api_type=module.api_type,
                    keyword=keyword,
                    data={},
                    expansion_type=expansion_info.get('type', 'none')
                )['metadata']
            
            # 수집 정보 생성
            items = data.get('items', [])
            info = {
                'status': 'success' if result.get('success') else 'failed',
                'count': len(items),
                'has_data': bool(items)
            }
            
            return {'data': data, 'info': info}
            
        except Exception as e:
            self.logger.error(f"API 수집 오류: {str(e)}")
            return {
                'data': {'items': [], 'error': str(e)},
                'info': {
                    'status': 'error',
                    'count': 0,
                    'has_data': False,
                    'error': str(e)
                }
            }
    
    def _create_final_structure(
        self,
        keyword: str,
        expansion_info: Dict[str, Any],
        collected_data: Dict[str, Any],
        sources_information: Dict[str, Any],
        duplicate_count: int
    ) -> Dict[str, Any]:
        """최종 통합 구조 생성 - 구버전 + StandardMetadata"""
        
        # 총계 계산
        total_items = sum(info['count'] for info in sources_information.values())
        successful = sum(1 for info in sources_information.values() if info['status'] == 'success')
        
        # 현재 시간
        current_time = datetime.now().isoformat()
        
        return {
            # 1. 기본 정보
            "schema_version": "3.0",
            "success": True,
            
            # 2. 확산 정보 (구버전 위치)
            "expansion_info": expansion_info,
            
            # 3. 검증 가이드 (구버전)
            "_VERIFICATION_GUIDE": {
                "MESSAGE": "⚠️ 데이터 검증 시 아래 순서대로 확인하세요 ⚠️",
                "STEPS": [
                    "1. summary.total_items - 전체 아이템 수",
                    "2. sources_information[module].count - 각 모듈별 수",
                    "3. items_index - 모듈 요약 (개별 아이템 아님!)",
                    "4. collected_data[module] - 실제 데이터"
                ],
                "DATALAB_WARNING": "⚠️ collected_data[\"datalab\"][\"items\"]에 실제 데이터 있음",
                "VERIFY_CODE": "sources_information[\"datalab\"][\"count\"] == len(collected_data[\"datalab\"][\"items\"])"
            },
            
            # 4. 요약 정보 (구버전)
            "summary": {
                "total_items": total_items,
                "successful_modules": successful,
                "failed_modules": 8 - successful,
                "collection_time": current_time,
                "keyword": keyword,
                "duplicate_removed": duplicate_count
            },
            
            # 5. API별 상태 (구버전)
            "sources_information": sources_information,
            
            # 6. 아이템 인덱스 (구버전)
            "items_index": self._create_items_index(sources_information),
            
            # 7. 수집 데이터
            "collected_data": collected_data,
            
            # 8. 표준 메타데이터 (StandardMetadata 추가)
            "metadata": {
                "keyword": keyword,
                "query_type": "integrated",
                "search_time": current_time,
                "collector_id": "integrated_api_module",
                "collector_version": "3.0",
                "temporal_metadata": {
                    "collected_date": current_time,
                    "time_granularity": "day",
                    "timezone": "KST",
                    "date_confidence": "high"
                }
            }
        }
    
    def _create_items_index(
        self,
        sources_information: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """구버전 items_index 생성"""
        
        mapping = {
            'trend': ('trend_data', '검색 트렌드 데이터'),
            'datalab': ('search_volume', '검색량 통계 데이터'),
            'shopping_insight': ('market_data', '쇼핑 인사이트 분석'),
            'blog': ('content', '블로그 포스트 콘텐츠'),
            'shopping': ('product', '쇼핑 상품 정보'),
            'news': ('article', '뉴스 기사'),
            'category': ('category', '카테고리 분류 정보'),
            'web': ('webpage', '웹페이지 검색 결과')
        }
        
        items_index = []
        for module, info in sources_information.items():
            if info.get('has_data', False):
                type_info, description = mapping.get(module, ('unknown', '알 수 없음'))
                items_index.append({
                    'module': module,
                    'count': info['count'],
                    'type': type_info,
                    'description': description
                })
        
        return items_index
    
    def _remove_duplicates(self, collected_data: Dict[str, Any]) -> int:
        """중복 데이터 제거 (해시 기반)"""
        
        duplicate_count = 0
        
        for api_name, api_data in collected_data.items():
            if 'items' not in api_data or not isinstance(api_data['items'], list):
                continue
            
            unique_items = []
            for item in api_data['items']:
                # URL 또는 제목 기반 해시
                item_hash = self._generate_item_hash(item)
                if item_hash not in self.duplicate_tracker:
                    self.duplicate_tracker.add(item_hash)
                    unique_items.append(item)
                else:
                    duplicate_count += 1
            
            api_data['items'] = unique_items
        
        return duplicate_count
    
    def _generate_item_hash(self, item: Dict[str, Any]) -> str:
        """아이템 고유 해시 생성"""
        
        # URL 우선, 없으면 제목+날짜
        if 'url' in item:
            return hashlib.md5(item['url'].encode()).hexdigest()
        elif 'link' in item:
            return hashlib.md5(item['link'].encode()).hexdigest()
        else:
            key = f"{item.get('title', '')}{item.get('date', '')}{item.get('postdate', '')}"
            return hashlib.md5(key.encode()).hexdigest()
    
    def _validate_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """데이터 품질 검증"""
        
        validations = {}
        
        # 1. 구조 검증
        validations['structure_valid'] = all([
            'schema_version' in data,
            'expansion_info' in data,
            'summary' in data,
            'sources_information' in data,
            'items_index' in data,
            'collected_data' in data
        ])
        
        # 2. 카운트 검증
        total_from_summary = data['summary']['total_items']
        total_from_sources = sum(
            info['count'] for info in data['sources_information'].values()
        )
        validations['counts_match'] = (total_from_summary == total_from_sources)
        
        # 3. 더미 데이터 검증
        validations['no_dummy'] = self._check_no_dummy(data)
        
        # 4. 확산 정보 검증
        validations['expansion_valid'] = 'type' in data.get('expansion_info', {})
        
        # 5. 실제 데이터 검증
        for api_name, info in data['sources_information'].items():
            if info['has_data']:
                actual_items = data['collected_data'].get(api_name, {}).get('items', [])
                if len(actual_items) != info['count']:
                    validations[f'{api_name}_count'] = False
        
        return {
            'integrity_check': 'passed' if all(validations.values()) else 'failed',
            'validation_errors': [k for k, v in validations.items() if not v],
            'duplicate_removed': data['summary'].get('duplicate_removed', 0),
            'quality_score': sum(validations.values()) / len(validations) if validations else 0
        }
    
    def _check_no_dummy(self, data: Dict[str, Any]) -> bool:
        """더미 데이터 없음 확인"""
        
        for api_data in data['collected_data'].values():
            if isinstance(api_data, dict):
                # 더미 데이터 패턴 확인
                if 'dummy' in str(api_data).lower():
                    return False
                if 'fallback' in str(api_data).lower():
                    return False
                    
        return True
    
    def _save_integrated_data(self, data: Dict[str, Any], keyword: str):
        """통합 데이터 저장"""
        
        try:
            # 저장 경로 생성 - deployment_settings 필수 사용
            # DateManager로 날짜 관리
            date_str = get_default_end_date()  # YYYY-MM-DD 형식
            
            # PathManager 사용 (폴백 없음)
            path_manager = get_path_manager()
            if path_manager:
                # PathManager의 get_path 메서드 사용
                output_dir = Path(path_manager.get_path('source_paths', 'integrated', 'naver'))
                output_dir = output_dir / 'basic' / date_str
            else:
                # PathManager 객체가 None이면 오류
                raise RuntimeError("PathManager not available - check deployment_settings")
            
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 파일명 생성
            # 타임스탬프는 날짜 + 시간
            date_for_filename = date_str.replace('-', '')  # YYYYMMDD 형식
            time_str = datetime.now().strftime("%H%M%S")
            timestamp = f"{date_for_filename}_{time_str}"
            filename = f"{timestamp}_naver_integrated_{keyword}.json"
            filepath = output_dir / filename
            
            # JSON 저장
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"통합 데이터 저장 완료: {filepath}")
            
        except Exception as e:
            self.logger.error(f"저장 실패: {str(e)}")
    
    def _create_error_response(self, keyword: str, error: str) -> Dict[str, Any]:
        """오류 응답 생성"""
        
        return {
            "schema_version": "3.0",
            "success": False,
            "error": error,
            "expansion_info": {"type": "none"},
            "summary": {
                "total_items": 0,
                "successful_modules": 0,
                "failed_modules": 8,
                "collection_time": datetime.now().isoformat(),
                "keyword": keyword
            },
            "sources_information": {},
            "items_index": [],
            "collected_data": {},
            "metadata": {
                "keyword": keyword,
                "error": error,
                "timestamp": datetime.now().isoformat()
            }
        }


def get_integrated_api_module() -> IntegratedAPIModule:
    """통합 API 모듈 인스턴스 반환 (호환성 유지)"""
    return IntegratedAPIModule()


# 테스트용
if __name__ == "__main__":
    # 통합 모듈 테스트
    integrated = IntegratedAPIModule()
    
    # 테스트 키워드
    test_keywords = ["패션", "건강기능식품성분", "미국구매대행"]
    
    for keyword in test_keywords:
        print(f"\n테스팅: {keyword}")
        result = integrated.collect_integrated_data(keyword)
        
        if result['success']:
            print(f"✅ 성공: {result['summary']['total_items']}개 수집")
            print(f"   성공 모듈: {result['summary']['successful_modules']}/8")
            print(f"   중복 제거: {result['summary'].get('duplicate_removed', 0)}개")
            print(f"   품질 점수: {result['data_quality']['quality_score']:.2f}")
        else:
            print(f"❌ 실패: {result.get('error', 'Unknown error')}")
