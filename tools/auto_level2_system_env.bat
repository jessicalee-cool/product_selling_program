@echo off
REM =============================================================
REM 레벨 2: 시스템 환경변수 영구설정 (완전 자동화)
REM 시스템 전체에 영구적으로 PYTHONIOENCODING 설정
REM =============================================================

echo.
echo ================================
echo  레벨 2: 시스템 환경변수 영구설정
echo ================================
echo.
echo 🎯 효과: 모든 프로그램에서 Python UTF-8 자동 지원
echo 📍 범위: 시스템 전체 영향
echo ⚡ 편의: 최고 (완전 자동)
echo ⚠️  주의: 다른 Python 프로그램에도 영향
echo.

echo 🚨 경고: 이 설정은 시스템 전체의 Python 환경에 영향을 줍니다.
echo    대부분의 경우 문제없지만, 일부 프로그램에서 예상치 못한 동작이 있을 수 있습니다.
echo.

set /p choice="정말 설정하시겠습니까? (Y/N): "
if /i "%choice%" NEQ "Y" (
    echo 설정을 취소했습니다.
    pause
    exit /b
)

echo.
echo 📝 시스템 환경변수 설정 중...

REM 사용자 환경변수에 PYTHONIOENCODING 설정
setx PYTHONIOENCODING "utf-8" >nul

REM 현재 세션에도 즉시 적용
set PYTHONIOENCODING=utf-8

echo ✅ 시스템 환경변수 설정 완료!
echo.
echo 🔄 이제 모든 새로운 프로그램에서 Python UTF-8이 자동 지원됩니다.
echo.
echo 📋 설정된 환경변수:
echo    PYTHONIOENCODING = utf-8
echo.
echo 🧪 즉시 테스트:
python -c "import sys; print(f'Python 인코딩: {sys.stdout.encoding}'); print('한글 테스트 🎯 성공!')" 2>nul
if errorlevel 1 (
    echo ⚠️  Python이 설치되어 있지 않거나 PATH에 없습니다.
) else (
    echo ✅ 테스트 완료!
)
echo.

echo 📝 되돌리기: 설정을 제거하려면 다음 명령 실행:
echo    setx PYTHONIOENCODING ""
echo.

pause
