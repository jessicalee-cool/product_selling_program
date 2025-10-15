# 🔧 통합 로깅 시스템 사용 가이드

## 📋 개요
2024년 12월 26일 전면 개편된 로깅 시스템 사용 가이드입니다.

---

## 🚀 빠른 시작

### 1. 기본 사용법
```python
from utils.common.unified_logger import get_logger

# 모듈에서 로거 생성
logger = get_logger(__name__, 'api')  # 카테고리: api, collectors, utils, errors, performance

# 로그 출력
logger.debug("디버깅 정보")
logger.info("일반 정보")
logger.warning("경고 메시지")
logger.error("에러 발생")
logger.critical("심각한 오류")
```

### 2. 카테고리별 로거 사용
```python
from utils.common.unified_logger import LoggerFactory

# API 모듈
api_logger = LoggerFactory.get_api_logger(__name__)
api_logger.info(f"API 호출: {endpoint}")

# 수집기 모듈
collector_logger = LoggerFactory.get_collector_logger(__name__)
collector_logger.info(f"데이터 수집 시작: {keyword}")

# 유틸리티 모듈
util_logger = LoggerFactory.get_util_logger(__name__)
util_logger.debug("유틸리티 함수 실행")
```

---

## 🎯 표준 로그 레벨 가이드

| 레벨 | 용도 | 예시 |
|------|------|------|
| **DEBUG** | 상세 디버깅 정보 | `logger.debug(f"변수 값: {variable}")` |
| **INFO** | 정상 작업 진행 상황 | `logger.info(f"수집 완료: {count}개")` |
| **WARNING** | 경고 (작업은 계속됨) | `logger.warning("API 응답 지연")` |
| **ERROR** | 오류 (복구 가능) | `logger.error(f"API 오류: {e}")` |
| **CRITICAL** | 심각한 오류 (중단 필요) | `logger.critical("데이터베이스 연결 실패")` |

---

## 🎨 데코레이터 사용

### API 호출 로깅
```python
from utils.common.unified_logger import UnifiedLogger

class NaverAPI:
    @UnifiedLogger.log_api_call
    def search_blog(self, keyword):
        # API 호출 로직
        return results
```

### 성능 측정
```python
from utils.common.unified_logger import measure_performance

@measure_performance('api')
def process_data(data):
    # 데이터 처리 로직
    return processed_data
```

### 수집기 액션 로깅
```python
from utils.common.unified_logger import UnifiedLogger

class BlogCollector:
    @UnifiedLogger.log_collector_action("블로그 수집")
    def collect(self, keyword):
        # 수집 로직
        return data
```

---

## 📁 로그 파일 구조

```
logs/
├── api/                    # API 관련 로그
│   └── api.json           # JSON 형식 API 로그
├── collectors/            # 수집기 로그
│   └── collectors.json    # JSON 형식 수집기 로그
├── utils/                 # 유틸리티 로그
│   └── utils.json        # JSON 형식 유틸 로그
├── errors/               # 에러 전용 로그
│   └── errors.log        # ERROR 이상 레벨만
├── performance/          # 성능 로그
│   └── performance.json # 성능 메트릭
├── app.json             # 통합 JSON 로그
└── errors.log           # 통합 에러 로그
```

---

## 💡 베스트 프랙티스

### ✅ 권장 사항
1. **모듈별 로거 생성**: 항상 `__name__`을 사용하여 로거 생성
2. **적절한 카테고리 선택**: 모듈 성격에 맞는 카테고리 사용
3. **구조화된 로깅**: extra 파라미터로 메타데이터 추가
   ```python
   logger.info("수집 완료", extra={
       'keyword': keyword,
       'item_count': len(items),
       'elapsed_time': elapsed
   })
   ```

### ❌ 피해야 할 사항
1. **print() 사용 금지**: 모든 출력은 로거 사용
2. **하드코딩된 로그 레벨**: 설정 파일로 관리
3. **민감한 정보 로깅**: 비밀번호, API 키 등 제외

---

## 🔍 JSON 로그 분석

### 로그 검색 예시
```python
import json
from pathlib import Path

# JSON 로그 읽기
with open('logs/api/api.json', 'r', encoding='utf-8') as f:
    for line in f:
        log = json.loads(line)
        if log['level'] == 'ERROR':
            print(f"{log['timestamp']}: {log['message']}")
```

### 성능 분석
```python
# 성능 로그 분석
performance_logs = []
with open('logs/performance/performance.json', 'r', encoding='utf-8') as f:
    for line in f:
        log = json.loads(line)
        if 'elapsed_seconds' in log:
            performance_logs.append({
                'function': log['function'],
                'time': log['elapsed_seconds']
            })

# 평균 실행 시간 계산
from statistics import mean
avg_time = mean([p['time'] for p in performance_logs])
print(f"평균 실행 시간: {avg_time:.2f}초")
```

---

## 🛠️ 마이그레이션 가이드

### 기존 코드 수정
```python
# ❌ 이전 방식
import logging
logger = logging.getLogger(__name__)

# ✅ 새 방식
from utils.common.unified_logger import get_logger
logger = get_logger(__name__, 'collectors')  # 카테고리 지정
```

### 카테고리 매핑
- `src.collectors.*` → 'collectors'
- `src.apis.*` → 'api'
- `utils.*` → 'utils'
- 에러 처리 → 'errors'
- 성능 측정 → 'performance'

---

## 📊 모니터링 대시보드

향후 Grafana/ELK Stack 연동을 위한 JSON 로그 구조가 준비되어 있습니다.

---

## 🆘 문제 해결

### 로그가 생성되지 않는 경우
1. 로그 디렉토리 권한 확인
2. 카테고리 이름 확인
3. 로그 레벨 설정 확인

### 로그 파일이 너무 큰 경우
- RotatingFileHandler가 자동으로 순환 (10MB)
- 백업 파일 5개 유지

---

## 📝 변경 이력
- 2024.12.26: 전면 개편
  - 150개 로그 파일 → 통합 구조
  - JSON 로깅 도입
  - 카테고리별 분류
  - 성능 측정 기능 추가
