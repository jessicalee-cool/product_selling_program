@echo off
echo Checking proxy settings...
echo.

netsh winhttp show proxy

echo.
echo =====================================
echo.
echo Current system proxy:
reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" | findstr ProxyEnable
reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" | findstr ProxyServer

echo.
echo =====================================
echo.
echo If proxy is not set to 127.0.0.1:8888, please:
echo 1. Open Settings
echo 2. Network and Internet
echo 3. Proxy
echo 4. Manual proxy setup: ON
echo 5. Address: 127.0.0.1
echo 6. Port: 8888
echo.
pause
