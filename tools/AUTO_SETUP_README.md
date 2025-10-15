# 🚀 자동실행 설정 가이드

## 📊 자동실행 레벨별 선택

### 🥇 레벨 1: PowerShell 프로필 자동설정 (★★★ 추천)
**파일**: `auto_level1_powershell_profile.bat`

**효과**: PowerShell 시작할 때마다 자동으로 한글/이모지 지원
- ✅ 안전함 (PowerShell만 영향)
- ✅ 효과적 (매번 자동 설정)
- ✅ 되돌리기 쉬움

**적용 후**: 새 PowerShell 창 열면 자동으로 `✅ 한글/이모지 지원 환경 자동 활성화!` 메시지 표시

---

### 🥈 레벨 2: 시스템 환경변수 영구설정 (완전 자동화)
**파일**: `auto_level2_system_env.bat`

**효과**: 시스템 전체에서 Python UTF-8 자동 지원
- ✅ 완전 자동 (아무것도 안 해도 됨)
- ⚠️ 시스템 전체 영향
- ⚠️ 다른 Python 프로그램에도 영향

**주의**: 기존 Python 프로그램에 예상치 못한 영향 가능

---

### 🥉 레벨 3: 스마트 바로가기 생성 (편의성)
**파일**: `auto_level3_smart_shortcuts.bat`

**효과**: 바탕화면 아이콘 더블클릭으로 즉시 환경 활성화
- ✅ 간편함 (바탕화면에서 클릭)
- ✅ 시각적 (이모지 아이콘)
- ✅ 안전함 (클릭할 때만 적용)

**생성되는 바로가기**:
- 🚀 구매대행분석 개발환경.lnk
- ⚡ 빠른시작.lnk

---

## 🎯 추천 사용 시나리오

### 👨‍💻 개인 개발자 (레벨 1 추천)
```
1. auto_level1_powershell_profile.bat 실행
2. 이후 PowerShell 열 때마다 자동 설정
3. 안전하고 효과적
```

### 🏢 팀 환경 (레벨 3 추천)
```
1. auto_level3_smart_shortcuts.bat 실행
2. 팀원들과 바로가기 공유
3. 일관된 개발 환경 보장
```

### 🔧 시스템 관리자 (레벨 2 고려)
```
1. auto_level2_system_env.bat 실행
2. 모든 Python 프로그램에 자동 적용
3. 완전 자동화 (주의 필요)
```

---

## 🔄 설정 제거 방법

### 레벨 1 제거
```
파일 삭제: %USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1
```

### 레벨 2 제거
```powershell
setx PYTHONIOENCODING ""
```

### 레벨 3 제거
```
바탕화면 바로가기 삭제
```

---

## 🧪 설정 확인 방법

### 모든 레벨 공통
```python
python -c "import sys; print(f'인코딩: {sys.stdout.encoding}'); print('한글 🎯 테스트')"
```

**정상 출력**:
```
인코딩: utf-8
한글 🎯 테스트
```

---

## 💡 조합 사용 권장

**최적 조합**: 레벨 1 + 레벨 3
- PowerShell 자동 설정 + 편리한 바로가기
- 안전하면서도 편리함
- 팀 공유 가능

**완전 자동화**: 레벨 2만
- 모든 것이 자동
- 시스템 영향 주의
