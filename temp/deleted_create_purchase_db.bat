@echo off
echo ================================================
echo   purchase_db 데이터베이스 생성 스크립트
echo ================================================
echo.

echo PostgreSQL 비밀번호를 입력하세요 (Purchase2024!):
echo.

cd /d "D:\구매대행분석"

echo SQL 스크립트 실행 중...
"C:\Program Files\PostgreSQL\17\bin\psql.exe" -U postgres -h localhost -f create_purchase_db.sql

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ purchase_db 데이터베이스 생성 완료!
    echo.
    echo 이제 PostgreSQL MCP가 정상 작동합니다.
    echo.
) else (
    echo.
    echo ❌ 데이터베이스 생성 실패
    echo PostgreSQL 서비스와 비밀번호를 확인하세요.
    echo.
)

echo.
pause