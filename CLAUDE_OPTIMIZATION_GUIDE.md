# Claude Desktop 최적 운영 가이드 (저사양 PC)

## 🚀 즉시 적용 설정

### 1. MCP 최소화 운영
```
필수 MCP만 활성화:
✅ memory - 대화 기억용
✅ Filesystem - 파일 작업용
❌ 나머지 모두 OFF
```

### 2. Claude 시작 순서 (중요!)
```
1. PC 재부팅
2. 다른 프로그램 모두 종료
3. Claude Desktop 실행
4. 30초 대기 (MCP 로딩 대기)
5. 첫 메시지는 간단하게 ("안녕" 등)
6. 정상 응답 확인 후 작업 시작
```

### 3. 메모리 부족 시 응급조치
```batch
# 즉시 메모리 확보 명령어 (CMD 관리자 권한)
taskkill /F /IM chrome.exe
taskkill /F /IM msedge.exe
net stop "Windows Search"
```

### 4. 대화 최적화 팁
- 긴 대화 피하기 (20회 이하 유지)
- 복잡한 작업은 새 대화에서 시작
- 파일 작업 후 즉시 메모리 체크포인트
- 코드는 작은 단위로 나누어 작업

### 5. 일일 유지보수
```
매일 아침:
1. temp 폴더 비우기
2. Claude 캐시 정리
3. Windows 재시작
```

## 🔧 영구 해결책

### PC 교체 시 권장 스펙
- RAM: 최소 16GB (32GB 권장)
- SSD: NVMe 500GB 이상
- CPU: 8코어 이상
- GPU: 별도 그래픽카드 (옵션)

## 📊 현재 상태 모니터링

### 메모리 사용량 체크 (PowerShell)
```powershell
Get-Process Claude* | Select-Object Name, @{n='Memory(MB)';e={$_.WorkingSet/1MB}}
```

### MCP 프로세스 확인
```powershell
Get-Process node | Select-Object Name, @{n='Memory(MB)';e={$_.WorkingSet/1MB}}
```

## 🚨 긴급 상황 대처

### Claude 완전 초기화
1. Claude Desktop 종료
2. %APPDATA%\Claude 폴더 삭제
3. 재설치
4. 필수 MCP만 설정

### 메모리 부족 경고 시
1. 현재 대화 내보내기
2. Claude 재시작
3. 새 대화에서 계속

## ✅ 체크리스트

일일 점검:
□ 불필요한 MCP OFF 확인
□ 가상메모리 8GB 이상 확인
□ 백그라운드 앱 종료
□ temp 폴더 정리
□ 20회 이상 대화 시 새 대화 시작