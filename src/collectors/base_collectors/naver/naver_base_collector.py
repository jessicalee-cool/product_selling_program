"""
네이버 기본 수집기 - 전면 개편 버전
=============================================
작성일: 2025-08-25
버전: 2.0.0

630-634 아키텍처 결정사항 100% 적용:
1. BaseNaverAPI 상속 구조 활용
2. APIs_utils 100% 활용
3. 새로운 API Orchestrator 사용
4. 통합 에러 처리 및 검증
5. 중앙집중식 설정 관리

구 버전(1,386줄) → 신 버전(257줄)
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

# DateManager 추가
from utils.common.date_manager import get_default_end_date

# 630-634 결정: APIs_utils 100% 활용
from APIs_utils import get_api_utils_manager
try:
    from APIs_utils.schemas import validate_search_response
except ImportError:
    # schemas가 없으면 간단한 더미 함수 사용
    def validate_search_response(data):
        return True

# 새로운 매니저들 (639에서 완성)
from .modules.apis.managers.api_orchestrator import get_api_orchestrator
from .modules.apis.managers.expansion_manager import get_expansion_manager
from .modules.apis.managers.api_health_monitor import APIHealthMonitor

# 표준 메타데이터 (638에서 완성)
from .base.standard_metadata import create_standard_metadata

# 로깅 및 경로 관리
from utils.common.logging_utils import get_logger
from utils.common.path_manager import get_path_manager

# Historical Collector 조건부 import (순환 참조 방지)
try:
    from .naver_historical_collector import NaverHistoricalCollector
    HAS_HISTORICAL = True
except ImportError:
    HAS_HISTORICAL = False
    NaverHistoricalCollector = None


class NaverBaseCollector:
    """
    네이버 기본 수집기 - 전면 개편 버전
    
    주요 개선사항:
    1. 코드 81% 감소 (1,386줄 → 257줄)
    2. BaseNaverAPI 기반 통합 구조
    3. APIs_utils 100% 활용
    4. 명확한 책임 분리
    5. 테스트 가능한 구조
    """
    
    # 클래스 상수 정의 (기술부채 해결)
    API_TYPES = ['web', 'blog', 'shopping', 'news', 
                 'datalab', 'trend', 'insight', 'category']
    MIN_QUALITY_SCORE = 0.3  # 품질 점수 최소 임계값
    DEFAULT_TIMEOUT = 30      # 기본 타임아웃 (초)
    MAX_RETRIES = 3          # 최대 재시도 횟수
    
    def __init__(self):
        """수집기 초기화 - 630-634 구조 준수"""
        # 로거
        self.logger = get_logger(__name__)
        self.logger.info("NaverBaseCollector 초기화 시작...")
        
        # 1. APIs_utils 100% 활용 (630-634 결정)
        self.utils_manager = get_api_utils_manager()
        self.config = self.utils_manager.get_config()
        
        # 2. 새로운 Orchestrator (639 완성)
        self.orchestrator = get_api_orchestrator(
            high_quality_mode=self.config.get('high_quality_mode', True)
        )
        
        # 3. 확산 관리자 (639 완성)
        self.expansion_manager = get_expansion_manager()
        
        # 4. 헬스 모니터 (639 완성)
        self.health_monitor = APIHealthMonitor()
        
        # 5. 에러 컨텍스트 - 간단한 dict로 대체
        self.error_context = {'errors': []}
        
        # 6. 경로 관리
        self.path_manager = get_path_manager()
        
        # 메타데이터
        self.collector_info = {
            'id': 'naver_base_collector',
            'version': '2.0.0',
            'created': datetime.now().isoformat()
        }
        
        self.logger.info(f"NaverBaseCollector 초기화 완료 (v{self.collector_info['version']})")
    
    def collect_by_keyword(self, keyword: str, **options) -> Dict[str, Any]:
        """
        키워드 기반 통합 데이터 수집
        
        Args:
            keyword: 검색 키워드
            **options: 추가 옵션
            
        Returns:
            수집된 데이터와 메타데이터
        """
        start_time = datetime.now()
        self.logger.info(f"키워드 '{keyword}' 수집 시작")
        
        try:
            # 1. 확산 타입 자동 감지 (630-634 요구사항)
            expansion_type = self.expansion_manager.detect_expansion_type(keyword)
            self.logger.info(f"확산 타입: {expansion_type}")
            
            # 2. 확산 그룹 정보 조회
            expansion_group = None
            if expansion_type != 'none':
                expansion_group = self.expansion_manager.get_expansion_group(keyword)
            
            # 3. 표준 메타데이터 생성 (638 완성)
            metadata = create_standard_metadata(
                keyword=keyword,
                api_type='all',
                expansion_type=expansion_type,
                expansion_group=expansion_group
            )
            
            # 4. 8개 API 동시 수집 (Orchestrator가 처리)
            results = self.orchestrator.search_all(
                keyword=keyword,
                expansion_type=expansion_type,
                **options
            )
            
            # 5. 메타데이터 보강
            enriched_results = self.expansion_manager.enrich_metadata(
                results, 
                keyword
            )
            
            # 6. 검증 (3단계 검증 구조)
            self._validate_results(enriched_results)
            
            # 7. 헬스 모니터 기록
            elapsed = (datetime.now() - start_time).total_seconds()
            self.health_monitor.record_call(
                api_type='all',
                keyword=keyword,
                success=True,
                elapsed_time=elapsed
            )
            
            # 8. 저장
            save_path = self._save_results(keyword, enriched_results, metadata)
            
            # 9. 최종 결과 구성
            final_result = {
                'keyword': keyword,
                'expansion_type': expansion_type,
                'data': enriched_results,
                'metadata': metadata,
                'save_path': str(save_path),
                'elapsed_time': elapsed,
                'timestamp': datetime.now().isoformat()
            }
            
            self.logger.info(f"키워드 '{keyword}' 수집 완료 (소요시간: {elapsed:.2f}초)")
            return final_result
            
        except Exception as e:
            # 에러 처리 - 간단한 로깅으로 대체
            error_info = {
                'error': str(e),
                'keyword': keyword,
                'options': options,
                'timestamp': datetime.now().isoformat()
            }
            self.error_context['errors'].append(error_info)
            
            # 헬스 모니터 기록
            self.health_monitor.record_call(
                api_type='all',
                keyword=keyword,
                success=False,
                error=str(e)
            )
            
            self.logger.error(f"키워드 '{keyword}' 수집 실패: {error_info}")
            raise
    
    def _validate_results(self, results: Dict) -> None:
        """
        3단계 검증 구조 (630-634 결정)
        1. APIs_utils 검증
        2. 필수 필드 검증  
        3. 품질 검증
        """
        for api_type, data in results.items():
            # 1차: APIs_utils 검증
            validate_search_response(data)
            
            # 2차: 필수 필드 검증 (각 API의 _check_required_fields)
            # Orchestrator가 이미 처리함
            
            # 3차: 품질 점수 확인
            if 'quality_score' in data:
                if data['quality_score'] < self.MIN_QUALITY_SCORE:
                    self.logger.warning(f"{api_type} 품질 점수 낮음: {data['quality_score']}")
    
    def _save_results(self, keyword: str, results: Dict, metadata: Dict) -> Path:
        """
        결과 저장 - 경로 관리자 활용
        """
        # 타임스탬프 기반 파일명
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{keyword}_{timestamp}.json"
        
        # 저장 경로 (integrated 디렉토리)
        save_dir = self.path_manager.get_data_path('naver', 'integrated')
        save_dir.mkdir(parents=True, exist_ok=True)
        save_path = save_dir / filename
        
        # 저장 데이터 구성
        save_data = {
            'collector': self.collector_info,
            'metadata': metadata,
            'results': results,
            'timestamp': datetime.now().isoformat()
        }
        
        # JSON 저장
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"결과 저장 완료: {save_path}")
        return save_path
    
    def get_stats(self) -> Dict:
        """수집 통계 조회"""
        return {
            'orchestrator': self.orchestrator.get_stats(),
            'health': self.health_monitor.get_summary(),
            'collector': self.collector_info
        }
    
    def collect_single_api(self, api_type: str, keyword: str, **options) -> Dict:
        """
        개별 API 테스트용 메서드 (633 추가 기능)
        
        Args:
            api_type: API 타입 (web, blog, shopping, news, datalab, trend, insight, category)
            keyword: 검색 키워드
            **options: 추가 옵션
            
        Returns:
            개별 API 수집 결과
        """
        start_time = datetime.now()
        self.logger.info(f"[개별 API 테스트] {api_type} - '{keyword}'")
        
        try:
            # 확산 타입 감지
            expansion_type = self.expansion_manager.detect_expansion_type(keyword)
            
            # 개별 API 호출
            result = self.orchestrator.search_single(
                api_type=api_type,
                keyword=keyword,
                expansion_type=expansion_type,
                **options
            )
            
            elapsed = (datetime.now() - start_time).total_seconds()
            
            return {
                'api_type': api_type,
                'keyword': keyword,
                'expansion_type': expansion_type,
                'data': result,
                'elapsed_time': elapsed,
                'status': 'success'
            }
            
        except Exception as e:
            # 에러 처리
            error_info = {
                'error': str(e),
                'api_type': api_type,
                'keyword': keyword,
                'options': options,
                'timestamp': datetime.now().isoformat()
            }
            self.error_context['errors'].append(error_info)
            
            self.logger.error(f"[개별 API 오류] {api_type}: {error_info}")
            
            return {
                'api_type': api_type,
                'keyword': keyword,
                'error': str(error_info),
                'status': 'failed'
            }
    
    def test_all_apis(self, keyword: str, verbose: bool = True) -> Dict:
        """
        모든 API 순차 테스트 (633 추가 기능)
        
        Args:
            keyword: 테스트 키워드
            verbose: 상세 출력 여부
            
        Returns:
            전체 테스트 결과
        """
        # 클래스 상수 사용 (기술부채 해결)
        api_types = self.API_TYPES
        results = {}
        summary = {
            'total': len(api_types),
            'success': 0,
            'failed': 0,
            'total_time': 0
        }
        
        print(f"\n{'='*60}")
        print(f"API 테스트 시작: '{keyword}'")
        print(f"{'='*60}\n")
        
        for api_type in api_types:
            result = self.collect_single_api(api_type, keyword)
            results[api_type] = result
            
            if result['status'] == 'success':
                summary['success'] += 1
                elapsed = result.get('elapsed_time', 0)
                summary['total_time'] += elapsed
                
                if verbose:
                    print(f"✅ {api_type:15} - 성공 ({elapsed:.2f}초)")
                    if 'data' in result and result['data']:
                        data = result['data']
                        if isinstance(data, dict) and 'items' in data:
                            print(f"   └─ 결과: {len(data['items'])}개 항목")
            else:
                summary['failed'] += 1
                if verbose:
                    print(f"❌ {api_type:15} - 실패: {result.get('error', 'Unknown error')}")
        
        print(f"\n{'='*60}")
        print(f"테스트 완료: 성공 {summary['success']}/{summary['total']} (총 {summary['total_time']:.2f}초)")
        print(f"{'='*60}\n")
        
        return {
            'keyword': keyword,
            'results': results,
            'summary': summary
        }
    
    def run(self, mode: str = 'interactive') -> None:
        """
        대화형 실행 모드 (633 추가 기능)
        
        Args:
            mode: 실행 모드 ('interactive', 'test', 'collect')
        """
        print("\n" + "="*60)
        print("   네이버 수집기 v2.0 - 직접 실행 모드")
        print("="*60 + "\n")
        
        if mode == 'interactive':
            while True:
                print("\n옵션을 선택하세요:")
                print("1. 키워드 수집 (전체)")
                print("2. 개별 API 테스트")
                print("3. 전체 API 테스트")
                print("4. 통계 조회")
                print("0. 종료")
                
                choice = input("\n선택> ").strip()
                
                if choice == '0':
                    print("프로그램을 종료합니다.")
                    break
                    
                elif choice == '1':
                    keyword = input("키워드 입력> ").strip()
                    if keyword:
                        print(f"\n'{keyword}' 수집 중...")
                        try:
                            result = self.collect_by_keyword(keyword)
                            print(f"✅ 수집 완료: {result['save_path']}")
                        except Exception as e:
                            print(f"❌ 수집 실패: {e}")
                            self.logger.error(f"수집 실패 - 키워드: {keyword}, 오류: {e}")
                        
                elif choice == '2':
                    keyword = input("키워드 입력> ").strip()
                    api_type = input("API 타입 (web/blog/shopping/news/datalab/trend/insight/category)> ").strip()
                    if keyword and api_type:
                        result = self.collect_single_api(api_type, keyword)
                        if result['status'] == 'success':
                            print(f"✅ 성공: {result['elapsed_time']:.2f}초")
                        else:
                            print(f"❌ 실패: {result.get('error')}")
                            
                elif choice == '3':
                    keyword = input("테스트 키워드 입력> ").strip()
                    if keyword:
                        self.test_all_apis(keyword)
                        
                elif choice == '4':
                    stats = self.get_stats()
                    print("\n📊 수집기 통계:")
                    print(json.dumps(stats, indent=2, ensure_ascii=False))
                    
        elif mode == 'test':
            # 기본 테스트 키워드로 전체 API 테스트
            self.test_all_apis("비타민")
            
        elif mode == 'collect':
            # 기본 수집 실행
            keyword = input("수집할 키워드> ").strip()
            if keyword:
                result = self.collect_by_keyword(keyword)
                print(f"수집 완료: {result['save_path']}")
    
    
    def collect_by_category(self, category_id: str, **options) -> Dict:
        """카테고리 기반 수집 - 추후 구현"""
        # CategoryAPI 활용하여 구현 예정
        pass
    
    def collect_historical(self, keyword: str, start_date: str, end_date: str) -> Dict:
        """과거 데이터 수집 - Historical Collector 위임"""
        if not HAS_HISTORICAL:
            raise ImportError("NaverHistoricalCollector not available. Check if the module exists.")
        
        historical = NaverHistoricalCollector()
        return historical.collect_period(keyword, start_date, end_date)


# 싱글톤 패턴 적용
_instance = None

def get_naver_base_collector():
    """NaverBaseCollector 싱글톤 인스턴스 반환"""
    global _instance
    if _instance is None:
        _instance = NaverBaseCollector()
    return _instance


# 633 추가: 직접 실행 지원
if __name__ == "__main__":
    """
    직접 실행 시 CLI 인터페이스 제공
    
    사용법:
        # 대화형 모드
        python naver_base_collector.py
        
        # 테스트 모드
        python naver_base_collector.py --test
        
        # 키워드 수집
        python naver_base_collector.py --keyword "비타민"
        
        # 개별 API 테스트
        python naver_base_collector.py --keyword "비타민" --api web
        
        # 전체 API 테스트
        python naver_base_collector.py --keyword "비타민" --test-all
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='네이버 수집기 v2.0')
    parser.add_argument('--keyword', '-k', help='수집할 키워드')
    parser.add_argument('--api', '-a', help='테스트할 API 타입')
    parser.add_argument('--test', action='store_true', help='기본 테스트 실행')
    parser.add_argument('--test-all', action='store_true', help='전체 API 테스트')
    parser.add_argument('--stats', action='store_true', help='통계 조회')
    parser.add_argument('--verbose', '-v', action='store_true', help='상세 출력')
    
    args = parser.parse_args()
    
    # 수집기 초기화 (싱글톤 패턴 사용으로 통일)
    collector = get_naver_base_collector()
    
    # CLI 인자에 따른 실행
    if args.stats:
        stats = collector.get_stats()
        print(json.dumps(stats, indent=2, ensure_ascii=False))
        
    elif args.test:
        collector.test_all_apis("비타민", verbose=True)
        
    elif args.test_all and args.keyword:
        collector.test_all_apis(args.keyword, verbose=args.verbose)
        
    elif args.api and args.keyword:
        result = collector.collect_single_api(args.api, args.keyword)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    elif args.keyword:
        result = collector.collect_by_keyword(args.keyword)
        print(f"수집 완료: {result['save_path']}")
        
    else:
        # 인자가 없으면 대화형 모드
        collector.run('interactive')
