@echo off
title Quick Disk Optimization
color 0E
echo ========================================
echo    QUICK DISK OPTIMIZATION
echo ========================================
echo.

REM 디스크 타입 확인
echo [1] Checking disk type...
powershell -Command "$disk = Get-PhysicalDisk | Where {$_.DeviceID -eq 0}; Write-Host 'Disk Type:' $disk.MediaType"

echo.
echo [2] Running appropriate optimization...

REM C 드라이브 최적화 (SSD는 TRIM, HDD는 조각모음)
echo Optimizing C: drive...
defrag C: /O /U /V

echo.
echo [3] Cleaning disk space...
cleanmgr /sagerun:1

echo.
echo ========================================
echo    OPTIMIZATION COMPLETE
echo ========================================
pause