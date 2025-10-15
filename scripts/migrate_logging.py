"""
로깅 시스템 마이그레이션 스크립트
기존 코드를 새로운 통합 로깅 시스템으로 마이그레이션
"""

import os
import re
from pathlib import Path
from typing import List, Tuple

def get_category_by_path(file_path: str) -> str:
    """파일 경로에 따라 로그 카테고리 결정"""
    path_lower = file_path.lower()
    
    if 'api' in path_lower or 'apis' in path_lower:
        return 'api'
    elif 'collector' in path_lower:
        return 'collectors'
    elif 'util' in path_lower:
        return 'utils'
    elif 'error' in path_lower or 'exception' in path_lower:
        return 'errors'
    elif 'performance' in path_lower or 'metric' in path_lower:
        return 'performance'
    else:
        return 'general'


def migrate_file(file_path: Path) -> Tuple[bool, str]:
    """단일 파일 마이그레이션"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # 1. import 문 수정
        patterns = [
            # 기본 logging import
            (r'import logging\n', 
             'from utils.common.unified_logger import get_logger\n'),
            
            # from logging import
            (r'from logging import .*\n', 
             'from utils.common.unified_logger import get_logger\n'),
            
            # logging.getLogger
            (r'logging\.getLogger\((.*?)\)', 
             r'get_logger(\1, "{}}")'.format(get_category_by_path(str(file_path)))),
            
            # self.logger = 
            (r'self\.logger = logging\.getLogger\((.*?)\)',
             r'self.logger = get_logger(\1, "{}")'.format(get_category_by_path(str(file_path)))),
            
            # logger = 
            (r'logger = logging\.getLogger\((.*?)\)',
             r'logger = get_logger(\1, "{}")'.format(get_category_by_path(str(file_path)))),
        ]
        
        for pattern, replacement in patterns:
            content = re.sub(pattern, replacement, content)
        
        # 2. setup_logger 함수 호출 수정
        content = re.sub(
            r'from utils\.common\.logging_utils import setup_logger\n',
            'from utils.common.unified_logger import get_logger\n',
            content
        )
        
        content = re.sub(
            r'setup_logger\((.*?)\)',
            r'get_logger(\1, "{}")'.format(get_category_by_path(str(file_path))),
            content
        )
        
        # 3. print() 문을 로깅으로 변경
        content = re.sub(
            r'print\(f?"(.+?)"\)',
            r'logger.info("\1")',
            content
        )
        
        if content != original_content:
            # 백업 생성
            backup_path = file_path.with_suffix('.py.bak')
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(original_content)
            
            # 수정된 내용 저장
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True, f"✅ {file_path.name} 마이그레이션 완료"
        else:
            return False, f"⏭️ {file_path.name} 변경 없음"
            
    except Exception as e:
        return False, f"❌ {file_path.name} 오류: {str(e)}"


def migrate_directory(directory: Path, exclude_dirs: List[str] = None) -> List[Tuple[bool, str]]:
    """디렉토리 전체 마이그레이션"""
    if exclude_dirs is None:
        exclude_dirs = ['__pycache__', '.git', 'venv', 'env', 'logs', 'data', 'backups']
    
    results = []
    
    for py_file in directory.rglob('*.py'):
        # 제외 디렉토리 확인
        if any(excluded in py_file.parts for excluded in exclude_dirs):
            continue
        
        # unified_logger.py 자체는 제외
        if py_file.name == 'unified_logger.py':
            continue
        
        # logging_utils.py는 유지
        if py_file.name == 'logging_utils.py':
            continue
            
        result = migrate_file(py_file)
        results.append(result)
    
    return results


def generate_migration_report(results: List[Tuple[bool, str]]) -> str:
    """마이그레이션 리포트 생성"""
    successful = sum(1 for success, _ in results if success)
    skipped = sum(1 for success, _ in results if not success and "변경 없음" in _)
    failed = sum(1 for success, _ in results if not success and "오류" in _)
    
    report = f"""
# 로깅 시스템 마이그레이션 리포트

## 📊 요약
- 전체 파일: {len(results)}개
- 성공: {successful}개
- 건너뜀: {skipped}개
- 실패: {failed}개

## 📋 상세 내역
"""
    
    for success, message in results:
        report += f"- {message}\n"
    
    return report


def main():
    """메인 실행 함수"""
    print("🔧 로깅 시스템 마이그레이션 시작...")
    
    # 프로젝트 루트 경로
    project_root = Path("D:/구매대행분석")
    
    # 마이그레이션 대상 디렉토리
    target_dirs = [
        project_root / "src",
        project_root / "utils",
    ]
    
    all_results = []
    
    for target_dir in target_dirs:
        if target_dir.exists():
            print(f"\n📂 {target_dir} 처리 중...")
            results = migrate_directory(target_dir)
            all_results.extend(results)
    
    # 리포트 생성 및 저장
    report = generate_migration_report(all_results)
    
    report_path = project_root / "logs" / "migration_report.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n✅ 마이그레이션 완료!")
    print(f"📄 리포트 저장: {report_path}")
    
    # 요약 출력
    successful = sum(1 for success, _ in all_results if success)
    print(f"\n📊 결과: {successful}/{len(all_results)} 파일 마이그레이션 성공")


if __name__ == "__main__":
    # 실행 전 확인
    response = input("⚠️ 로깅 시스템 마이그레이션을 시작하시겠습니까? (y/n): ")
    if response.lower() == 'y':
        main()
    else:
        print("❌ 마이그레이션 취소됨")
