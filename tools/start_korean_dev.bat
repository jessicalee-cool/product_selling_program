@echo off
REM =============================================================
REM 한글/이모지 완전 지원 개발 환경 설정
REM 구매대행분석 프로젝트 전용
REM =============================================================

echo.
echo ================================
echo  한글/이모지 지원 환경 설정 중...
echo ================================

REM 코드페이지를 UTF-8로 설정
chcp 65001 > nul

REM Python 인코딩을 UTF-8로 설정
set PYTHONIOENCODING=utf-8

REM 콘솔 출력 인코딩 설정
set PYTHONLEGACYWINDOWSSTDIO=0

echo ✅ 코드페이지: UTF-8 (65001) 설정 완료
echo ✅ Python 인코딩: UTF-8 설정 완료
echo ✅ 콘솔 출력 최적화 완료

echo.
echo 📍 프로젝트 디렉토리로 이동 중...
cd /d "D:\구매대행분석"

echo 🎯 현재 위치: %CD%

echo.
echo ================================
echo  🚀 한글/이모지 지원 환경 활성화!
echo ================================
echo.
echo 💡 사용법:
echo    - Python: python -c "print('한글 테스트 🎯')"
echo    - 파일읽기: Get-Content filename.txt -Encoding UTF8
echo.
echo 🔧 환경 확인:

REM 환경 확인
python -c "import sys; print(f'Python 인코딩: {sys.stdout.encoding}')" 2>nul
if errorlevel 1 (
    echo ⚠️  Python이 설치되어 있지 않거나 PATH에 없습니다.
) else (
    echo ✅ Python 환경 정상
)

echo.
echo 🏁 설정 완료! 파워셸을 시작합니다...
echo.

REM 파워셸 시작 (현재 디렉토리 유지)
powershell.exe -NoExit -Command "Write-Host '🎉 한글/이모지 지원 환경이 활성화되었습니다!' -ForegroundColor Green"
