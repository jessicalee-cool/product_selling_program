# 🔍 키워드 확산 검증 대상 11개 메인키워드 정리표

## 📊 검증해야 할 메인키워드 목록

| 번호 | **메인키워드** | 설정파일 | 카테고리 | 확산방식 | 검증포인트 |
|------|------------|--------|----------|----------|-----------|
| 01 | **`창업`** | business.json | 창업/사업 | 1→20개 확산 | 창업아이템, 사업아이템 등 |
| 02 | **`경제`** | economy.json | 경제 | 1→20개 확산 | 환율, 금리, 주식 등 |
| 03 | **`금융`** | finance.json | 금융 | 1→20개 확산 | 은행, 증권, 보험 등 |
| 04 | **`자금`** | fund.json | 자금/펀드 | 1→20개 확산 | 대출, 융자, 보증 등 |
| 05 | **`시사`** | general.json | 일반시사 | 1→20개 확산 | 뉴스, 이슈, 화제 등 |
| 06 | **`산업`** | industry.json | 산업 | 1→20개 확산 | 제조업, 서비스업 등 |
| 07 | **`정책`** | policy.json | 정책 | 1→20개 확산 | 정부정책, 국정과제 등 |
| 08 | **`정치`** | politics.json | 정치 | 1→20개 확산 | 대통령, 국회, 선거 등 |
| 09 | **`지원금`** | support.json | 지원정책 | 1→20개 확산 | 정부지원금, 보조금 등 |
| 10 | **`AI`** | technology.json | AI/기술 | 1→20개 확산 | 인공지능, ChatGPT 등 |
| 11 | **`복지`** | welfare.json | 복지 | 1→20개 확산 | 복지정책, 복지혜택 등 |

## 🎯 키워드 확산 검증 계획

### **검증 순서**
1. **우선 검증 키워드**: `AI`, `경제`, `금융` (3개)
2. **중간 검증 키워드**: `창업`, `정책`, `지원금` (3개)  
3. **후순위 검증 키워드**: `시사`, `산업`, `정치`, `자금`, `복지` (5개)

### **검증 포인트**
✅ **키워드 확산 작동 여부**
- 1개 메인키워드 → 20개 관련 키워드로 확산
- `expansion_type: "keyword_expansion"` 메타데이터 포함

✅ **API 모듈별 확산 적용**
- Blog API: 키워드별 개별 블로그 수집
- Shopping API: 키워드별 개별 상품 수집  
- DataLab API: 키워드별 분석 데이터
- Trend API: 키워드별 트렌드 데이터

✅ **데이터 품질 검증**
- 실제 관련 키워드로 확산되는지 확인
- 메타데이터 일관성 검증
- 통합 파일에 모든 확산 키워드 포함 여부

## 🔧 검증 방법

### **1단계: 설정 파일 확인 (정정)**
```
D:\구매대행분석\config\paths\current_affairs\
├── business.json (창업)
├── economy.json (경제)
├── finance.json (금융)
├── fund.json (자금)
├── general.json (시사)
├── industry.json (산업)
├── policy.json (정책)
├── politics.json (정치)
├── support.json (지원금)
├── technology.json (AI)
└── welfare.json (복지)

연관 설정 파일:
- D:\구매대행분석\config\paths\search_trend_config.json
- D:\구매대행분석\config\paths\current_affairs_loader.py
- D:\구매대행분석\config\mapping\naver\naver_search_optimization.json
```

### **2단계: 실제 데이터 수집 테스트**
```python
# 테스트 실행 예시
python naver_base_collector.py --keyword "AI"
python naver_base_collector.py --keyword "경제"
python naver_base_collector.py --keyword "금융"
```

### **3단계: 확산 결과 검증**
- 수집된 데이터에서 20개 키워드 확산 확인
- expansion_info에서 expanded_count: 20 확인
- 각 키워드별 실제 데이터 수집 여부 확인

## ⚠️ 성분확산과 구분되는 특징

| 구분 | 성분확산 | 키워드확산 |
|------|---------|-----------|
| **확산 대상** | 화장품성분, 건강식품성분 등 | 창업, 경제, AI 등 11개 |
| **확산 수** | 25~250개 (키워드별 상이) | 20개 내외 (키워드별 상이) |
| **expansion_type** | `"ingredient"` | `"keyword_expansion"` |
| **설정 위치** | `ingredients/` 폴더 | `current_affairs/` 폴더 |
| **목적** | 성분별 전문 데이터 수집 | 시사/트렌드 키워드 확산 |

## 🚨 검증 시 주의사항

### **정확한 키워드 입력 필수**
- ✅ `AI` (대문자)
- ❌ `ai` (소문자)
- ✅ `지원금` (공백없음)  
- ❌ `지원 금` (공백포함)

### **확산 vs 성분 구분**
- 키워드 확산: 시사/트렌드 관련 20개 키워드
- 성분 확산: 화장품/건강기능식품 관련 성분

### **메타데이터 확인**
```json
{
  "expansion_type": "keyword_expansion",
  "expanded_from": "AI", 
  "expansion_method": "trends_2025_expansion",
  "expanded_count": 20
}
```

## 🎯 검증 우선순위

**1순위 (즉시 검증)**: `AI`, `경제`, `금융`
- 가장 검색량이 높고 확산 효과가 명확한 키워드

**2순위 (1차 완료 후)**: `창업`, `정책`, `지원금`  
- 중간 검색량으로 안정적 확산 예상

**3순위 (마지막)**: 나머지 5개 키워드
- 전체 시스템 검증 완료 후 진행

---

**검증 시작할 키워드를 선택해주세요!**