@echo off
setlocal EnableDelayedExpansion

:: ================================================
:: MCP 도구 일괄 다운로드 및 설치 스크립트
:: ================================================

echo ================================================
echo    MCP 통합 설치 관리자 v1.0
echo    구매대행분석 프로젝트
echo ================================================
echo.

:: 관리자 권한 체크
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [경고] 관리자 권한이 필요합니다.
    echo 스크립트를 관리자 권한으로 다시 실행해주세요.
    pause
    exit /b 1
)

:: Node.js 설치 확인
echo [체크] Node.js 설치 확인 중...
node --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [오류] Node.js가 설치되어 있지 않습니다.
    echo.
    echo Node.js를 먼저 설치해주세요:
    echo https://nodejs.org/
    pause
    exit /b 1
) else (
    for /f "tokens=*" %%i in ('node --version') do set NODE_VER=%%i
    echo [확인] Node.js 버전: !NODE_VER!
)

:: npm 버전 확인
for /f "tokens=*" %%i in ('npm --version') do set NPM_VER=%%i
echo [확인] npm 버전: !NPM_VER!
echo.

:: 설치 디렉토리 생성
set INSTALL_DIR=D:\구매대행분석\mcp_tools
if not exist "%INSTALL_DIR%" (
    echo [생성] MCP 도구 디렉토리 생성 중...
    mkdir "%INSTALL_DIR%"
)

cd /d "%INSTALL_DIR%"

:: ================================================
:: 1. Desktop Commander (이미 설치됨 - 확인만)
:: ================================================
echo [1/6] Desktop Commander 확인 중...
npm list -g desktop-commander >nul 2>&1
if %errorLevel% equ 0 (
    echo [확인] Desktop Commander - 이미 설치됨 ✓
) else (
    echo [설치] Desktop Commander 설치 중...
    npm install -g desktop-commander
    if !errorLevel! equ 0 (
        echo [완료] Desktop Commander 설치 완료 ✓
    ) else (
        echo [실패] Desktop Commander 설치 실패 ✗
    )
)
echo.

:: ================================================
:: 2. Sequential Thinking MCP
:: ================================================
echo [2/6] Sequential Thinking MCP 설치 중...
npm install -g @modelcontextprotocol/sequential-thinking >nul 2>&1
if %errorLevel% equ 0 (
    echo [완료] Sequential Thinking 설치 완료 ✓
) else (
    echo [실패] Sequential Thinking 설치 실패 ✗
)
echo.

:: ================================================
:: 3. PostgreSQL Server MCP
:: ================================================
echo [3/6] PostgreSQL Server MCP 설치 중...
npm install -g @modelcontextprotocol/server-postgres >nul 2>&1
if %errorLevel% equ 0 (
    echo [완료] PostgreSQL Server 설치 완료 ✓
) else (
    echo [실패] PostgreSQL Server 설치 실패 ✗
)
echo.

:: ================================================
:: 4. GitHub Server MCP
:: ================================================
echo [4/6] GitHub Server MCP 설치 중...
npm install -g @modelcontextprotocol/server-github >nul 2>&1
if %errorLevel% equ 0 (
    echo [완료] GitHub Server 설치 완료 ✓
) else (
    echo [실패] GitHub Server 설치 실패 ✗
)
echo.

:: ================================================
:: 5. Playwright Server MCP (선택)
:: ================================================
echo [5/6] Playwright Server MCP 설치 중...
npm install -g @modelcontextprotocol/server-playwright >nul 2>&1
if %errorLevel% equ 0 (
    echo [완료] Playwright Server 설치 완료 ✓
) else (
    echo [실패] Playwright Server 설치 실패 ✗
)
echo.

:: ================================================
:: 6. Puppeteer Server MCP (추가 옵션)
:: ================================================
echo [6/6] Puppeteer Server MCP 설치 중...
npm install -g @modelcontextprotocol/server-puppeteer >nul 2>&1
if %errorLevel% equ 0 (
    echo [완료] Puppeteer Server 설치 완료 ✓
) else (
    echo [실패] Puppeteer Server 설치 실패 ✗
)
echo.

:: ================================================
:: 설치 확인
:: ================================================
echo ================================================
echo    설치 결과 확인
echo ================================================
echo.

echo 설치된 MCP 도구 목록:
echo --------------------------------
npm list -g --depth=0 2>nul | findstr "@modelcontextprotocol desktop-commander"
echo --------------------------------
echo.

:: ================================================
:: 설정 파일 생성 안내
:: ================================================
echo ================================================
echo    다음 단계
echo ================================================
echo.
echo 1. PostgreSQL 설치 (별도)
echo    - https://www.postgresql.org/download/windows/
echo.
echo 2. Claude Desktop 설정 파일 업데이트
echo    - setup_claude_config.bat 실행
echo.
echo 3. Claude Desktop 재시작
echo.
echo ================================================

pause