# Windows 디스크 정리 설정 자동화
# PowerShell 스크립트 (관리자 권한 필요)

Write-Host "=== Advanced Disk Cleanup ===" -ForegroundColor Green

# 1. 디스크 정리 프로필 생성
Write-Host "`n[1/5] Creating disk cleanup profile..." -ForegroundColor Yellow
$VolumeCaches = @(
    "Active Setup Temp Folders",
    "Downloaded Program Files", 
    "Internet Cache Files",
    "Memory Dump Files",
    "Old ChkDsk Files",
    "Previous Installations",
    "Recycle Bin",
    "Service Pack Cleanup",
    "System error memory dump files",
    "System error minidump files",
    "Temporary Files",
    "Temporary Setup Files",
    "Thumbnail Cache",
    "Update Cleanup",
    "Upgrade Discarded Files",
    "User file versions",
    "Windows Defender",
    "Windows Error Reporting Archive Files",
    "Windows Error Reporting Queue Files",
    "Windows Error Reporting System Archive Files",
    "Windows Error Reporting System Queue Files",
    "Windows ESD installation files",
    "Windows Upgrade Log Files"
)

foreach ($Cache in $VolumeCaches) {
    New-ItemProperty -Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\VolumeCaches\$Cache" -Name StateFlags0001 -Value 2 -PropertyType DWord -Force | Out-Null
}

# 2. 디스크 타입 확인
Write-Host "`n[2/5] Checking disk type..." -ForegroundColor Yellow
$diskInfo = Get-PhysicalDisk | Select-Object MediaType, FriendlyName, HealthStatus, Size
$diskInfo | Format-Table -AutoSize

# 3. 페이지 파일 최적화
Write-Host "`n[3/5] Optimizing page file..." -ForegroundColor Yellow
$computerSystem = Get-WmiObject Win32_ComputerSystem
$totalRAM = [math]::Round($computerSystem.TotalPhysicalMemory/1GB, 2)
Write-Host "Total RAM: $totalRAM GB"

if ($totalRAM -le 8) {
    Write-Host "Recommended page file: 12-16 GB (Low RAM detected)" -ForegroundColor Red
} else {
    Write-Host "Recommended page file: 8-12 GB" -ForegroundColor Green
}

# 4. TRIM 상태 확인 (SSD)
Write-Host "`n[4/5] Checking TRIM status (for SSD)..." -ForegroundColor Yellow
fsutil behavior query DisableDeleteNotify

# 5. 조각화 상태 확인
Write-Host "`n[5/5] Analyzing fragmentation..." -ForegroundColor Yellow
$defragAnalysis = defrag C: /A
$defragAnalysis | Select-String "fragmented" | Write-Host

# 실행 권장사항
Write-Host "`n=== Recommendations ===" -ForegroundColor Cyan
Write-Host "1. Run 'cleanmgr /sagerun:1' for configured cleanup"
Write-Host "2. Run 'defrag C: /O' for optimization"
Write-Host "3. Restart PC after optimization"
Write-Host "4. Keep 6 MCPs active for best performance"

# 디스크 공간 확인
Write-Host "`n=== Disk Space Status ===" -ForegroundColor Cyan
Get-PSDrive -PSProvider FileSystem | Select-Object Name, 
    @{Name="Used(GB)";Expression={[math]::Round($_.Used/1GB,2)}},
    @{Name="Free(GB)";Expression={[math]::Round($_.Free/1GB,2)}},
    @{Name="Total(GB)";Expression={[math]::Round(($_.Used+$_.Free)/1GB,2)}},
    @{Name="Free(%)";Expression={[math]::Round($_.Free/($_.Used+$_.Free)*100,2)}} |
    Format-Table -AutoSize

Write-Host "`nScript complete. Press any key to exit..." -ForegroundColor Green
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")