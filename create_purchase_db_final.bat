@echo off
echo ================================================
echo   PostgreSQL purchase_db 데이터베이스 생성
echo ================================================
echo.

REM PostgreSQL 환경 변수 설정
set PGPASSWORD=Purchase2024!
set PGUSER=postgres
set PGHOST=localhost
set PGPORT=5432

echo 1단계: 기존 데이터베이스 목록 확인...
"C:\Program Files\PostgreSQL\17\bin\psql.exe" -l

echo.
echo 2단계: purchase_db 데이터베이스 생성...
"C:\Program Files\PostgreSQL\17\bin\createdb.exe" purchase_db

if %ERRORLEVEL% EQU 0 (
    echo ✅ purchase_db 데이터베이스 생성 성공!
) else (
    echo ❌ 데이터베이스 생성 실패 (이미 존재하거나 권한 문제)
)

echo.
echo 3단계: 생성된 데이터베이스 확인...
"C:\Program Files\PostgreSQL\17\bin\psql.exe" -l | findstr purchase_db

echo.
echo 4단계: purchase_db 연결 테스트...
"C:\Program Files\PostgreSQL\17\bin\psql.exe" -d purchase_db -c "SELECT 'purchase_db 연결 성공!' as status;"

echo.
echo 작업 완료!
pause