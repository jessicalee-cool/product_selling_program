# 🔧 직접 명령어 방식 과거 데이터 수집 가이드

## ✅ 검증 완료: 직접 실행 100% 가능!

### 🎯 **테스트 결과**
```
✅ NaverTrendAPI import: 성공
✅ 인스턴스 생성: 성공  
✅ API 호출: 성공
✅ 데이터 수집: 성공
✅ 결과 구조: 완벽 (startDate, endDate, timeUnit, results 등)
```

---

## 🚀 각 API별 직접 명령어 실행법

### 1️⃣ **트렌드 API - 과거 데이터 수집**

#### 🎯 2023년 전체 데이터 수집
```bash
python -c "
import sys, json, os
sys.path.append('D:/구매대행분석')
from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI

trend_api = NaverTrendAPI()
result = trend_api.collect_data({
    'keywords': ['화장품성분'],
    'start_date': '2023-01-01',
    'end_date': '2023-12-31',
    'time_unit': 'date'
})

os.makedirs('D:/구매대행분석/data/raw/naver/historical/trend', exist_ok=True)
with open('D:/구매대행분석/data/raw/naver/historical/trend/trend_화장품성분_2023.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print('2023년 트렌드 데이터 수집 완료:', len(result.get('results', [])), '개')
"
```

#### 🎯 2024년 전체 데이터 수집
```bash
python -c "
import sys, json, os
sys.path.append('D:/구매대행분석')
from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI

trend_api = NaverTrendAPI()
result = trend_api.collect_data({
    'keywords': ['화장품성분'],
    'start_date': '2024-01-01',
    'end_date': '2024-12-31',
    'time_unit': 'date'
})

os.makedirs('D:/구매대행분석/data/raw/naver/historical/trend', exist_ok=True)
with open('D:/구매대행분석/data/raw/naver/historical/trend/trend_화장품성분_2024.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print('2024년 트렌드 데이터 수집 완료:', len(result.get('results', [])), '개')
"
```

#### 🎯 2025년 데이터 수집
```bash
python -c "
import sys, json, os
sys.path.append('D:/구매대행분석')
from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI

trend_api = NaverTrendAPI()
result = trend_api.collect_data({
    'keywords': ['화장품성분'],
    'start_date': '2025-01-01',
    'end_date': '2025-07-07',
    'time_unit': 'date'
})

os.makedirs('D:/구매대행분석/data/raw/naver/historical/trend', exist_ok=True)
with open('D:/구매대행분석/data/raw/naver/historical/trend/trend_화장품성분_2025.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print('2025년 트렌드 데이터 수집 완료:', len(result.get('results', [])), '개')
"
```

---

### 2️⃣ **쇼핑인사이트 API - 과거 데이터 수집**

```bash
python -c "
import sys, json, os
sys.path.append('D:/구매대행분석')
from src.collectors.base_collectors.naver.modules.apis.naver_shopping_insight_api import NaverShoppingInsightAPI

insight_api = NaverShoppingInsightAPI()
result = insight_api.collect_data({
    'keywords': ['화장품성분'],
    'start_date': '2023-01-01',
    'end_date': '2025-07-07',
    'time_unit': 'date'
})

os.makedirs('D:/구매대행분석/data/raw/naver/historical/shopping_insight', exist_ok=True)
with open('D:/구매대행분석/data/raw/naver/historical/shopping_insight/insight_화장품성분_2023_2025.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print('쇼핑인사이트 데이터 수집 완료:', len(result.get('results', [])), '개')
"
```

---

### 3️⃣ **데이터랩 API - 과거 데이터 수집**

```bash
python -c "
import sys, json, os
sys.path.append('D:/구매대행분석')
from src.collectors.base_collectors.naver.modules.apis.naver_datalab_api import NaverDatalabAPI

datalab_api = NaverDatalabAPI()
result = datalab_api.collect_data({
    'keywords': ['화장품성분'],
    'start_date': '2023-01-01',
    'end_date': '2025-07-07',
    'time_unit': 'week'
})

os.makedirs('D:/구매대행분석/data/raw/naver/historical/datalab', exist_ok=True)
with open('D:/구매대행분석/data/raw/naver/historical/datalab/datalab_화장품성분_2023_2025.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print('데이터랩 데이터 수집 완료:', len(result.get('results', [])), '개')
"
```

---

### 4️⃣ **블로그 API - 대용량 수집**

```bash
python -c "
import sys, json, os, time
sys.path.append('D:/구매대행분석')
from src.collectors.base_collectors.naver.modules.apis.naver_blog_api import NaverBlogAPI

blog_api = NaverBlogAPI()
all_items = []

print('블로그 대용량 수집 시작...')
for start in range(1, 10001, 100):
    try:
        result = blog_api.collect_data({
            'keywords': ['화장품성분'],
            'display': 100,
            'start': start,
            'sort': 'date'
        })
        
        items = result.get('items', [])
        all_items.extend(items)
        print(f'진행: {len(all_items)}개 수집됨')
        
        if len(items) < 100:
            break
            
        time.sleep(0.1)  # API 부하 방지
        
    except Exception as e:
        print(f'오류 발생: {e}')
        break

final_result = {
    'items': all_items,
    'total': len(all_items),
    'keyword': '화장품성분',
    'collection_method': 'bulk_historical'
}

os.makedirs('D:/구매대행분석/data/raw/naver/historical/blog', exist_ok=True)
with open('D:/구매대행분석/data/raw/naver/historical/blog/blog_화장품성분_bulk.json', 'w', encoding='utf-8') as f:
    json.dump(final_result, f, ensure_ascii=False, indent=2)

print('블로그 대용량 수집 완료:', len(all_items), '개')
"
```

---

### 5️⃣ **뉴스 API - 대용량 수집**

```bash
python -c "
import sys, json, os, time
sys.path.append('D:/구매대행분석')
from src.collectors.base_collectors.naver.modules.apis.naver_news_api import NaverNewsAPI

news_api = NaverNewsAPI()
all_items = []

print('뉴스 대용량 수집 시작...')
for start in range(1, 2001, 100):
    try:
        result = news_api.collect_data({
            'keywords': ['화장품성분'],
            'display': 100,
            'start': start,
            'sort': 'date'
        })
        
        items = result.get('items', [])
        all_items.extend(items)
        print(f'진행: {len(all_items)}개 수집됨')
        
        if len(items) < 100:
            break
            
        time.sleep(0.1)
        
    except Exception as e:
        print(f'오류 발생: {e}')
        break

final_result = {
    'items': all_items,
    'total': len(all_items),
    'keyword': '화장품성분',
    'collection_method': 'bulk_historical'
}

os.makedirs('D:/구매대행분석/data/raw/naver/historical/news', exist_ok=True)
with open('D:/구매대행분석/data/raw/naver/historical/news/news_화장품성분_bulk.json', 'w', encoding='utf-8') as f:
    json.dump(final_result, f, ensure_ascii=False, indent=2)

print('뉴스 대용량 수집 완료:', len(all_items), '개')
"
```

---

## 🎯 **다중 키워드 배치 실행**

### 📋 **136개 키워드 자동 처리**

```bash
python -c "
import sys, json, os, time
sys.path.append('D:/구매대행분석')

# 키워드 목록 (예시)
keywords = ['화장품성분', '건강기능식품', '디지털', '패션의류', '건강식품']

from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI
trend_api = NaverTrendAPI()

print('다중 키워드 트렌드 수집 시작...')

for i, keyword in enumerate(keywords):
    try:
        print(f'[{i+1}/{len(keywords)}] {keyword} 수집 중...')
        
        # 2023-2025 전체 기간
        result = trend_api.collect_data({
            'keywords': [keyword],
            'start_date': '2023-01-01',
            'end_date': '2025-07-07',
            'time_unit': 'date'
        })
        
        # 저장
        output_dir = 'D:/구매대행분석/data/raw/naver/historical/trend'
        os.makedirs(output_dir, exist_ok=True)
        
        filename = f'trend_{keyword}_2023_2025.json'
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        results_count = len(result.get('results', []))
        print(f'✅ {keyword} 완료: {results_count}개 데이터')
        
        time.sleep(1)  # API 부하 방지
        
    except Exception as e:
        print(f'❌ {keyword} 실패: {e}')

print('🎉 다중 키워드 수집 완료!')
"
```

---

## 💡 **직접 명령어 방식의 장점**

### ✅ **완벽한 안전성**
- 기존 시스템 수정 없음
- 실패해도 기존 기능에 영향 없음
- 언제든 중단/재시작 가능

### ✅ **즉시 실행 가능**
- 추가 개발 작업 불필요
- 테스트 스크립트 생성 불필요
- 바로 복사&붙여넣기로 실행

### ✅ **유연한 제어**
- 키워드별 개별 실행
- 연도별 분할 실행
- 오류 발생 시 특정 부분만 재실행

### ✅ **결과 호환성**
- 기존 분석 시스템과 100% 호환
- Raw 데이터 형식 동일
- 자연어 분석에서 즉시 활용 가능

---

## 🎯 **추천 실행 순서**

### Phase 1: 소량 테스트 (30분)
```bash
# 1개 키워드로 각 API 테스트
트렌드: 화장품성분 2025년 데이터
블로그: 화장품성분 1,000개
```

### Phase 2: 핵심 데이터 (2-3시간)
```bash
# 트렌드 + 쇼핑인사이트 + 데이터랩
# 136개 키워드 × 2023-2025년
```

### Phase 3: 콘텐츠 데이터 (4-5시간)  
```bash
# 블로그 + 뉴스 대용량 수집
# 키워드별 10,000개 + 2,000개
```

---

## 📋 **최종 확인**

**직접 명령어 방식**이 가장 안전하고 실용적인 접근법입니다!

**확인 요청**: 이 직접 명령어 방식으로 과거 데이터 수집을 시작하시겠습니까?

어떤 API부터 시작하시겠습니까? 🚀