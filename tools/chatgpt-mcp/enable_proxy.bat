@echo off
echo Setting Windows Proxy to 127.0.0.1:8888...
echo.

REM Enable proxy
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyEnable /t REG_DWORD /d 1 /f

REM Set proxy server
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyServer /t REG_SZ /d "127.0.0.1:8888" /f

REM Apply to WinHTTP
netsh winhttp set proxy 127.0.0.1:8888

echo.
echo =====================================
echo Proxy settings updated!
echo =====================================
echo.
echo Proxy Server: 127.0.0.1:8888
echo Proxy Enabled: Yes
echo.
echo Please restart ChatGPT desktop app now.
echo.
pause
