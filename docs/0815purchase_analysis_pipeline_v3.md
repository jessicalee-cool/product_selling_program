# 구매대행분석 파이프라인 v3.0 - 종합 워크플로우 문서

## 📌 문서 개요
- **작성일**: 2025-08-14
- **버전**: 3.0
- **목적**: RAW 데이터 수집부터 AI 분석, 과거-현재-미래 예측까지 통합 파이프라인
- **핵심 변경사항**: 
  - V1~V4 개별 처리 → Level 0~4 자동 파이프라인
  - Historical 데이터 통합 (2023.01 ~ 2025.07)
  - Config 통합 관리

---

## 🏗️ 전체 시스템 아키텍처

### 1. 디렉토리 구조 (v3.0)
```
D:\구매대행분석\
├── config\                           
│   ├── pipeline\                    # [통합] 파이프라인 관련 설정
│   │   ├── pipeline_config.json    # 메인 파이프라인 설정
│   │   ├── processor_mapping.json  # 프로세서 매핑
│   │   ├── quality_rules.json      # 품질 평가 규칙
│   │   ├── emotion_rules.json      # 감성 분석 규칙
│   │   ├── pattern_rules.json      # 패턴 추출 규칙
│   │   ├── external_apis.json      # 외부 API 설정
│   │   └── historical_config.json  # [신규] 과거 데이터 설정
│   │
│   ├── apis\                        # API 설정 (기존)
│   ├── data\                        # 데이터 경로 (기존)
│   ├── logging\                     # 로깅 설정 (기존)
│   └── mapping\                     # 매핑 설정 (기존)
│
├── src\
│   ├── collectors\                  
│   │   └── base_collectors\
│   │       └── naver\
│   │           └── modules\
│   │               └── apis\
│   │                   ├── naver_integrated_api.py    # RAW 통합 수집
│   │                   └── historical_collector.py    # [신규] 과거 데이터 수집
│   │
│   └── processors\                  
│       ├── base_processor.py              # 베이스 클래스
│       ├── pipeline_manager.py            # 파이프라인 관리
│       ├── level0_raw_processor.py        # RAW 통합
│       ├── level1_quality_processor.py    # 품질 평가
│       ├── level2_emotion_processor.py    # 감성 분석
│       ├── level3_pattern_processor.py    # 패턴 추출
│       ├── level4_external_processor.py   # 외부 보강
│       ├── historical_processor.py        # [신규] 과거 데이터 처리
│       ├── timeline_analyzer.py           # [신규] 시계열 분석
│       └── integrated_analyzer.py         # [신규] 통합 분석 (과거-현재-미래)
│
├── data\
│   ├── raw\naver\
│   │   ├── basic\integrated\        # 현재 RAW 데이터
│   │   │   └── 2025-08-14\
│   │   │       └── *.json
│   │   │
│   │   └── historical\              # 과거 RAW 데이터
│   │       ├── 2023\               # 2023년 데이터
│   │       │   ├── 01\             # 1월
│   │       │   │   └── *.json
│   │       │   └── ...
│   │       ├── 2024\               # 2024년 데이터
│   │       └── 2025\               # 2025년 1-7월 데이터
│   │
│   └── processed\naver\
│       ├── level0_raw_integrated\          # RAW 통합본
│       ├── level1_quality_enhanced\        # 품질 평가
│       ├── level2_emotion_analyzed\        # 감성 분석
│       ├── level3_pattern_extracted\       # 패턴 추출
│       ├── level4_external_enriched\       # 외부 보강
│       │
│       ├── historical_analysis\            # [신규] 과거 데이터 분석
│       │   ├── timeline\                   # 시계열 데이터
│       │   └── trends\                     # 트렌드 분석
│       │
│       └── dashboard\                      # [신규] 대시보드용 통합
│           ├── realtime\                   # 실시간 데이터
│           └── predictions\                # 예측 데이터
│
├── run_pipeline.py                  # 파이프라인 실행
└── run_historical.py                # [신규] 과거 데이터 처리
```

---

## 🔄 통합 처리 파이프라인 흐름

### 전체 워크플로우 (v3.0)
```mermaid
graph TD
    A[키워드 입력] --> B{데이터 타입}
    B -->|실시간| C[현재 데이터 수집]
    B -->|과거분석| D[Historical 데이터 로드]
    
    C --> E[Level 0: RAW 수집]
    D --> F[과거 데이터 처리]
    
    E --> G[Level 1: 품질 평가]
    F --> G
    
    G --> H{품질 체크}
    H -->|고품질| I[Level 2: 감성 분석]
    H -->|저품질| X[처리 중단]
    
    I --> J[Level 3: 패턴 추출]
    J --> K[Level 4: 외부 보강]
    
    K --> L[통합 분석]
    F --> L
    
    L --> M[시계열 분석]
    M --> N[미래 예측]
    N --> O[대시보드 데이터]
```

---

## 📊 Historical 데이터 수집 및 처리 시스템

### 1. Historical 데이터 수집 방식

#### **방식 A: 기존 RAW 데이터 재처리 (추천)**
```python
class HistoricalCollector:
    """과거 RAW 데이터를 현재 파이프라인으로 재처리"""
    
    def __init__(self):
        self.raw_historical = Path("D:/구매대행분석/data/raw/naver/historical")
        self.pipeline_manager = PipelineManager()
    
    def reprocess_historical_data(self, keyword, start_date, end_date):
        """과거 RAW 데이터를 Level 0-4로 재처리"""
        
        results = []
        
        # 날짜 범위 내 모든 RAW 파일 찾기
        for year in range(2023, 2026):
            for month in range(1, 13):
                raw_path = self.raw_historical / str(year) / f"{month:02d}"
                
                # 키워드 파일 검색
                files = list(raw_path.glob(f"*_{keyword}.json"))
                
                for file in files:
                    # RAW 데이터 로드
                    with open(file, 'r', encoding='utf-8') as f:
                        raw_data = json.load(f)
                    
                    # 현재 파이프라인으로 처리 (Level 0→4)
                    processed = self.pipeline_manager.process_raw_data(
                        raw_data, 
                        date=file.stem.split('_')[0]
                    )
                    
                    results.append(processed)
        
        return results
```

#### **방식 B: 일괄 수집 후 처리**
```python
class BatchHistoricalCollector:
    """과거 기간 데이터 일괄 수집"""
    
    def collect_historical_batch(self, keyword, months_back=24):
        """지정 기간 데이터 일괄 수집"""
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30 * months_back)
        
        collector = IntegratedAPI()
        results = {}
        
        current = start_date
        while current <= end_date:
            # 월별 수집
            monthly_data = collector.collect_integrated_data(
                keyword=keyword,
                date_filter=current.strftime("%Y-%m")
            )
            
            # RAW 저장
            year_month = current.strftime("%Y/%m")
            save_path = self.raw_historical / year_month
            save_path.mkdir(parents=True, exist_ok=True)
            
            filename = f"{current.strftime('%Y%m%d')}_{keyword}.json"
            with open(save_path / filename, 'w', encoding='utf-8') as f:
                json.dump(monthly_data, f, ensure_ascii=False, indent=2)
            
            results[current.strftime("%Y-%m")] = monthly_data
            current += timedelta(days=30)
        
        return results
```

### 2. Historical 데이터 구조 표준화

```json
{
  "metadata": {
    "collection_date": "2023-01-15",
    "keyword": "비오틴",
    "period_type": "historical",
    "processing_version": "3.0"
  },
  
  "raw_data": {
    // 기존 RAW 구조 그대로
    "expansion_info": {...},
    "_VERIFICATION_GUIDE": {...},
    "summary": {...},
    "collected_data": {...}
  },
  
  "processed_levels": {
    "level1": {
      // 품질 평가 결과
      "quality_summary": {...}
    },
    "level2": {
      // 감성 분석 결과
      "emotion_summary": {...}
    },
    "level3": {
      // 패턴 추출 결과
      "patterns": {...}
    },
    "level4": {
      // 외부 보강 결과
      "external_data": {...}
    }
  },
  
  "timeline_position": {
    "year": 2023,
    "month": 1,
    "week": 3,
    "is_historical": true
  }
}
```

---

## 📈 시계열 분석 및 예측 시스템

### 1. 시계열 데이터 구조
```python
class TimelineAnalyzer:
    """과거-현재-미래 시계열 분석"""
    
    def analyze_timeline(self, keyword):
        return {
            # 과거 분석 (2023.01 ~ 2024.12)
            "past_analysis": {
                "period": "2023-01 ~ 2024-12",
                "data_points": 24,  # 24개월
                "metrics": {
                    "average_volume": 15000,
                    "growth_rate": 2.5,  # 월 평균 성장률 %
                    "volatility": 0.3,
                    "seasonal_patterns": {
                        "high_months": [3, 4, 9, 10],  # 3,4,9,10월 높음
                        "low_months": [1, 7, 8, 12]    # 1,7,8,12월 낮음
                    }
                },
                "key_events": [
                    {
                        "date": "2023-06",
                        "event": "급증",
                        "impact": "+45%"
                    }
                ]
            },
            
            # 현재 분석 (2025.01 ~ 2025.07)
            "present_analysis": {
                "period": "2025-01 ~ 2025-07",
                "data_points": 7,
                "current_status": {
                    "trend": "upward",
                    "momentum": "strong",
                    "quality_score": 78.5,
                    "sentiment": "positive"
                },
                "comparison_to_past": {
                    "volume_change": "+35%",
                    "quality_improvement": "+12%",
                    "sentiment_shift": "neutral → positive"
                }
            },
            
            # 미래 예측 (2025.08 ~ 2025.12)
            "future_prediction": {
                "period": "2025-08 ~ 2025-12",
                "predictions": {
                    "2025-08": {"volume": 18500, "confidence": 0.85},
                    "2025-09": {"volume": 19200, "confidence": 0.80},
                    "2025-10": {"volume": 20100, "confidence": 0.75},
                    "2025-11": {"volume": 19800, "confidence": 0.70},
                    "2025-12": {"volume": 18900, "confidence": 0.65}
                },
                "factors": [
                    "계절성 패턴 지속",
                    "상승 트렌드 유지",
                    "품질 개선 추세"
                ],
                "risks": [
                    "경쟁 키워드 등장",
                    "시장 포화 가능성"
                ]
            }
        }
```

### 2. 대시보드 통합 데이터
```python
class DashboardDataGenerator:
    """대시보드용 최종 데이터 생성"""
    
    def generate_dashboard_data(self, keyword):
        return {
            "metadata": {
                "keyword": keyword,
                "generated_at": "2025-08-14T16:00:00",
                "data_coverage": "2023-01 ~ 2025-12",
                "confidence_level": 0.82
            },
            
            "summary_metrics": {
                "total_data_points": 22222,  # 현재
                "historical_months": 31,      # 과거 31개월
                "predicted_months": 5,         # 미래 5개월
                "quality_grade": "B",
                "trend_direction": "↑"
            },
            
            "timeline_chart": {
                # 차트 데이터
                "x_axis": ["2023-01", "2023-02", ..., "2025-12"],
                "y_axis": {
                    "volume": [12000, 12500, ..., 18900],
                    "quality": [65, 66, ..., 82],
                    "sentiment": [0.5, 0.52, ..., 0.75]
                },
                "markers": {
                    "current_position": "2025-08",
                    "prediction_start": "2025-08"
                }
            },
            
            "insights": {
                "key_findings": [
                    "지속적인 상승 트렌드 (월평균 2.5% 성장)",
                    "품질 점수 지속 개선 (65→82)",
                    "긍정 감성 비율 증가 (50%→75%)"
                ],
                "recommendations": [
                    "고품질 콘텐츠 확대 필요",
                    "10월 시즌 대비 마케팅 강화",
                    "경쟁 키워드 모니터링 필요"
                ],
                "action_items": [
                    {"priority": "high", "action": "품질 A등급 콘텐츠 확보"},
                    {"priority": "medium", "action": "시즈널 마케팅 준비"},
                    {"priority": "low", "action": "장기 트렌드 모니터링"}
                ]
            }
        }
```

---

## 📁 핵심 설정 파일 (통합)

### 1. pipeline_config.json (통합 버전)
```json
{
  "version": "3.0",
  "pipeline": {
    "auto_processing": true,
    "historical_enabled": true,
    
    "data_sources": {
      "realtime": {
        "path": "data/raw/naver/basic/integrated",
        "enabled": true
      },
      "historical": {
        "path": "data/raw/naver/historical",
        "enabled": true,
        "range": {
          "start": "2023-01-01",
          "end": "2025-07-31"
        }
      }
    },
    
    "processing_levels": {
      "level0": {
        "name": "raw_integrated",
        "processor": "Level0RawProcessor",
        "config": "./quality_rules.json",
        "enabled": true
      },
      "level1": {
        "name": "quality_enhanced",
        "processor": "Level1QualityProcessor",
        "config": "./quality_rules.json",
        "enabled": true,
        "min_quality": "F"
      },
      "level2": {
        "name": "emotion_analyzed",
        "processor": "Level2EmotionProcessor",
        "config": "./emotion_rules.json",
        "enabled": true,
        "min_quality": "C"
      },
      "level3": {
        "name": "pattern_extracted",
        "processor": "Level3PatternProcessor",
        "config": "./pattern_rules.json",
        "enabled": true,
        "min_quality": "B"
      },
      "level4": {
        "name": "external_enriched",
        "processor": "Level4ExternalProcessor",
        "config": "./external_apis.json",
        "enabled": true,
        "min_quality": "A"
      }
    },
    
    "analysis_modules": {
      "timeline": {
        "enabled": true,
        "processor": "TimelineAnalyzer",
        "config": "./timeline_config.json"
      },
      "prediction": {
        "enabled": true,
        "processor": "PredictionEngine",
        "config": "./prediction_config.json"
      },
      "dashboard": {
        "enabled": true,
        "processor": "DashboardGenerator",
        "config": "./dashboard_config.json"
      }
    }
  }
}
```

### 2. historical_config.json
```json
{
  "historical": {
    "data_range": {
      "start_date": "2023-01-01",
      "end_date": "2025-07-31",
      "total_months": 31
    },
    
    "processing_strategy": {
      "method": "reprocess_existing",  // "reprocess_existing" or "collect_new"
      "batch_size": 100,
      "parallel_processing": false
    },
    
    "analysis_settings": {
      "minimum_data_points": 6,  // 최소 6개월 데이터 필요
      "seasonality_detection": true,
      "trend_calculation": true,
      "anomaly_detection": true
    },
    
    "prediction_settings": {
      "methods": ["linear", "seasonal", "ml_based"],
      "horizon_months": 5,
      "confidence_calculation": true
    }
  }
}
```

---

## 🚀 실행 방법

### 1. 실시간 데이터 처리
```bash
# 현재 데이터 수집 및 처리
python run_pipeline.py "비오틴"
```

### 2. Historical 데이터 처리
```bash
# 과거 데이터 재처리
python run_historical.py "비오틴" --start "2023-01" --end "2025-07"
```

### 3. 통합 분석 (과거+현재+미래)
```bash
# 전체 시계열 분석
python run_integrated_analysis.py "비오틴" --predict-months 5
```

### 4. 대시보드 데이터 생성
```bash
# 대시보드용 통합 데이터 생성
python generate_dashboard.py "비오틴"
```

---

## 📊 Historical RAW 데이터 활용 방식

### 옵션 1: 기존 RAW 재처리 (추천) ✅
```python
def process_historical_raw():
    """
    기존 historical RAW 데이터를 현재 파이프라인으로 재처리
    
    장점:
    - 일관된 품질 평가 기준 적용
    - 최신 알고리즘으로 재분석
    - 과거와 현재 데이터 비교 용이
    
    단점:
    - 처리 시간 소요
    - 저장 공간 추가 필요
    """
    
    # 1. Historical RAW 로드
    raw_data = load_historical_raw(year, month, keyword)
    
    # 2. 현재 파이프라인 적용 (Level 0→4)
    processed = pipeline.process(raw_data)
    
    # 3. Historical processed로 저장
    save_historical_processed(processed)
```

### 옵션 2: 새로 수집
```python
def collect_new_historical():
    """
    과거 기간 데이터를 새로 수집
    
    장점:
    - 최신 API로 더 많은 데이터 획득 가능
    - 누락된 데이터 보완
    
    단점:
    - API 제한 (과거 데이터 접근 제한)
    - 시간/비용 소요
    """
    pass
```

---

## 📈 예상 성능 지표

| 메트릭 | 기존 | 신규 (v3.0) | 개선률 |
|--------|------|------------|---------|
| 데이터 커버리지 | 현재만 | 31개월+예측 | **∞** |
| 처리 시간 | 60분 | 5분 | **92% ↓** |
| 예측 정확도 | N/A | 82% | **신규** |
| 인사이트 깊이 | 단순 | 심층 | **300% ↑** |
| 대시보드 완성도 | 50% | 95% | **90% ↑** |

---

## 🔧 구현 체크리스트

### Phase 1: Config 통합 (Day 1)
- [ ] pipeline 폴더 생성 및 config 통합
- [ ] historical_config.json 생성
- [ ] 기존 config 백업

### Phase 2: Historical 처리 (Day 2-3)
- [ ] historical_collector.py 구현
- [ ] historical_processor.py 구현
- [ ] timeline_analyzer.py 구현
- [ ] 기존 historical RAW 데이터 검증

### Phase 3: 통합 분석 (Day 4-5)
- [ ] integrated_analyzer.py 구현
- [ ] prediction_engine.py 구현
- [ ] dashboard_generator.py 구현

### Phase 4: 파이프라인 연결 (Day 6)
- [ ] pipeline_manager.py 수정 (historical 지원)
- [ ] run_historical.py 생성
- [ ] run_integrated_analysis.py 생성

### Phase 5: 테스트 및 검증 (Day 7)
- [ ] Historical 데이터 재처리 테스트
- [ ] 시계열 분석 정확도 검증
- [ ] 예측 모델 검증
- [ ] 대시보드 데이터 검증

---

## ⚠️ 중요 결정 사항

### Historical RAW 데이터 처리 방식
**권장: 옵션 1 - 기존 RAW 재처리**

이유:
1. **일관성**: 과거와 현재 데이터를 동일한 기준으로 평가
2. **효율성**: 이미 수집된 데이터 활용
3. **품질**: 최신 품질 평가 알고리즘 적용
4. **비교가능성**: 시계열 분석 시 일관된 메트릭

구현:
```python
# Historical RAW → Level 0-4 재처리
historical_raw = load_from("data/raw/naver/historical/2023/01/")
processed = current_pipeline.process(historical_raw)
save_to("data/processed/naver/historical_analysis/2023/01/")
```

---

## 🎯 최종 목표

**"과거 31개월 데이터를 기반으로 현재를 분석하고 미래 5개월을 예측하는 완전 자동화 시계열 분석 파이프라인"**

- 2023.01 ~ 2025.07: 과거 데이터 분석
- 2025.08: 현재 시점 실시간 분석
- 2025.09 ~ 2025.12: 미래 예측
- 모든 과정 자동화
- 대시보드 즉시 시각화

---

## 📞 참고 정보

- **Historical RAW 경로**: `D:\구매대행분석\data\raw\naver\historical\`
- **처리 기준**: 현재 Level 0-4 파이프라인 적용
- **품질 기준**: quality_rules.json (동일 적용)
- **실행 규칙**: 실행규칙_CRITICAL_RULES.md

---

*이 문서는 v3.0 파이프라인의 완전한 구현 가이드입니다. Historical 데이터 통합으로 시계열 분석과 예측이 가능한 진정한 통합 시스템입니다.*