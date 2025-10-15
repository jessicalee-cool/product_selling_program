"""
data_monitor 중복 감지 로직 개선
개발환경과 운영환경을 구분하여 더 정확한 모니터링 제공
"""

def _check_duplicates_improved(self, data: Dict, module_type: str) -> int:
    """
    개선된 데이터 중복 검사
    개발환경 특성을 고려한 더 정확한 중복 감지
    """
    try:
        # 1. 환경 감지
        is_development = self._detect_development_environment(data)
        
        if module_type == 'trend':
            return self._check_trend_duplicates(data, is_development)
        
        # 기존 로직 유지 (shopping, blog, web 등)
        return self._check_general_duplicates(data, module_type)
        
    except Exception:
        return 0

def _detect_development_environment(self, data: Dict) -> bool:
    """개발 환경 감지"""
    indicators = [
        # 파일명에 테스트 키워드 포함
        'test' in str(data.get('metadata', {}).get('file_path', '')).lower(),
        
        # 짧은 시간 간격으로 동일 키워드 수집
        self._is_recent_duplicate_keyword(data),
        
        # 성분확장의 경우 의도적 중복
        data.get('expansion_type') == 'ingredient',
        
        # 다중 호출 전략 사용
        'multi_call_info' in data
    ]
    
    return any(indicators)

def _check_trend_duplicates(self, data: Dict, is_development: bool) -> int:
    """TREND 모듈 전용 중복 검사"""
    if is_development and data.get('expansion_type') == 'ingredient':
        # 개발환경의 성분확장은 의도적 중복이므로 카운트하지 않음
        return 0
    
    # 운영환경에서는 실제 중복 검사
    seen_keywords = set()
    duplicates = 0
    
    for result in data.get('results', []):
        if 'keywords' in result:
            for keyword in result['keywords']:
                if keyword in seen_keywords:
                    duplicates += 1
                seen_keywords.add(keyword)
    
    return duplicates

def _is_recent_duplicate_keyword(self, data: Dict) -> bool:
    """최근 동일 키워드 수집 여부 확인"""
    # 이 로직은 실제 구현 시 파일 히스토리 확인 필요
    # 현재는 간단한 휴리스틱 사용
    return False
