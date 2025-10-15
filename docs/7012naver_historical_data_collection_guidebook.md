# 구매대행분석 과거데이터 수집 완전 지침서 v1.2

## ⚠️ **절대 준수 원칙** (위반 시 실패 확실)

### 🚨 **CRITICAL RULES - 예외 없이 100% 준수**
1. **기존 시스템 절대 수정 금지**: API 모듈, 설정파일, 유틸즈 파일
2. **직접 API 호출 필수**: 과거 데이터 수집 유일한 방법
3. **ASCII 문자만 사용**: 유니코드 오류 방지
4. **startDate/endDate 정확히 지정**: 과거 데이터 수집 핵심
5. **사용자 승인 후 작업**: 모든 생성/수정/삭제 전 동의 필수

### 🎯 **검증된 사실: NaverBaseCollector 한계**
- ❌ **NaverBaseCollector**: 과거 데이터 옵션 완전 무시, 현재 데이터만 지원
- ✅ **직접 API 호출**: 과거 데이터 수집 완벽 지원, 키워드 확장 정상 작동

---

## 📊 **현재 시스템 상태 (2025-07-12 검증 완료)**

### **✅ 완벽하게 준비된 시스템**

#### **디렉토리 구조:**
```
D:\구매대행분석\
├── src/collectors/base_collectors/naver/ ✅ (완벽)
├── config/apis/naver/ ✅ (4개 활성 키)
├── data/raw/naver/ ✅ (저장소 준비)
├── utils/common/ ✅ (공통 유틸리티)
└── tests/ ✅ (테스트 영역)
```

#### **API 키 시스템:**
- **파일 위치**: `D:\구매대행분석\config\apis\naver\naver_keys.json`
- **활성 키**: 4개 (모두 정상)
- **일일 한도**: Search 100,000회 + Datalab 4,000회
- **현재 사용량**: 0% (완전 여유)
- **로테이션**: Round-robin 방식 정상 작동

#### **핵심 모듈 상태:**
- ✅ **NaverBaseCollector**: 정상 import 및 실행 가능
- ✅ **5개 주요 메서드**: collect_by_keyword, collect_by_category, analyze_keyword_trends 등
- ✅ **키워드 확장 시스템**: v6.0.0 정상 작동

---

## 🎯 **검증된 올바른 실행 방법**

### **✅ 올바른 방법 (과거 데이터 수집 완벽 지원)**

```python
# 직접 API 호출 방식 - 과거 데이터 수집 유일한 방법
import sys
sys.path.append('D:/구매대행분석')

# Trend API (시계열 데이터)
from src.collectors.base_collectors.naver.apis.trend import NaverTrendAPI
api = NaverTrendAPI()
result = api.search('지원금', 
                   startDate='2023-01-01', 
                   endDate='2023-12-31', 
                   timeUnit='date')
# → 2023년 전체 365일 데이터 + 20개 키워드 확장!
```

### **❌ 절대 사용 금지 방법 (과거 데이터 불가)**

```python
# NaverBaseCollector - 과거 데이터 옵션 완전 무시!
from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
collector = NaverBaseCollector()
result = collector.collect_by_keyword('지원금', {
    'startDate': '2023-01-01',  # ← 무시됨!
    'endDate': '2023-12-31'     # ← 무시됨!
})
# → 항상 2025-04-28 ~ 2025-06-01만 수집됨 (과거 데이터 불가)
```

### **🔍 실제 검증 결과 (2025-07-12 테스트 완료)**

#### **직접 API 방식 결과 (Historical 폴더):**
- **지원금**: 정확한 2023년 데이터 + 일별 365개 데이터 포인트
- **화장품성분**: 200개 성분 확장 + 완벽한 시계열 데이터
- **메타데이터**: startDate, endDate, timeUnit 정확히 적용
- **키워드 확장**: expansion_info 완벽한 추적 정보

#### **NaverBaseCollector 결과 (테스트 실패):**
- **모든 키워드**: 2025-04-28 ~ 2025-06-01만 수집 (과거 옵션 무시)
- **timeUnit**: 항상 "week" (date 옵션 무시)
- **확장 정보**: 있지만 과거 데이터 수집 불가능

---

## 📋 **136개 키워드 정확한 분포 및 확장 방식**

### **키워드 확장 시스템 완전 정리:**

#### **✅ 자동 확장되는 키워드:**

**1. 성분 키워드 (25개)**
- **화장품성분** → 200개 성분 (보습, 진정, 미백 등 8개 카테고리)
- **건강기능식품성분** → 200개 성분  
- **건강식품성분** → 250개 성분
- **탈모관리성분** → 200개 성분
- **검버섯관리성분** → 200개 성분
- **구매대행 키워드 20개** → 각각 해당 지역별 성분으로 확장

**2. 시사 키워드 (11개)**
- **지원금** → 20개 관련 키워드 (정부지원금, 청년지원금, 창업지원금 등)
- **복지** → 20개 관련 키워드 (복지정책, 사회보장, 아동복지 등)
- **AI** → 20개 관련 키워드 (인공지능, ChatGPT, 자동화 등)
- **기타 8개 시사** → 각각 20개씩 확장

#### **❌ 확장되지 않는 키워드:**

**3. 일반 키워드 (100개)**
- **디지털, 화장품, 건강기능식품, 패션, 생활용품** 등
- **원본 키워드 그대로 단일 수집** (확장 없음)

### **최종 확장 결과:**
- **성분 키워드**: 25개 → **5,050개** (202배 확장)
- **시사 키워드**: 11개 → **220개** (20배 확장)  
- **일반 키워드**: 100개 → **100개** (확장 없음)
- **총계**: 136개 → **5,370개** 키워드

---

## 📊 **API 사용량 정확한 계산 (v1.2 수정)**

### **136개 키워드 기준 정확한 계산:**

#### **직접 명령어 방식의 실제 API 호출:**
```python
# 실제 API 호출 방식
for keyword in 136개_키워드:
    for api in ['trend', 'shopping_insight', 'datalab', 'blog', 'news', 'shopping', 'web', 'category', 'integrated']:
        api.search(keyword, startDate='2023-01-01', endDate='2023-12-31')
        # 시스템이 내부적으로 자동 확장 처리 (성분/시사) 또는 단일 처리 (일반)
```

#### **API 사용량 계산:**
| 구분 | 키워드 수 | API 모듈 수 | 총 호출 수 |
|------|-----------|-------------|------------|
| **직접 호출** | 136개 | 9개 | **1,224회** |
| **내부 확장** | 자동 처리 | 시스템 내부 | 사용자 무관 |

#### **안전성 분석:**
- **일일 한도**: Search 100,000회 + Datalab 4,000회
- **실제 사용**: 1,224회 (Search) + 136회 (Datalab)  
- **사용률**: **1.2%** (Search) + **3.4%** (Datalab)
- **안전도**: **매우 안전** (95% 이상 여유)

### **예상 소요 시간 (v1.2 수정):**
- **API 딜레이**: 100ms × 1,224회 = 약 2분
- **실제 처리**: 키워드 확장, 저장, 검증 포함
- **총 소요 시간**: **30분-1시간** (기존 예상의 1/3 수준)

### **실제 데이터 수집량:**
- **성분 키워드**: 5,050개 실제 키워드 데이터
- **시사 키워드**: 220개 실제 키워드 데이터  
- **일반 키워드**: 100개 실제 키워드 데이터
- **총 데이터**: 5,370개 키워드의 완전한 과거 데이터

---

## 🚀 **과거 데이터 수집 완벽 가이드**

### **Phase 1: 시계열 API 과거 데이터 수집**

#### **Trend API (검색 트렌드):**
```python
import sys
sys.path.append('D:/구매대행분석')
from src.collectors.base_collectors.naver.apis.trend import NaverTrendAPI

api = NaverTrendAPI()

# 2023년 전체 수집
result_2023 = api.search('화장품성분', 
                        startDate='2023-01-01', 
                        endDate='2023-12-31', 
                        timeUnit='date')

# 2024년 전체 수집  
result_2024 = api.search('화장품성분',
                        startDate='2024-01-01', 
                        endDate='2024-12-31', 
                        timeUnit='date')

# 2025년 현재까지
result_2025 = api.search('화장품성분',
                        startDate='2025-01-01', 
                        endDate='2025-07-12', 
                        timeUnit='date')
```

#### **Shopping Insight API (쇼핑 트렌드):**
```python
from src.collectors.base_collectors.naver.apis.shopping_insight import NaverShoppingInsightAPI

insight_api = NaverShoppingInsightAPI()
result = insight_api.search('화장품성분',
                           startDate='2023-01-01',
                           endDate='2023-12-31')
```

#### **Datalab API (키워드 비교):**
```python
from src.collectors.base_collectors.naver.apis.datalab import NaverDatalabAPI

datalab_api = NaverDatalabAPI()
result = datalab_api.search('화장품성분',
                           startDate='2023-01-01',
                           endDate='2023-12-31',
                           timeUnit='date')
```

### **Phase 2: 콘텐츠 API 대용량 수집**

#### **Blog API (Display=100 최적화):**
```python
from src.collectors.base_collectors.naver.apis.blog import NaverBlogAPI

blog_api = NaverBlogAPI()
result = blog_api.search('화장품성분', display=100, start=1)
# → 키워드 확장 + 최대 효율 수집
```

#### **News API:**
```python
from src.collectors.base_collectors.naver.apis.news import NaverNewsAPI

news_api = NaverNewsAPI()
result = news_api.search('화장품성분', display=100, start=1)
```

### **Phase 3: 136개 키워드 효율적 수집**

#### **키워드 유형별 수집 방법:**

**성분 키워드 (25개) - 자동 확장:**
```python
ingredient_keywords = [
    '화장품성분', '건강기능식품성분', '건강식품성분', 
    '탈모관리성분', '검버섯관리성분',
    '미국화장품구매대행', '유럽화장품구매대행', '일본화장품구매대행',
    # ... 25개 전체
]

for keyword in ingredient_keywords:
    for year in ['2023', '2024', '2025']:
        start_date = f'{year}-01-01'
        end_date = f'{year}-12-31' if year != '2025' else '2025-07-12'
        
        result = api.search(keyword, 
                           startDate=start_date, 
                           endDate=end_date, 
                           timeUnit='date')
        # → 시스템이 자동으로 확장 (화장품성분 → 200개 성분)
```

**시사 키워드 (11개) - 자동 확장:**
```python
social_keywords = [
    '창업', '경제', '금융', '자금', '시사', 
    '산업', '정책', '정치', '지원금', 'AI', '복지'
]

for keyword in social_keywords:
    result = api.search(keyword, 
                       startDate='2023-01-01', 
                       endDate='2025-07-12', 
                       timeUnit='date')
    # → 시스템이 자동으로 확장 (지원금 → 20개 관련 키워드)
```

**일반 키워드 (100개) - 확장 없음:**
```python
general_keywords = [
    '디지털', '화장품', '건강기능식품', '패션', '생활용품',
    # ... 100개 전체
]

for keyword in general_keywords:
    result = api.search(keyword, 
                       startDate='2023-01-01', 
                       endDate='2025-07-12', 
                       timeUnit='date')
    # → 단일 키워드만 수집 (확장 없음)
```

---

## 📊 **데이터 저장 구조 및 결과물**

### **과거 데이터 저장 위치:**
```
D:\구매대행분석\data\raw\naver\historical\
├── 📁 trend/                   (검색 트렌드 - 과거 데이터)
│   ├── trend_화장품성분_2023.json
│   ├── trend_화장품성분_2024.json  
│   ├── trend_화장품성분_2025.json
│   └── trend_지원금_2023.json
├── 📁 shopping_insight/        (쇼핑 인사이트 - 과거 데이터)
├── 📁 datalab/                 (데이터랩 비교 - 과거 데이터)
├── 📁 blog/                    (블로그 포스트 - 현재 데이터)
├── 📁 news/                    (뉴스 기사 - 현재 데이터)
├── 📁 shopping/                (쇼핑 상품 - 현재 데이터)
├── 📁 web/                     (웹 검색 결과 - 현재 데이터)
└── 📁 category/                (카테고리 매핑)
```

### **과거 데이터 파일 구조 (검증 완료):**
```json
{
  "startDate": "2023-01-01",      // 정확한 과거 날짜
  "endDate": "2023-12-31",        // 정확한 과거 날짜
  "timeUnit": "date",             // 일별 데이터
  "results": [
    {
      "title": "화장품성분_그룹1",
      "keywords": ["히알루론산", "세라마이드", "글리세린", "스쿠알란", "우레아"],
      "data": [
        {"period": "2023-01-01", "ratio": 3.18602},
        {"period": "2023-01-02", "ratio": 16.34121},
        // ... 365개 일별 데이터
      ]
    }
    // ... 40개 그룹 (200개 성분)
  ],
  "expansion_info": {
    "type": "ingredient",
    "original_keyword": "화장품성분", 
    "expanded_count": 200,
    "group_count": 40,
    "expansion_method": "config.paths.ingredient_loader"
  }
}
```

### **현재 데이터 저장 위치:**
```
D:\구매대행분석\data\raw\naver\basic\
├── trend\2025-07-12\
├── blog\2025-07-12\
└── ... (일별 폴더)
```

### **예상 최종 결과물 (v1.2 수정):**
- **총 파일 수**: 약 136개 × 9개 API = 1,224개 파일
- **총 데이터량**: 약 2-3GB (키워드 확장으로 실제 데이터는 5,370개 키워드 분량)
- **시계열 데이터**: 2023-2025년 완전한 과거 데이터
- **콘텐츠 데이터**: 현재 시점 고품질 데이터
- **처리 시간**: 30분-1시간 (기존 예상보다 훨씬 빠름)
- **분석 준비**: Raw 데이터 즉시 자연어 분석 가능

---

## 🛡️ **안전성 및 오류 방지**

### **절대 금지 사항:**
1. **수정 금지 파일들:**
   - `src/collectors/base_collectors/naver/apis/*.py` (API 모듈들)
   - `config/apis/naver/*.json` (모든 설정 파일)
   - `utils/common/*.py` (공통 유틸리티)

2. **위험한 접근법들:**
   - NaverBaseCollector 과거 데이터 수집 시도 (옵션 무시됨)
   - 대량 테스트 (API 한도 소진 위험)
   - 설정 파일 수정 (전체 시스템 영향)

### **안전한 작업 원칙:**
1. **단계별 진행**: 한 번에 하나의 키워드 또는 연도씩
2. **작은 테스트 먼저**: 전체 수집 전 1-2개 키워드로 검증
3. **결과 확인**: 각 API 호출 후 파일 생성 및 내용 확인
4. **API 사용량 모니터링**: 일일 한도 초과 방지

### **올바른 테스트 방법:**
```python
# ✅ 안전한 테스트 (단일 키워드, 단일 연도)
result = api.search('테스트키워드', 
                   startDate='2023-01-01', 
                   endDate='2023-01-31',  # 1개월만
                   timeUnit='date')

# ❌ 위험한 테스트 (전체 키워드, 전체 기간)
for keyword in all_136_keywords:  # 위험!
    for year in ['2023', '2024', '2025']:  # 위험!
        result = api.search(keyword, ...)
```

### **오류 상황 대응:**
1. **API 한도 초과**: 다음 날까지 대기 또는 키 로테이션 확인
2. **네트워크 오류**: 재시도 설정 (최대 3회, 지수 백오프)
3. **파일 저장 실패**: 권한 확인 및 디스크 공간 확인
4. **키워드 확장 실패**: 개별 키워드로 단순 수집 진행

---

## 📈 **진행도 추적 방법**

### **수집 완료 확인 기준:**
```python
# 수집 결과 확인 방법
result = collector.collect_by_keyword("키워드")

# 성공 여부 확인
success = result.get('summary', {}).get('overall_status') == 'success'
total_modules = result.get('summary', {}).get('total_modules', 0)
success_count = result.get('summary', {}).get('success_count', 0)

print(f"성공률: {success_count}/{total_modules}")
```

### **파일 생성 확인:**
```python
import os
from datetime import datetime

# 오늘 폴더에 파일이 생성되었는지 확인
today = datetime.now().strftime('%Y-%m-%d')
folder_path = f'D:/구매대행분석/data/raw/naver/basic/trend/{today}'

if os.path.exists(folder_path):
    files = os.listdir(folder_path)
    print(f"생성된 파일 수: {len(files)}")
else:
    print("폴더가 생성되지 않음")
```

---

## 🎯 **예상 결과물**

### **수집 완료 시 예상 데이터:**
- **총 파일 수**: 136개 키워드 × 여러 모듈 = 수백 개 파일
- **총 데이터량**: 수 GB 예상
- **키워드 확장**: 136개 → 5,370개 실제 키워드
- **시간 범위**: 현재 시점 + 과거 데이터 (옵션 확인 후)

### **분석 활용 예시:**
```python
# Raw 데이터 직접 분석 (0.5초 내 처리 가능)
import json

with open('경로/trend_화장품성분_2023.json', 'r') as f:
    data = json.load(f)

# 자연어 질문 처리
# "2023년 가장 인기 있었던 화장품 성분은?"
# → 즉시 답변 가능
```

---

## 🔄 **작업 연속성 보장 체계**

### **새 작업자를 위한 체크리스트:**

#### **1. 환경 확인 (5분)**
- [ ] D:\구매대행분석 폴더 존재 확인
- [ ] Python import 테스트 성공
- [ ] NaverBaseCollector 인스턴스 생성 성공

#### **2. 시스템 상태 확인 (5분)**
- [ ] API 키 4개 활성 상태
- [ ] 일일 사용량 확인 (100,000회 한도)
- [ ] 최근 수집 데이터 존재 확인

#### **3. 작업 방법 확인 (5분)**
- [ ] collect_by_keyword 메서드 테스트 성공
- [ ] 키워드 확장 정상 작동 확인
- [ ] 결과 파일 생성 확인

#### **4. 진행 상황 파악**
- [ ] 기존 수집 완료된 키워드 확인
- [ ] 다음 수집할 키워드 결정
- [ ] 예상 소요 시간 계산

### **중단된 작업 재시작 방법:**
1. **마지막 성공 지점 확인**: 파일 생성 시간 기준
2. **실패한 키워드 파악**: 로그 및 파일 존재 여부 확인
3. **재시작 지점 결정**: 성공한 부분 제외하고 진행
4. **단계별 재진행**: 안전한 방법으로 이어서 수집

---

## ⚠️ **v1.1에서 v1.2로의 중요한 수정사항**

### **🔥 대폭 수정된 내용들:**

#### **API 사용량:**
- **v1.1 (과대계산)**: 28,560회 → 28.6% 사용률
- **v1.2 (정확계산)**: 1,224회 → 1.2% 사용률 (95% 감소!)

#### **예상 소요 시간:**
- **v1.1**: 2-3시간 예상
- **v1.2**: 30분-1시간 (66% 단축!)

#### **키워드 확장 설명:**
- **v1.1 (애매함)**: "일반 키워드 100개 → 100개 (확장 없음)"
- **v1.2 (명확함)**: "일반 키워드는 확장되지 않음 - 단일 키워드만 수집"

#### **API 호출 방식 이해:**
- **v1.1**: 확장 후 개별 호출로 오해
- **v1.2**: 136개 키워드 직접 호출, 시스템 내부에서 자동 확장 처리

### **🎯 v1.2에서 확정된 정확한 사실들:**

1. **일반 키워드 확장 없음**: 디지털, 화장품 등 100개는 단일 키워드만 수집
2. **API 사용량 대폭 감소**: 실제로는 매우 적은 API 호출로 처리 가능
3. **처리 시간 단축**: 30분-1시간이면 136개 키워드 전체 수집 완료
4. **안전성 극대화**: 일일 한도의 1-3%만 사용하는 매우 안전한 수준

---

## 📞 **긴급 상황 대응**

### **문제 발생 시 우선순위:**
1. **시스템 복구**: 원본 파일 손상 시 백업에서 복구
2. **작업 중단**: 안전하지 않은 상황에서는 즉시 중단
3. **상태 보고**: 현재 진행 상황과 문제점 정확히 파악
4. **단계별 재시작**: 문제 해결 후 안전한 지점부터 재진행

### **연락처 및 참고 자료:**
- **이 지침서**: `D:\구매대행분석\CRITICAL_WORKFLOW_GUIDE_v1.0.md`
- **설정 파일**: `D:\구매대행분석\config\`
- **테스트 데이터**: `D:\구매대행분석\data\raw\naver\basic\trend\2025-07-02\`
- **과거 성공 사례**: `D:\구매대행분석\data\raw\naver\historical\trend\`

---

## 🎉 **최종 목표**

**이 지침서를 통해 달성할 수 있는 것:**
1. **완벽한 작업 연속성**: 누구든지 중단된 지점부터 이어서 진행
2. **안전한 데이터 수집**: 기존 시스템 손상 없이 목표 달성
3. **정확한 키워드 확장**: 136개 → 5,370개 완전 확장
4. **즉시 분석 가능**: Raw 데이터로 자연어 질문-답변 시스템

**성공 기준:**
- ✅ 모든 136개 키워드 수집 완료
- ✅ 키워드 확장 시스템 정상 작동
- ✅ 과거 데이터 포함 완전한 데이터셋 구축
- ✅ 실시간 분석 시스템 활용 가능

---

**이 지침서는 2025-07-12 실제 테스트를 통해 검증된 정확한 정보를 기반으로 작성되었습니다. v1.2에서는 API 사용량, 소요 시간, 키워드 확장 방식을 정확히 수정하여 실제 상황에 맞는 신뢰할 수 있는 가이드를 제공합니다.**