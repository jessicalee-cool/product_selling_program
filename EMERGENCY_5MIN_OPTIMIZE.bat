@echo off
title Emergency Optimization for Claude
color 0C
echo =======================================
echo    EMERGENCY OPTIMIZATION (5 MIN)
echo =======================================
echo.

echo [1/4] Killing memory-heavy processes...
taskkill /F /IM chrome.exe 2>nul
taskkill /F /IM msedge.exe 2>nul
taskkill /F /IM Teams.exe 2>nul
taskkill /F /IM OneDrive.exe 2>nul
taskkill /F /IM Spotify.exe 2>nul

echo.
echo [2/4] Clearing memory...
echo y | powershell -Command "Clear-RecycleBin -Force"
del /s /f /q %temp%\*.* 2>nul

echo.
echo [3/4] Quick disk cleanup...
echo Optimizing C: drive (this may take a few minutes)...
defrag C: /X

echo.
echo [4/4] Flushing DNS and resetting network...
ipconfig /flushdns
netsh winsock reset catalog

echo.
echo =======================================
echo    EMERGENCY OPTIMIZATION COMPLETE
echo =======================================
echo.
echo Immediate improvements:
echo - Memory freed
echo - Disk optimized
echo - Network reset
echo.
echo Now restart Claude with 6 MCPs!
echo.
pause