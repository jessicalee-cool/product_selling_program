"""
Base abstract class for all quality metrics implementations.
Ensures interface consistency across all API-specific quality metrics.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseQualityMetrics(ABC):
    """Abstract base class for quality metrics calculation"""
    
    @abstractmethod
    def calculate_quality_score(self, data: Dict[str, Any]) -> float:
        """
        Calculate quality score for the given data.
        
        Args:
            data: API response data to evaluate
            
        Returns:
            float: Quality score between 0.0 and 1.0
        """
        pass
    
    @abstractmethod
    def get_metrics_details(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get detailed metrics information.
        
        Args:
            data: API response data to analyze
            
        Returns:
            dict: Detailed metrics with various quality indicators
        """
        pass
    
    @staticmethod
    def _check_field_exists(data: Dict[str, Any], field_path: str) -> bool:
        """
        Check if a field exists in nested dictionary.
        
        Args:
            data: Dictionary to check
            field_path: Dot-separated path to field (e.g., 'data.items')
            
        Returns:
            bool: True if field exists
        """
        current = data
        for field in field_path.split('.'):
            if not isinstance(current, dict) or field not in current:
                return False
            current = current[field]
        return True
    
    @staticmethod
    def _get_nested_value(data: Dict[str, Any], field_path: str, default: Any = None) -> Any:
        """
        Get value from nested dictionary safely.
        
        Args:
            data: Dictionary to access
            field_path: Dot-separated path to field
            default: Default value if field doesn't exist
            
        Returns:
            Value at the specified path or default
        """
        current = data
        for field in field_path.split('.'):
            if not isinstance(current, dict) or field not in current:
                return default
            current = current[field]
        return current
    
    @staticmethod
    def _normalize_score(score: float) -> float:
        """
        Normalize score to be between 0.0 and 1.0.
        
        Args:
            score: Raw score value
            
        Returns:
            float: Normalized score
        """
        return max(0.0, min(1.0, score))
