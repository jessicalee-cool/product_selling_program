@echo off
REM =============================================================
REM 레벨 1: PowerShell 프로필 자동설정 (추천)
REM PowerShell 시작할 때마다 자동으로 UTF-8 환경 설정
REM =============================================================

echo.
echo ================================
echo  레벨 1: PowerShell 프로필 자동설정
echo ================================
echo.
echo 🎯 효과: PowerShell 시작시마다 자동으로 한글/이모지 지원
echo 📍 범위: PowerShell만 영향 (안전)
echo ⚡ 편의: 중상 (PowerShell 시작시 자동)
echo.

set /p choice="설정하시겠습니까? (Y/N): "
if /i "%choice%" NEQ "Y" (
    echo 설정을 취소했습니다.
    pause
    exit /b
)

echo.
echo 📝 PowerShell 프로필 생성 중...

REM PowerShell 프로필 디렉토리 생성
if not exist "%USERPROFILE%\Documents\WindowsPowerShell" (
    mkdir "%USERPROFILE%\Documents\WindowsPowerShell"
)

REM 프로필 파일 생성/수정
echo # 구매대행분석 프로젝트 자동 환경설정 > "%USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1"
echo # 한글/이모지 지원 자동 활성화 >> "%USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1"
echo. >> "%USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1"
echo $env:PYTHONIOENCODING = "utf-8" >> "%USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1"
echo chcp 65001 ^>^> $null >> "%USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1"
echo. >> "%USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1"
echo Write-Host "✅ 한글/이모지 지원 환경 자동 활성화!" -ForegroundColor Green >> "%USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1"

echo ✅ PowerShell 프로필 설정 완료!
echo.
echo 🔄 이제 새로운 PowerShell 창을 열 때마다 자동으로 한글/이모지가 지원됩니다.
echo.
echo 📝 설정 파일 위치:
echo    %USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1
echo.
echo 🧪 테스트: 새 PowerShell 창을 열고 다음을 실행해보세요:
echo    python -c "print('한글 테스트 🎯')"
echo.

pause
