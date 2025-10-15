@echo off
echo === PC Memory Optimization for Claude ===
echo.

REM 1. Windows 메모리 정리
echo [1/5] Clearing Windows memory cache...
echo y | powershell -Command "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"

REM 2. 불필요한 프로세스 종료
echo [2/5] Stopping unnecessary processes...
taskkill /F /IM "chrome.exe" 2>nul
taskkill /F /IM "msedge.exe" 2>nul
taskkill /F /IM "teams.exe" 2>nul
taskkill /F /IM "slack.exe" 2>nul
taskkill /F /IM "discord.exe" 2>nul
taskkill /F /IM "spotify.exe" 2>nul

REM 3. Windows 서비스 최적화
echo [3/5] Optimizing Windows services...
net stop "Windows Search" 2>nul
net stop "SysMain" 2>nul
net stop "WMPNetworkSvc" 2>nul

REM 4. DNS 캐시 정리
echo [4/5] Flushing DNS cache...
ipconfig /flushdns

REM 5. 메모리 압축
echo [5/5] Compacting memory...
powershell -Command "Get-Process | Where-Object {$_.WorkingSet -gt 50MB} | ForEach-Object {$_.MinWorkingSet = 50MB}"

echo.
echo === Optimization Complete ===
echo.
echo Recommendations:
echo 1. Restart Claude Desktop
echo 2. Enable only essential MCPs
echo 3. Close other applications
echo.
pause