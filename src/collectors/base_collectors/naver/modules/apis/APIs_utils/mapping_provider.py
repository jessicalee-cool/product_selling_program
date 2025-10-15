"""
매핑 데이터 제공자 모듈

이 모듈은 네이버 API 모듈에서 사용되는 간단한 매핑 기능을 제공합니다.
주요 기능:
- API 엔드포인트 URL 매핑 (간단한 매핑 기능)
- 간단한 API 매개변수 변환
- 복잡한 매핑은 매핑 매니저로 위임

이 모듈은 API 매니저에 필요한 기본적인 매핑 기능을 제공하며,
복잡한 매핑 작업은 매핑 매니저를 통해 처리합니다.

Version: 2.0
Last Updated: 2025-05-21
"""

from typing import Dict, Any, List, Optional, Tuple
# 지연 임포트로 변경
# from utils.common.logging_utils import get_logger
# from utils.common.config_loader import load_config

# 로컬 매핑 시스템 임포트
from src.collectors.base_collectors.naver.modules.mapping.mapping_manager import get_mapping_manager

# 로거 설정 - 지연 임포트
logger = None

def _get_logger():
    """지연 로거 초기화"""
    global logger
    if logger is None:
        try:
            from utils.common.logging_utils import get_logger
            logger = get_logger("apis_utils.mapping_provider")
        except ImportError:
            import logging
            logger = logging.getLogger("apis_utils.mapping_provider")
    return logger

def _load_config(*args):
    """지연 config_loader 사용"""
    try:
        # 로컬 config_loader를 먼저 시도
        from .config_loader import load_config
        
        # args가 ("mapping", "naver", "category_hierarchy") 형태라면
        if len(args) == 3 and args[0] == "mapping" and args[1] == "naver":
            return load_config("mapping", args[1], args[2])
        elif len(args) == 3 and args[0] == "api":
            return load_config("api", args[1], args[2])
        else:
            # 기본값 반환
            return {}
            
    except ImportError:
        # 로컬 config_loader가 없으면 중앙 config_loader 시도
        try:
            from utils.common.config_loader import get_config_loader
            config_loader = get_config_loader()
            
            # args가 ("mapping", "naver", "category_hierarchy") 형태라면
            if len(args) == 3 and args[0] == "mapping" and args[1] == "naver":
                # config/mapping/naver/naver_categories.json 파일을 로드
                config_path = f"config/mapping/{args[1]}/naver_categories.json"
                return config_loader.load_json_config(config_path, default={})
            elif len(args) == 3 and args[0] == "mapping":
                # 다른 플랫폼의 매핑 파일
                config_path = f"config/mapping/{args[1]}/{args[2]}.json"
                return config_loader.load_json_config(config_path, default={})
            elif len(args) == 3 and args[0] == "api":
                # API 설정 파일
                config_path = f"config/apis/{args[1]}/{args[2]}.json"
                return config_loader.load_json_config(config_path, default={})
            else:
                # 기본 경로 구성
                config_path = "/".join(args) + ".json"
                return config_loader.load_json_config(config_path, default={})
        except ImportError:
            _get_logger().warning("config_loader를 찾을 수 없어 빈 설정 반환")
            return {}
    except Exception as e:
        _get_logger().error(f"설정 로드 중 오류: {e}")
        return {}

# 엔드포인트 매핑 캐싱
_endpoint_mapping_cache = {}

def get_category_mapping(provider: str = "naver", reload: bool = False) -> Dict[str, str]:
    """
    카테고리 매핑 데이터 제공
    
    Args:
        provider: API 제공자 (naver, kakao) - 구글 비활성화
        reload: 캐시 무시하고 다시 로드할지 여부
        
    Returns:
        Dict: 카테고리 이름 -> ID 매핑
    """
    if provider.lower() == "naver":
        # 네이버의 경우 기본 카테고리 매핑 반환 (매핑 매니저를 사용하지 않음)
        # APIs_utils 레벨에서는 간단한 매핑만 제공
        try:
            # 매핑 파일에서 직접 로드
            hierarchy_data = _load_config("mapping", "naver", "category_hierarchy")
            category_mapping = _process_category_hierarchy(hierarchy_data)
            
            if category_mapping:
                _get_logger().debug(f"네이버 카테고리 매핑 로드: {len(category_mapping)}개 항목")
                return category_mapping
            else:
                _get_logger().warning("카테고리 매핑 파일이 비어있음, 기본 카테고리 사용")
                return get_default_categories("naver")
        except Exception as e:
            _get_logger().error(f"카테고리 매핑 로드 실패: {e}, 기본 카테고리 사용")
            return get_default_categories("naver")
    
    # 다른 제공자 처리 (기존 방식 유지)
    hierarchy_data = _load_config("mapping", provider, "category_hierarchy")
    category_mapping = _process_category_hierarchy(hierarchy_data)
    
    _get_logger().debug(f"{provider} 카테고리 매핑 로드: {len(category_mapping)}개 항목")
    return category_mapping

def get_complex_mapping(keyword: str, category_id: str = None, provider: str = "naver") -> Dict[str, Any]:
    """
    복잡한 매핑이 필요한 경우 매핑 매니저로 위임
    
    Args:
        keyword: 키워드
        category_id: 카테고리 ID (선택적)
        provider: API 제공자
        
    Returns:
        Dict: 매핑 결과
    """
    # 복잡한 매핑은 매핑 매니저에 위임
    if provider.lower() == "naver":
        mapping_manager = get_mapping_manager()
        if category_id:
            return mapping_manager.get_keyword_category_mapping(keyword, category_id)
        else:
            return mapping_manager.map_keyword_to_category(keyword)
    
    # 다른 제공자는 기본값 반환
    return {
        "keyword": keyword,
        "category_id": category_id,
        "confidence": 0.0,
        "status": "unsupported_provider"
    }

def get_enhanced_category(category_id: str, provider: str = "naver") -> Dict[str, Any]:
    """
    향상된 카테고리 정보 가져오기
    
    Args:
        category_id: 카테고리 ID
        provider: API 제공자
        
    Returns:
        Dict: 향상된 카테고리 정보
    """
    if provider.lower() == "naver":
        # 새로운 매핑 시스템의 카테고리 향상 기능 활용
        mapping_manager = get_mapping_manager()
        enhancer = mapping_manager.get_category_enhancer()
        return enhancer.enhance_category(category_id)
    
    # 다른 제공자는 빈 정보 반환
    return {}

def get_search_optimization(provider: str = "naver", api_type: Optional[str] = None) -> Dict[str, Any]:
    """
    검색 최적화 설정 제공
    
    Args:
        provider: API 제공자 (naver, kakao) - 구글 비활성화
        api_type: API 유형 (shopping, blog, ...)
        
    Returns:
        Dict: 검색 최적화 설정
    """
    if provider.lower() == "naver":
        # 새로운 매핑 시스템의 설정 제공자 활용
        mapping_manager = get_mapping_manager()
        settings_provider = mapping_manager.get_settings_provider()
        
        # API 유형별 필터링
        if api_type:
            return settings_provider.get_api_settings(api_type)
        
        return settings_provider.get_all_settings()
    
    # 다른 제공자 처리 (기존 방식 유지)
    optimization_data = _load_config("mapping", provider, "search_optimization")
    
    # API 유형별 필터링
    if api_type and "api_settings" in optimization_data:
        return optimization_data.get("api_settings", {}).get(api_type, {})
    
    return optimization_data

def get_api_endpoint(provider: str = "naver", api_type: str = "search") -> str:
    """
    API 엔드포인트 URL 제공
    
    Args:
        provider: API 제공자 (naver, kakao) - 구글 비활성화
        api_type: API 유형 (search, shopping, blog, ...)
        
    Returns:
        str: API 엔드포인트 URL
    """
    # 캐시 확인
    cache_key = f"{provider}_endpoints"
    
    if cache_key not in _endpoint_mapping_cache:
        # API 설정 로드
        api_config = _load_config("api", provider, "base")
        
        # 엔드포인트 매핑 추출
        endpoints = {}
        # 기본 URL에 스키마가 없으면 추가
        base_url = api_config.get("base_url", "") if isinstance(api_config, dict) else ""
        if base_url and not base_url.startswith(('http://', 'https://')):
            base_url = f"https://{base_url.lstrip('/')}"
            _get_logger().info(f"Base URL에 스키마 추가됨: {base_url}")
        
        # API 엔드포인트 처리
        if isinstance(api_config, dict) and "endpoints" in api_config:
            for endpoint_type, endpoint_path in api_config["endpoints"].items():
                # 상대 경로면 기본 URL에 추가
                if endpoint_path.startswith("/"):
                    endpoints[endpoint_type] = f"{base_url}{endpoint_path}"
                elif not endpoint_path.startswith(('http://', 'https://')):
                    # 상대 경로가 아니고 스키마가 없으면 기본 스키마 추가
                    endpoints[endpoint_type] = f"https://{endpoint_path.lstrip('/')}"
                else:
                    endpoints[endpoint_type] = endpoint_path
                    
        # 포맷 기반 엔드포인트 생성
        if isinstance(api_config, dict) and "endpoint_format" in api_config:
            endpoint_format = api_config["endpoint_format"]
            for endpoint_type in api_config.get("available_endpoints", []):
                if endpoint_type not in endpoints:
                    endpoints[endpoint_type] = endpoint_format.format(
                        base_url=base_url,
                        endpoint=endpoint_type
                    )
        
        # 결과 캐싱
        _endpoint_mapping_cache[cache_key] = endpoints
    
    # 요청된 API 유형의 엔드포인트 반환
    endpoints = _endpoint_mapping_cache[cache_key]
    
    if api_type in endpoints:
        endpoint = endpoints[api_type]
        # URL에 스키마가 없으면 추가
        if endpoint and not endpoint.startswith(('http://', 'https://')):
            endpoint = f"https://{endpoint.lstrip('/')}"
            _get_logger().info(f"Endpoint URL에 스키마 추가됨: {endpoint}")
        return endpoint
    
    # 기본 엔드포인트 형식 구성
    api_config = _load_config("api", provider, "base")
    base_url = api_config.get("base_url", "") if isinstance(api_config, dict) else "https://openapi.naver.com"
    # 기본 URL에 스키마가 없으면 추가
    if base_url and not base_url.startswith(('http://', 'https://')):
        base_url = f"https://{base_url.lstrip('/')}"
        _get_logger().info(f"Base URL에 스키마 추가됨: {base_url}")
    
    # 네이버 특화 엔드포인트 패턴
    if provider == "naver":
        if api_type in ["shop", "shopping"]:
            return f"{base_url}/v1/search/shop.json"
        elif api_type == "blog":
            return f"{base_url}/v1/search/blog.json"
        elif api_type == "news":
            return f"{base_url}/v1/search/news.json"
        elif api_type == "datalab" or api_type == "datalab_search":
            return f"{base_url}/v1/datalab/search"
        else:
            return f"{base_url}/v1/search/{api_type}.json"
    
    # 기본 형식
    return f"{base_url}/v1/{api_type}"

def _process_category_hierarchy(hierarchy_data: Dict[str, Any]) -> Dict[str, str]:
    """
    카테고리 계층 구조 처리
    
    Args:
        hierarchy_data: 카테고리 계층 구조 데이터
        
    Returns:
        Dict: 카테고리 이름 -> ID 매핑
    """
    category_mapping = {}
    
    # 계층 구조 확인
    if not hierarchy_data or not isinstance(hierarchy_data, dict):
        _get_logger().warning("카테고리 계층 구조가 비어있거나 유효하지 않음")
        return category_mapping
    
    # 카테고리 데이터 형식 확인
    if "categories" in hierarchy_data:
        # 새로운 형식 (categories 키 아래에 데이터)
        categories = hierarchy_data.get("categories", {})
        
        # 메타데이터 및 계층 구조 항목 제외
        for category_id, category_info in categories.items():
            if category_id in ["_hierarchy", "_metadata"]:
                continue
                
            # 카테고리 이름 추출
            category_name = category_info.get("name", "")
            if category_name:
                category_mapping[category_name] = category_id
            
            # 하위 카테고리 처리
            subcategories = category_info.get("subcategories", {})
            for subcategory_id, subcategory_info in subcategories.items():
                subcategory_name = subcategory_info.get("name", "")
                if subcategory_name:
                    # 전체 경로 포함 (상위/하위)
                    full_path = f"{category_name}/{subcategory_name}"
                    category_mapping[full_path] = subcategory_id
                    
                    # 하위 카테고리 이름만으로도 매핑 제공
                    # 주의: 동일 이름 하위 카테고리 충돌 가능성
                    if subcategory_name not in category_mapping:
                        category_mapping[subcategory_name] = subcategory_id
    else:
        # 이전 형식 (직접 카테고리 매핑)
        for category_name, category_id in hierarchy_data.items():
            category_mapping[category_name] = category_id
    
    return category_mapping

def get_default_categories(provider: str = "naver") -> Dict[str, str]:
    """
    기본 카테고리 매핑 제공 (매핑 파일 로드 실패 시)
    
    Args:
        provider: API 제공자
        
    Returns:
        Dict: 기본 카테고리 매핑
    """
    if provider.lower() == "naver":
        # 새로운 매핑 시스템의 기본 카테고리 사용
        try:
            mapping_manager = get_mapping_manager()
            return mapping_manager.get_default_categories()
        except Exception as e:
            _get_logger().error(f"매핑 매니저에서 기본 카테고리 가져오기 실패: {e}")
            # 실패 시 하드코딩된 카테고리 사용
            return {
                "패션의류": "50000000",
                "패션잡화": "50000001",
                "화장품/미용": "50000002",
                "디지털/가전": "50000003",
                "가구/인테리어": "50000004",
                "출산/육아": "50000005",
                "식품": "50000006",
                "스포츠/레저": "50000007",
                "생활/건강": "50000008",
                "자동차용품": "50000009",
                "도서/음반/DVD": "50000010",
                "문구/오피스": "50000011",
                "반려동물용품": "50000012",
                "여가/생활편의": "50000013",
                "면세점": "50000014",
                "여행/숙박": "50000015",
                "티켓/공연/예약": "50000016",
                "e쿠폰/모바일상품권": "50000017",
                "건강기능식품": "50000018"
            }
    elif provider == "kakao":
        # 카카오 기본 카테고리 (예시)
        return {
            "패션": "FAS",
            "식품": "FOD",
            "가전": "ELEC",
            "디지털": "DIG"
        }
    else:
        return {}  # 빈 매핑

def is_complex_mapping_required(params: Dict[str, Any]) -> bool:
    """
    복잡한 매핑이 필요한지 판단 (API 매니저가 매핑 매니저를 활용할지 결정)
    
    Args:
        params: 요청 파라미터
        
    Returns:
        bool: 복잡한 매핑 필요 여부
    """
    # 새 매핑 시스템을 통한 복잡성 판단 - 매핑 매니저로 위임
    if "provider" in params and params["provider"].lower() == "naver":
        try:
            mapping_manager = get_mapping_manager()
            return mapping_manager.is_complex_mapping_required(params)
        except Exception as e:
            _get_logger().error(f"매핑 복잡성 판단 중 오류: {e}")
    
    # 기본 복잡성 판단 로직 (매핑 매니저가 없거나 오류 발생 시 사용)
    complex_indicators = [
        "complex_hierarchy",
        "cross_mapping",
        "include_all_relations",
        "mapping_target",
        "requires_learning",
        "use_advanced_mapping",
        "categories_with_relations",
        "deep_category_analysis"
    ]
    
    return any(indicator in params for indicator in complex_indicators)
