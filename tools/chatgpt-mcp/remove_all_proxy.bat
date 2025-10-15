@echo off
echo ========================================
echo  Removing ALL Proxy Settings
echo ========================================
echo.

REM 1. 인터넷 설정 레지스트리 프록시 비활성화
echo [1/4] Disabling Internet Settings proxy...
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyEnable /t REG_DWORD /d 0 /f
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyServer /f 2>nul

REM 2. WinHTTP 프록시 초기화
echo [2/4] Resetting WinHTTP proxy...
netsh winhttp reset proxy

REM 3. WinInet 프록시 초기화
echo [3/4] Resetting WinInet proxy...
netsh wininet reset proxy 2>nul

REM 4. 시스템 프록시 설정 확인
echo [4/4] Verifying settings...
echo.
echo Current Registry Settings:
reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" | findstr "Proxy"

echo.
echo Current WinHTTP Settings:
netsh winhttp show proxy

echo.
echo ========================================
echo  ALL PROXY SETTINGS REMOVED!
echo ========================================
echo.
echo Your internet connection is back to normal.
echo Please restart any open browsers.
echo.
pause
