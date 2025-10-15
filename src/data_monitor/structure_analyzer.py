"""
구조 분석기 - 데이터 파일의 구조를 정확히 파악
각 모듈별 데이터 구조의 차이점을 명확히 분석
"""

import json
import os
from pathlib import Path
from datetime import datetime

class DataStructureAnalyzer:
    """
    네이버 수집 데이터의 구조를 분석하여
    각 모듈별 데이터 위치와 구조를 파악
    """
    
    def __init__(self):
        self.raw_path = Path("D:/구매대행분석/data/raw")
        self.structure_patterns = {}
        
    def analyze_file_structure(self, file_path):
        """
        단일 파일의 구조 분석
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 파일명에서 모듈 타입 추출 (정확한 패턴 사용)
            filename = file_path.name
            if 'naver_shopping_' in filename:
                module_type = 'shopping'
            elif 'naver_blog_' in filename:
                module_type = 'blog'
            elif 'naver_trend_' in filename:
                module_type = 'trend'
            elif 'naver_web_' in filename:
                module_type = 'web'
            elif 'naver_shopping_insight_' in filename:
                module_type = 'shopping_insight'
            elif 'naver_category_' in filename:
                module_type = 'category'
            elif 'naver_integrated_' in filename:
                module_type = 'integrated'
            else:
                module_type = 'unknown'
            
            structure_info = self.detect_data_structure(data)
            structure_info['module_type'] = module_type
            structure_info['file_path'] = str(file_path)
            
            return structure_info
            
        except Exception as e:
            return {
                'error': str(e),
                'file_path': str(file_path)
            }
    
    def detect_data_structure(self, data):
        """
        데이터 구조 패턴 감지
        """
        structure = {
            'top_keys': list(data.keys()) if isinstance(data, dict) else [],
            'data_location': None,
            'data_count': 0,
            'structure_type': None
        }
        
        if not isinstance(data, dict):
            structure['structure_type'] = 'not_dict'
            return structure
        
        # Web 타입: data["results"]["web"]["items"] 존재 (가장 먼저 체크)
        if 'results' in data and isinstance(data['results'], dict):
            if 'web' in data['results'] and 'items' in data['results']['web']:
                structure['data_location'] = 'data["results"]["web"]["items"]'
                structure['data_count'] = len(data['results']['web']['items'])
                structure['structure_type'] = 'deep_nested'
                
        # Shopping/Blog 타입: data["items"] 직접 존재
        elif 'items' in data and isinstance(data['items'], list):
            structure['data_location'] = 'data["items"]'
            structure['data_count'] = len(data['items'])
            structure['structure_type'] = 'direct_items'
            
        # Trend 타입: data["results"][n]["data"] 존재
        elif 'results' in data and isinstance(data['results'], list):
            if len(data['results']) > 0 and 'data' in data['results'][0]:
                structure['data_location'] = 'data["results"][n]["data"]'
                
                # 🔧 수정: 다중 호출 전략 지원
                # multi_call_info가 있으면 그 값 사용, 없으면 기존 로직 사용
                if 'multi_call_info' in data and 'successful_results' in data['multi_call_info']:
                    structure['data_count'] = data['multi_call_info']['successful_results']
                    structure['count_method'] = 'multi_call_info'
                else:
                    total_count = 0
                    for result in data['results']:
                        if 'data' in result:
                            total_count += len(result['data'])
                    structure['data_count'] = total_count
                    structure['count_method'] = 'legacy_sum'
                
                structure['structure_type'] = 'nested_results'
                
        # Shopping Insight 타입: data["data"][n]["data"] 존재
        elif 'data' in data and isinstance(data['data'], list):
            if len(data['data']) > 0 and 'data' in data['data'][0]:
                structure['data_location'] = 'data["data"][n]["data"]'
                total_count = 0
                for item in data['data']:
                    if 'data' in item:
                        total_count += len(item['data'])
                structure['data_count'] = total_count
                structure['structure_type'] = 'insight_type'
                
        # Integrated 타입: data["unified_items"] 존재
        elif 'unified_items' in data and isinstance(data['unified_items'], list):
            structure['data_location'] = 'data["unified_items"]'
            structure['data_count'] = len(data['unified_items'])
            structure['structure_type'] = 'integrated_type'
            # 통계 정보도 확인
            if 'statistics' in data and 'total_items' in data['statistics']:
                structure['statistics_count'] = data['statistics']['total_items']
        
        return structure
    
    def analyze_sample_files(self, max_files=20):
        """
        각 모듈별로 고르게 샘플 파일들을 분석하여 구조 패턴 파악
        """
        print(f"구조 분석 시작: 각 모듈별 샘플 분석")
        
        results = {}
        
        # 각 모듈 폴더별로 1개씩 파일 선택
        module_folders = ['shopping', 'blog', 'trend', 'web', 'shopping_insight', 'category', 'integrated']
        
        for module_folder in module_folders:
            module_path = self.raw_path / 'naver' / 'basic' / module_folder
            if module_path.exists():
                # 각 모듈에서 최신 파일 1개 선택
                json_files = list(module_path.rglob("*.json"))
                if json_files:
                    # 최신 파일 선택 (파일명 기준 정렬)
                    latest_file = sorted(json_files)[-1]
                    
                    structure = self.analyze_file_structure(latest_file)
                    module_type = structure.get('module_type', 'unknown')
                    
                    if module_type not in results:
                        results[module_type] = []
                    results[module_type].append(structure)
                    
                    print(f"  {module_folder}: {latest_file.name}")
                else:
                    print(f"  {module_folder}: 파일 없음")
            else:
                print(f"  {module_folder}: 폴더 없음")
                
        print(f"분석 완료: {sum(len(structures) for structures in results.values())}개 파일")
        return results
    
    def print_structure_summary(self, results):
        """
        구조 분석 결과 요약 출력
        """
        print("\n=== 데이터 구조 분석 결과 ===")
        
        for module_type, structures in results.items():
            print(f"\n[{module_type.upper()}] 모듈:")
            print(f"  분석 파일 수: {len(structures)}개")
            
            if structures:
                sample = structures[0]
                if 'error' in sample:
                    print(f"  오류: {sample['error']}")
                else:
                    print(f"  구조 타입: {sample.get('structure_type', 'unknown')}")
                    print(f"  데이터 위치: {sample.get('data_location', 'not_found')}")
                    print(f"  데이터 개수: {sample.get('data_count', 0)}개")
                    print(f"  최상위 키: {sample.get('top_keys', [])[:5]}")
    
    def get_data_count_logic(self, module_type):
        """
        모듈별 정확한 데이터 카운팅 로직 반환
        
        🔧 수정: TREND 모듈에 다중 호출 전략 지원 추가
        """
        if module_type == 'trend':
            # TREND 모듈은 다중 호출 정보 우선 사용
            return '''
if 'multi_call_info' in data and 'successful_results' in data['multi_call_info']:
    return data['multi_call_info']['successful_results']  # 다중 호출 결과
else:
    return sum(len(r.get("data", [])) for r in data.get("results", []))  # 기존 방식
            '''.strip()
        
        logic_map = {
            'shopping': 'len(data.get("items", []))',
            'blog': 'len(data.get("items", []))',
            'web': 'len(data.get("results", {}).get("web", {}).get("items", []))',
            'shopping_insight': 'sum(len(item.get("data", [])) for item in data.get("data", []))',
            'category': 'len(data.get("categories", data.get("items", [])))',
            'integrated': 'len(data.get("unified_items", []))'
        }
        return logic_map.get(module_type, 'len(data.get("items", []))')

def test_structure_analyzer():
    """
    구조 분석기 테스트
    """
    print("=== 구조 분석기 테스트 ===")
    
    analyzer = DataStructureAnalyzer()
    results = analyzer.analyze_sample_files(max_files=14)  # 각 모듈별 2개씩
    analyzer.print_structure_summary(results)
    
    print("\n=== 모듈별 카운팅 로직 ===")
    for module_type in ['shopping', 'blog', 'trend', 'web', 'shopping_insight']:
        logic = analyzer.get_data_count_logic(module_type)
        print(f"{module_type}: {logic}")
    
    return analyzer, results

if __name__ == "__main__":
    test_structure_analyzer()
