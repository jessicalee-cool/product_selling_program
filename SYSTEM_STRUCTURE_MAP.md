# 📁 구매대행분석 시스템 - 전체 디렉토리 구조 맵

## 🏗️ 시스템 아키텍처 개요
```
구매대행분석/
├── 📁 src/              # 소스 코드 (핵심)
├── 📁 config/           # 설정 파일
├── 📁 data/             # 데이터 저장소
├── 📁 utils/            # 유틸리티
├── 📁 tests/            # 테스트 코드
├── 📁 tools/            # 도구 (MCP 등)
├── 📁 docs/             # 문서
└── 📁 logs/             # 로그 파일
```

## 🎯 핵심 디렉토리 상세 구조

### 1. 📂 src/ (소스 코드)
```
src/
├── collectors/                        # 데이터 수집기
│   └── base_collectors/              # 기본 수집기
│       └── naver/                    # 네이버 수집기 ⭐
│           ├── naver_base_collector.py          # 메인 수집기
│           ├── naver_base_historical_collector.py # 과거 데이터 수집기
│           ├── modules/                          # 모듈
│           │   ├── apis/                        # API 모듈들
│           │   │   ├── naver_datalab_api.py    # 데이터랩 API
│           │   │   ├── naver_shopping_api.py   # 쇼핑 API
│           │   │   ├── naver_trend_api.py      # 트렌드 API
│           │   │   ├── naver_blog_api.py       # 블로그 API
│           │   │   ├── naver_news_api.py       # 뉴스 API
│           │   │   ├── naver_web_api.py        # 웹검색 API
│           │   │   ├── naver_shopping_insight_api.py # 쇼핑인사이트
│           │   │   └── naver_integrated_api.py # 통합 API
│           │   ├── category/                    # 카테고리 관리
│           │   │   ├── category_enhancer.py
│           │   │   └── category_manager.py
│           │   └── mapping/                     # 매핑 관리
│           │       ├── keyword_mapper.py
│           │       └── mapping_handler.py
│           ├── utils/                           # 유틸리티
│           │   ├── cache_manager.py
│           │   ├── error_handler.py
│           │   └── retry_manager.py
│           └── historical/                      # 과거 데이터
│               └── historical_processor.py
├── processors/                        # 데이터 처리
│   └── keyword_processor.py         # 키워드 처리기
└── data_monitor/                     # 데이터 모니터링
    └── monitoring_dashboard.py      # 모니터링 대시보드
```

### 2. 📂 config/ (설정 파일)
```
config/
├── apis/                             # API 설정
│   ├── naver_api_keys.json         # 네이버 API 키
│   └── search_trend_config.json    # 검색 트렌드 설정 ⭐
├── expansion/                        # 확산 설정
│   ├── cosmetic_ingredients.json   # 화장품 성분
│   ├── health_ingredients.json     # 건강식품 성분
│   └── keyword_expansion.json      # 키워드 확산
├── mapping/                          # 매핑 설정
│   ├── category_mapping.json       # 카테고리 매핑
│   └── keyword_mapping.json        # 키워드 매핑
├── logging/                          # 로깅 설정
│   └── logging_config.json         # 로그 설정
├── pipeline/                         # 파이프라인 설정
│   └── pipeline_config.json        # 파이프라인 설정
└── paths/                           # 경로 설정
    └── path_config.json            # 경로 설정
```

### 3. 📂 data/ (데이터 저장소)
```
data/
├── raw/                              # 원시 데이터
│   ├── naver/                       # 네이버 수집 데이터
│   │   ├── datalab/                # 데이터랩 결과
│   │   ├── shopping/               # 쇼핑 결과
│   │   ├── trend/                  # 트렌드 결과
│   │   ├── blog/                   # 블로그 결과
│   │   ├── news/                   # 뉴스 결과
│   │   └── web/                    # 웹검색 결과
│   └── kakao/                       # 카카오 수집 데이터
├── processed/                        # 처리된 데이터
│   ├── analysis/                   # 분석 결과
│   ├── reports/                    # 리포트
│   └── insights/                   # 인사이트
└── cache/                           # 캐시 데이터
    ├── api_cache/                  # API 캐시
    └── processing_cache/           # 처리 캐시
```

### 4. 📂 utils/ (공통 유틸리티)
```
utils/
├── common/                           # 공통 유틸
│   ├── logging_utils.py           # 로깅 유틸
│   ├── file_utils.py              # 파일 유틸
│   └── date_utils.py              # 날짜 유틸
└── data/                            # 데이터 유틸
    ├── json_handler.py            # JSON 처리
    └── csv_handler.py             # CSV 처리
```

### 5. 📂 tools/ (도구 및 MCP)
```
tools/
├── mcp/                              # MCP 서버들
│   ├── chatgpt-mcp/               # ChatGPT MCP
│   ├── gemini-mcp/                # Gemini MCP
│   └── zen-mcp/                   # ZEN MCP
└── scripts/                         # 유틸리티 스크립트
    ├── optimize_claude.bat        # Claude 최적화
    └── install_all_mcp.bat       # MCP 설치
```

## 🔄 데이터 흐름

```mermaid
graph LR
    A[설정 파일<br/>config/] --> B[수집기<br/>collectors/]
    B --> C[원시 데이터<br/>data/raw/]
    C --> D[처리기<br/>processors/]
    D --> E[처리된 데이터<br/>data/processed/]
    E --> F[분석/리포트<br/>data/processed/analysis/]
```

## 📊 현재 구현 상태

### ✅ 완성된 부분 (네이버)
- ✅ 네이버 기본 수집기 (naver_base_collector.py)
- ✅ 8개 API 모듈 (DataLab, Shopping, Trend, Blog, News, Web, Insight, Category)
- ✅ 카테고리 관리 시스템
- ✅ 캐시 시스템
- ✅ 에러 처리 시스템
- ✅ 재시도 메커니즘
- ✅ 과거 데이터 수집기

### ⏳ 진행 중
- ⏳ 카카오 수집기
- ⏳ 구글 수집기
- ⏳ 통합 대시보드

### ⬜ 미구현
- ⬜ AI 분석 모듈
- ⬜ 자동 리포트 생성
- ⬜ Web GUI
- ⬜ API 서버

## 🎯 다음 단계 우선순위

1. **네이버 시스템 검증 및 완성도 확인**
   - 모든 API 정상 작동 확인
   - 데이터 수집 테스트
   - 성능 최적화

2. **카카오/구글 수집기 추가**
   - 네이버 구조를 기반으로 확장
   - 동일한 디렉토리 구조 유지

3. **AI 분석 레이어 추가**
   - Vertex AI 연동
   - 패턴 분석 모듈
   - 예측 엔진

## 📝 중요 파일 위치

| 구분 | 파일 경로 | 용도 |
|------|----------|------|
| **메인 수집기** | `src/collectors/base_collectors/naver/naver_base_collector.py` | 네이버 통합 수집 |
| **API 설정** | `config/apis/naver_api_keys.json` | API 키 관리 |
| **카테고리 설정** | `config/apis/search_trend_config.json` | 카테고리/키워드 |
| **데이터 경로** | `config/data_paths.ini` | 데이터 저장 경로 |
| **로그** | `logs/` | 실행 로그 |

## 🔧 실행 방법

```python
# 네이버 수집기 실행
from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector

collector = NaverBaseCollector()
collector.collect_by_keyword("캠핑용품")
```

---

*최종 업데이트: 2024-08-24*
*작성자: Claude with Sequential Thinking*
