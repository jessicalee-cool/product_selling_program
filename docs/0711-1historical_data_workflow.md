# 📊 과거 데이터 수집 상세 워크플로우

## 🔍 정밀 점검 결과 요약

### ✅ 1. Raw 데이터 분석 성능 검증
- **파일 로딩**: 287.68ms (19,281개 아이템)
- **날짜 필터링**: 2.20ms (4,624개 필터링)
- **총 처리 시간**: 289.88ms
- **136개 키워드 예상**: 39.42초
- **성능 등급**: GOOD ⭐⭐⭐⭐
- **결론**: Raw 데이터 직접 분석 완벽 가능! ✅

### ✅ 2. 저장 방식 비교 분석
**현재 방식 (날짜 폴더)**:
- 구조: `2025-06-28/파일명.json`
- 장점: 날짜별 즉시 접근, 직관적 구조
- 분석: 폴더 경로로 즉시 날짜 필터링

**과거 데이터 방식 (모듈 폴더)**:
- 구조: `historical/blog/bulk_files.json`
- 장점: 모듈별 집중 관리, 대용량 처리
- 분석: 파일 내용 파싱으로 날짜 필터링

**결론**: 두 방식 모두 동시 비교 분석 완벽 지원! ✅

### ✅ 3. API 키 로테이션 시스템 검증
- **활성 키**: 4개 (모두 정상)
- **일일 한도**: Search 100,000회 + Datalab 4,000회
- **로테이션 방식**: Round-robin (균등 분배)
- **건강 상태**: 모든 키 HEALTHY
- **결론**: 로테이션 시스템 완벽 작동! ✅

---

## 🚀 과거 데이터 수집 워크플로우

### 📋 Phase 1: 사전 준비 (30분)

#### 1.1 디렉토리 구조 생성
```
D:\구매대행분석\data\raw\naver\historical\
├── blog\
├── news\
├── trend\
├── shopping_insight\
├── datalab\
├── shopping\
├── web\
└── category\
```

#### 1.2 키워드 목록 확인
- 총 136개 키워드 (설정 파일에서 자동 로드)
- 성분 확장: 화장품성분 14개 → 200개씩 확장
- 키워드 확장: 일반 키워드 → 20개씩 확장

#### 1.3 수집 범위 확정
- **기간**: 2023-01-01 ~ 2025-07-07
- **저장 위치**: `historical` 폴더
- **파일명 패턴**: `YYYYMMDD_HHMMSS_naver_{module}_{keyword}_historical.json`

---

### 📊 Phase 2: 우선순위 1 - 시계열 핵심 데이터 (2-3시간)

#### 2.1 트렌드 API 수집 (1시간)
```bash
# 실행 명령 예시
python -m src.collectors.base_collectors.naver.modules.trend_collector \
  --start-date "2023-01-01" \
  --end-date "2025-07-07" \
  --output-dir "historical/trend" \
  --keywords-all
```

**수집 목표**:
- 136개 키워드 × 1회 호출 = 136회
- 각 키워드별 2.5년간 일별/주별 데이터
- 예상 용량: ~50MB

#### 2.2 쇼핑인사이트 API 수집 (1시간)
```bash
python -m src.collectors.base_collectors.naver.modules.shopping_insight_collector \
  --start-date "2023-01-01" \
  --end-date "2025-07-07" \
  --output-dir "historical/shopping_insight" \
  --keywords-all
```

**수집 목표**:
- 136개 키워드 × 1회 호출 = 136회
- 일별 쇼핑 검색 트렌드 데이터
- 예상 용량: ~40MB

#### 2.3 데이터랩 API 수집 (1시간)
```bash
python -m src.collectors.base_collectors.naver.modules.datalab_collector \
  --start-date "2023-01-01" \
  --end-date "2025-07-07" \
  --output-dir "historical/datalab" \
  --keywords-all
```

**수집 목표**:
- 136개 키워드 × 1회 호출 = 136회
- 상대적 검색량 비교 데이터
- 예상 용량: ~30MB

---

### 📰 Phase 3: 우선순위 2 - 콘텐츠 데이터 (4-5시간)

#### 3.1 블로그 API 대용량 수집 (3시간)
```bash
python -m src.collectors.base_collectors.naver.modules.blog_collector \
  --bulk-mode \
  --items-per-keyword 10000 \
  --output-dir "historical/blog" \
  --keywords-all
```

**수집 목표**:
- 136개 키워드 × 10,000개 = 136만개 아이템
- API 호출: 136 × 100회 = 13,600회
- 예상 용량: ~2GB

#### 3.2 뉴스 API 수집 (1시간)
```bash
python -m src.collectors.base_collectors.naver.modules.news_collector \
  --bulk-mode \
  --items-per-keyword 2000 \
  --output-dir "historical/news" \
  --keywords-all
```

**수집 목표**:
- 136개 키워드 × 2,000개 = 27만개 아이템
- API 호출: 136 × 20회 = 2,720회
- 예상 용량: ~500MB

---

### 🛒 Phase 4: 우선순위 3 - 보조 데이터 (1시간)

#### 4.1 쇼핑 API 수집 (30분)
- 키워드당 1,000개 수집
- API 호출: 1,360회
- 현재 시점 상품 정보 위주

#### 4.2 웹 + 카테고리 API 수집 (30분)
- 웹: 키워드당 500개 수집
- 카테고리: 전체 매핑 테이블
- API 호출: 816회

---

## 📈 실행 모니터링 및 검증

### 🔧 자동 모니터링
```python
# 진행 상황 실시간 모니터링
class HistoricalDataCollector:
    def monitor_progress(self):
        """실시간 진행 상황 출력"""
        print(f"Phase: {self.current_phase}")
        print(f"API 호출: {self.api_calls_used}/{self.total_api_calls}")
        print(f"수집 데이터: {self.items_collected}개")
        print(f"예상 완료: {self.estimated_completion}")
```

### ✅ 품질 검증 체크리스트
1. **파일 생성 확인**: 모든 키워드별 파일 존재
2. **데이터 무결성**: JSON 구조 및 필수 필드 검증
3. **날짜 범위**: 2023-2025 데이터 포함 여부
4. **용량 확인**: 예상 용량과 실제 용량 비교
5. **샘플 검증**: 무작위 파일 내용 확인

---

## 🔄 Phase 5: 데이터 통합 (선택사항)

### 5.1 일회성 통합 모듈 개발 (1일)
```python
class HistoricalDataIntegrator:
    def integrate_by_date_range(self, start_date, end_date):
        """날짜 범위별 통합 데이터 생성"""
        for date in self.date_range(start_date, end_date):
            self.create_integrated_file(date)
```

### 5.2 통합 실행 (3시간)
- 2023-2025년 전체 기간 통합
- 날짜별 통합 파일 생성
- `integrated/historical/YYYY-MM-DD/` 구조

---

## 📊 예상 결과물

### 💾 저장 용량
- **트렌드**: ~50MB (핵심 시계열)
- **쇼핑인사이트**: ~40MB (구매 의도)
- **데이터랩**: ~30MB (상대 비교)
- **블로그**: ~2GB (콘텐츠 분석)
- **뉴스**: ~500MB (뉴스 트렌드)
- **기타**: ~200MB (쇼핑, 웹, 카테고리)
- **총합**: ~2.8GB

### ⏱️ 소요 시간
- **사전 준비**: 30분
- **핵심 데이터**: 3시간
- **콘텐츠 데이터**: 4시간
- **보조 데이터**: 1시간
- **통합 작업**: 3시간 (선택)
- **총 소요**: 8-11시간

### 🎯 분석 활용
```python
# 자연어 질문 예시 처리
def answer_historical_question():
    question = "2023년 7월에 가장 인기 있었던 화장품 성분 5개는?"
    
    # Raw 데이터 직접 분석
    blog_data = load_historical_data("blog", "2023-07")
    trend_data = load_historical_data("trend", "2023-07")
    
    # 즉시 분석 및 응답
    top_ingredients = analyze_ingredients(blog_data, trend_data)
    return format_response(top_ingredients)
```

---

## ✅ 최종 확인 사항

1. **Raw 데이터 분석**: 별도 전처리 없이 즉시 분석 가능 ✅
2. **저장 구조**: 현재 방식과 완벽 호환 ✅
3. **API 용량**: 충분한 일일 한도 확보 ✅
4. **성능**: 실시간 자연어 분석 시스템 구축 가능 ✅

**결론**: 모든 기술적 검증 완료, 즉시 실행 가능! 🚀