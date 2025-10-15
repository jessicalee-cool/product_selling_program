"""
NaverBaseCollector 기술부채 해결 - Phase 1
=============================================
작성일: 2025-08-25

목적: HIGH 우선순위 이슈 즉시 해결
"""

# 1. 예외 처리 일관성 통일을 위한 수정사항

## 1.1 collect_single_api 메서드 수정
```python
def collect_single_api(self, api_type: str, keyword: str, **options) -> Dict:
    """개별 API 테스트용 메서드 - 예외 처리 개선"""
    start_time = datetime.now()
    self.logger.info(f"[개별 API 테스트] {api_type} - '{keyword}'")
    
    try:
        # ... 기존 코드 ...
        
    except Exception as e:
        # error_context 활용 추가
        error_info = self.error_context.handle_error(e, {
            'api_type': api_type,
            'keyword': keyword,
            'options': options
        })
        
        self.logger.error(f"[개별 API 오류] {api_type}: {error_info}")
        
        # 테스트 목적이므로 딕셔너리 반환 유지
        return {
            'api_type': api_type,
            'keyword': keyword,
            'error': str(error_info),  # error_info 사용
            'status': 'failed'
        }
```

## 1.2 run 메서드 예외 처리 추가
```python
def run(self, mode: str = 'interactive') -> None:
    """대화형 실행 모드 - 예외 처리 강화"""
    
    # ... 기존 코드 ...
    
    elif choice == '1':
        keyword = input("키워드 입력> ").strip()
        if keyword:
            print(f"\n'{keyword}' 수집 중...")
            try:
                result = self.collect_by_keyword(keyword)
                print(f"✅ 수집 완료: {result['save_path']}")
            except Exception as e:
                print(f"❌ 수집 실패: {e}")
                self.logger.error(f"수집 실패 - 키워드: {keyword}, 오류: {e}")
```

# 2. import 구조 개선

## 2.1 파일 상단에 조건부 import 추가
```python
# 파일 상단에 추가
try:
    from .naver_historical_collector import NaverHistoricalCollector
    HAS_HISTORICAL = True
except ImportError:
    HAS_HISTORICAL = False
    
# collect_historical 메서드 수정
def collect_historical(self, keyword: str, start_date: str, end_date: str) -> Dict:
    """과거 데이터 수집 - Historical Collector 위임"""
    if not HAS_HISTORICAL:
        raise ImportError("NaverHistoricalCollector not available")
    
    historical = NaverHistoricalCollector()
    return historical.collect_period(keyword, start_date, end_date)
```

# 3. 상수 정의 추가

## 3.1 클래스 상수 정의
```python
class NaverBaseCollector:
    """네이버 기본 수집기 - 기술부채 해결 버전"""
    
    # API 타입 상수
    API_TYPES = ['web', 'blog', 'shopping', 'news', 
                 'datalab', 'trend', 'insight', 'category']
    
    # 품질 점수 임계값
    MIN_QUALITY_SCORE = 0.3
    
    # 타임아웃 설정
    DEFAULT_TIMEOUT = 30
    MAX_RETRIES = 3
    
    # 파일 저장 설정
    MAX_FILE_SIZE_MB = 100
    FILE_ENCODING = 'utf-8'
```

# 4. 싱글톤 패턴 일관성

## 4.1 __main__ 블록 수정
```python
if __name__ == "__main__":
    # 싱글톤 인스턴스 사용으로 통일
    # collector = NaverBaseCollector()  # 이전
    collector = get_naver_base_collector()  # 수정
```
