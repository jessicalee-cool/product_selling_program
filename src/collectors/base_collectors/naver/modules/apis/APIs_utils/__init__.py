"""
API 유틸리티 패키지

이 패키지는 API 매니저와 관련 모듈에서 사용되는 유틸리티를 제공합니다.
주요 기능:
- API 설정 로드 및 관리 (config_loader)
- API 엔드포인트 URL 매핑 (mapping_provider)
- API별 최적화 로직 (optimizers)
- API 요청/응답 스키마 검증 (schemas)
- 통합 API 유틸리티 관리 (api_utils_manager)

APIs_utils는 단순하고 특화된 API 유틸리티 기능에 집중합니다.
복잡한 매핑 작업은 매핑 매니저에, 카테고리 관리는 카테고리 매니저에 위임합니다.

Version: 2.0
Last Updated: 2025-05-21
"""

# 주요 유틸리티 편리한 임포트
from .config_loader import config_loader, load_config
from .mapping_provider import (
    get_api_endpoint,               # API 엔드포인트 URL 매핑
    get_category_mapping,           # 간단한 카테고리 매핑
    get_search_optimization,        # 검색 최적화 설정
    is_complex_mapping_required,    # 복잡한 매핑 필요 여부 판단
    get_complex_mapping             # 복잡한 매핑은 매핑 매니저로 위임
)
from .api_utils_manager import get_api_utils_manager

# 버전 정보
__version__ = '2.0.0'

__all__ = [
    # 설정 로더
    'config_loader', 'load_config',
    
    # 매핑 제공자
    'get_api_endpoint', 'get_category_mapping', 'get_search_optimization',
    'is_complex_mapping_required', 'get_complex_mapping',
    
    # 통합 매니저
    'get_api_utils_manager'
]
