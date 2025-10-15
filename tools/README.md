# 구매대행분석 프로젝트 개발 도구

## 📁 설치된 도구들

### 🚀 start_korean_dev.bat
**용도**: 완전한 한글/이모지 지원 개발 환경
**기능**:
- UTF-8 코드페이지 설정
- Python 인코딩 UTF-8 설정
- 프로젝트 디렉토리 자동 이동
- 환경 상태 확인
- 상세한 사용법 안내

### ⚡ quick_start.bat  
**용도**: 빠른 환경 설정 (간단 버전)
**기능**:
- 필수 설정만 적용
- 빠른 시작

## 📋 사용법

### 🎯 매번 작업 시작할 때
1. **윈도우 탐색기**에서 `D:\구매대행분석\tools` 폴더 열기
2. **start_korean_dev.bat** 더블클릭
3. 자동으로 한글/이모지 지원 파워셸 환경 시작

### 🔄 사용 패턴
```
매일 작업 시작 → start_korean_dev.bat 실행 → 하루 종일 사용
새 세션 필요 시 → quick_start.bat 실행
```

### ✅ 정상 작동 확인
배치 파일 실행 후:
```powershell
python -c "print('한글 테스트 🎯 성공!')"
```

## 🚨 중요 사항

### ❌ 매번 실행 필요
- 각 **새로운 개발 세션**마다 배치 파일 실행 필요
- 컴퓨터 재부팅 후에도 실행 필요
- 파워셸 창을 닫았다가 다시 열면 실행 필요

### ⚠️ 언제 실행해야 하나?
1. **컴퓨터 켠 후 첫 작업**: start_korean_dev.bat
2. **기존 파워셸 창 닫고 새로 시작**: quick_start.bat
3. **Python에서 한글 깨질 때**: quick_start.bat
4. **이모지 파일 읽기 안 될 때**: quick_start.bat

### 💡 편의 팁
- **바탕화면 바로가기** 생성 권장
- **작업표시줄에 고정** 권장
- 팀원들과 공유하여 동일한 환경 구성

## 🔧 문제 해결

### Python 인코딩 확인
```python
import sys
print(f"stdout: {sys.stdout.encoding}")
print(f"파일시스템: {sys.getfilesystemencoding()}")
```

### 파일 읽기 (UTF-8)
```powershell
Get-Content filename.txt -Encoding UTF8
```

### 환경변수 확인
```powershell
echo $env:PYTHONIOENCODING
```
