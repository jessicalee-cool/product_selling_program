@echo off
setlocal EnableDelayedExpansion

:: ================================================
:: Claude Desktop MCP 설정 자동 구성
:: ================================================

echo ================================================
echo    Claude Desktop MCP 설정 구성
echo ================================================
echo.

:: Claude 설정 파일 경로
set CONFIG_DIR=%APPDATA%\Claude
set CONFIG_FILE=%CONFIG_DIR%\claude_desktop_config.json

:: 설정 디렉토리 생성
if not exist "%CONFIG_DIR%" (
    echo [생성] Claude 설정 디렉토리 생성 중...
    mkdir "%CONFIG_DIR%"
)

:: 기존 설정 백업
if exist "%CONFIG_FILE%" (
    set BACKUP_FILE=%CONFIG_FILE%.backup_%date:~0,4%%date:~5,2%%date:~8,2%_%time:~0,2%%time:~3,2%%time:~6,2%
    set BACKUP_FILE=!BACKUP_FILE: =0!
    echo [백업] 기존 설정 파일 백업 중...
    copy "%CONFIG_FILE%" "!BACKUP_FILE!" >nul
    echo [완료] 백업 완료: !BACKUP_FILE!
)

:: PostgreSQL 연결 정보 입력
echo.
echo ================================================
echo    PostgreSQL 연결 정보 설정
echo ================================================
echo.
echo PostgreSQL이 설치되어 있지 않다면 기본값을 사용하세요.
echo 나중에 설정 파일을 수정할 수 있습니다.
echo.

set /p PG_HOST="PostgreSQL Host (기본값: localhost): "
if "!PG_HOST!"=="" set PG_HOST=localhost

set /p PG_PORT="PostgreSQL Port (기본값: 5432): "
if "!PG_PORT!"=="" set PG_PORT=5432

set /p PG_DB="Database Name (기본값: purchase_db): "
if "!PG_DB!"=="" set PG_DB=purchase_db

set /p PG_USER="Username (기본값: postgres): "
if "!PG_USER!"=="" set PG_USER=postgres

set /p PG_PASS="Password (설치시 설정한 비밀번호): "
if "!PG_PASS!"=="" set PG_PASS=postgres

:: PostgreSQL 연결 문자열
set PG_CONNECTION=postgresql://!PG_USER!:!PG_PASS!@!PG_HOST!:!PG_PORT!/!PG_DB!

:: GitHub 저장소 정보 입력
echo.
echo ================================================
echo    GitHub 저장소 정보 설정 (선택사항)
echo ================================================
echo.
echo GitHub 저장소가 없다면 Enter를 눌러 건너뛰세요.
echo.

set /p GH_OWNER="GitHub Username: "
set /p GH_REPO="Repository Name (기본값: purchase-analysis): "
if "!GH_REPO!"=="" set GH_REPO=purchase-analysis

:: GitHub 저장소 경로
if not "!GH_OWNER!"=="" (
    set GH_REPO_PATH=!GH_OWNER!/!GH_REPO!
) else (
    set GH_REPO_PATH=username/purchase-analysis
)

:: 설정 파일 생성
echo.
echo [생성] MCP 설정 파일 생성 중...

(
echo {
echo   "mcpServers": {
echo     "desktop-commander": {
echo       "command": "npx",
echo       "args": ["desktop-commander"]
echo     },
echo     "sequential-thinking": {
echo       "command": "npx",
echo       "args": ["@modelcontextprotocol/sequential-thinking"]
echo     },
echo     "postgres": {
echo       "command": "npx",
echo       "args": [
echo         "@modelcontextprotocol/server-postgres",
echo         "!PG_CONNECTION!"
echo       ]
echo     },
echo     "github": {
echo       "command": "npx",
echo       "args": [
echo         "@modelcontextprotocol/server-github",
echo         "--owner", "!GH_OWNER!",
echo         "--repo", "!GH_REPO!"
echo       ]
echo     },
echo     "playwright": {
echo       "command": "npx",
echo       "args": ["@modelcontextprotocol/server-playwright"]
echo     },
echo     "puppeteer": {
echo       "command": "npx",
echo       "args": ["@modelcontextprotocol/server-puppeteer"]
echo     }
echo   }
echo }
) > "%CONFIG_FILE%"

echo [완료] 설정 파일 생성 완료!
echo.

:: 설정 내용 표시
echo ================================================
echo    설정 내용
echo ================================================
echo.
echo 설정 파일 위치: %CONFIG_FILE%
echo.
echo 구성된 MCP 서버:
echo   1. Desktop Commander     - 파일 시스템 관리
echo   2. Sequential Thinking   - 체계적 사고 프로세스
echo   3. PostgreSQL           - 데이터베이스 (!PG_HOST!:!PG_PORT!/!PG_DB!)
echo   4. GitHub               - 버전 관리 (!GH_REPO_PATH!)
echo   5. Playwright           - 웹 자동화
echo   6. Puppeteer           - 웹 스크래핑
echo.

:: 테스트 스크립트 생성
echo [생성] 테스트 스크립트 생성 중...

(
echo // MCP 연결 테스트 스크립트
echo // Claude에서 실행하여 연결 확인
echo.
echo // 1. Desktop Commander 테스트
echo // 명령: "현재 디렉토리의 파일 목록을 보여줘"
echo.
echo // 2. PostgreSQL 테스트
echo // 명령: "PostgreSQL 버전을 확인해줘"
echo // SQL: SELECT version();
echo.
echo // 3. Sequential Thinking 테스트
echo // 명령: "v시리즈 설계를 단계적으로 분석해줘"
echo.
echo // 4. GitHub 테스트 (저장소 설정 필요^)
echo // 명령: "GitHub 저장소 정보를 확인해줘"
) > D:\구매대행분석\test_mcp_connection.txt

echo [완료] 테스트 스크립트: D:\구매대행분석\test_mcp_connection.txt
echo.

echo ================================================
echo    설정 완료!
echo ================================================
echo.
echo 다음 단계:
echo   1. Claude Desktop을 완전히 종료
echo   2. Claude Desktop을 다시 실행
echo   3. test_mcp_connection.txt의 명령으로 테스트
echo.
echo 문제가 발생하면:
echo   - 설정 파일 확인: %CONFIG_FILE%
echo   - 백업 파일 복원 가능
echo.
echo ================================================

pause