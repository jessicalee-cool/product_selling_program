"""
경로 관리 모듈 - 단순화 버전

이 모듈은 프로젝트의 파일 경로를 관리하는 유틸리티입니다.
- 설정파일(paths.json) 연계 유지
- 출력 최소화 (Silent Operation)
- 단순하고 직관적인 구조
- 빠른 초기화 및 안정적 동작
"""

import os
import json
import datetime
from typing import Dict, Optional, Any


class PathManager:
    """단순하고 직관적인 경로 관리 클래스"""
    
    def __init__(self):
        """PathManager 초기화 - Silent Operation"""
        self.project_root = self._find_project_root()
        self.paths_config = self._load_paths_config()
        self._ensure_base_directories()
    
    def _find_project_root(self) -> str:
        """프로젝트 루트 디렉토리 찾기 - 단순 방식"""
        # 현재 파일 위치에서 시작
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 상위 디렉토리로 이동하면서 프로젝트 루트 찾기
        for _ in range(5):  # 최대 5단계 상위까지
            indicators = ['config', 'src', 'utils', 'data']
            if all(os.path.exists(os.path.join(current_dir, indicator)) for indicator in indicators):
                return current_dir
            
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:  # 루트 도달
                break
            current_dir = parent_dir
        
        # 대체 경로 시도
        alt_paths = ["D:\\구매대행분석", "D:/구매대행분석"]
        for path in alt_paths:
            if os.path.exists(path):
                return path
                
        # 기본값 반환
        return "D:\\구매대행분석"
    
    def _load_paths_config(self) -> Dict:
        """paths.json 설정 파일 로드 - 오류 시 기본값 반환"""
        paths_file = os.path.join(self.project_root, 'config', 'data_path', 'paths.json')
        
        try:
            if os.path.exists(paths_file):
                with open(paths_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass  # Silent 실패
        
        # 기본 설정 반환
        return {
            "base_paths": {
                "raw_data": os.path.join(self.project_root, "data", "raw")
            },
            # processed_paths 제거 - 2025-08-08
            # 현재 시스템은 naver/level1~4 구조만 사용
            # "processed_paths": {
            #     "keywords": os.path.join(self.project_root, "data", "processed", "keywords"),
            #     "trends": os.path.join(self.project_root, "data", "processed", "trends"),
            #     "analysis": os.path.join(self.project_root, "data", "processed", "analysis")
            # },
            "source_paths": {
                "naver": os.path.join(self.project_root, "data", "raw", "naver"),
                "kakao": os.path.join(self.project_root, "data", "raw", "kakao")
                # "google": os.path.join(self.project_root, "data", "raw", "google")  # 주석처리: 특별한 경우가 아닌 이상 사용하지 않음
            },
            "collector_types": {
                "naver": {
                    "basic": {
                        "paths": ["shopping", "blog", "news", "trend", "shopping_insight", "category", "web", "datalab", "integrated"]
                    },
                    "enhanced": {
                        "paths": ["shopping_insight", "trend_analysis", "integrated_insights"]
                    }
                },
                "kakao": {
                    "basic": {
                        "paths": ["blog", "cafearticle", "integrated"]
                    }
                }
            },
            "naming_patterns": {
                "raw_data": "{YYYYmmdd}_{HHMMSS}_{source}_{type}_{keyword}.json"
            }
        }
    
    def _ensure_base_directories(self):
        """기본 디렉토리 생성 - Silent Operation"""
        try:
            # processed_paths 제외 - 2025-08-08
            # 현재 시스템은 ProcessorPathManager가 관리
            for category in ['base_paths', 'source_paths']:
                if category in self.paths_config:
                    for _, path in self.paths_config[category].items():
                        os.makedirs(path, exist_ok=True)
        except:
            pass  # Silent 실패
    
    def get_project_root(self) -> str:
        """프로젝트 루트 디렉토리 반환"""
        return self.project_root
    
    def get_raw_data_path(self) -> str:
        """원시 데이터 디렉토리 경로 반환"""
        raw_data_path = os.path.join(self.project_root, "data", "raw")
        os.makedirs(raw_data_path, exist_ok=True)
        return raw_data_path
    
    def get_raw_path(self, platform: str, today: str = None, collector_type: str = "basic") -> str:
        """원시 데이터 경로 반환 (카카오 데이터 세이버 호환용)"""
        base_path = os.path.join(self.project_root, "data", "raw", platform)
        if collector_type:
            base_path = os.path.join(base_path, collector_type)
        if today:
            base_path = os.path.join(base_path, today)
        os.makedirs(base_path, exist_ok=True)
        return base_path
    
    def get_path(self, path_type: str, path_name: str = None, platform: str = None) -> str:
        """설정 기반 경로 반환"""
        try:
            # 매핑 경로 처리 (최우선)
            if path_type.startswith('mapping_naver_'):
                mapping_type = path_type.replace('mapping_naver_', '')
                config_mapping_path = os.path.join(self.project_root, 'config', 'mapping', 'naver')
                
                # 매핑 타입별 파일 매핑
                mapping_files = {
                    'categories': 'naver_categories.json',
                    'category_mapping': 'naver_category_mapping.json',
                    'search_config': 'naver_search_config.json',
                    'search_optimization': 'naver_search_optimization.json',
                    'demographics': 'naver_demographics.json',
                    'price_ranges': 'naver_price_ranges.json',
                    'category_hierarchy': 'naver_category_hierarchy.json',
                    'category_enhancement': 'naver_category_enhancement.json',
                    'settings': 'naver_settings.json'
                }
                
                if mapping_type in mapping_files:
                    file_path = os.path.join(config_mapping_path, mapping_files[mapping_type])
                    # 디렉토리 생성
                    os.makedirs(config_mapping_path, exist_ok=True)
                    return file_path
                else:
                    # 기본 매핑 경로
                    return os.path.join(config_mapping_path, f'naver_{mapping_type}.json')
            
            # 카카오 매핑 경로 처리 추가
            elif path_type.startswith('mapping_kakao_'):
                mapping_type = path_type.replace('mapping_kakao_', '')
                config_mapping_path = os.path.join(self.project_root, 'config', 'mapping', 'kakao')
                
                # 카카오 매핑 타입별 파일 매핑
                mapping_files = {
                    'categories': 'kakao_categories.json',
                    'category_mapping': 'kakao_category_mapping.json',
                    'search_config': 'kakao_search_config.json',
                    'search_optimization': 'kakao_search_optimization.json',
                    'demographics': 'kakao_demographics.json',
                    'price_ranges': 'kakao_price_ranges.json',
                    'category_hierarchy': 'kakao_category_hierarchy.json',
                    'category_enhancement': 'kakao_category_enhancement.json',
                    'settings': 'kakao_settings.json'
                }
                
                if mapping_type in mapping_files:
                    file_path = os.path.join(config_mapping_path, mapping_files[mapping_type])
                    # 디렉토리 생성
                    os.makedirs(config_mapping_path, exist_ok=True)
                    return file_path
                else:
                    # 기본 카카오 매핑 경로
                    return os.path.join(config_mapping_path, f'kakao_{mapping_type}.json')
            
            # 기본 경로 조회
            if path_type == 'base_paths' and path_name:
                if path_type in self.paths_config and path_name in self.paths_config[path_type]:
                    return self.paths_config[path_type][path_name]
                    
            elif path_type == 'processed_paths' and path_name:
                if path_type in self.paths_config and path_name in self.paths_config[path_type]:
                    return self.paths_config[path_type][path_name]
                    
            elif path_type == 'source_paths' and platform:
                if path_type in self.paths_config and platform in self.paths_config[path_type]:
                    source_path = self.paths_config[path_type][platform]
                    
                    # 하위 경로 처리
                    if path_name and platform in self.paths_config.get('collector_types', {}):
                        for collector_type, config in self.paths_config['collector_types'][platform].items():
                            if 'paths' in config and path_name in config['paths']:
                                return os.path.join(source_path, collector_type, path_name)
                    
                    if path_name:
                        return os.path.join(source_path, path_name)
                    
                    return source_path
        except:
            pass  # Silent 실패
        
        # 기본 경로 구성
        if path_type == 'base_paths':
            return os.path.join(self.project_root, "data", "raw", path_name or "")
        elif path_type == 'processed_paths':
            return os.path.join(self.project_root, "data", "processed", path_name or "")
        elif path_type == 'source_paths':
            platform_path = os.path.join(self.project_root, "data", "raw", platform or "")
            if path_name:
                return os.path.join(platform_path, path_name)
            return platform_path
        
        return os.path.join(self.project_root, path_type, path_name or "")
    
    def ensure_directory(self, path: str) -> str:
        """디렉토리 생성 - Silent Operation"""
        try:
            if not os.path.isabs(path):
                path = os.path.join(self.project_root, path)
            os.makedirs(path, exist_ok=True)
        except:
            pass  # Silent 실패
        return path
    
    def generate_file_name(self, platform: str, data_type: str, keyword: str, extension: str = "json") -> str:
        """파일명 생성"""
        now = datetime.datetime.now()
        
        # 안전한 키워드 생성
        safe_keyword = "".join(c for c in keyword if c.isalnum() or c in [' ', '_', '-'])
        safe_keyword = safe_keyword.replace(' ', '_')
        
        # 명명 패턴 사용
        try:
            if 'naming_patterns' in self.paths_config and 'raw_data' in self.paths_config['naming_patterns']:
                pattern = self.paths_config['naming_patterns']['raw_data']
                filename = pattern.format(
                    YYYYmmdd=now.strftime('%Y%m%d'),
                    HHMMSS=now.strftime('%H%M%S'),
                    source=platform,
                    type=data_type,
                    keyword=safe_keyword
                )
            else:
                # 기본 패턴
                filename = f"{now.strftime('%Y%m%d')}_{now.strftime('%H%M%S')}_{platform}_{data_type}_{safe_keyword}.{extension}"
        except:
            # 최후의 기본 패턴
            filename = f"{now.strftime('%Y%m%d')}_{now.strftime('%H%M%S')}_{platform}_{data_type}_{safe_keyword}.{extension}"
        
        if not filename.endswith(f".{extension}"):
            filename = f"{filename}.{extension}"
            
        return filename
    
    def generate_file_path(self, platform: str, data_type: str, keyword: str, extension: str = "json") -> str:
        """파일 전체 경로 생성 - 날짜 폴더 포함"""
        filename = self.generate_file_name(platform, data_type, keyword, extension)
        base_dir = self.get_path('source_paths', data_type, platform)
        
        # 날짜 폴더 처리
        use_date_folders = self.paths_config.get('directory_structure', {}).get('use_date_folders', True)
        if use_date_folders:
            date_format = self.paths_config.get('directory_structure', {}).get('date_folder_format', 'YYYY-MM-DD')
            now = datetime.datetime.now()
            
            if date_format == 'YYYY-MM-DD':
                date_folder = now.strftime('%Y-%m-%d')
            else:
                date_folder = now.strftime('%Y-%m-%d')  # 기본값
                
            final_dir = os.path.join(base_dir, date_folder)
        else:
            final_dir = base_dir
        
        # 디렉토리 생성
        self.ensure_directory(final_dir)
        
        return os.path.join(final_dir, filename)
    
    def get_config_path(self, *path_parts) -> str:
        """설정 파일 경로 생성"""
        elements = ['config']
        elements.extend(path_parts)
        return os.path.join(self.project_root, *elements)
    
    def get_collector_config(self, platform: str, collector_type: str) -> Dict:
        """수집기 설정 반환"""
        try:
            if ('collector_types' in self.paths_config and 
                    platform in self.paths_config['collector_types'] and
                    collector_type in self.paths_config['collector_types'][platform]):
                return self.paths_config['collector_types'][platform][collector_type]
        except:
            pass  # Silent 실패
        return {}
    
    def get_full_path(self, path_elements, ensure_dir: bool = True) -> str:
        """전체 경로 생성"""
        try:
            if isinstance(path_elements, str):
                full_path = os.path.join(self.project_root, path_elements)
            elif isinstance(path_elements, list):
                full_path = os.path.join(self.project_root, *path_elements)
            else:
                full_path = os.path.join(self.project_root, str(path_elements))
                
            if ensure_dir:
                dir_path = os.path.dirname(full_path) if '.' in os.path.basename(full_path) else full_path
                if not os.path.exists(dir_path):
                    os.makedirs(dir_path, exist_ok=True)
                
            return full_path
        except:
            # 기본 경로 반환
            if isinstance(path_elements, list):
                return os.path.join(self.project_root, *path_elements)
            return os.path.join(self.project_root, str(path_elements))
    
    def load_json_config(self, config_path: str, default: Optional[Dict] = None) -> Dict[str, Any]:
        """
        JSON 설정 파일 로드
        
        Args:
            config_path: JSON 파일 경로 (상대 경로 또는 절대 경로)
            default: 파일이 없을 경우 반환할 기본값
            
        Returns:
            JSON 데이터 또는 기본값
        """
        try:
            # 상대 경로인 경우 프로젝트 루트 기준으로 변환
            if not os.path.isabs(config_path):
                config_path = os.path.join(self.project_root, config_path)
            
            # 파일 존재 확인
            if not os.path.exists(config_path):
                return default if default is not None else {}
            
            # JSON 로드
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
                
        except Exception as e:
            # 오류 발생 시 기본값 반환
            return default if default is not None else {}
    
    def save_json_config(self, config_path: str, data: Dict[str, Any], ensure_parent: bool = True) -> bool:
        """
        JSON 설정 파일 저장
        
        Args:
            config_path: JSON 파일 경로 (상대 경로 또는 절대 경로)
            data: 저장할 데이터
            ensure_parent: 부모 디렉토리 자동 생성 여부
            
        Returns:
            성공 여부
        """
        try:
            # 상대 경로인 경우 프로젝트 루트 기준으로 변환
            if not os.path.isabs(config_path):
                config_path = os.path.join(self.project_root, config_path)
            
            # 부모 디렉토리 생성
            if ensure_parent:
                parent_dir = os.path.dirname(config_path)
                if not os.path.exists(parent_dir):
                    os.makedirs(parent_dir, exist_ok=True)
            
            # JSON 저장
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            return False


# 단순한 전역 인스턴스 관리
_path_manager = None

def get_path_manager() -> PathManager:
    """PathManager 인스턴스 반환"""
    global _path_manager
    if _path_manager is None:
        _path_manager = PathManager()
    return _path_manager
