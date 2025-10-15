# 📋 Deployment Settings 가이드

## 🎯 목적
이 폴더는 PC별로 다른 설정이나 민감한 정보를 관리합니다.
- API 키, 비밀번호 등 보안 정보
- PC별 설치 경로
- 개발/운영 환경 구분

## ⚠️ 중요 보안 사항
**이 폴더의 `.env` 파일은 절대 Git에 업로드하지 마세요!**
- `.gitignore`에 이미 등록되어 있음
- 실수로라도 커밋하지 않도록 주의

## 📁 파일 구조
```
deployment_settings/
├── .env                # 실제 환경 변수 (Git 제외)
├── .env.example        # 환경 변수 템플릿 (Git 포함)
├── settings.py         # PC 종속 설정 관리
├── .gitignore         # 보안 파일 제외 목록
└── README.md          # 이 파일
```

## 🚀 PC 이동 시 설정 방법

### 1. `.env` 파일 생성
`.env.example`을 복사하여 `.env` 파일 생성:
```bash
cp .env.example .env
```

### 2. `.env` 파일 수정
자신의 PC 환경에 맞게 수정:
```bash
# PC별 설치 경로
PURCHASE_ANALYSIS_DIR=D:/구매대행분석  # 자신의 경로로 변경

# API 키 (네이버 개발자센터에서 발급)
NAVER_CLIENT_ID=your_client_id_here
NAVER_CLIENT_SECRET=your_secret_here

# 환경 설정
ENVIRONMENT=development  # 또는 production
DEBUG=false
LOG_LEVEL=INFO
```

### 3. 설정 확인
```python
cd D:\구매대행분석
python deployment_settings\settings.py
```

## 🔐 보안 체크리스트
- [ ] `.env` 파일이 `.gitignore`에 포함되어 있는가?
- [ ] API 키가 코드에 하드코딩되지 않았는가?
- [ ] 배포 시 production 환경으로 설정했는가?
- [ ] 로그 레벨이 적절한가? (개발: DEBUG, 운영: INFO)

## 📞 문제 발생 시
1. `settings.py` 실행하여 시스템 상태 확인
2. PathManager/DataPathManager 연동 확인
3. `.env` 파일 경로와 권한 확인

## 🔄 다른 PC로 이동 시
1. 프로젝트 전체 복사 (또는 Git clone)
2. `deployment_settings/.env` 파일만 수정
3. 경로와 API 키만 변경하면 즉시 실행 가능!
