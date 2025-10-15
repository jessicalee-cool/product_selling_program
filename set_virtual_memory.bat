@echo off
echo === Virtual Memory Configuration ===
echo.
echo Recommended settings for low-spec PC:
echo.
echo 1. Press Win+X and select System
echo 2. Click "Advanced system settings"
echo 3. Performance Settings - Advanced tab
echo 4. Virtual Memory - Change
echo.
echo Optimal Settings:
echo - Initial size: 8192 MB (8 GB)
echo - Maximum size: 16384 MB (16 GB)
echo - Drive: C:\ (or fastest SSD)
echo.
echo Current System Info:
wmic computersystem get TotalPhysicalMemory /value
wmic pagefile list /format:list
echo.

REM 자동 설정 (관리자 권한 필요)
echo Do you want to set virtual memory automatically? (Run as Admin)
echo Press Y to continue, N to skip...
choice /C YN /T 10 /D N

if %ERRORLEVEL%==1 (
    wmic computersystem set AutomaticManagedPagefile=False
    wmic pagefileset where name="C:\\pagefile.sys" set InitialSize=8192,MaximumSize=16384
    echo Virtual memory configured successfully!
) else (
    echo Please configure manually using the steps above.
)

pause