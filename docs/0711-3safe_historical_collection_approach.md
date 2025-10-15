# 🛡️ 안전한 과거 데이터 수집 접근 방식

## ⚠️ 현재 시스템 보존이 최우선!

### 🎯 **기존 시스템 수정의 위험성**
```
❌ 위험한 접근 방식:
├── API 매니저 수정 → 기존 수집 기능 영향
├── 설정 파일 변경 → 전체 시스템 오작동  
├── 기존 클래스 수정 → 일상 수집 중단
└── 의존성 변경 → 예상치 못한 부작용
```

### ✅ **안전한 접근 방식: 독립적 실행**

---

## 🔧 Option 1: 직접 명령어 방식 (추천)

### 📋 **각 모듈별 직접 실행 스크립트**

#### 1️⃣ 트렌드 API 직접 실행
```bash
# D:\구매대행분석\scripts\historical\trend_historical.py
python -c "
import sys
sys.path.append('D:/구매대행분석')

from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI
import json

# 직접 API 인스턴스 생성
trend_api = NaverTrendAPI()

# 과거 데이터 수집 (2023-2025)
result = trend_api.search(
    keyword='화장품성분',
    startDate='2023-01-01',
    endDate='2025-07-07',
    timeUnit='date'
)

# 결과 저장
with open('D:/구매대행분석/data/raw/naver/historical/trend/trend_화장품성분_2023_2025.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print('트렌드 데이터 수집 완료')
"
```

#### 2️⃣ 블로그 API 직접 실행  
```bash
# 대용량 블로그 데이터 수집
python -c "
import sys
sys.path.append('D:/구매대행분석')

from src.collectors.base_collectors.naver.modules.apis.naver_blog_api import NaverBlogAPI
import json

blog_api = NaverBlogAPI()
all_items = []

# 10,000개 수집 (100개씩 100번)
for start in range(1, 10001, 100):
    try:
        result = blog_api.search(
            keyword='화장품성분',
            display=100,
            start=start,
            sort='date'
        )
        all_items.extend(result.get('items', []))
        print(f'수집 진행: {len(all_items)}개')
        
    except Exception as e:
        print(f'오류 발생: {e}')
        break

# 결과 저장
final_result = {'items': all_items, 'total': len(all_items)}
with open('D:/구매대행분석/data/raw/naver/historical/blog/blog_화장품성분_bulk.json', 'w', encoding='utf-8') as f:
    json.dump(final_result, f, ensure_ascii=False, indent=2)

print(f'블로그 데이터 수집 완료: {len(all_items)}개')
"
```

---

## 🔧 Option 2: 독립적 테스트 스크립트

### 📂 **D:\tests\historical_collection\ 디렉토리 생성**

#### 🎯 **테스트 스크립트 구조**
```
D:\tests\historical_collection\
├── test_trend_historical.py      # 트렌드 과거 데이터 테스트
├── test_blog_bulk.py             # 블로그 대용량 테스트  
├── test_shopping_insight.py      # 쇼핑인사이트 테스트
├── test_datalab_historical.py    # 데이터랩 테스트
├── test_news_bulk.py             # 뉴스 대용량 테스트
├── config_test.json              # 테스트 전용 설정
└── run_all_historical.py         # 전체 실행 스크립트
```

#### 📋 **테스트 스크립트 예시**

```python
# D:\tests\historical_collection\test_trend_historical.py
import sys
import os
sys.path.append('D:/구매대행분석')

import json
import time
from datetime import datetime

def test_trend_historical_collection():
    """트렌드 API 과거 데이터 수집 테스트"""
    
    try:
        # 안전한 임포트 (기존 시스템 영향 없음)
        from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI
        
        print("=== 트렌드 과거 데이터 수집 테스트 ===")
        
        # API 인스턴스 생성
        trend_api = NaverTrendAPI()
        
        # 테스트용 키워드 목록
        test_keywords = ['화장품성분', '건강기능식품', '디지털']
        
        for keyword in test_keywords:
            print(f"\n키워드 '{keyword}' 수집 시작...")
            
            start_time = time.time()
            
            # 2023-2025 데이터 수집
            result = trend_api.search(
                keyword=keyword,
                startDate='2023-01-01',
                endDate='2025-07-07',
                timeUnit='date'
            )
            
            # 결과 저장
            output_dir = "D:/tests/historical_collection/output/trend"
            os.makedirs(output_dir, exist_ok=True)
            
            filename = f"trend_{keyword}_2023_2025.json"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            elapsed = time.time() - start_time
            items_count = len(result.get('results', []))
            
            print(f"✅ 완료: {items_count}개 수집 ({elapsed:.2f}초)")
            print(f"📁 저장: {filepath}")
        
        print(f"\n🎉 모든 테스트 완료!")
        return True
        
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        return False

if __name__ == "__main__":
    test_trend_historical_collection()
```

---

## 🔧 Option 3: 배치 실행 스크립트 (최종 추천)

### 🚀 **전체 과거 데이터 수집 스크립트**

```python
# D:\tests\historical_collection\run_historical_collection.py

import sys
import os
import json
import time
from datetime import datetime

sys.path.append('D:/구매대행분석')

class SafeHistoricalCollector:
    """기존 시스템을 건드리지 않는 안전한 과거 데이터 수집기"""
    
    def __init__(self):
        self.output_base = "D:/tests/historical_collection/output"
        self.results = {}
        
    def collect_trend_data(self, keywords):
        """트렌드 데이터 안전 수집"""
        try:
            from src.collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI
            trend_api = NaverTrendAPI()
            
            print("🔥 트렌드 데이터 수집 시작...")
            
            for keyword in keywords:
                result = trend_api.search(
                    keyword=keyword,
                    startDate='2023-01-01',
                    endDate='2025-07-07',
                    timeUnit='date'
                )
                
                # 안전한 저장
                self._save_result('trend', keyword, result)
                print(f"✅ {keyword} 트렌드 완료")
                
                time.sleep(1)  # API 부하 방지
                
        except Exception as e:
            print(f"❌ 트렌드 수집 오류: {e}")
    
    def collect_blog_bulk(self, keywords):
        """블로그 대용량 데이터 안전 수집"""
        try:
            from src.collectors.base_collectors.naver.modules.apis.naver_blog_api import NaverBlogAPI
            blog_api = NaverBlogAPI()
            
            print("📝 블로그 대용량 수집 시작...")
            
            for keyword in keywords:
                all_items = []
                
                # 10,000개 수집 (안전하게 100개씩)
                for start in range(1, 10001, 100):
                    try:
                        result = blog_api.search(
                            keyword=keyword,
                            display=100,
                            start=start,
                            sort='date'
                        )
                        
                        items = result.get('items', [])
                        all_items.extend(items)
                        
                        if len(items) < 100:  # 더 이상 데이터 없음
                            break
                            
                        time.sleep(0.5)  # API 부하 방지
                        
                    except Exception as e:
                        print(f"⚠️ {keyword} 페이지 {start} 오류: {e}")
                        break
                
                final_result = {
                    'items': all_items,
                    'total': len(all_items),
                    'keyword': keyword,
                    'collected_at': datetime.now().isoformat()
                }
                
                self._save_result('blog', keyword, final_result)
                print(f"✅ {keyword} 블로그 완료: {len(all_items)}개")
                
        except Exception as e:
            print(f"❌ 블로그 수집 오류: {e}")
    
    def _save_result(self, module, keyword, data):
        """결과 안전 저장"""
        output_dir = os.path.join(self.output_base, module)
        os.makedirs(output_dir, exist_ok=True)
        
        filename = f"{module}_{keyword}_historical.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        # 결과 기록
        if module not in self.results:
            self.results[module] = []
        self.results[module].append({
            'keyword': keyword,
            'filepath': filepath,
            'items': len(data.get('items', [])) if 'items' in data else len(data.get('results', [])),
            'completed_at': datetime.now().isoformat()
        })

def main():
    """메인 실행 함수"""
    print("🛡️ 안전한 과거 데이터 수집 시작")
    print("⚠️ 기존 시스템에 영향 없는 독립 실행")
    
    # 테스트용 키워드 (일부만)
    test_keywords = ['화장품성분', '건강기능식품', '디지털']
    
    collector = SafeHistoricalCollector()
    
    # 1. 트렌드 데이터 수집
    collector.collect_trend_data(test_keywords)
    
    # 2. 블로그 데이터 수집  
    collector.collect_blog_bulk(test_keywords)
    
    # 결과 요약
    print(f"\n🎉 수집 완료!")
    print(f"📊 결과: {collector.results}")

if __name__ == "__main__":
    main()
```

---

## ✅ 최종 추천 방안

### 🎯 **단계별 안전한 접근**

#### 1단계: 테스트 스크립트로 검증 (1일)
```bash
# 테스트 스크립트 생성 및 실행
python D:\tests\historical_collection\test_trend_historical.py
```

#### 2단계: 소량 데이터로 검증 (1일)  
```bash
# 3개 키워드로 전체 워크플로우 테스트
python D:\tests\historical_collection\run_historical_collection.py
```

#### 3단계: 전체 수집 실행 (2-3일)
```bash
# 136개 키워드 전체 수집
python D:\tests\historical_collection\run_full_historical.py
```

---

## 💡 **핵심 장점**

✅ **기존 시스템 100% 보존**
- 네이버 기본 수집기 수정 없음
- 설정 파일 변경 없음  
- 일상적 데이터 수집 영향 없음

✅ **독립적 실행**
- `D:\tests\` 폴더에서만 작업
- 실패해도 기존 시스템 무관
- 언제든 중단/재시작 가능

✅ **점진적 검증**
- 소량 테스트부터 시작
- 각 단계별 검증 후 진행
- 문제 발생 시 즉시 중단

✅ **결과 호환성**
- 수집된 데이터는 기존 분석 도구와 호환
- Raw 데이터 형식 동일
- 기존 자연어 분석 시스템에서 즉시 활용 가능

---

## 🎯 다음 단계

**확인 요청**: 안전한 테스트 스크립트 방식으로 과거 데이터 수집을 진행하시겠습니까?

1. **테스트 스크립트 생성** (D:\tests\historical_collection\)
2. **소량 검증** (3개 키워드)  
3. **점진적 확장** (전체 136개 키워드)

이 방식이 가장 안전하고 현실적입니다! 🛡️