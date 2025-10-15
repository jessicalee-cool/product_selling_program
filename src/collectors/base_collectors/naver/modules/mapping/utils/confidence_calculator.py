"""
매핑 신뢰도 계산 유틸리티 모듈

네이버 매핑 모듈에서 사용하는 신뢰도 계산 메커니즘을 제공합니다.
다양한 매핑에 대한 신뢰도 점수를 계산하고 관리합니다.
"""

from typing import Dict, List, Set, Tuple, Optional, Any, Union
import math

# 공통 유틸리티 임포트
from utils.common.logging_utils import get_logger

class ConfidenceCalculator:
    """매핑 신뢰도 계산을 위한 클래스
    
    다양한 매핑 유형에 대한 신뢰도 점수를 계산하고 판단하는 기능을 제공합니다.
    
    Attributes:
        default_threshold (float): 기본 신뢰도 임계값
        logger (logging.Logger): 로깅을 위한 로거
    """
    
    def __init__(self, default_threshold: float = 0.7):
        """ConfidenceCalculator 초기화
        
        Args:
            default_threshold (float, optional): 기본 신뢰도 임계값. 기본값은 0.7.
        """
        self.default_threshold = default_threshold
        self.logger = get_logger("confidence_calculator")
        
    def calculate_mapping_confidence(self, source: Dict[str, Any], target: Dict[str, Any]) -> float:
        """두 객체 간 매핑 신뢰도 계산
        
        여러 요소(키워드 유사성, 메타데이터 일치도 등)를 고려하여 신뢰도 점수를 계산합니다.
        
        Args:
            source (Dict[str, Any]): 소스 객체 (일반적으로 네이버 카테고리)
            target (Dict[str, Any]): 타겟 객체 (일반적으로 타 플랫폼 카테고리)
            
        Returns:
            float: 0.0 ~ 1.0 사이의 신뢰도 점수
        """
        # 기본 가중치 설정
        weights = {
            'name_similarity': 0.4,
            'keyword_overlap': 0.3,
            'hierarchy_match': 0.2,
            'metadata_match': 0.1
        }
        
        scores = {
            'name_similarity': self._calculate_name_similarity(source, target),
            'keyword_overlap': self._calculate_keyword_overlap(source, target),
            'hierarchy_match': self._calculate_hierarchy_match(source, target),
            'metadata_match': self._calculate_metadata_match(source, target)
        }
        
        # 가중 평균 계산
        weighted_sum = sum(weights[key] * scores[key] for key in weights)
        
        self.logger.debug(f"매핑 신뢰도 계산: {source.get('id', 'unknown')} → {target.get('id', 'unknown')} = {weighted_sum:.2f}")
        
        return weighted_sum
    
    def is_reliable_mapping(self, confidence: float, threshold: Optional[float] = None) -> bool:
        """신뢰도 점수가 임계값을 넘는지 확인
        
        Args:
            confidence (float): 신뢰도 점수
            threshold (Optional[float], optional): 적용할 임계값. 지정하지 않으면 기본값 사용.
            
        Returns:
            bool: 신뢰할 수 있는 매핑인지 여부
        """
        effective_threshold = threshold if threshold is not None else self.default_threshold
        return confidence >= effective_threshold
    
    def compare_confidences(self, conf1: float, conf2: float, margin: float = 0.05) -> int:
        """두 신뢰도 점수 비교
        
        Args:
            conf1 (float): 첫 번째 신뢰도 점수
            conf2 (float): 두 번째 신뢰도 점수
            margin (float, optional): 유의미한 차이로 판단할 마진. 기본값은 0.05.
            
        Returns:
            int: conf1이 더 높으면 1, conf2가 더 높으면 -1, 비슷하면 0
        """
        if abs(conf1 - conf2) < margin:
            return 0
        return 1 if conf1 > conf2 else -1
    
    def adjust_confidence(self, base_confidence: float, adjustment_factors: Dict[str, float]) -> float:
        """컨텍스트 기반 신뢰도 조정
        
        Args:
            base_confidence (float): 기본 신뢰도 점수
            adjustment_factors (Dict[str, float]): 조정 요소와 가중치
            
        Returns:
            float: 조정된 신뢰도 점수 (0.0 ~ 1.0 범위로 제한)
        """
        adjusted = base_confidence
        
        for factor, weight in adjustment_factors.items():
            adjusted += weight
            
        # 0.0 ~ 1.0 범위로 제한
        adjusted = max(0.0, min(1.0, adjusted))
        
        self.logger.debug(f"신뢰도 조정: {base_confidence:.2f} → {adjusted:.2f}")
        
        return adjusted
    
    def _calculate_name_similarity(self, source: Dict[str, Any], target: Dict[str, Any]) -> float:
        """카테고리 이름 유사성 계산
        
        Args:
            source (Dict[str, Any]): 소스 객체
            target (Dict[str, Any]): 타겟 객체
            
        Returns:
            float: 이름 유사성 점수 (0.0 ~ 1.0)
        """
        # 간단한 구현: 이름이 정확히 일치하면 1.0, 아니면 부분 일치도 계산
        source_name = source.get('name', '').lower()
        target_name = target.get('name', '').lower()
        
        if not source_name or not target_name:
            return 0.0
            
        if source_name == target_name:
            return 1.0
            
        # 부분 일치도 계산 (Jaccard 유사도 사용)
        source_words = set(source_name.split())
        target_words = set(target_name.split())
        
        intersection = len(source_words.intersection(target_words))
        union = len(source_words.union(target_words))
        
        return intersection / union if union > 0 else 0.0
    
    def _calculate_keyword_overlap(self, source: Dict[str, Any], target: Dict[str, Any]) -> float:
        """키워드 중복도 계산
        
        Args:
            source (Dict[str, Any]): 소스 객체
            target (Dict[str, Any]): 타겟 객체
            
        Returns:
            float: 키워드 중복도 점수 (0.0 ~ 1.0)
        """
        source_keywords = set(source.get('keywords', []))
        target_keywords = set(target.get('keywords', []))
        
        if not source_keywords or not target_keywords:
            return 0.0
            
        intersection = len(source_keywords.intersection(target_keywords))
        smaller_set_size = min(len(source_keywords), len(target_keywords))
        
        return intersection / smaller_set_size if smaller_set_size > 0 else 0.0
    
    def _calculate_hierarchy_match(self, source: Dict[str, Any], target: Dict[str, Any]) -> float:
        """계층 구조 일치도 계산
        
        Args:
            source (Dict[str, Any]): 소스 객체
            target (Dict[str, Any]): 타겟 객체
            
        Returns:
            float: 계층 구조 일치도 점수 (0.0 ~ 1.0)
        """
        # 부모 카테고리 ID가 있으면 비교
        source_parent = source.get('parent_id')
        target_parent = target.get('parent_id')
        
        # 둘 다 최상위 카테고리(부모 없음)이면 일치
        if source_parent is None and target_parent is None:
            return 1.0
            
        # 둘 중 하나만 최상위면 부분 일치
        if source_parent is None or target_parent is None:
            return 0.5
            
        # 부모 카테고리 ID를 직접 비교하기 어려우므로 
        # 계층 레벨로 비교 (네이버와 타 플랫폼의 ID 체계가 다름)
        source_level = source.get('level', 0)
        target_level = target.get('level', 0)
        
        return 1.0 if source_level == target_level else 0.7
    
    def _calculate_metadata_match(self, source: Dict[str, Any], target: Dict[str, Any]) -> float:
        """메타데이터 일치도 계산
        
        Args:
            source (Dict[str, Any]): 소스 객체
            target (Dict[str, Any]): 타겟 객체
            
        Returns:
            float: 메타데이터 일치도 점수 (0.0 ~ 1.0)
        """
        # 카테고리 속성 비교 (예: 활성화 여부, 우선순위 등)
        matches = 0
        total = 0
        
        # 활성화 여부 비교
        if 'enabled' in source and 'enabled' in target:
            total += 1
            if source['enabled'] == target['enabled']:
                matches += 1
                
        # 우선순위 비교
        if 'priority' in source and 'priority' in target:
            total += 1
            source_priority = source['priority']
            target_priority = target['priority']
            
            # 우선순위 차이가 1 이하면 비슷하다고 간주
            if abs(source_priority - target_priority) <= 1:
                matches += 1
        
        return matches / total if total > 0 else 0.5  # 메타데이터가 없으면 중간값 반환

# 싱글톤 인스턴스
_calculator_instance = None

def get_confidence_calculator(default_threshold: float = 0.7) -> ConfidenceCalculator:
    """ConfidenceCalculator 싱글톤 인스턴스 반환
    
    Args:
        default_threshold (float, optional): 기본 신뢰도 임계값. 기본값은 0.7.
        
    Returns:
        ConfidenceCalculator: 신뢰도 계산기 인스턴스
    """
    global _calculator_instance
    if _calculator_instance is None:
        _calculator_instance = ConfidenceCalculator(default_threshold)
    return _calculator_instance
