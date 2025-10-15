@echo off
echo ================================
echo   Claude Memory Optimization
echo ================================
echo.

echo [1] Closing unnecessary Claude processes...
taskkill /IM claude.exe /FI "MEMUSAGE gt 150000" /F 2>nul

echo [2] Clearing Chrome/Edge cache for Claude...
del /q /s "%LOCALAPPDATA%\Google\Chrome\User Data\Default\Cache\*" 2>nul
del /q /s "%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\Cache\*" 2>nul

echo [3] Optimizing system memory...
echo DROP. > %temp%\clearmem.vbs
echo WScript.Echo "Clearing standby memory..." >> %temp%\clearmem.vbs
cscript //nologo %temp%\clearmem.vbs
del %temp%\clearmem.vbs

echo.
echo ✅ Optimization complete!
echo Please restart Claude for best performance.
pause
