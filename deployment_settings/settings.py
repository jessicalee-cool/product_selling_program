"""
PC 이동성 최적화 설정 - deployment_settings 버전
- deployment_settings 폴더로 격리
- 민감 정보 보호
- PathManager/DataPathManager와 협력

작성일: 2024-12-26
버전: 3.0 - 보안 구조 개선
"""

import os
from pathlib import Path
import sys

# deployment_settings 폴더 경로
DEPLOYMENT_DIR = Path(__file__).parent

# .env 파일 로드 (deployment_settings 폴더에서)
def load_env():
    """deployment_settings/.env 파일 로더"""
    env_file = DEPLOYMENT_DIR / '.env'
    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ.setdefault(key.strip(), value.strip())

# .env 파일 로드
load_env()

# ========================
# PC 종속 설정 (민감 정보)
# ========================

# 1. 설치 경로 (PC마다 다름)
INSTALL_DIR = Path(os.getenv('PURCHASE_ANALYSIS_DIR', 'D:/구매대행분석'))

# 2. API 인증 정보 (보안 필요)
NAVER_CLIENT_ID = os.getenv('NAVER_CLIENT_ID', '')
NAVER_CLIENT_SECRET = os.getenv('NAVER_CLIENT_SECRET', '')

# 추가 API 키 (로테이션용)
NAVER_CLIENT_ID_2 = os.getenv('NAVER_CLIENT_ID_2', '')
NAVER_CLIENT_SECRET_2 = os.getenv('NAVER_CLIENT_SECRET_2', '')

# 3. 환경 구분
ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')
DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
TEST_MODE = os.getenv('TEST_MODE', 'false').lower() == 'true'

# 4. 로깅 설정
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# ========================
# PathManager 연동 (config 폴더 활용)
# ========================
def get_path_manager():
    """기존 PathManager 가져오기"""
    if str(INSTALL_DIR) not in sys.path:
        sys.path.insert(0, str(INSTALL_DIR))
    
    try:
        from utils.common.path_manager import get_path_manager as _get_pm
        pm = _get_pm()
        # 설치 경로 주입
        if hasattr(pm, 'project_root'):
            pm.project_root = str(INSTALL_DIR)
        return pm
    except ImportError as e:
        if DEBUG:
            print(f"PathManager 임포트 실패: {e}")
        return None

# ========================
# DataPathManager 연동 (config/data_paths.ini 사용)
# ========================
def get_data_path_manager():
    """기존 DataPathManager 가져오기"""
    try:
        from utils.common.data_path_manager import DataPathManager
        # config 폴더의 ini 파일 사용
        ini_path = INSTALL_DIR / 'config' / 'data_paths.ini'
        if ini_path.exists():
            return DataPathManager(str(ini_path))
        else:
            if DEBUG:
                print(f"data_paths.ini 파일 없음: {ini_path}")
            return None
    except ImportError as e:
        if DEBUG:
            print(f"DataPathManager 임포트 실패: {e}")
        return None

# ========================
# 보안 검증
# ========================
def check_security():
    """보안 설정 검증"""
    issues = []
    
    # .env 파일 권한 체크
    env_file = DEPLOYMENT_DIR / '.env'
    if env_file.exists():
        # Git에 추가되었는지 확인
        gitignore_file = DEPLOYMENT_DIR / '.gitignore'
        if gitignore_file.exists():
            with open(gitignore_file, 'r', encoding='utf-8') as f:
                if '.env' not in f.read():
                    issues.append(".env 파일이 .gitignore에 없음!")
        else:
            issues.append(".gitignore 파일 없음!")
    
    # API 키 설정 확인
    if not NAVER_CLIENT_ID:
        issues.append("API 키 미설정")
    elif len(NAVER_CLIENT_ID) < 10:
        issues.append("API 키가 너무 짧음 (테스트용?)")
    
    return issues

# ========================
# 시스템 준비 상태
# ========================
def is_ready():
    """시스템 준비 상태 종합 확인"""
    print("=" * 50)
    print("시스템 준비 상태 검사")
    print("=" * 50)
    
    # 경로 확인
    print("\n[경로 설정]")
    print(f"  설치 경로: {INSTALL_DIR}")
    print(f"  설정 경로: {DEPLOYMENT_DIR}")
    print(f"  경로 존재: {INSTALL_DIR.exists()}")
    
    # 관리자 연동
    print("\n[시스템 연동]")
    pm = get_path_manager()
    dpm = get_data_path_manager()
    print(f"  PathManager: {'OK' if pm else 'X'}")
    print(f"  DataPathManager: {'OK' if dpm else 'X'}")
    
    # 보안 체크
    print("\n[보안 설정]")
    security_issues = check_security()
    if security_issues:
        for issue in security_issues:
            print(f"  WARNING: {issue}")
    else:
        print("  OK: 보안 설정 정상")
    
    # 환경 정보
    print("\n[환경 정보]")
    print(f"  환경: {ENVIRONMENT}")
    print(f"  디버그: {DEBUG}")
    print(f"  테스트: {TEST_MODE}")
    
    print("=" * 50)
    
    return pm is not None and dpm is not None and not security_issues

# ========================
# 메인 실행
# ========================
if __name__ == "__main__":
    is_ready()
