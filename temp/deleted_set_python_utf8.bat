@echo off
REM UTF-8 인코딩 설정 배치 파일
REM 2025-08-20 생성

echo ========================================
echo Python UTF-8 환경 설정
echo ========================================

REM Python을 UTF-8 모드로 설정
setx PYTHONIOENCODING "utf-8"
setx PYTHONUTF8 "1"

REM 현재 세션에도 적용
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

echo.
echo [완료] Python UTF-8 환경 변수 설정 완료
echo.
echo 다음 환경 변수가 설정되었습니다:
echo - PYTHONIOENCODING = utf-8
echo - PYTHONUTF8 = 1
echo.
echo 변경사항이 완전히 적용되려면 명령 프롬프트를 재시작하세요.
echo.
pause
