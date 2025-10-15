# 네이버 트렌드 API 구현 가이드라인

## 목차
1. [개요](#개요)
2. [트렌드 API의 특수성](#트렌드-api의-특수성)
3. [APIs_utils 활용 방안](#apis_utils-활용-방안)
4. [설정 로드 균형 접근법](#설정-로드-균형-접근법)
5. [스키마 및 데이터 검증](#스키마-및-데이터-검증)
6. [최적화 모듈 구현](#최적화-모듈-구현)
7. [적용 사례 및 권장 패턴](#적용-사례-및-권장-패턴)

## 개요

이 문서는 구매대행분석 프로젝트의 네이버 트렌드 API 모듈 구현에 관한 가이드라인을 제공합니다. 네이버 트렌드 API는 인구통계학적 데이터, 시계열 분석 데이터, 카테고리별 검색량 등 복잡한 데이터 구조를 가지고 있어 특별한 처리가 필요합니다. 이 가이드라인은 트렌드 API의 특수성을 존중하면서도 프로젝트 전체의 일관성을 유지하는 방법을 설명합니다.

## 트렌드 API의 특수성

네이버 트렌드 API는 다음과 같은 특수성을 가지고 있습니다:

1. **복잡한 데이터 구조**:
   - 인구통계학적 데이터 (연령, 성별, 지역별 세분화)
   - 시계열 분석 데이터 (주간, 월간, 연간 트렌드)
   - 카테고리별 검색량 및 관심도 변화
   - 계절성 검색 패턴과 이벤트 영향 데이터

2. **특화된 설정 파일**:
   - `search_trend_config.json` 파일에 트렌드 특화 설정 정보 저장
   - 복잡한 인구통계 필터링 및 카테고리 매핑 정보 포함

3. **특수한 매개변수 요구사항**:
   - 시간 범위 설정 (startDate, endDate)
   - 세분화된 그룹화 옵션 (주간, 월간, 분기별)
   - 인구통계학적 필터링 옵션

## APIs_utils 활용 방안

APIs_utils 디렉토리 구조를 활용하여 트렌드 API의 특수성을 효과적으로 관리합니다:

### 1. optimizers/trend_optimizer.py
트렌드 API 호출의 매개변수를 최적화하는 모듈입니다:

```python
# APIs_utils/optimizers/trend_optimizer.py

from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
from utils.common.logging_utils import get_logger, setup_optimized_logging

# 로거 설정
logger = get_logger("apis_utils.optimizers.trend")

# 로그 오버플로우 방지 설정
setup_optimized_logging(
    logger_name="apis_utils.optimizers.trend",
    max_file_size_mb=10,  # 10MB
    backup_count=5,       # 5개 로그 파일 유지
    log_level="INFO"
)

def optimize_trend_params(keywords: Union[str, List[str]], category_params: Dict = None, **kwargs) -> Dict[str, Any]:
    """
    트렌드 API 파라미터 최적화
    
    Args:
        keywords: 검색 키워드 또는 키워드 리스트
        category_params: 카테고리별 최적화 설정 (선택사항)
            - search_params: 검색 파라미터
            - demographics: 인구통계 정보
        **kwargs: 추가 파라미터
            
    Returns:
        Dict: 최적화된 파라미터
    """
    # 구현...
```

### 2. schemas/trend_schema.py
트렌드 API의 요청 및 응답 데이터 구조를 정의하고 검증하는 모듈입니다:

```python
# APIs_utils/schemas/trend_schema.py

from typing import Dict, List, Any, Optional, Union
from datetime import datetime, timedelta
from utils.common.logging_utils import get_logger
import json

# 로거 설정
logger = get_logger("apis_utils.schemas.trend")

class TrendKeywordGroup:
    """검색어 트렌드 키워드 그룹 정의"""
    
    def __init__(self, group_name: str, keywords: List[str]):
        """
        키워드 그룹 초기화
        
        Args:
            group_name (str): 그룹 이름
            keywords (List[str]): 키워드 목록
        """
        self.group_name = group_name
        self.keywords = keywords
        
    def to_dict(self) -> Dict[str, Any]:
        """API 요청용 딕셔너리 반환"""
        return {
            "groupName": self.group_name,
            "keywords": self.keywords
        }

class TrendRequestData:
    """검색어 트렌드 API 요청 데이터 구조"""
    
    def __init__(self, 
                 keyword_groups: List[TrendKeywordGroup] = None,
                 start_date: str = None, 
                 end_date: str = None,
                 time_unit: str = 'week',
                 device: str = 'pc',
                 gender: str = 'a',
                 ages: List[str] = None):
        """트렌드 요청 데이터 초기화"""
        # 구현...
    
    def validate(self) -> List[str]:
        """
        요청 데이터 유효성 검증
        
        Returns:
            List[str]: 오류 메시지 목록 (비어있으면 검증 성공)
        """
        # 구현...
```

## 설정 로드 균형 접근법

트렌드 API의 특수한 설정 로드 요구사항을 충족하면서도 프로젝트 전체의 일관성을 유지하기 위한 균형 잡힌 접근법을 적용합니다:

```python
def load_search_trend_config(self) -> Dict:
    """검색 트렌드 설정 파일 로드"""
    try:
        # 1. 중앙 설정 로더를 우선 사용
        from utils.common.config_loader import load_config
        config = load_config("paths", "search_trend_config")
        
        if config:
            if self.debug_mode:
                self.logger.info(f"검색 트렌드 설정 로드 완료: {len(config.get('categories', {}))}개 키워드, "
                              f"{len(config.get('search_types', {}))}개 검색 유형")
            return config
            
        # 2. 실패 시 대체 경로 사용 (fallback)
        config_path = "D:\\구매대행분석\\config\\paths\\search_trend_config.json"
        
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            if self.debug_mode:
                self.logger.info(f"대체 경로에서 검색 트렌드 설정 로드 완료: {len(config.get('categories', {}))}개 키워드, "
                              f"{len(config.get('search_types', {}))}개 검색 유형")
            return config
        else:
            self.logger.warning(f"검색 트렌드 설정 파일을 찾을 수 없음: {config_path}")
            return {}
            
    except Exception as e:
        self.logger.error(f"검색 트렌드 설정 로드 실패: {str(e)}")
        return {}
```

이 접근법의 장점은 다음과 같습니다:
- 중앙화된 설정 로더를 **우선적으로 사용**하여 프로젝트 일관성 유지
- 중앙 설정 로드 실패 시 **대체 경로를 제공**하여 강건성 확보
- 설정 로드 상태에 대한 **상세한 로깅** 제공으로 디버깅 용이성 증대
- 다양한 상황(개발, 테스트, 운영)에서 **유연하게 대응** 가능

## 스키마 및 데이터 검증

트렌드 API의 복잡한 데이터 구조를 효과적으로 관리하기 위해 스키마 기반 검증을 적용합니다:

```python
def validate_trend_params(params: Dict[str, Any]) -> List[str]:
    """
    트렌드 파라미터 유효성 검증 (독립 함수)
    
    Args:
        params (Dict[str, Any]): 검증할 파라미터
        
    Returns:
        List[str]: 오류 메시지 목록
    """
    errors = []
    
    # 필수 카테고리 정보 확인
    if not (params.get('keywords') or params.get('keyword_groups') or params.get('keywordGroups')):
        errors.append("keywords 또는 keyword_groups 중 하나는 필요합니다.")
    
    # 날짜 범위 검증
    start_date = params.get('start_date') or params.get('startDate')
    end_date = params.get('end_date') or params.get('endDate')
    
    if start_date and end_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            
            # 시작일이 종료일보다 이후인 경우
            if start > end:
                errors.append(f"시작 날짜({start_date})가 종료 날짜({end_date})보다 이후입니다.")
                
            # 최대 기간 검증 (1년)
            if (end - start).days > 365:
                errors.append("최대 검색 기간은 1년입니다.")
        except ValueError:
            errors.append("날짜 형식이 올바르지 않습니다. YYYY-MM-DD 형식이어야 합니다.")
    
    # 추가 검증 로직...
    
    return errors
```

## 최적화 모듈 구현

트렌드 API의 호출을 최적화하기 위한 모듈을 구현합니다:

```python
def get_optimized_params(self, keyword: str) -> Dict:
    """
    키워드에 맞는 최적화된 트렌드 파라미터 가져오기
    
    Args:
        keyword (str): 키워드
        
    Returns:
        Dict: 최적화된 파라미터
    """
    # 키워드 정보 및 관련 카테고리 데이터 가져오기
    keyword_info = self.get_keyword_info(keyword)
    category = keyword_info.get("대분류") if keyword_info else None
    
    # 카테고리별 매개변수 준비
    category_params = {}
    if category:
        category_params = {
            "search_params": self.get_category_search_params(category),
            "demographics": self.get_category_demographics(category)
        }
    
    # APIs_utils의 optimize_trend_params 함수를 사용하여 최적화된 매개변수 가져오기
    # 확장된 함수 인터페이스를 활용하여 카테고리 정보 전달
    from .APIs_utils.optimizers.trend_optimizer import optimize_trend_params
    return optimize_trend_params(keyword, category_params=category_params)
```

## 적용 사례 및 권장 패턴

다음은 트렌드 API 모듈에서 스키마와 최적화 모듈을 활용하는 패턴입니다:

```python
@handle_api_errors
@timeit(threshold_ms=200, level="INFO")
def search_trend(self, keywords: Union[List[str], str] = None, start_date: Optional[str] = None, 
               end_date: Optional[str] = None, time_unit: str = "week", 
               device: str = "pc", gender: str = "f", ages: Optional[List[str]] = None,
               keyword_groups: Optional[List[Dict]] = None, **kwargs) -> Dict[str, Any]:
    """네이버 통합 검색어 트렌드 API 호출"""
    # 스키마 활용하여 요청 데이터 생성 및 검증
    from .APIs_utils.schemas.trend_schema import create_trend_request, validate_trend_params
    
    # 복잡한 케이스 확인 - 복잡한 경우 중재자에게 위임
    if self._requires_mediator_handling(kwargs):
        # 중재자 처리 코드...
    
    # 파라미터 검증
    params = {
        "keywords": keywords,
        "start_date": start_date,
        "end_date": end_date,
        "time_unit": time_unit,
        "device": device,
        "gender": gender,
        "ages": ages,
        "keyword_groups": keyword_groups,
        **kwargs
    }
    
    # 스키마를 사용하여 파라미터 검증
    errors = validate_trend_params(params)
    if errors:
        error_msg = f"파라미터 검증 실패: {', '.join(errors)}"
        self.logger.error(error_msg)
        raise ValueError(error_msg)
    
    # 키워드 그룹 데이터 준비
    prepared_keyword_groups = self._prepare_keyword_groups(
        keywords=keywords,
        keyword_groups=keyword_groups,
        group_name=kwargs.get('group_name')
    )
    
    # 키워드 최적화 적용
    first_keyword = None
    if prepared_keyword_groups and prepared_keyword_groups[0].get("keywords"):
        first_keyword = prepared_keyword_groups[0]["keywords"][0]
        
    if first_keyword:
        # 검색 최적화 파라미터 가져오기
        optimized_params = self.get_optimized_params(first_keyword)
        
        # 최적화 파라미터 적용
        # 구현...
    
    # API 요청 데이터 생성 - 스키마 활용
    request_params = {
        # 요청 파라미터 구성...
    }
    
    # 스키마 객체 생성 및 변환
    trend_request = create_trend_request(request_params)
    request_data = trend_request.to_dict()
    
    # API 요청 실행
    response = self._make_api_request(
        self.SEARCH_TREND_API_URL,
        method="POST",
        service="datalab",
        endpoint="search",
        json=request_data
    )
    
    # 응답 검증 및 파싱 (스키마 활용)
    self._validate_trend_response(response)
    
    # 추가 처리 후 응답 반환
    from .APIs_utils.schemas.trend_schema import parse_trend_response
    trend_response = parse_trend_response(response)
    
    return trend_response.to_dict()
```

이 가이드라인을 따르면 네이버 트렌드 API의 특수성을 효과적으로 처리하면서도 프로젝트 전체의 일관성을 유지할 수 있습니다.
