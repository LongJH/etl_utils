"""
Base Validator - Abstract base class for all validators.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
import pandas as pd


class ValidationError(Exception):
    """Custom exception for validation failures."""
    pass


class BaseValidator(ABC):
    """
    Abstract base class for all validators.
    
    Subclasses should:
    1. Define a TYPE class variable (e.g., 'not_empty')
    2. Implement the validate() method
    """
    
    TYPE: str = None  # Must be overridden by subclass
    
    @abstractmethod
    def validate(self, df: pd.DataFrame, rule: Dict[str, Any]):
        """
        Validate DataFrame according to rule.
        
        Args:
            df: DataFrame to validate
            rule: Validation rule configuration
            
        Raises:
            ValidationError: If validation fails
        """
        pass
