# TREND 모듈 검증 가이드

## 🚨 중요 공지: TREND 모듈 데이터 구조 주의사항

### ⚠️ 핵심 문제점
TREND 모듈은 다른 모듈들과 **완전히 다른 데이터 구조**를 사용합니다!

**잘못된 검증 방법 (절대 사용 금지):**
```python
# ❌ 이렇게 하면 항상 0이 나옵니다!
results = data.get("results", [])
count = len(results)  # 항상 0
quality = "CRITICAL" if count == 0 else "GOOD"  # 항상 CRITICAL로 잘못 판단
```

**올바른 검증 방법:**
```python
# ✅ 이렇게 해야 정확한 데이터 개수를 얻습니다!
keyword_groups = data.get("keywordGroups", [])
actual_count = len(keyword_groups)  # 실제 데이터 개수 (예: 320개)
quality = "EXCELLENT" if actual_count > 0 else "NO_DATA"  # 정확한 판단
```

## 📊 TREND 모듈 데이터 구조

### 실제 구조
```json
{
  "_TREND_VERIFICATION_GUIDE": {
    "WARNING": "⚠️ TREND 모듈 데이터 검증 시 주의사항",
    "CRITICAL_NOTICE": "results는 빈 배열, keywordGroups에 실제 데이터"
  },
  "expansion_info": { ... },
  "startDate": "2025-07-19",
  "endDate": "2025-08-18", 
  "timeUnit": "week",
  "results": [],  // ⚠️ 항상 빈 배열!
  "keywordGroups": [  // ✅ 실제 데이터는 여기에 있음!
    {
      "title": "건강기능식품성분_그룹1",
      "keywords": ["비타민A", "비타민B1", "비타민B2", "비타민B3", "비타민B5"],
      "data": [
        {"period": "2025-07-21", "ratio": 45.2},
        {"period": "2025-07-28", "ratio": 48.1},
        // ... 더 많은 트렌드 데이터
      ]
    },
    {
      "title": "건강기능식품성분_그룹2", 
      "keywords": ["비타민B6", "비타민B7", "비타민B9", "비타민B12", "비타민C"],
      "data": [
        {"period": "2025-07-21", "ratio": 52.8},
        {"period": "2025-07-28", "ratio": 51.4},
        // ... 더 많은 트렌드 데이터
      ]
    },
    // ... 총 320개 그룹
  ]
}
```

## 🔍 올바른 검증 단계

### 1단계: results 필드 확인 (참고용)
```python
results = data.get("results", [])
results_count = len(results)  # 보통 0 (정상)
print(f"results 개수: {results_count}")  # 항상 0이므로 무시
```

### 2단계: keywordGroups 필드 확인 (핵심!)
```python
keyword_groups = data.get("keywordGroups", [])
actual_data_count = len(keyword_groups)  # 실제 데이터 개수
print(f"실제 데이터 개수: {actual_data_count}")  # 예: 320개
```

### 3단계: 상세 데이터 분석
```python
total_keywords = 0
total_trend_points = 0

for group in keyword_groups:
    keywords = group.get("keywords", [])
    trend_data = group.get("data", [])
    
    total_keywords += len(keywords)
    total_trend_points += len(trend_data)
    
print(f"총 키워드 수: {total_keywords}")      # 예: 1,600개
print(f"총 트렌드 포인트: {total_trend_points}")  # 예: 1,464개
```

### 4단계: 품질 판정
```python
if actual_data_count > 0:
    quality = "EXCELLENT"
    status = f"{actual_data_count}개 그룹, {total_keywords}개 키워드"
else:
    quality = "NO_DATA"
    status = "데이터 없음"
    
print(f"품질: {quality}, 상태: {status}")
```

## 📈 실제 데이터 예시

### 건강기능식품성분 키워드
- **잘못된 판단**: results=[] → 0개 → CRITICAL
- **올바른 판단**: keywordGroups=320개 → EXCELLENT

### 검버섯관리성분 키워드  
- **잘못된 판단**: results=[] → 0개 → CRITICAL
- **올바른 판단**: keywordGroups=80개 → EXCELLENT

### 미국건강기능식품구매대행 키워드
- **잘못된 판단**: results=[] → 0개 → CRITICAL  
- **올바른 판단**: keywordGroups=320개 → EXCELLENT

## 🛠️ 자동 검증 가이드

TREND 모듈은 수집 시 자동으로 검증 가이드를 추가합니다:

```json
{
  "_TREND_VERIFICATION_GUIDE": {
    "WARNING": "⚠️ TREND 모듈 데이터 검증 시 주의사항",
    "VERIFICATION_STEPS": [
      "1. results 필드 확인 (보통 빈 배열 [])",
      "2. ⭐ keywordGroups 필드 반드시 확인 (실제 데이터 위치)",
      "3. keywordGroups 길이로 실제 데이터 개수 판단",
      "4. 각 그룹의 keywords와 data 필드 확인"
    ],
    "CORRECT_LOGIC": {
      "WRONG": "len(data.get('results', []))",
      "CORRECT": "len(data.get('keywordGroups', []))"
    },
    "CURRENT_DATA_INFO": {
      "results_count": 0,
      "keywordGroups_count": 320,
      "total_keywords": 1600,
      "total_trend_points": 1464,
      "data_status": "EXCELLENT"
    }
  }
}
```

## ⚡ 빠른 검증 스니펫

```python
def verify_trend_data(data):
    """TREND 모듈 데이터 올바른 검증"""
    # 잘못된 방법 (사용 금지)
    # wrong_count = len(data.get("results", []))
    
    # 올바른 방법
    keyword_groups = data.get("keywordGroups", [])
    actual_count = len(keyword_groups)
    
    if actual_count > 0:
        print(f"✅ TREND 데이터 정상: {actual_count}개 그룹")
        return "EXCELLENT"
    else:
        print("❌ TREND 데이터 없음")
        return "NO_DATA"

# 사용 예시
quality = verify_trend_data(trend_data)
```

## 🎯 핵심 메시지

**"TREND 모듈에서는 results가 아닌 keywordGroups를 확인하세요!"**

- `results = []` ← 항상 빈 배열 (무시)
- `keywordGroups = [...]` ← 실제 데이터 (확인 필수)

이 가이드를 따르면 TREND 모듈의 데이터를 정확하게 검증할 수 있습니다. 🚀
