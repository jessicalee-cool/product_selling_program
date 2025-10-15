# MCP 상황별 운영 가이드

## 🎮 작업별 최적 MCP 조합

### 1. 📝 코드 개발 작업
```
필수 ON:
✅ Filesystem
✅ sequential-thinking
✅ memory

선택 ON:
✅ zen (복잡한 분석 시)
❌ sqlite (DB 불필요 시 OFF)
❌ desktop-commander (파일 작업만 필요 시 OFF)
```

### 2. 🔍 데이터 분석 작업
```
필수 ON:
✅ sqlite
✅ sequential-thinking
✅ desktop-commander

선택 ON:
✅ zen (AI 분석 필요 시)
❌ Filesystem (파일 작업 없으면 OFF)
```

### 3. 🚀 시스템 관리 작업
```
필수 ON:
✅ desktop-commander
✅ Filesystem
✅ memory

모두 OFF:
❌ zen
❌ sqlite
❌ sequential-thinking
```

## 💊 메모리 부족 시 긴급 조치

### LEVEL 1 - 경미한 랙 (즉시 조치)
```batch
# sqlite OFF (DB 작업 없을 때)
# 메모리 절약: ~50MB
```

### LEVEL 2 - 중간 랙 (선택적 OFF)
```batch
# desktop-commander OFF (PC 제어 불필요 시)
# zen OFF (AI 분석 불필요 시)
# 메모리 절약: ~190MB
```

### LEVEL 3 - 심각한 랙 (최소 모드)
```batch
# 오직 3개만 유지:
✅ memory
✅ Filesystem
✅ sequential-thinking
# 나머지 모두 OFF
# 메모리 절약: ~240MB
```

## 🔄 Claude 재시작 팁

### 올바른 재시작 순서
1. Claude 완전 종료 (Alt+F4)
2. 작업 관리자에서 Claude 프로세스 확인
3. 남은 node.exe 프로세스 종료
4. 30초 대기
5. Claude 재실행
6. MCP 아이콘 확인 (파란불 점등)
7. 간단한 테스트 메시지 ("안녕")

## 📈 성능 모니터링

### PowerShell 명령어
```powershell
# Claude 메모리 사용량
Get-Process Claude* | ft Name, @{n='Mem(MB)';e={$_.WS/1MB}}

# MCP (Node.js) 메모리 사용량
Get-Process node | ft Name, @{n='Mem(MB)';e={$_.WS/1MB}}

# 전체 메모리 상태
Get-WmiObject Win32_OperatingSystem | fl TotalVisibleMemorySize, FreePhysicalMemory
```

## ⚡ 빠른 전환 스크립트

### all_on.bat (모든 MCP ON)
```batch
echo All MCPs will be activated
echo Please restart Claude after this
pause
```

### minimal.bat (최소 모드)
```batch
echo Switching to minimal mode
echo Only memory, Filesystem, sequential-thinking
pause
```

### performance.bat (성능 모드)
```batch
taskkill /F /IM chrome.exe
taskkill /F /IM msedge.exe
net stop "Windows Search"
echo Performance mode activated
pause
```