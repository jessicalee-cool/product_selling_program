# 네이버 과거 데이터 수집 표준화 가이드 v2.0

> **작성일**: 2025-07-16  
> **목적**: 일관성 있는 과거 데이터 수집을 위한 검증된 표준 가이드
> **검증 기반**: 533번 문서 (API 키 문제 해결), v1.2 지침서, 실제 테스트 결과

---

## 🚨 필수 사전 점검 사항 (가장 중요!)

### 1. API 키 확인 (533번 문서에서 확인된 핵심 문제)
```python
# 반드시 실행하여 올바른 API 키 확인
import json
with open('D:/구매대행분석/config/apis/naver/naver_keys.json', 'r', encoding='utf-8') as f:
    keys = json.load(f)
    print("사용 가능한 API 키:")
    for key in keys['naver']['search']:
        print(f"  - Client ID: {key['client_id']}")
        print(f"  - Client Secret: {key['client_secret'][:10]}...")
```

### 2. 직접 명령어 환경 설정
```python
import sys
sys.path.append('D:/구매대행분석')
```

---

## ✅ 검증된 과거 데이터 수집 방법

### 1. 트렌드 API (시계열 데이터)
```python
# 올바른 import 경로
from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI

# API 인스턴스 생성
api = NaverTrendAPI()

# 과거 데이터 수집 (search_trend 메서드 사용)
result = api.search_trend(
    keywords='화장품성분',     # 주의: keywords (복수형)
    start_date='2023-01-01',   # 주의: start_date (언더스코어)
    end_date='2023-12-31',     # 주의: end_date (언더스코어)
    time_unit='date'           # 주의: time_unit (언더스코어)
)
```

### 2. 블로그 API (콘텐츠 데이터)
```python
from src.collectors.base_collectors.naver.modules.apis.naver_blog_api import NaverBlogAPI

api = NaverBlogAPI()
result = api.search_blog(
    keywords='화장품성분',    # 주의: keywords (복수형)
    display=100,              # 최대 효율
    start=1
)
```

### 3. 쇼핑인사이트 API
```python
from src.collectors.base_collectors.naver.modules.apis.naver_shopping_insight_api import NaverShoppingInsightAPI

api = NaverShoppingInsightAPI()
result = api.search_shopping_insight(
    keywords='화장품성분',     # 주의: keywords (복수형)
    start_date='2023-01-01',   # 주의: start_date (언더스코어)
    end_date='2023-12-31'      # 주의: end_date (언더스코어)
)
```

---

## 📊 키워드 분류 및 확장 규칙

### 1. 성분 키워드 (25개 → 5,050개)
| 키워드 | 확장 수 | 확장 방식 |
|--------|---------|-----------|
| 화장품성분 | 200개 | cosmetics.json |
| 건강기능식품성분 | 200개 | health_supplements.json |
| 건강식품성분 | 250개 | health_foods.json |
| 탈모관리성분 | 200개 | hair_loss.json |
| 검버섯관리성분 | 200개 | age_spots.json |

### 2. 시사 키워드 (11개 → 220개)
- AI, 경제, 금융, 복지, 산업, 시사, 자금, 정책, 정치, 지원금, 창업
- 각각 20개씩 자동 확장

### 3. 일반 키워드 (100개)
- 확장 없음, 단일 수집
- display=100 최적화 적용

---

## 🔧 수집 계획 및 API 사용량

### Phase별 수집 계획
| Phase | 기간 | 설명 |
|-------|------|------|
| Phase 1 | 2023-01-01 ~ 2023-12-31 | 2023년 전체 |
| Phase 2 | 2024-01-01 ~ 2024-12-31 | 2024년 전체 |
| Phase 3 | 2025-01-01 ~ 2025-07-15 | 2025년 현재까지 |

### API 사용량 계산
- 총 API 호출: 1,224회 (136키워드 × 9API)
- 일일 한도 사용률: 약 1.2% (매우 안전)
- 예상 소요 시간: 30분-1시간

---

## ⚠️ 자주 발생하는 문제와 해결법

### 1. API 키 오류
```
Error: Unauthorized (401)
```
**해결**: 올바른 API 키 사용 확인 (위의 API 키 확인 코드 실행)

### 2. 날짜 형식 오류
```
Error: Invalid date format
```
**해결**: YYYY-MM-DD 형식 사용 (예: '2023-01-01')

### 3. Import 오류
```
ModuleNotFoundError: No module named 'src'
```
**해결**: sys.path.append('D:/구매대행분석') 실행

---

## 📝 실제 실행 예시 (복사하여 바로 사용)

### 화장품성분 2023년 데이터 수집
```python
import sys
sys.path.append('D:/구매대행분석')

from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI

api = NaverTrendAPI()
result = api.search_trend(
    keyword='화장품성분',
    startDate='2023-01-01',
    endDate='2023-12-31',
    timeUnit='date'
)

print(f"수집 완료: {len(result.get('results', []))}개 그룹")
```

### 지원금 2023년 데이터 수집
```python
import sys
sys.path.append('D:/구매대행분석')

from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI

api = NaverTrendAPI()
result = api.search_trend(
    keyword='지원금',
    startDate='2023-01-01',
    endDate='2023-12-31',
    timeUnit='date'
)

print(f"수집 완료: {len(result.get('results', []))}개 키워드")
```

---

## 🎯 표준 작업 순서

1. **API 키 확인** (가장 중요!)
2. **테스트 수집** (1개 키워드, 1개월)
3. **결과 검증**
4. **전체 수집 진행**

---

## 📌 이 가이드의 검증 이력

1. **2025-06-04**: 1년치 데이터 수집 성공
2. **2025-06-10**: 9년치 데이터 수집 가능 확인 (358-360 문서)
3. **2025-07-15**: API 키 문제 발견 및 해결 (533 문서)
4. **2025-07-16**: 표준화 가이드 v2.0 작성

---

## ❌ 절대 하지 말아야 할 것들

1. **NaverBaseCollector 사용 금지** (과거 데이터 옵션 무시됨)
2. **API 키 확인 없이 실행 금지**
3. **테스트 없이 전체 수집 금지**
4. **여러 키워드 동시 실행 금지** (순차 실행 필수)

---

## ✅ 마지막 점검 사항

- [ ] API 키 정상 확인
- [ ] 경로 설정 완료
- [ ] 1개 키워드 테스트 성공
- [ ] 날짜 형식 YYYY-MM-DD
- [ ] 메서드명 search_trend 확인

이 모든 사항이 확인되면 안전하게 과거 데이터 수집을 시작할 수 있습니다!
