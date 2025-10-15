@echo off
REM =============================================================
REM 간단 버전: 한글/이모지 지원 환경
REM =============================================================

chcp 65001 > nul
set PYTHONIOENCODING=utf-8
cd /d "D:\구매대행분석"

echo ✅ 한글/이모지 환경 활성화
echo 📍 위치: %CD%

powershell.exe -NoExit
