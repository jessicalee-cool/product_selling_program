"""
Expansion Manager - 확산 메타데이터 관리자 (간소화 버전)
- 성분확산/키워드확산 자동 감지
- 메타데이터 보강
- BaseNaverAPI와 통합
"""
from pathlib import Path
from typing import Dict, Any, Optional, List
import json
import logging

# 경로 관리자
from utils.common.path_manager import get_path_manager

# 표준 메타데이터
from ...base.standard_metadata import StandardMetadata


class ExpansionManager:
    """
    확산 메타데이터 관리자
    - 성분확산/키워드확산 타입 자동 감지
    - 확산 그룹 관리
    - 메타데이터 보강
    """
    
    def __init__(self):
        """확산 관리자 초기화"""
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # 설정 경로
        path_manager = get_path_manager()
        self.base_path = Path(path_manager.get_config_path()) / "expansion"
        
        # 캐시
        self._cache = {}
        
        # 확산 타입별 키워드 패턴
        self.expansion_patterns = {
            'ingredient': [
                '성분', '건강기능식품', '화장품성분', '탈모관리성분',
                '검버섯관리성분', '건강식품성분', '영양제', '원료'
            ],
            'keyword_expansion': [
                'AI', '경제', '정책', '산업', '금융', '창업',
                '지원금', '자금', '복지', '정치', '시사', '트렌드'
            ]
        }
        
        # 확산 설정 로드
        self._load_expansion_configs()
        
        self.logger.info("ExpansionManager initialized")
    
    def _load_expansion_configs(self):
        """확산 설정 파일 로드"""
        if not self.base_path.exists():
            self.logger.warning(f"Expansion config path not found: {self.base_path}")
            return
        
        # 성분확산 설정
        ingredient_file = self.base_path / "ingredient_expansion.json"
        if ingredient_file.exists():
            try:
                with open(ingredient_file, 'r', encoding='utf-8') as f:
                    self._cache['ingredient'] = json.load(f)
                    self.logger.info(f"Loaded {len(self._cache['ingredient'])} ingredient groups")
            except Exception as e:
                self.logger.error(f"Failed to load ingredient config: {e}")
        
        # 키워드확산 설정
        keyword_file = self.base_path / "keyword_expansion.json"
        if keyword_file.exists():
            try:
                with open(keyword_file, 'r', encoding='utf-8') as f:
                    self._cache['keyword'] = json.load(f)
                    self.logger.info(f"Loaded {len(self._cache['keyword'])} keyword groups")
            except Exception as e:
                self.logger.error(f"Failed to load keyword config: {e}")
    
    def detect_expansion_type(self, keyword: str) -> str:
        """
        키워드에서 확산 타입 자동 감지
        
        Args:
            keyword: 검색 키워드
            
        Returns:
            확산 타입 (ingredient, keyword_expansion, none)
        """
        keyword_lower = keyword.lower()
        
        # 성분확산 패턴 확인
        for pattern in self.expansion_patterns['ingredient']:
            if pattern in keyword_lower:
                self.logger.debug(f"Detected ingredient expansion for '{keyword}'")
                return 'ingredient'
        
        # 키워드확산 패턴 확인
        for pattern in self.expansion_patterns['keyword_expansion']:
            if pattern in keyword_lower:
                self.logger.debug(f"Detected keyword expansion for '{keyword}'")
                return 'keyword_expansion'
        
        return 'none'
    
    def get_expansion_group(self, keyword: str, expansion_type: Optional[str] = None) -> Dict[str, Any]:
        """
        키워드의 확산 그룹 정보 조회
        
        Args:
            keyword: 검색 키워드
            expansion_type: 확산 타입 (자동 감지 가능)
            
        Returns:
            확산 그룹 정보
        """
        # 확산 타입 자동 감지
        if not expansion_type:
            expansion_type = self.detect_expansion_type(keyword)
        
        if expansion_type == 'none':
            return {
                'type': 'none',
                'group_name': keyword,
                'keywords': [keyword],
                'expanded_count': 0
            }
        
        # 캐시에서 확산 그룹 찾기
        expansion_data = self._cache.get(expansion_type, {})
        
        for group_name, group_info in expansion_data.items():
            keywords = group_info.get('keywords', [])
            if keyword in keywords or any(kw in keyword for kw in keywords):
                return {
                    'type': expansion_type,
                    'group_name': group_name,
                    'keywords': keywords,
                    'expanded_count': len(keywords),
                    'source_keyword': keyword,
                    'metadata': group_info.get('metadata', {})
                }
        
        # 그룹을 찾지 못한 경우
        return {
            'type': expansion_type,
            'group_name': keyword,
            'keywords': [keyword],
            'expanded_count': 0,
            'source_keyword': keyword
        }
    
    def enrich_metadata(self, data: Dict, keyword: str, expansion_type: Optional[str] = None) -> Dict:
        """
        확산 메타데이터로 데이터 보강
        
        Args:
            data: API 응답 데이터
            keyword: 검색 키워드
            expansion_type: 확산 타입
            
        Returns:
            보강된 데이터
        """
        # 확산 그룹 정보 조회
        expansion_info = self.get_expansion_group(keyword, expansion_type)
        
        # expansion_info를 data 레벨에 추가 (StandardMetadata 규격)
        if expansion_info['type'] != 'none':
            data['expansion_info'] = {
                'type': expansion_info['type'],
                'expanded_from': expansion_info.get('source_keyword'),
                'group_name': expansion_info['group_name'],
                'group_count': len(expansion_info['keywords']),
                'expanded_count': expansion_info['expanded_count'],
                'source_keyword': keyword
            }
            
            # 메타데이터 업데이트
            if 'metadata' not in data:
                data['metadata'] = {}
            
            data['metadata']['expansion_type'] = expansion_info['type']
            data['metadata']['is_expanded'] = True
        
        return data
    
    def get_all_expansion_keywords(self, expansion_type: str) -> List[str]:
        """
        특정 확산 타입의 모든 키워드 조회
        
        Args:
            expansion_type: 확산 타입
            
        Returns:
            키워드 리스트
        """
        all_keywords = []
        expansion_data = self._cache.get(expansion_type, {})
        
        for group_info in expansion_data.values():
            keywords = group_info.get('keywords', [])
            all_keywords.extend(keywords)
        
        return list(set(all_keywords))  # 중복 제거
    
    def get_stats(self) -> Dict[str, Any]:
        """
        확산 관리자 통계
        
        Returns:
            통계 정보
        """
        return {
            'ingredient_groups': len(self._cache.get('ingredient', {})),
            'keyword_groups': len(self._cache.get('keyword', {})),
            'total_ingredient_keywords': len(self.get_all_expansion_keywords('ingredient')),
            'total_keyword_expansion_keywords': len(self.get_all_expansion_keywords('keyword_expansion'))
        }


def get_expansion_manager() -> ExpansionManager:
    """
    ExpansionManager 싱글톤 인스턴스
    
    Returns:
        ExpansionManager 인스턴스
    """
    if not hasattr(get_expansion_manager, '_instance'):
        get_expansion_manager._instance = ExpansionManager()
    return get_expansion_manager._instance
