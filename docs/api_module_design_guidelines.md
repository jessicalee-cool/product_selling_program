# 구매대행분석 프로젝트 API 모듈 설계 개선 지침서

## 목차
1. [개요](#개요)
2. [배경 및 목적](#배경-및-목적)
3. [핵심 설계 원칙](#핵심-설계-원칙) 
4. [변경 우선순위 및 단계](#변경-우선순위-및-단계)
5. [모듈 간 의존성 맵](#모듈-간-의존성-맵)
6. [상세 변경 지침](#상세-변경-지침)
   - [6.1 API 모듈 구조 변경](#61-api-모듈-구조-변경)
   - [6.2 오류 처리 시스템 변경](#62-오류-처리-시스템-변경)
   - [6.3 매핑 시스템 통합](#63-매핑-시스템-통합)
   - [6.4 중앙 유틸리티 사용 표준화](#64-중앙-유틸리티-사용-표준화)
   - [6.5 향상된 API 모니터링 활용](#65-향상된-api-모니터링-활용)
   - [6.6 특수 API 모듈 처리](#66-특수-api-모듈-처리)
7. [테스트 및 검증 방법](#테스트-및-검증-방법)
8. [참조 코드 및 예시](#참조-코드-및-예시)
9. [작업 체크리스트](#작업-체크리스트)
10. [참조 문서](#참조-문서)

## 개요

이 지침서는 구매대행분석 프로젝트의 API 모듈 설계 및 변경을 위한 표준을 제공합니다. 프로젝트 구조, 의존성 관리, 표준 모듈 사용에 관한 지침을 포함하여 개발 과정에서 일관성을 유지할 수 있도록 합니다.

## 배경 및 목적

구매대행분석 프로젝트는 다음과 같은 변경을 진행했습니다:

1. **오류 처리 시스템 리팩토링**: 외부 의존성 제거 및 로컬화
   - `errors.errors` → `errors.handlers` 디렉토리 구조 변경
   - 외부 오류 처리 유틸리티를 로컬 구현으로 대체

2. **매핑 시스템 4단계 구현**: 
   - 새로운 매핑 모듈 구축: `hierarchy_manager.py`, `category_enhancer.py`, `settings_provider.py`
   - 외부 매핑 매니저에서 로컬 매핑 매니저로 변경

3. **중재자(mediator) 모듈 업데이트**:
   - 오류 처리 및 매핑 변경 사항 반영
   - 컴포넌트 간 일관된 통신 제공

현재 API 모듈들은 이러한 변경 사항을 반영하지 못한 상태로, 이 지침서는 API 모듈들을 프로젝트 전체 구조와 일관되게 업데이트하기 위한 목적으로 작성되었습니다.

## 핵심 설계 원칙

1. **책임 분리**
   - API 모듈: 기본적인 API 호출 및 오류 처리 담당
   - 중재자: 복잡한 작업 흐름 및 고급 오류 처리 담당
   - 매핑 모듈: 카테고리 및 데이터 매핑 담당
   - APIs_utils 모듈:
     - optimizers: API별 최적화 로직 담당
     - schemas: API 데이터 구조 및 검증 담당
     - mapping_provider: 중앙 매핑 시스템과 API 간 연결 담당
     - config_loader: API 설정 로드 담당

2. **의존성 관리**
   - **중앙 공통 유틸리티**: 프로젝트 전체에서 공유되는 기능 (`utils/common`, `utils/api`)
   - **로컬 구현**: 네이버 수집기 특화 기능 (`src/collectors/base_collectors/naver/*`)
   - **설정 로드 계층화**: 
     - 중앙 설정 로더 우선 사용
     - 실패 시 대체 경로 사용 (fallback 메커니즘)

3. **표준화된 경로 사용**
   - 공통 유틸리티: `utils/common/*`, `utils/api/enhanced/*`
   - 오류 처리: `src/collectors/base_collectors/naver/utils/errors/handlers/*`
   - 매핑 시스템: `src/collectors/base_collectors/naver/modules/mapping/*`
   - API 유틸리티: `modules/apis/APIs_utils/*`
   - API 모듈: `modules/apis/*.py`

4. **구성 요소 독립성**
   - 각 모듈은 기본 기능이 독립적으로 작동해야 함
   - 복잡한 케이스만 중재자에게 위임
   - 필요한 경우 지연 로딩(lazy loading) 사용
   - 특수 케이스(예: 트렌드 API) 처리를 위한 균형 잡힌 접근법 적용

## 변경 우선순위 및 단계

### 직접적 순차 변경 접근법

현재 대대적 변경을 진행하고 있으므로, 과도적 상황 없이 각 모듈을 순차적으로 직접 변경합니다. 레거시 시스템과의 호환성을 고려할 필요 없이 최신 아키텍처를 즉시 적용합니다.

### 1단계: 핵심 인프라 유틸리티 변경 (1주 예상)
- **매핑 시스템 통합**:
  - APIs_utils/mapping_provider.py 직접 수정
  - 새 매핑 시스템 즉시 적용
  - 구현 완료 후 단위 테스트 수행

- **오류 처리 모듈 경로 수정**:
  - 외부 오류 처리 임포트 → 로컬 구현으로 즉시 변경
  - 오류 클래스 이름 및 생성자 매개변수 직접 업데이트

- **로깅, 설정, 경로 관리 표준화**:
  - 중앙 공통 유틸리티 사용 방식 즉시 업데이트
  - 각 변경 후 단위 테스트로 정상 작동 확인

### 2단계: 기본 클라이언트 변경 (2-3일 예상)
- **naver_api_client.py 수정**:
  - 1단계에서 변경된 인프라 즉시 활용
  - 향상된 API 모니터링 통합
  - 오류 처리 및 로깅 패턴 최적화
  - 변경 후 즉시 단위 테스트 및 통합 테스트 진행

### 3단계: 개별 API 모듈 순차적 변경 (모듈당 1-2일 예상)
- **의존성 최소 모듈부터 수정**:
  - 다른 API 모듈에 의존하지 않는 모듈 우선 수정
  - 각 모듈 수정 후 즉시 단위 테스트 및 통합 테스트 진행
  - 우선순위: 독립 모듈 → 의존성 낮은 모듈 → 의존성 높은 모듈

- **모듈 간 인터페이스 일관성 확보**:
  - 공통 패턴 및 스타일 즉시 적용
  - 중재자와의 연동 검증

## 모듈 간 의존성 맵

API 모듈 시스템의 의존성 관계를 이해하는 것은 효과적인 변경을 위해 중요합니다.

### APIs_utils와 API 모듈 관계
```
APIs_utils/
├── mapping_provider.py ─────┐
├── config_loader.py ────────┤
├── optimizers/ ─────────────┤
│   ├── trend_optimizer.py ──┤
│   ├── blog_optimizer.py ───┤
│   └── shopping_optimizer.py┤
├── schemas/ ───────────────┬┤
│   ├── trend_schema.py ────┤│
│   ├── search_schema.py ───┤│
│   └── category_schema.py ─┘│
└── connector.py ────────────┘
                          │
                          ▼
naver_api_client.py ◄───────────┐
         │                      │
         ▼                      │
       ┌─────────────────┐      │
       │                 │      │
┌─────►│ search_api.py   │◄─────┤
│      │                 │      │
│      └─────────────────┘      │
│                               │
│      ┌─────────────────┐      │
│      │                 │      │
└─────►│ trend_api.py    │◄─────┘
       │                 │
       └─────────────────┘
```

### 외부 의존성 맵
```
┌─────────────────────────────────────┐
│ utils/common/                       │
├─────────────────────────────────────┤
│ • logging_utils.py                  │
│ • config_loader.py                  │
│ • path_manager.py                   │
└───────────────┬─────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ utils/api/                          │
├─────────────────────────────────────┤
│ • core/monitor.py                   │◄─── 변경 필요
│ • enhanced/monitor_enhanced.py      │◄─── 이걸로 대체
└───────────────┬─────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ src/.../naver/modules/mapping/      │
├─────────────────────────────────────┤
│ • mapping_manager.py                │
│ • hierarchy_manager.py (신규)       │
│ • category_enhancer.py (신규)       │
│ • settings_provider.py (신규)       │
└───────────────┬─────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ src/.../naver/utils/errors/handlers/│
├─────────────────────────────────────┤
│ • base_collector_error_handler.py   │
└─────────────────────────────────────┘
```

### 트렌드 API 관련 구성 요소 관계
```
┌─────────────────────────────────────┐
│ config/paths/                       │
├─────────────────────────────────────┤
│ • search_trend_config.json          │
└───────────────┬─────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ utils/common/config_loader.py       │◄─── 우선 사용
└───────────────┬─────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ APIs_utils/                         │
├─────────────────────────────────────┤
│ • optimizers/trend_optimizer.py     │
│ • schemas/trend_schema.py           │
└───────────────┬─────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ modules/apis/naver_trend_api.py     │
└─────────────────────────────────────┘
```

이 의존성 맵을 통해 각 모듈의 변경이 미치는 영향과 순서를 결정할 수 있습니다.

## 상세 변경 지침

### 6.1 API 모듈 구조 변경

#### 기본 구조
- 각 API 모듈은 `NaverAPIClient`를 상속받아 구현
- APIs_utils 디렉토리에 공통 유틸리티 배치
- 모든 API 모듈은 싱글톤 패턴 사용

#### 변경 사항
- 파일 경로 유지
- 내부 임포트 경로 및 의존성 직접 변경
- 필요 시 클래스 구조 조정
- APIs_utils의 하위 구조 활용:
  - optimizers/: API별 최적화 로직 분리
  - schemas/: API 데이터 구조 및 검증 분리

### 6.2 오류 처리 시스템 변경

#### 의존성 변경
외부 오류 처리 모듈을 로컬 구현으로 즉시 변경:

```python
# 변경 전
from utils.core.errors_utils.errors.naver.naver_error_handler import (
    ApiError, ApiRateLimitError, ApiAuthError, retry, 
    handle_naver_api_errors as handle_api_errors
)

# 변경 후
from src.collectors.base_collectors.naver.utils.errors.handlers.base_collector_error_handler import (
    NaverAPIError, NaverQuotaExceededError, NaverCollectorError, 
    NaverResponseParsingError, retry, handle_naver_api_errors as handle_api_errors
)
```

#### 오류 클래스 및 메서드 변경
오류 클래스 이름과 생성자 매개변수 변경:

```python
# 변경 전
raise ApiError("오류 메시지", status_code=status_code, response=response, source="naver")

# 변경 후
raise NaverAPIError(error_message="오류 메시지", status_code=status_code, response=response)
```

#### 장식자 적용
새 오류 처리 장식자 즉시 사용:

```python
@retry(max_attempts=3, backoff_factor=1.5)
@handle_api_errors
def my_api_method():
    # 구현
```

### 6.3 매핑 시스템 통합

#### APIs_utils 매핑 제공자 직접 업데이트
APIs_utils의 mapping_provider.py를 새 매핑 시스템을 활용하도록 즉시 변경:

```python
# mapping_provider.py 내부

from src.collectors.base_collectors.naver.modules.mapping.mapping_manager import get_mapping_manager

def get_category_mapping(provider="naver"):
    """카테고리 매핑 데이터 가져오기"""
    if provider.lower() == "naver":
        mapping_manager = get_mapping_manager()
        return mapping_manager.get_category_mapping()
    # 다른 제공자 처리...
    return {}
```

#### 새 매핑 기능 전체 구현
신규 매핑 시스템의 모든 기능 즉시 활용:

```python
# mapping_provider.py 내부

def get_category_path(category_id, provider="naver"):
    """카테고리 경로 가져오기"""
    if provider.lower() == "naver":
        mapping_manager = get_mapping_manager()
        hierarchy_manager = mapping_manager.get_hierarchy_manager()
        return hierarchy_manager.get_path(category_id)
    # 다른 제공자 처리...
    return []

def get_enhanced_category(category_id, provider="naver"):
    """향상된 카테고리 정보 가져오기"""
    if provider.lower() == "naver":
        mapping_manager = get_mapping_manager()
        enhancer = mapping_manager.get_category_enhancer()
        return enhancer.enhance_category(category_id)
    # 다른 제공자 처리...
    return {}
```

#### API 클라이언트에서 매핑 매니저 직접 참조
매핑 매니저를 직접 참조하도록 즉시 변경:

```python
# 매핑 매니저 접근
from src.collectors.base_collectors.naver.modules.mapping.mapping_manager import get_mapping_manager

# 사용
mapping_manager = get_mapping_manager()
category_data = mapping_manager.get_category_with_metadata(category_id)
```

### 6.4 중앙 유틸리티 사용 표준화

#### 로깅 표준화
모든 로깅 임포트를 즉시 변경:

```python
# 변경 전
from utils.core.logging import get_logger, performance_log, log_errors

# 변경 후
from utils.common.logging_utils import get_logger, setup_optimized_logging
```

**장식자 대체 구현**:
```python
# utils/common/logging_utils.py에 추가

def performance_timer(func):
    """performance_log 대체 장식자"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger = get_logger(func.__module__)
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            logger.info(f"성능 측정: {func.__name__} - {execution_time:.4f}초")
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"오류 발생: {func.__name__} - {execution_time:.4f}초 - {str(e)}")
            raise
    return wrapper

def error_logger(func):
    """log_errors 대체 장식자"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger = get_logger(func.__module__)
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"함수 실행 오류: {func.__name__} - {str(e)}", exc_info=True)
            raise
    return wrapper
```

#### 설정 로드 표준화
모든 설정 로드 임포트를 즉시 변경:

```python
# 변경 전
from utils.core.config import get_api_config, get_api_keys, get_base_config_path

# 변경 후
from utils.common.config_loader import load_config
```

**기존 기능 즉시 대체**:
```python
# 변경 전
api_config = get_api_config('naver')

# 변경 후
api_config = load_config("api_config", "naver", "base")
```

#### 경로 관리 표준화
모든 경로 관리 임포트를 즉시 변경:

```python
# 변경 전
from utils.core.paths import get_path_manager

# 변경 후
from utils.common.path_manager import get_path_manager
```

### 6.5 향상된 API 모니터링 활용

#### 기본 모니터링에서 향상된 모니터링으로 즉시 변경
```python
# 변경 전
from utils.api.core.monitor import get_api_monitor, timeit

# 변경 후
from utils.api.enhanced.monitor_enhanced import get_api_monitor, timeit
```

#### 추가 모니터링 기능 즉시 활용
오버플로우 방지 및 자동 로그 관리 기능 즉시 적용:

```python
# API 모니터링 초기화
if self.use_monitor:
    self.api_monitor = get_api_monitor('naver')
    self.api_monitor.set_overflow_protection(True)
    self.api_monitor.set_max_log_file_size(10 * 1024 * 1024)  # 10MB
    self.api_monitor.set_log_rotation(True, 5)  # 5개 로그 파일 유지
```

## 테스트 및 검증 방법

### 테스트 주도 변경 방법론
각 모듈 변경 전 테스트 케이스를 먼저 작성하고, 변경 후 테스트를 통과하는지 확인합니다:

```python
# D:\tests\api_modules\test_search_api.py

import unittest
from src.collectors.base_collectors.naver.modules.apis.search_api import SearchAPI

class TestSearchAPI(unittest.TestCase):
    
    def setUp(self):
        self.api = SearchAPI()
    
    def test_search_basic(self):
        """기본 검색 기능 테스트"""
        results = self.api.search("테스트 키워드")
        self.assertIsNotNone(results)
        self.assertIn("items", results)
    
    def test_error_handling(self):
        """오류 처리 테스트"""
        # 고의적 오류 발생 케이스
        with self.assertRaises(NaverAPIError):
            self.api._handle_error_response(MockErrorResponse(400))
```

### 단계별 테스트
1. **모듈 단위 테스트**: 각 API 모듈별 기본 기능 확인
2. **통합 테스트**: 중재자와의 연동 확인
3. **오류 시나리오 테스트**: 다양한 오류 상황에서의 동작 확인

### 검증 체크리스트
- [ ] API 호출이 성공적으로 실행되는가?
- [ ] 오류가 발생했을 때 올바르게 처리되는가?
- [ ] 복잡한 요청이 중재자에게 위임되는가?
- [ ] 로그 파일이 제한된 크기로 관리되는가?
- [ ] 매핑 시스템이 올바르게 통합되어 있는가?

## 참조 코드 및 예시

### NaverAPIClient 구현 예시

```python
"""
네이버 API 클라이언트 기본 모듈

이 모듈은 네이버 API 호출을 위한 기본 클래스와 공통 기능을 제공합니다.
"""

import os
import json
import time
import requests
from typing import Dict, List, Optional, Any, Tuple, Union

# 표준 로깅 시스템 임포트
from utils.common.logging_utils import get_logger, setup_optimized_logging

# 공통 유틸리티 임포트
from utils.common.config_loader import load_config
from utils.common.path_manager import get_path_manager

# 로컬 오류 처리 모듈 임포트
from src.collectors.base_collectors.naver.utils.errors.handlers.base_collector_error_handler import (
    NaverAPIError, NaverQuotaExceededError, NaverCollectorError, 
    NaverResponseParsingError, retry, handle_naver_api_errors
)

# 향상된 API 모니터링 시스템 사용
from utils.api.enhanced.monitor_enhanced import get_api_monitor, timeit

# APIs_utils 모듈 임포트
from .APIs_utils.config_loader import load_config
from .APIs_utils.mapping_provider import get_category_mapping, get_api_endpoint, is_complex_mapping_required

# 로깅 시스템 설정
logger = get_logger("naver_api_client")

class NaverAPIClient:
    """
    네이버 API와의 통신을 담당하는 기본 클라이언트 클래스
    """
    
    def __init__(self, config_path=None, use_monitor=True, retries=3, debug_mode=False, 
                 project_root=None, logger=None, use_cache=True, cache_ttl=3600):
        # 초기화 코드
        # ...
        
        # API 모니터 초기화 - 향상된 모니터링 시스템 활용
        if self.use_monitor:
            self.api_monitor = get_api_monitor('naver')
            self.api_monitor.set_overflow_protection(True)
    
    # API 메서드 구현
    # ...
```

### 오류 처리 예시
```python
def _handle_error_response(self, response: requests.Response) -> None:
    """오류 응답 처리"""
    # 상태 코드별 처리
    if response.status_code == 401 or response.status_code == 403:
        raise NaverAPIError(
            error_message=f"API 인증 오류: {response.text}",
            status_code=response.status_code,
            response=response.text
        )
    elif response.status_code == 429:
        raise NaverQuotaExceededError(
            error_message=f"API 할당량 초과: {response.text}",
            status_code=response.status_code,
            response=response.text
        )
    else:
        raise NaverAPIError(
            error_message=f"API 오류 응답: {response.text}",
            status_code=response.status_code,
            response=response.text
        )
```

### 매핑 통합 예시
```python
def get_category_hierarchy(self) -> Dict:
    """
    네이버 카테고리 계층 구조 가져오기
    """
    try:
        # 로컬 매핑 매니저 활용
        from src.collectors.base_collectors.naver.modules.mapping.mapping_manager import get_mapping_manager
        mapping_manager = get_mapping_manager()
        hierarchy_data = mapping_manager.get_category_hierarchy_info("all")
        
        # 로그 추가
        if self.debug_mode:
            self.logger.debug(f"매핑 매니저를 통해 카테고리 계층 구조 로드: {len(hierarchy_data) if hierarchy_data else 0}개 항목")
        
        return hierarchy_data
    except Exception as e:
        self.logger.error(f"카테고리 계층 구조 로드 오류: {str(e)}")
        return {}
```

## 작업 체크리스트

API 모듈 변경 시 다음 체크리스트를 사용하여 일관성을 유지하세요:

1. **기본 임포트 변경**
   - [ ] 로깅 모듈: `utils.common.logging_utils` 사용
   - [ ] 설정 로드: `utils.common.config_loader` 사용
   - [ ] 경로 관리: `utils.common.path_manager` 사용
   - [ ] API 모니터링: `utils.api.enhanced.monitor_enhanced` 사용

2. **오류 처리 시스템 변경**
   - [ ] 오류 클래스: `NaverAPIError` 등 로컬 구현 사용
   - [ ] 오류 핸들링 장식자: 로컬 구현 사용
   - [ ] 예외 생성: 올바른 생성자 매개변수 사용

3. **매핑 시스템 통합**
   - [ ] APIs_utils 매핑 제공자: 로컬 매핑 매니저 활용
   - [ ] 카테고리 계층 구조: 매핑 매니저 활용
   - [ ] 추가 기능: 계층 관리자, 카테고리 향상 기능 활용

4. **APIs_utils 구조 활용**
   - [ ] optimizers/: API별 최적화 로직 분리
   - [ ] schemas/: API 데이터 구조 및 검증 분리
   - [ ] 특수 API (트렌드 등): 별도 가이드라인 참조

5. **테스트 및 검증**
   - [ ] 기본 API 호출 테스트
   - [ ] 오류 처리 테스트
   - [ ] 중재자 연동 테스트
   - [ ] 로그 관리 확인

이 체크리스트에 따라 모든 API 모듈을 일관되게 변경하면, 프로젝트 전체의 구조적 통일성과 안정성이 향상됩니다.

## 참조 문서

* [네이버 트렌드 API 구현 가이드라인](trend_api_implementation_guidelines.md) - 트렌드 API 관련 특수 구현 지침
