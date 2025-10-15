@echo off
:: ================================================
:: MCP 통합 설치 마스터 스크립트
:: 모든 MCP 도구 자동 설치 및 설정
:: ================================================

echo ================================================
echo     MCP 통합 설치 마스터 v1.0
echo     구매대행분석 프로젝트
echo ================================================
echo.
echo 이 스크립트는 다음 작업을 수행합니다:
echo   1. 필요한 MCP 도구 일괄 설치
echo   2. Claude Desktop 설정 자동 구성
echo   3. PostgreSQL 다운로드 및 설치 안내
echo   4. 연결 테스트 준비
echo.
echo ================================================
pause

:: Step 1: MCP 도구 설치
echo.
echo [단계 1/4] MCP 도구 일괄 설치
echo ================================================
call D:\구매대행분석\install_all_mcp.bat

:: Step 2: PostgreSQL 설치 확인
echo.
echo [단계 2/4] PostgreSQL 설치 확인
echo ================================================
echo.

psql --version >nul 2>&1
if %errorLevel% equ 0 (
    echo [확인] PostgreSQL이 이미 설치되어 있습니다.
) else (
    echo [안내] PostgreSQL이 설치되어 있지 않습니다.
    echo.
    echo PostgreSQL을 설치하시겠습니까? (Y/N)
    set /p INSTALL_PG=
    
    if /i "!INSTALL_PG!"=="Y" (
        echo PostgreSQL 다운로드 페이지를 엽니다...
        start https://www.postgresql.org/download/windows/
        echo.
        echo PostgreSQL 설치 후 이 창으로 돌아와 Enter를 누르세요.
        pause
    )
)

:: Step 3: Claude 설정
echo.
echo [단계 3/4] Claude Desktop MCP 설정
echo ================================================
call D:\구매대행분석\setup_claude_config.bat

:: Step 4: 완료 및 안내
echo.
echo [단계 4/4] 설치 완료
echo ================================================
echo.
echo ✅ MCP 도구 설치 완료!
echo ✅ Claude Desktop 설정 완료!
echo.
echo ================================================
echo     다음 단계
echo ================================================
echo.
echo 1. Claude Desktop 재시작
echo    - 현재 실행 중인 Claude를 완전히 종료
echo    - Claude Desktop 다시 실행
echo.
echo 2. PostgreSQL 데이터베이스 초기화 (필요시)
echo    - pgAdmin 실행
echo    - purchase_db 데이터베이스 생성
echo    - D:\구매대행분석\database\init_v_series.sql 실행
echo.
echo 3. MCP 연결 테스트
echo    - Claude에서 "현재 디렉토리 파일 목록" 요청
echo    - PostgreSQL 버전 확인 요청
echo.
echo ================================================
echo.
echo 모든 설정이 완료되었습니다!
echo.
pause