# 🎯 모든 API 일관성 분석 및 통합 수집 전략

## ✅ 완전히 맞는 지적입니다!

### 🤔 **질문의 핵심**
> "트렌드, 데이터랩, 쇼핑인사이트, 카테고리도 데이터당 100개 수집이 일관성을 가지는 것 아닌가?"

**답변**: **부분적으로 맞습니다!** API 유형에 따라 다르게 접근해야 합니다.

---

## 📊 API 분류 및 특성 분석

### 🔍 **실제 테스트 결과 기반 분류**

#### 1️⃣ **시계열 데이터 API** (Display 개념 다름)
```
📈 TREND API:
  - 데이터 타입: 시간별 검색량 추이
  - 수집 단위: 날짜/주/월별 데이터 포인트
  - Display 의미: 기간 범위 (예: 30일간 데이터)
  - 결과 구조: 시간→값 매핑

📊 DATALAB API:
  - 데이터 타입: 상대적 검색량 비교
  - 수집 단위: 키워드 그룹별 시계열
  - Display 의미: 비교 대상 키워드 수
  - 결과 구조: 키워드→시계열 매핑

💰 SHOPPING INSIGHT API:
  - 데이터 타입: 쇼핑 검색 트렌드
  - 수집 단위: 일별 검색량/클릭량
  - Display 의미: 기간 범위
  - 결과 구조: 일자→지표 매핑
```

#### 2️⃣ **아이템 기반 API** (Display=100 적용 가능)
```
📝 BLOG API:
  - 데이터 타입: 개별 블로그 포스트
  - 수집 단위: 게시물 개수
  - Display 적용: ✅ (최대 100개/호출)

📰 NEWS API:
  - 데이터 타입: 개별 뉴스 기사
  - 수집 단위: 기사 개수
  - Display 적용: ✅ (최대 100개/호출)

🌐 WEB API:
  - 데이터 타입: 웹페이지 검색 결과
  - 수집 단위: 페이지 개수
  - Display 적용: ✅ (최대 100개/호출)

🛒 SHOPPING API:
  - 데이터 타입: 상품 정보
  - 수집 단위: 상품 개수
  - Display 적용: ✅ (최대 100개/호출)

📁 CATEGORY API:
  - 데이터 타입: 카테고리 정보
  - 수집 단위: 카테고리 개수
  - Display 적용: ✅ (테스트에서 56개 반환)
```

---

## 🎯 일관성 있는 수집 전략

### ✅ **시계열 API - 기간 기반 일관성**

#### 트렌드 API
```python
# 일관된 기간 수집
trend_params = {
    'keywords': ['화장품성분'],
    'start_date': '2023-01-01',
    'end_date': '2025-07-07',
    'time_unit': 'date'  # 일별 데이터
}
# 결과: 약 920개 일별 데이터 포인트
```

#### 데이터랩 API
```python
# 동일한 기간 수집
datalab_params = {
    'keywords': ['화장품성분'],
    'start_date': '2023-01-01', 
    'end_date': '2025-07-07'
}
# 결과: 상대적 검색량 시계열
```

#### 쇼핑인사이트 API
```python
# 동일한 기간 수집
insight_params = {
    'keyword': '화장품성분',
    'start_date': '2023-01-01',
    'end_date': '2025-07-07'
}
# 결과: 일별 쇼핑 검색 트렌드
```

### ✅ **아이템 기반 API - Display=100 일관성**

#### 모든 아이템 API 통일
```python
# 일관된 Display=100 적용
for api in ['blog', 'news', 'web', 'shopping']:
    params = {
        'query': '화장품성분',
        'display': 100,  # ✅ 모든 API 동일
        'start': 1,
        'sort': 'date'
    }
    # 각 API당 동일한 방식으로 수집
```

---

## 📊 완전 일관성 수집 전략

### 🎯 **Option A: 최대 효율 일관성**

| API 분류 | 수집 방식 | 수집량 | API 호출 |
|----------|-----------|--------|----------|
| **시계열 API** | 기간 기반 | 2.5년 전체 | 1회/키워드 |
| **아이템 API** | Display=100 | 10,000개 | 100회/키워드 |

```python
# 시계열 API (기간 일관성)
time_series_apis = ['trend', 'datalab', 'shopping_insight']
for api in time_series_apis:
    collect_full_period(api, '2023-01-01', '2025-07-07')

# 아이템 API (Display 일관성)  
item_apis = ['blog', 'news', 'web', 'shopping', 'category']
for api in item_apis:
    collect_with_display_100(api, target_items=10000)
```

### 🎯 **Option B: 균등 일관성**

| API | 수집 목표 | 수집 방식 | 근거 |
|-----|-----------|-----------|------|
| **모든 API** | 5,000개 상당 | Display=100 또는 기간 조정 | 완전 균등 |

### 🎯 **Option C: 가치 기반 일관성** (추천)

| API | 수집량 | 근거 | 일관성 원칙 |
|-----|--------|------|-------------|
| **Blog** | 10,000개 | 높은 개인성, 다양성 | Display=100 최대 활용 |
| **News** | 10,000개 | 높은 다양성 확인됨 | Display=100 최대 활용 |
| **Web** | 5,000개 | 테스트 후 결정 | Display=100 적용 |
| **Shopping** | 5,000개 | 테스트 후 결정 | Display=100 적용 |
| **Category** | 전체 수집 | 카테고리 매핑 완성 | Display=100 적용 |
| **Trend** | 2.5년 전체 | 시계열 완성도 | 기간 기반 일관성 |
| **Datalab** | 2.5년 전체 | 비교 분석 완성도 | 기간 기반 일관성 |
| **Shopping Insight** | 2.5년 전체 | 쇼핑 트렌드 완성도 | 기간 기반 일관성 |

---

## 💰 API 사용량 계산 (Option C 기준)

### 📊 **136개 키워드 전체 수집**

| API | 키워드당 호출 | 총 호출 수 | 비고 |
|-----|---------------|------------|------|
| **Blog** | 100회 | 13,600회 | Display=100 |
| **News** | 100회 | 13,600회 | Display=100 |
| **Web** | 50회 | 6,800회 | Display=100 |
| **Shopping** | 50회 | 6,800회 | Display=100 |
| **Category** | 1회 | 136회 | 전체 카테고리 |
| **Trend** | 1회 | 136회 | 2.5년 기간 |
| **Datalab** | 1회 | 136회 | 2.5년 기간 |
| **Shopping Insight** | 1회 | 136회 | 2.5년 기간 |
| **총계** | **304회** | **41,344회** | |

### 💡 **API 한도 대비**
- **일일 한도**: 100,000회 (4개 키 합계)
- **실제 사용**: 41,344회
- **사용률**: 41% (안전한 수준)

---

## 🚀 완전 일관성 명령어

### 📋 **시계열 API 일관성 수집**

#### 모든 시계열 API 동일 기간
```bash
# 트렌드 API
python -c "
import sys, json, os
sys.path.append('D:/구매대행분석')
from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI

for keyword in ['화장품성분', '건강기능식품', '디지털']:
    trend_api = NaverTrendAPI()
    result = trend_api.collect_data({
        'keywords': [keyword],
        'start_date': '2023-01-01',
        'end_date': '2025-07-07',
        'time_unit': 'date'
    })
    
    os.makedirs('D:/구매대행분석/data/raw/naver/historical/trend', exist_ok=True)
    with open(f'D:/구매대행분석/data/raw/naver/historical/trend/trend_{keyword}_2023_2025.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f'{keyword} 트렌드 수집 완료: 2.5년 시계열')
"

# 데이터랩 API (동일 기간)
python -c "
# 동일한 방식으로 데이터랩 수집
"

# 쇼핑인사이트 API (동일 기간)  
python -c "
# 동일한 방식으로 쇼핑인사이트 수집
"
```

### 📋 **아이템 API 일관성 수집**

#### 모든 아이템 API Display=100
```bash
# 블로그 API (10,000개)
python -c "
import sys, json, os, time
sys.path.append('D:/구매대행분석')
from src.collectors.base_collectors.naver.modules.apis.naver_blog_api import NaverBlogAPI

blog_api = NaverBlogAPI()
all_items = []

for start in range(1, 10001, 100):  # Display=100 일관성
    result = blog_api.collect_data({
        'query': '화장품성분',
        'display': 100,  # ✅ 일관된 Display
        'start': start,
        'sort': 'date'
    })
    
    items = result.get('items', [])
    all_items.extend(items)
    
    if len(items) < 100:
        break
    time.sleep(0.1)

print(f'블로그 일관성 수집 완료: {len(all_items)}개 (Display=100 사용)')
"

# 뉴스 API (동일 방식)
# 웹 API (동일 방식)  
# 쇼핑 API (동일 방식)
# 카테고리 API (동일 방식)
```

---

## ✅ 최종 일관성 권장사항

### 🎯 **완전 일관성 원칙**

1. **시계열 API**: 모든 API에서 동일한 2.5년 기간 수집
2. **아이템 API**: 모든 API에서 Display=100 사용
3. **수집량**: 데이터 가치에 따른 차등 (하지만 동일한 방식)
4. **저장 구조**: 모든 API 동일한 메타데이터 포함

### 🚀 **즉시 적용 가능**

**완전히 맞는 지적입니다!** 일관성 있는 접근법이 필요하며, 위의 전략으로 모든 API에서 일관된 수집이 가능합니다.

**확인 요청**: 이 완전 일관성 전략으로 과거 데이터 수집을 진행하시겠습니까? 모든 API에서 Display=100 또는 동일 기간을 적용하는 방식입니다! 🎯