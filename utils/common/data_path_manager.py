"""
data_paths.ini 파일을 읽어서 경로를 관리하는 유틸리티
프로세서들이 ini 파일의 경로를 참조하도록 지원
"""

import configparser
import os
from pathlib import Path

class DataPathManager:
    """data_paths.ini 기반 경로 관리자"""
    
    def __init__(self, config_path=None):
        """
        초기화
        
        Args:
            config_path: ini 파일 경로 (기본값: config/data_paths.ini)
        """
        if config_path is None:
            config_path = r"D:\구매대행분석\config\data_paths.ini"
        
        self.config = configparser.ConfigParser()
        self.config.read(config_path, encoding='utf-8')
        
        # 경로 섹션 로드
        self.paths = dict(self.config['paths'])
        
        # 프로세서 정보 로드
        if 'processors' in self.config:
            self.processors = dict(self.config['processors'])
        
        # 설명 정보 로드
        if 'description' in self.config:
            self.descriptions = dict(self.config['description'])
    
    def get_path(self, key):
        """특정 키의 경로 반환"""
        return self.paths.get(key)
    
    def get_naver_level_path(self, level):
        """네이버 레벨별 경로 반환
        
        Args:
            level: 1, 2, 3, 4 또는 'level1', 'level2', 'level3', 'level4'
        
        Returns:
            경로 문자열
        """
        if isinstance(level, int):
            key = f"naver_level{level}"
        else:
            key = f"naver_{level}" if not level.startswith('naver_') else level
        
        return self.paths.get(key)
    
    def get_processor_info(self, version):
        """프로세서 버전 정보 반환"""
        if version.startswith('v'):
            return self.processors.get(version)
        return None
    
    def print_structure(self):
        """현재 설정된 전체 경로 구조 출력"""
        print("=" * 80)
        print("데이터 경로 구조 (data_paths.ini)")
        print("=" * 80)
        
        # 원본 데이터
        print("\n[원본 데이터]")
        for key, path in self.paths.items():
            if key.startswith('raw_'):
                print(f"  {key}: {path}")
        
        # 네이버 처리 데이터
        print("\n[네이버 처리 데이터]")
        for i in range(1, 5):
            key = f"naver_level{i}"
            if key in self.paths:
                desc = self.descriptions.get(f"level{i}_{self.processors.get(f'v{i}', '')}", "")
                print(f"  Level {i}: {self.paths[key]}")
                if desc:
                    print(f"    → {desc}")
        
        # 통합 데이터
        print("\n[통합 데이터]")
        for key, path in self.paths.items():
            if key.startswith('integrated_'):
                print(f"  {key}: {path}")
        
        # 캐시
        print("\n[캐시]")
        for key, path in self.paths.items():
            if key.startswith('cache_'):
                print(f"  {key}: {path}")
    
    def validate_paths(self):
        """모든 경로가 존재하는지 확인"""
        print("\n경로 유효성 검사:")
        print("-" * 40)
        
        missing = []
        for key, path in self.paths.items():
            if not os.path.exists(path):
                missing.append((key, path))
                print(f"  X {key}: 경로 없음")
            else:
                print(f"  O {key}: 존재")
        
        if missing:
            print(f"\n누락된 경로 {len(missing)}개 발견")
            create = input("누락된 경로를 생성하시겠습니까? (y/n): ")
            if create.lower() == 'y':
                for key, path in missing:
                    os.makedirs(path, exist_ok=True)
                    print(f"  생성됨: {path}")
        else:
            print("\n모든 경로가 정상입니다.")
        
        return len(missing) == 0

if __name__ == "__main__":
    # 테스트
    manager = DataPathManager()
    
    # 구조 출력
    manager.print_structure()
    
    # 경로 검증
    print("\n" + "=" * 80)
    manager.validate_paths()
    
    # 샘플 경로 조회
    print("\n" + "=" * 80)
    print("샘플 경로 조회:")
    print(f"naver_level1: {manager.get_naver_level_path(1)}")
    print(f"naver_level4: {manager.get_naver_level_path(4)}")
