# 📊 네이버 기본 수집기 작동 구조 분석

## 🎯 현재 시스템 구조 파악 결과

### 🔄 기본 수집기 작동 흐름

```mermaid
graph TD
    A[NaverBaseCollector.collect_by_keyword] --> B[키워드 확산 처리]
    B --> C[API 매니저 초기화]
    C --> D[설정 파일 자동 로딩]
    D --> E[8개 모듈 순차 수집]
    E --> F[결과 통합 및 저장]
    
    D --> D1[search_trend_config.json]
    D --> D2[naver_search_optimization.json]
    D --> D3[naver_keys.json]
    
    E --> E1[shopping 모듈]
    E --> E2[blog 모듈]
    E --> E3[news 모듈]
    E --> E4[trend 모듈]
    E --> E5[shopping_insight 모듈]
    E --> E6[category 모듈]
    E --> E7[web 모듈]
    E --> E8[datalab 모듈]
```

---

## 📁 자동 설정 파일 로딩 시스템

### 1️⃣ **주요 설정 파일 경로**

```bash
D:\구매대행분석\config\paths\
├── search_trend_config.json          # 키워드별 검색 최적화 설정
├── ingredient_loader.py               # 성분 확장 로더
├── current_affairs_loader.py          # 시사 키워드 확장 로더
└── simple_config_loader.py           # 공통 설정 로더

D:\구매대행분석\config\mapping\naver\
├── naver_search_optimization.json    # 네이버 검색 최적화 설정
├── naver_categories.json             # 카테고리 매핑
├── naver_category_enhancement.json   # 카테고리 향상 데이터
└── naver_settings.json               # 네이버 기본 설정
```

### 2️⃣ **자동 로딩 메커니즘**

```python
# PathManager를 통한 자동 경로 관리
class PathManager:
    def get_config_path(self, *path_parts) -> str:
        """설정 파일 경로 자동 생성"""
        elements = ['config']
        elements.extend(path_parts)
        return os.path.join(self.project_root, *elements)
    
    def get_collector_config(self, platform: str, collector_type: str) -> Dict:
        """수집기별 설정 자동 로드"""
        # paths_config에서 자동으로 설정 반환
```

---

## 🚀 API 매니저를 통한 모듈별 수집

### 📊 **8개 모듈 순차 처리 흐름**

```python
def collect_by_keyword(self, keyword: str) -> Dict:
    """키워드 기반 모든 API 모듈 자동 수집"""
    
    # 1. 설정 파일 자동 로딩
    collector_config = self.path_manager.get_collector_config('naver', 'basic')
    api_modules = ['shopping', 'blog', 'news', 'trend', 'shopping_insight', 
                   'category', 'web', 'datalab', 'integrated']
    
    # 2. 각 모듈별 순차 수집
    for module in api_modules:
        try:
            # API 매니저를 통한 데이터 수집
            result = self.api_manager.collect_module_data(module, keyword)
            
            # 자동 저장 (날짜별 폴더)
            self._save_module_data(module, keyword, result)
            
        except Exception as e:
            self.logger.error(f"{module} 모듈 수집 실패: {e}")
    
    return results
```

### 🔧 **설정 파일 연동 구조**

1. **search_trend_config.json**: 136개 키워드별 최적화 설정
   ```json
   {
     "화장품": {
       "naver": {
         "sort": "date",
         "filter": "medium", 
         "item_count": 50,
         "demographics": {"gender": "f", "age": ["20","30","40","50"]}
       }
     }
   }
   ```

2. **naver_search_optimization.json**: 네이버 API별 세부 설정
   ```json
   {
     "blog_settings": {...},
     "shopping_settings": {...},
     "ingredient_modules": {...}
   }
   ```

---

## 🎯 과거 데이터 수집을 위한 구조 활용

### 💡 **현재 구조의 장점**

✅ **기존 시스템 100% 재활용 가능**
- API 매니저가 이미 모든 모듈 지원
- 설정 파일이 자동으로 로딩
- 8개 모듈이 순차적으로 처리

✅ **설정 기반 유연성**
- 키워드별 최적화 설정 자동 적용
- 성분 확장 시스템 내장
- 카테고리별 차별화 전략

### 🔄 **과거 데이터 수집 적용 방안**

#### Option 1: 기존 시스템 활용 (추천)
```python
# 과거 데이터 수집을 위한 최소 수정
def collect_historical_data(self, keyword: str, date_range: tuple) -> Dict:
    """기존 collect_by_keyword를 활용한 과거 데이터 수집"""
    
    # 기존 API 매니저 활용
    for module in ['trend', 'shopping_insight', 'datalab']:
        # 시간대 지정 가능한 모듈들
        result = self.api_manager.collect_with_date_range(
            module, keyword, date_range
        )
    
    for module in ['blog', 'news', 'shopping', 'web']:
        # 대용량 수집 후 필터링 방식
        result = self.api_manager.collect_bulk_data(
            module, keyword, max_items=10000
        )
```

#### Option 2: 별도 과거 데이터 수집기
```python
class HistoricalNaverCollector(NaverBaseCollector):
    """과거 데이터 전용 수집기 (기존 시스템 상속)"""
    
    def __init__(self):
        super().__init__()
        # 기존 API 매니저, 설정 시스템 그대로 활용
    
    def collect_historical_bulk(self, start_date, end_date):
        """대용량 과거 데이터 수집"""
        # 기존 API 매니저의 모든 기능 활용
```

---

## 📋 과거 데이터 수집 구현 전략

### 🎯 **1단계: 기존 API 매니저 확장**

```python
# naver_api_manager.py에 메서드 추가
class NaverAPIManager:
    def collect_with_date_range(self, module, keyword, start_date, end_date):
        """시간대 지정 수집 (trend, shopping_insight, datalab용)"""
        
    def collect_bulk_data(self, module, keyword, max_items):
        """대용량 수집 (blog, news, shopping, web용)"""
```

### 🎯 **2단계: 저장 경로 확장**

```python
# 기존 path_manager 활용
def get_historical_path(self, module, date_type='bulk'):
    """과거 데이터 저장 경로"""
    if date_type == 'bulk':
        return f"data/raw/naver/historical/{module}/"
    else:
        return f"data/raw/naver/basic/{module}/{date_type}/"
```

### 🎯 **3단계: 설정 파일 재활용**

- **search_trend_config.json**: 136개 키워드 그대로 활용
- **naver_search_optimization.json**: 기존 최적화 설정 적용
- **ingredient 확장**: 기존 성분 확장 시스템 활용

---

## ✅ 최종 권장사항

### 🚀 **기존 시스템 최대 활용 전략**

1. **API 매니저 확장**: 2-3개 메서드만 추가
2. **설정 파일 재활용**: 기존 136개 키워드 설정 그대로 사용
3. **저장 구조 확장**: historical 폴더만 추가
4. **기존 로직 유지**: collect_by_keyword 구조 그대로 활용

### 📊 **구현 시간 단축 효과**

- **기존 방식**: 새로운 수집기 개발 (2-3주)
- **활용 방식**: API 매니저 확장 (2-3일)
- **설정 작업**: 기존 설정 재활용 (0일)
- **테스트**: 기존 검증된 시스템 활용 (1일)

**총 개발 시간**: 3-4일 vs 2-3주 (80% 단축!)

---

## 🎯 다음 단계 제안

확인 요청: 기존 네이버 기본 수집기의 API 매니저를 확장하여 과거 데이터 수집 기능을 추가하시겠습니까?

**장점**:
✅ 기존 검증된 시스템 활용
✅ 설정 파일 자동 로딩 시스템 그대로 사용  
✅ 136개 키워드 최적화 설정 재활용
✅ 최소한의 코드 수정으로 구현 가능
✅ 기존 오류 처리 및 로깅 시스템 활용

어떻게 진행하시겠습니까? 🚀