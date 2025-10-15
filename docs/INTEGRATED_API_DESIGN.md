"""
통합 API 모듈 설계서
=====================
작성일: 2025-08-25
버전: 1.0

## 1. 목적
8개 네이버 API의 데이터를 통합하여 AI 분석과 전망에 최적화된 구조로 제공

## 2. 핵심 요구사항

### 2.1 데이터 통합
- 8개 API 동시/순차 호출
- 결과 데이터 수집 및 병합
- 중복 제거 및 정규화

### 2.2 메타데이터 표준화
```python
{
    "keyword": "비타민",
    "expansion_type": "ingredient",
    "collection_timestamp": "2025-08-25T10:00:00",
    "api_sources": ["web", "blog", "shopping", ...],
    "total_items": 500,
    "quality_score": 0.85,
    "time_range": {
        "oldest": "2024-01-01",
        "newest": "2025-08-25"
    }
}
```

### 2.3 데이터 구조
```python
{
    "metadata": { ... },
    "summary": {
        "total_items": 500,
        "by_api": {
            "web": 50,
            "blog": 100,
            "shopping": 150,
            ...
        },
        "by_date": { ... },
        "trends": { ... }
    },
    "data": {
        "web": [...],
        "blog": [...],
        "shopping": [...],
        ...
    },
    "integrated": [
        # 모든 데이터 통합 및 시간순 정렬
        {
            "source": "blog",
            "timestamp": "2025-08-25T09:30:00",
            "title": "...",
            "content": "...",
            "normalized_score": 0.9
        },
        ...
    ],
    "analysis_ready": {
        # AI 분석용 전처리 데이터
        "time_series": [...],
        "sentiment_data": [...],
        "category_distribution": {...},
        "keyword_network": {...}
    }
}
```

## 3. 구현 전략

### 3.1 클래스 구조
```python
class IntegratedAPIModule:
    def __init__(self):
        self.orchestrator = APIOrchestrator()
        self.metadata_manager = StandardMetadata()
        self.quality_manager = IntegratedQualityManager()
        self.normalizer = DataNormalizer()
        self.deduplicator = DataDeduplicator()
        
    def collect_all(self, keyword, options):
        # 1. 8개 API 호출
        # 2. 메타데이터 통합
        # 3. 데이터 정규화
        # 4. 중복 제거
        # 5. 시간순 정렬
        # 6. AI 분석용 전처리
        return integrated_result
```

### 3.2 데이터 정규화
- 각 API별 데이터를 통일된 포맷으로 변환
- 점수 정규화 (0-1 스케일)
- 날짜 포맷 통일 (ISO 8601)
- 텍스트 정제 (HTML 태그 제거 등)

### 3.3 중복 제거
- URL 기반 중복 체크
- 제목 유사도 검사 (80% 이상)
- 컨텐츠 해시 비교

### 3.4 시간순 정렬
- 모든 데이터에 timestamp 필드 추가
- 최신순/오래된순 정렬 옵션
- 시계열 분석용 그룹화

## 4. AI 분석 최적화

### 4.1 시계열 데이터
```python
"time_series": {
    "daily": {
        "2025-08-25": {
            "volume": 150,
            "sentiment": 0.7,
            "apis": ["web", "blog", ...]
        },
        ...
    },
    "weekly": { ... },
    "monthly": { ... }
}
```

### 4.2 감성 분석 준비
```python
"sentiment_data": {
    "positive_keywords": [...],
    "negative_keywords": [...],
    "neutral_ratio": 0.4,
    "trend": "increasing"
}
```

### 4.3 카테고리 분포
```python
"category_distribution": {
    "건강식품": 0.4,
    "의약품": 0.3,
    "화장품": 0.2,
    "기타": 0.1
}
```

### 4.4 키워드 네트워크
```python
"keyword_network": {
    "비타민": {
        "related": ["영양제", "건강", "면역력"],
        "co_occurrence": {
            "비타민C": 0.8,
            "비타민D": 0.6
        }
    }
}
```

## 5. 성능 최적화

### 5.1 병렬 처리
- asyncio 활용한 동시 API 호출
- ThreadPoolExecutor로 CPU 바운드 작업 처리

### 5.2 캐싱
- Redis/메모리 캐시 활용
- TTL 설정 (기본 1시간)

### 5.3 배치 처리
- 대량 키워드 처리 시 배치 모드
- 진행률 표시 및 중간 저장

## 6. 품질 보증

### 6.1 데이터 검증
- 필수 필드 확인
- 데이터 타입 검증
- 범위 체크

### 6.2 품질 점수
- 각 API별 품질 점수 계산
- 통합 품질 점수 산출
- 임계값 미달 시 경고

### 6.3 모니터링
- API 호출 성공률
- 응답 시간 추적
- 에러 로깅
"""