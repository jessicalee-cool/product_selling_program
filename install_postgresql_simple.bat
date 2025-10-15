@echo off
echo ================================================
echo    PostgreSQL 간편 설치 도우미
echo ================================================
echo.
echo PostgreSQL 다운로드를 시작합니다...
echo.

:: PostgreSQL 16 다운로드 페이지 열기
echo 웹 브라우저에서 다운로드 페이지를 엽니다...
start https://www.enterprisedb.com/downloads/postgres-postgresql-downloads

echo.
echo ================================================
echo    설치 가이드
echo ================================================
echo.
echo 1. PostgreSQL 16.x for Windows x86-64 선택
echo 2. Download 클릭
echo 3. 다운로드된 설치 파일 실행
echo.
echo 설치 중 설정할 내용:
echo --------------------------------
echo ✓ Password: Purchase2024! (또는 원하는 비밀번호)
echo ✓ Port: 5432 (기본값)
echo ✓ Locale: Korean, Korea
echo --------------------------------
echo.
echo 설치가 완료되면 Enter를 눌러주세요...
pause

echo.
echo ================================================
echo    데이터베이스 생성
echo ================================================
echo.
echo pgAdmin 4가 자동으로 실행됩니다.
echo.
echo pgAdmin에서:
echo 1. localhost 연결 (비밀번호 입력)
echo 2. Databases 우클릭 → Create → Database
echo 3. Name: purchase_db 입력 → Save
echo.
pause