@echo off
echo ===============================================
echo PostgreSQL 16 자동 다운로드 및 설치 도우미
echo ===============================================
echo.

:: 다운로드 폴더 설정
set DOWNLOAD_DIR=%USERPROFILE%\Downloads
set POSTGRES_INSTALLER=postgresql-16.1-1-windows-x64.exe

echo [1/4] PostgreSQL 16.1 다운로드 중...
echo 다운로드 위치: %DOWNLOAD_DIR%\%POSTGRES_INSTALLER%
echo.

:: PowerShell을 사용하여 다운로드
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://get.enterprisedb.com/postgresql/postgresql-16.1-1-windows-x64.exe' -OutFile '%DOWNLOAD_DIR%\%POSTGRES_INSTALLER%'}"

if exist "%DOWNLOAD_DIR%\%POSTGRES_INSTALLER%" (
    echo ✓ 다운로드 완료!
    echo.
    echo [2/4] 설치 프로그램 실행 중...
    echo.
    echo ※ 설치 시 다음 정보를 사용하세요:
    echo ===============================================
    echo   Port: 5432 (기본값)
    echo   Password: Purchase2024! (또는 원하는 비밀번호)
    echo   Locale: Korean, Korea
    echo ===============================================
    echo.
    
    :: 설치 프로그램 실행
    start /wait "" "%DOWNLOAD_DIR%\%POSTGRES_INSTALLER%"
    
    echo.
    echo [3/4] 설치가 완료되었나요? (Y/N)
    set /p INSTALLED=
    
    if /i "%INSTALLED%"=="Y" (
        echo.
        echo [4/4] 환경 변수 설정 중...
        setx PATH "%PATH%;C:\Program Files\PostgreSQL\16\bin"
        echo ✓ 환경 변수 설정 완료!
    )
) else (
    echo ✗ 다운로드 실패!
    echo.
    echo 수동으로 다운로드하세요:
    echo https://www.enterprisedb.com/downloads/postgres-postgresql-downloads
)

echo.
echo ===============================================
echo 다음 단계:
echo 1. pgAdmin 4 실행
echo 2. purchase_db 데이터베이스 생성
echo 3. MCP 설정 파일 업데이트
echo ===============================================
pause
