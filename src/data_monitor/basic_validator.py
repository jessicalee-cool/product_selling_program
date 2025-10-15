"""
기본 검증기 - 데이터 파일의 기본적인 품질 검증
파일 존재, 크기, 구조, 내용의 정확성을 단순하고 명확하게 검증
"""

import json
import os
from pathlib import Path
from datetime import datetime
from structure_analyzer import DataStructureAnalyzer

class BasicDataValidator:
    """
    수집된 데이터 파일의 기본 품질을 검증
    단순하고 정확한 검증으로 신뢰할 수 있는 결과 제공
    """
    
    def __init__(self):
        self.analyzer = DataStructureAnalyzer()
        self.validation_results = []
        
    def validate_file(self, file_path):
        """
        단일 파일에 대한 종합 검증 수행
        """
        result = {
            'file_path': str(file_path),
            'file_name': file_path.name,
            'validation_time': datetime.now(),
            'overall_status': 'UNKNOWN',
            'checks': {}
        }
        
        # 1단계: 파일 기본 검증
        file_check = self.check_file_basics(file_path)
        result['checks']['file_basics'] = file_check
        
        if not file_check['passed']:
            result['overall_status'] = 'FAIL'
            return result
            
        # 2단계: JSON 구조 검증
        json_check = self.check_json_structure(file_path)
        result['checks']['json_structure'] = json_check
        
        if not json_check['passed']:
            result['overall_status'] = 'FAIL'
            return result
            
        # 3단계: 데이터 내용 검증
        content_check = self.check_data_content(file_path, json_check['data'])
        result['checks']['data_content'] = content_check
        
        # 최종 상태 결정
        if content_check['passed']:
            if content_check.get('has_warnings', False):
                result['overall_status'] = 'WARNING'
            else:
                result['overall_status'] = 'PASS'
        else:
            result['overall_status'] = 'FAIL'
            
        return result
    
    def check_file_basics(self, file_path):
        """
        파일의 기본적인 존재 여부와 크기 확인
        """
        check = {
            'name': 'File Basics',
            'passed': False,
            'details': {}
        }
        
        try:
            if not file_path.exists():
                check['details']['error'] = 'File does not exist'
                return check
                
            stat = file_path.stat()
            file_size = stat.st_size
            
            check['details']['size_bytes'] = file_size
            check['details']['created'] = datetime.fromtimestamp(stat.st_ctime)
            check['details']['modified'] = datetime.fromtimestamp(stat.st_mtime)
            
            # 크기 검증 (최소 100바이트, 최대 100MB)
            if file_size < 100:
                check['details']['error'] = f'File too small: {file_size} bytes'
                return check
            elif file_size > 100 * 1024 * 1024:  # 100MB
                check['details']['warning'] = f'File very large: {file_size} bytes'
                
            check['passed'] = True
            
        except Exception as e:
            check['details']['error'] = str(e)
            
        return check
    
    def check_json_structure(self, file_path):
        """
        JSON 파일의 구조적 유효성 검증
        """
        check = {
            'name': 'JSON Structure',
            'passed': False,
            'details': {},
            'data': None
        }
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            check['data'] = data
            check['details']['json_valid'] = True
            check['details']['data_type'] = type(data).__name__
            
            if not isinstance(data, dict):
                check['details']['error'] = f'Expected dict, got {type(data).__name__}'
                return check
                
            check['details']['top_keys'] = list(data.keys())
            check['details']['key_count'] = len(data.keys())
            
            # 필수 메타데이터 확인
            required_keys = ['metadata', 'api_module']
            missing_keys = [key for key in required_keys if key not in data]
            if missing_keys:
                check['details']['warning'] = f'Missing metadata keys: {missing_keys}'
            
            check['passed'] = True
            
        except json.JSONDecodeError as e:
            check['details']['error'] = f'Invalid JSON: {e}'
        except Exception as e:
            check['details']['error'] = f'Read error: {e}'
            
        return check
    
    def check_data_content(self, file_path, data):
        """
        데이터 내용의 정확성 검증
        """
        check = {
            'name': 'Data Content',
            'passed': False,
            'details': {}
        }
        
        try:
            # 구조 분석으로 모듈 타입과 데이터 위치 파악
            structure = self.analyzer.analyze_file_structure(file_path)
            
            module_type = structure.get('module_type', 'unknown')
            structure_type = structure.get('structure_type', None)
            data_location = structure.get('data_location', None)
            data_count = structure.get('data_count', 0)
            
            check['details']['module_type'] = module_type
            check['details']['structure_type'] = structure_type
            check['details']['data_location'] = data_location
            check['details']['data_count'] = data_count
            
            # 모듈 타입별 검증
            if module_type == 'unknown':
                check['details']['warning'] = 'Unknown module type'
                check['has_warnings'] = True
            
            if structure_type is None:
                check['details']['error'] = 'Could not detect data structure'
                return check
                
            # 데이터 개수 검증
            if data_count == 0:
                if module_type in ['shopping', 'blog', 'web']:
                    # Shopping/Blog/Web에서 0개는 경고 (검색 결과 없을 수 있음)
                    check['details']['warning'] = f'No data items found ({module_type})'
                    check['has_warnings'] = True
                elif module_type in ['trend', 'shopping_insight']:
                    # Trend/Shopping Insight에서 0개는 오류
                    check['details']['error'] = f'No data found in {module_type} (unexpected)'
                    return check
                    
            # 타임스탬프 검증
            timestamp_check = self.check_timestamp(data)
            if timestamp_check:
                check['details']['timestamp'] = timestamp_check
                
            check['passed'] = True
            
        except Exception as e:
            check['details']['error'] = f'Content analysis error: {e}'
            
        return check
    
    def check_timestamp(self, data):
        """
        타임스탬프 존재 및 유효성 검증
        """
        timestamp_info = {}
        
        # 다양한 타임스탬프 필드 확인
        timestamp_fields = ['timestamp', 'search_time', 'collection_time']
        
        for field in timestamp_fields:
            if field in data:
                timestamp_info[field] = data[field]
                
        # metadata 내부 타임스탬프 확인
        if 'metadata' in data and isinstance(data['metadata'], dict):
            for field in timestamp_fields:
                if field in data['metadata']:
                    timestamp_info[f'metadata.{field}'] = data['metadata'][field]
                    
        return timestamp_info if timestamp_info else None
    
    def validate_multiple_files(self, file_paths, max_files=10):
        """
        여러 파일에 대한 배치 검증
        """
        print(f"기본 검증 시작: 최대 {max_files}개 파일")
        
        results = []
        processed = 0
        
        for file_path in file_paths:
            if processed >= max_files:
                break
                
            result = self.validate_file(file_path)
            results.append(result)
            processed += 1
            
        print(f"검증 완료: {processed}개 파일")
        return results
    
    def print_validation_summary(self, results):
        """
        검증 결과 요약 출력
        """
        if not results:
            print("검증 결과가 없습니다.")
            return
            
        print(f"\n=== 검증 결과 요약 ({len(results)}개 파일) ===")
        
        # 상태별 분류
        status_counts = {}
        for result in results:
            status = result['overall_status']
            status_counts[status] = status_counts.get(status, 0) + 1
            
        for status, count in status_counts.items():
            print(f"{status}: {count}개")
            
        print("\n=== 상세 결과 ===")
        for result in results:
            status = result['overall_status']
            file_name = result['file_name']
            
            print(f"\n[{status}] {file_name}")
            
            # 각 검증 단계 결과
            for check_name, check_result in result['checks'].items():
                passed = "OK" if check_result['passed'] else "FAIL"
                print(f"  {passed} {check_result['name']}")
                
                # 오류나 경고 표시
                if 'error' in check_result.get('details', {}):
                    print(f"    오류: {check_result['details']['error']}")
                elif 'warning' in check_result.get('details', {}):
                    print(f"    경고: {check_result['details']['warning']}")
                elif check_result['passed']:
                    # 간단한 성공 정보
                    details = check_result.get('details', {})
                    if 'data_count' in details:
                        print(f"    데이터: {details['data_count']}개")

def test_basic_validator():
    """
    기본 검증기 테스트
    """
    print("=== 기본 검증기 테스트 ===")
    
    validator = BasicDataValidator()
    
    # 최신 파일들 몇 개 선택
    raw_path = Path("D:/구매대행분석/data/raw")
    latest_files = []
    
    # 각 모듈별로 최신 파일 1개씩 선택
    module_folders = ['shopping', 'blog', 'trend', 'web', 'integrated']
    
    for module_folder in module_folders:
        module_path = raw_path / 'naver' / 'basic' / module_folder
        if module_path.exists():
            json_files = list(module_path.rglob("*.json"))
            if json_files:
                latest_file = sorted(json_files)[-1]
                latest_files.append(latest_file)
                
    # 검증 실행
    results = validator.validate_multiple_files(latest_files, max_files=5)
    validator.print_validation_summary(results)
    
    return validator, results

if __name__ == "__main__":
    test_basic_validator()
