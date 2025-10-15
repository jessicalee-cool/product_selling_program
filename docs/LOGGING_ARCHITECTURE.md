# 🔧 로깅 시스템 통합 아키텍처

## 📁 현재 3개 로깅 시스템 구조

### 1️⃣ **config/logging/** (설정 파일)
- **역할**: 로깅 설정 저장소
- **파일들**:
  - `logging.json`: 메인 설정 파일
  - `emergency_logging.json`: 비상 모드 설정
  - `logging_new.json`: 새 통합 설정 (방금 생성)
- **유지 이유**: 설정과 코드 분리 원칙

### 2️⃣ **utils/common/logging_utils.py** (기존 유틸리티)
- **역할**: 로깅 기능 구현체
- **기능**:
  - LoggingUtils 클래스
  - 오버플로우 방지
  - 환경별 설정
  - 자동 압축/삭제
- **유지 이유**: 검증된 핵심 기능

### 3️⃣ **utils/common/unified_logger.py** (새 통합 인터페이스)
- **역할**: 통합 인터페이스 레이어
- **기능**:
  - logging_utils.py를 래핑
  - JSON 로깅 추가
  - 데코레이터 제공
  - 카테고리별 로거
- **신규 이유**: 일관성 있는 사용 인터페이스

---

## 🔄 통합 아키텍처

```
┌─────────────────────────────────────────┐
│         사용자 코드 (모든 모듈)           │
└────────────┬────────────────────────────┘
             │ import
             ▼
┌─────────────────────────────────────────┐
│     unified_logger.py (통합 인터페이스)   │
│   - get_logger()                        │
│   - @log_api_call                       │
│   - @measure_performance                │
│   - JSON 포맷팅                         │
└────────────┬────────────────────────────┘
             │ 내부 사용
             ▼
┌─────────────────────────────────────────┐
│    logging_utils.py (핵심 기능)          │
│   - LoggingUtils 클래스                 │
│   - 오버플로우 방지                      │
│   - 환경별 설정                         │
│   - 파일 관리                           │
└────────────┬────────────────────────────┘
             │ 설정 로드
             ▼
┌─────────────────────────────────────────┐
│    config/logging/ (설정 파일)           │
│   - logging.json (메인)                 │
│   - emergency_logging.json (비상)        │
│   - logging_new.json (통합)             │
└─────────────────────────────────────────┘
```

---

## 📋 각 파일의 역할 정리

### ✅ 유지해야 할 파일들

#### 1. **config/logging/logging.json**
```json
{
  "global": {...},           // 전역 설정
  "overflow_prevention": {}, // 오버플로우 방지
  "environments": {},        // 환경별 설정
  "storage": {}             // 저장 설정
}
```
- **유지 이유**: logging_utils.py가 참조
- **수정 사항**: 불필요한 로거 설정 정리

#### 2. **utils/common/logging_utils.py**
```python
class LoggingUtils:
    # 핵심 기능들
    def __init__(self)
    def get_logger(name, level)
    def _setup_overflow_prevention()
    def _manage_log_files()
```
- **유지 이유**: 검증된 핵심 기능
- **역할**: 백엔드 엔진

#### 3. **utils/common/unified_logger.py**
```python
class UnifiedLogger:
    # 통합 인터페이스
    def get_logger(name, category)
    @log_api_call
    @measure_performance
```
- **신규 역할**: 프론트엔드 인터페이스
- **장점**: 일관된 사용법 제공

---

## 🔄 마이그레이션 전략

### Phase 1: 공존 (현재)
- 기존 시스템 유지
- 새 시스템 병행 사용
- 점진적 전환

### Phase 2: 통합 (다음 단계)
```python
# logging_utils.py 수정
class LoggingUtils:
    def get_logger(self, name, level=None, category=None):
        # 카테고리 지원 추가
        if category:
            name = f"{category}.{name}"
        # 기존 로직
```

### Phase 3: 완전 통합 (최종)
- unified_logger가 메인 인터페이스
- logging_utils는 내부 엔진
- config는 설정 저장소

---

## 💡 권장 사용 방법

### 새 코드
```python
# ✅ 권장: unified_logger 사용
from utils.common.unified_logger import get_logger
logger = get_logger(__name__, 'api')
```

### 기존 코드
```python
# ⚠️ 동작하지만 점진적 마이그레이션
from utils.common.logging_utils import get_logger
logger = get_logger(__name__)
```

---

## 📊 설정 파일 통합 계획

### 1. logging.json (수정)
- 기본 설정 유지
- 카테고리별 설정 추가
```json
{
  "categories": {
    "api": {"level": "DEBUG", "handler": "json"},
    "collectors": {"level": "INFO", "handler": "json"},
    "utils": {"level": "WARNING", "handler": "text"}
  }
}
```

### 2. unified_logger 설정 우선순위
1. 환경변수
2. logging_new.json (있으면)
3. logging.json (기본)

---

## 🎯 결론

### 유지
- **config/logging/**: 설정 파일들
- **logging_utils.py**: 핵심 엔진
- **unified_logger.py**: 통합 인터페이스

### 관계
- unified_logger → logging_utils → config
- 상호 보완적 관계
- 점진적 통합 가능

### 다음 작업
1. logging.json 정리 (불필요한 설정 제거)
2. unified_logger와 logging_utils 연동 강화
3. 모든 모듈 점진적 마이그레이션
