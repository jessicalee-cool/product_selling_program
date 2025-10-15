"""
Historical 데이터 검증 및 경고 유틸리티

작성일: 2025-07-29
목적: Historical 데이터 로드 시 자동 검증 및 경고
기능:
  - 데이터 타입 자동 판별 (시계열/스냅샷)
  - 적절한 경고 메시지 출력
  - 분석 방법 추천
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional


class HistoricalDataValidator:
    """Historical 데이터 검증 및 경고"""
    
    # 시계열 분석 가능 모듈
    TIMESERIES_MODULES = ['trend', 'datalab', 'shopping_insight']
    
    # 스냅샷 모듈
    SNAPSHOT_MODULES = ['blog', 'news', 'web', 'shopping']
    
    # 통합/분석 모듈
    ANALYSIS_MODULES = ['category', 'integrated']
    
    @staticmethod
    def validate_and_warn(file_path: str) -> Dict:
        """
        데이터 로드 시 자동 검증 및 경고
        
        Args:
            file_path: 검증할 파일 경로
            
        Returns:
            로드된 데이터
        """
        # 파일 존재 확인
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")
        
        # JSON 로드
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 메타데이터 확인
        metadata = data.get('metadata', {})
        api_module = metadata.get('api_module', '')
        collection_type = metadata.get('collection_type', '')
        
        # Historical 데이터가 아니면 경고 없이 반환
        if collection_type != 'historical':
            return data
        
        # 스냅샷 데이터 경고
        if api_module in HistoricalDataValidator.SNAPSHOT_MODULES:
            print("\n" + "="*60)
            print("🟡 주의: 스냅샷 데이터")
            print("="*60)
            print(f"📁 파일: {os.path.basename(file_path)}")
            print(f"🏷️  API 모듈: {api_module}")
            print(f"📅 요청 기간: {metadata.get('date_range', {}).get('start')} ~ {metadata.get('date_range', {}).get('end')}")
            print(f"⏰ 수집 시점: {metadata.get('collected_at', 'Unknown')}")
            print("\n⚠️  중요 안내:")
            print("   - 이 데이터는 수집 시점의 검색 결과입니다")
            print("   - 요청한 과거 날짜의 데이터가 아닙니다")
            print("   - 시계열 분석에 적합하지 않습니다")
            
            # 적합한 활용 방법 안내
            print("\n✅ 권장 활용 방법:")
            suitable_uses = metadata.get('usage_guide', {}).get('suitable_for', [])
            for use in suitable_uses:
                print(f"   - {use}")
            print("="*60 + "\n")
            
        # 시계열 데이터 안내
        elif api_module in HistoricalDataValidator.TIMESERIES_MODULES:
            print("\n" + "="*60)
            print("🟢 시계열 데이터")
            print("="*60)
            print(f"📁 파일: {os.path.basename(file_path)}")
            print(f"🏷️  API 모듈: {api_module}")
            print(f"📅 데이터 기간: {metadata.get('date_range', {}).get('start')} ~ {metadata.get('date_range', {}).get('end')}")
            print("\n✅ 활용 가능:")
            print("   - 실제 과거 데이터입니다")
            print("   - 시계열 분석에 적합합니다")
            print("   - 트렌드 변화 추적 가능")
            print("="*60 + "\n")
        
        return data
    
    @staticmethod
    def get_data_type(file_path: str) -> str:
        """
        데이터 타입만 빠르게 확인
        
        Returns:
            'timeseries', 'snapshot', 'analysis', 'unknown'
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            api_module = data.get('metadata', {}).get('api_module', '')
            
            if api_module in HistoricalDataValidator.TIMESERIES_MODULES:
                return 'timeseries'
            elif api_module in HistoricalDataValidator.SNAPSHOT_MODULES:
                return 'snapshot'
            elif api_module in HistoricalDataValidator.ANALYSIS_MODULES:
                return 'analysis'
            else:
                return 'unknown'
        except:
            return 'unknown'
    
    @staticmethod
    def can_do_timeseries_analysis(data: Dict) -> bool:
        """
        시계열 분석 가능 여부 확인
        
        Args:
            data: 검증할 데이터
            
        Returns:
            시계열 분석 가능 여부
        """
        api_module = data.get('metadata', {}).get('api_module', '')
        return api_module in HistoricalDataValidator.TIMESERIES_MODULES
    
    @staticmethod
    def suggest_analysis_methods(data: Dict) -> List[str]:
        """
        데이터에 적합한 분석 방법 추천
        
        Args:
            data: 분석할 데이터
            
        Returns:
            추천 분석 방법 리스트
        """
        api_module = data.get('metadata', {}).get('api_module', '')
        suggestions = []
        
        if api_module in HistoricalDataValidator.TIMESERIES_MODULES:
            suggestions = [
                "시계열 트렌드 분석",
                "계절성 패턴 분석",
                "성장률 계산",
                "예측 모델링",
                "주기성 분석"
            ]
        elif api_module in HistoricalDataValidator.SNAPSHOT_MODULES:
            suggestions = [
                "콘텐츠 수명 분석",
                "SEO 순위 추적",
                "경쟁사 모니터링",
                "키워드 포화도 분석",
                "콘텐츠 품질 평가"
            ]
        elif api_module in HistoricalDataValidator.ANALYSIS_MODULES:
            suggestions = [
                "카테고리별 분포 분석",
                "통합 인사이트 도출",
                "크로스 플랫폼 비교"
            ]
        
        return suggestions
    
    @staticmethod
    def batch_validate(file_paths: List[str]) -> Dict[str, str]:
        """
        여러 파일 일괄 검증
        
        Args:
            file_paths: 검증할 파일 경로 리스트
            
        Returns:
            파일별 데이터 타입 딕셔너리
        """
        results = {}
        for file_path in file_paths:
            data_type = HistoricalDataValidator.get_data_type(file_path)
            results[file_path] = data_type
        return results
    
    @staticmethod
    def create_analysis_report(data: Dict) -> str:
        """
        데이터 분석 가능성 리포트 생성
        
        Args:
            data: 분석할 데이터
            
        Returns:
            리포트 문자열
        """
        metadata = data.get('metadata', {})
        api_module = metadata.get('api_module', '')
        
        report = []
        report.append("="*60)
        report.append("📊 데이터 분석 가능성 리포트")
        report.append("="*60)
        
        # 기본 정보
        report.append(f"\n[기본 정보]")
        report.append(f"- API 모듈: {api_module}")
        report.append(f"- 수집 유형: {metadata.get('collection_type', 'unknown')}")
        report.append(f"- 데이터 기간: {metadata.get('date_range', {}).get('start')} ~ {metadata.get('date_range', {}).get('end')}")
        
        # 데이터 특성
        characteristics = metadata.get('data_characteristics', {})
        report.append(f"\n[데이터 특성]")
        report.append(f"- 데이터 타입: {characteristics.get('data_type', 'unknown')}")
        report.append(f"- 시계열 분석 가능: {'예' if characteristics.get('time_series_capable', False) else '아니오'}")
        
        # 권장 분석 방법
        suggestions = HistoricalDataValidator.suggest_analysis_methods(data)
        if suggestions:
            report.append(f"\n[권장 분석 방법]")
            for suggestion in suggestions:
                report.append(f"- {suggestion}")
        
        # 주의사항
        warnings = metadata.get('usage_guide', {}).get('warnings', [])
        if warnings:
            report.append(f"\n[주의사항]")
            for warning in warnings:
                report.append(f"⚠️  {warning}")
        
        report.append("\n" + "="*60)
        
        return "\n".join(report)


# 사용 예시를 위한 헬퍼 함수
def validate_historical_data(file_path: str, verbose: bool = True) -> Dict:
    """
    Historical 데이터 검증 헬퍼 함수
    
    Args:
        file_path: 검증할 파일 경로
        verbose: 상세 출력 여부
        
    Returns:
        검증된 데이터
    """
    validator = HistoricalDataValidator()
    
    if verbose:
        # 상세 경고와 함께 데이터 로드
        data = validator.validate_and_warn(file_path)
        
        # 분석 리포트 출력
        report = validator.create_analysis_report(data)
        print(report)
    else:
        # 경고 없이 데이터만 로드
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    
    return data


if __name__ == "__main__":
    # 테스트 코드
    import sys
    
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        print(f"검증할 파일: {file_path}")
        
        try:
            data = validate_historical_data(file_path)
            print(f"\n데이터 로드 성공!")
            print(f"- 키워드: {data.get('metadata', {}).get('keyword')}")
            print(f"- 모듈: {data.get('metadata', {}).get('api_module')}")
        except Exception as e:
            print(f"오류 발생: {e}")
    else:
        print("사용법: python data_validator.py [파일경로]")
