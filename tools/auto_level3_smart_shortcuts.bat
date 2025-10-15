@echo off
REM =============================================================
REM 레벨 3: 스마트 바로가기 생성
REM 바탕화면에 원클릭 자동설정 바로가기 생성
REM =============================================================

echo.
echo ================================
echo  레벨 3: 스마트 바로가기 생성
echo ================================
echo.
echo 🎯 효과: 바탕화면 아이콘 더블클릭으로 즉시 환경 활성화
echo 📍 범위: 클릭할 때만 적용
echo ⚡ 편의: 중 (클릭 한번으로 자동)
echo.

set /p choice="스마트 바로가기를 생성하시겠습니까? (Y/N): "
if /i "%choice%" NEQ "Y" (
    echo 생성을 취소했습니다.
    pause
    exit /b
)

echo.
echo 📝 스마트 바로가기 생성 중...

REM VBScript로 바로가기 생성
echo Set oWS = WScript.CreateObject("WScript.Shell") > temp_shortcut.vbs
echo sLinkFile = "%USERPROFILE%\Desktop\🚀 구매대행분석 개발환경.lnk" >> temp_shortcut.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> temp_shortcut.vbs
echo oLink.TargetPath = "%~dp0start_korean_dev.bat" >> temp_shortcut.vbs
echo oLink.WorkingDirectory = "D:\구매대행분석" >> temp_shortcut.vbs
echo oLink.Description = "한글/이모지 지원 개발환경 자동 시작" >> temp_shortcut.vbs
echo oLink.Save >> temp_shortcut.vbs

REM 바로가기 생성 실행
cscript //nologo temp_shortcut.vbs

REM 임시 파일 삭제
del temp_shortcut.vbs

REM 빠른 실행 바로가기도 생성
echo Set oWS = WScript.CreateObject("WScript.Shell") > temp_shortcut2.vbs
echo sLinkFile = "%USERPROFILE%\Desktop\⚡ 빠른시작.lnk" >> temp_shortcut2.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> temp_shortcut2.vbs
echo oLink.TargetPath = "%~dp0quick_start.bat" >> temp_shortcut2.vbs
echo oLink.WorkingDirectory = "D:\구매대행분석" >> temp_shortcut2.vbs
echo oLink.Description = "한글/이모지 환경 빠른 시작" >> temp_shortcut2.vbs
echo oLink.Save >> temp_shortcut2.vbs

cscript //nologo temp_shortcut2.vbs
del temp_shortcut2.vbs

echo ✅ 스마트 바로가기 생성 완료!
echo.
echo 📍 생성된 바로가기:
echo    🚀 구매대행분석 개발환경.lnk (완전 버전)
echo    ⚡ 빠른시작.lnk (간단 버전)
echo.
echo 🎯 사용법:
echo    1. 바탕화면의 바로가기 더블클릭
echo    2. 자동으로 한글/이모지 지원 환경 시작
echo    3. 프로젝트 디렉토리로 자동 이동
echo.

pause
