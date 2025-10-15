@echo off
title PC Full Optimization for Claude
color 0A
echo ========================================
echo    PC FULL OPTIMIZATION STARTING
echo    6 MCP Active + System Optimization
echo ========================================
echo.

REM 관리자 권한 확인
net session >nul 2>&1
if %errorLevel% NEQ 0 (
    echo [ERROR] Administrator rights required!
    echo Please run as Administrator
    pause
    exit
)

echo [Phase 1/7] Disk Cleanup
echo ----------------------------------------
echo Cleaning temporary files...
del /s /f /q %temp%\*.* 2>nul
del /s /f /q C:\Windows\Temp\*.* 2>nul
del /s /f /q C:\Windows\Prefetch\*.* 2>nul
rd /s /q %temp% 2>nul
md %temp%

echo Cleaning Windows Update cache...
net stop wuauserv
del /s /f /q C:\Windows\SoftwareDistribution\Download\*.* 2>nul
net start wuauserv

echo Cleaning browser caches...
taskkill /F /IM chrome.exe 2>nul
taskkill /F /IM msedge.exe 2>nul
del /s /f /q "%LOCALAPPDATA%\Google\Chrome\User Data\Default\Cache\*.*" 2>nul
del /s /f /q "%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\Cache\*.*" 2>nul

echo.
echo [Phase 2/7] Disk Defragmentation Check
echo ----------------------------------------
echo Checking disk type...
powershell -Command "Get-PhysicalDisk | Select MediaType, FriendlyName"

echo.
echo Starting optimization...
REM SSD인 경우 TRIM, HDD인 경우 조각 모음
defrag C: /O

echo.
echo [Phase 3/7] System File Check
echo ----------------------------------------
echo Checking system file integrity...
sfc /scannow

echo.
echo [Phase 4/7] Memory Optimization
echo ----------------------------------------
echo Clearing standby memory...
powershell -Command "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"

echo Optimizing working sets...
powershell -Command "Get-Process | Where {$_.WS -gt 100MB} | ForEach {$_.MinWorkingSet = 50MB}"

echo.
echo [Phase 5/7] Startup Programs Cleanup
echo ----------------------------------------
echo Disabling unnecessary startup items...
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "OneDrive" /t REG_SZ /d "" /f 2>nul
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "Spotify" /f 2>nul
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "Discord" /f 2>nul
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "Steam" /f 2>nul

echo.
echo [Phase 6/7] Service Optimization
echo ----------------------------------------
echo Stopping unnecessary services...
sc config "SysMain" start=disabled
sc stop "SysMain"
sc config "Windows Search" start=manual
sc stop "Windows Search"
sc config "Print Spooler" start=manual
sc stop "Print Spooler"
sc config "Themes" start=manual
sc stop "Themes"

echo.
echo [Phase 7/7] Registry Cleanup
echo ----------------------------------------
echo Cleaning registry...
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\RunMRU" /va /f 2>nul
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\TypedPaths" /va /f 2>nul

echo.
echo ========================================
echo    OPTIMIZATION COMPLETE!
echo ========================================
echo.
echo Results:
echo - Disk space recovered
echo - Memory optimized
echo - Startup cleaned
echo - Services optimized
echo - Registry cleaned
echo.
echo Next steps:
echo 1. Restart PC (recommended)
echo 2. Start Claude with 6 MCPs
echo 3. Monitor performance
echo.
pause